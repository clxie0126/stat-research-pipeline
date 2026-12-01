#!/usr/bin/env python3
"""Check theory/proofs coverage against proof_obligations.json."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from fact_graph_lib import graph_path, illegal_closures  # noqa: E402

PROVABLE = {
    "PROVABLE_AS_STATED",
    "PROVABLE_AFTER_WEAKENING",
}
CLOSURES = {"CLOSED-LOCAL", "CLOSED-CITED", "BLOCKED"}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def md_proof_files(proof_dir: Path) -> list[Path]:
    if not proof_dir.is_dir():
        return []
    return sorted(
        p
        for p in proof_dir.iterdir()
        if p.suffix.lower() == ".md" and p.name.lower() != "readme.md"
    )


def validate_ledger(ledger: dict, module_id: str, expected_obs: list[str]) -> list[str]:
    errors: list[str] = []
    if ledger.get("module") and ledger["module"] != module_id:
        errors.append(
            f"{module_id}: ledger.module={ledger.get('module')!r} != module id"
        )

    obs_entries = ledger.get("obligations") or []
    if not isinstance(obs_entries, list):
        errors.append(f"{module_id}: ledger.obligations must be a list")
        return errors

    by_id = {
        o.get("id"): o
        for o in obs_entries
        if isinstance(o, dict) and o.get("id")
    }
    for oid in expected_obs:
        if oid not in by_id:
            errors.append(f"{module_id}: ledger missing obligation entry {oid}")

    steps = ledger.get("steps") or []
    if not isinstance(steps, list):
        errors.append(f"{module_id}: ledger.steps must be a list")
        return errors

    blocked_obs: set[str] = set()
    for step in steps:
        if not isinstance(step, dict):
            errors.append(f"{module_id}: non-object step")
            continue
        sid = step.get("id", "?")
        closure = step.get("closure")
        if closure not in CLOSURES:
            errors.append(f"{module_id}: step {sid} bad closure {closure!r}")
        if closure == "CLOSED-CITED":
            if not step.get("citation"):
                errors.append(f"{module_id}: step {sid} CLOSED-CITED missing citation")
            app = step.get("applicability")
            if not isinstance(app, dict) or not any(
                str(app.get(k) or "").strip()
                for k in ("clause_used", "assumption_map", "conclusion_fit")
            ):
                errors.append(
                    f"{module_id}: step {sid} CLOSED-CITED missing applicability block"
                )
        if closure == "BLOCKED":
            oid = step.get("obligation_id")
            if oid:
                blocked_obs.add(str(oid))

    overall = ledger.get("overall_status")
    for o in obs_entries:
        if not isinstance(o, dict):
            continue
        oid = o.get("id")
        st = o.get("status")
        if st in PROVABLE and oid in blocked_obs:
            errors.append(
                f"{module_id}: obligation {oid} marked {st} but has BLOCKED steps"
            )
        if st in PROVABLE and st == "PROVABLE_AS_STATED" and o.get("blockage"):
            errors.append(
                f"{module_id}: obligation {oid} PROVABLE_AS_STATED but blockage set"
            )

    if overall in PROVABLE and blocked_obs:
        # Allow AFTER_WEAKENING only if no BLOCKED — still inconsistent
        errors.append(
            f"{module_id}: overall_status={overall} but BLOCKED steps for {sorted(blocked_obs)}"
        )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check proof file / ledger coverage vs proof_obligations.json"
    )
    parser.add_argument(
        "--workspace",
        type=Path,
        default=Path("workspace/reference-grounded"),
        help="Workspace root containing theory/",
    )
    parser.add_argument(
        "--obligations",
        type=Path,
        default=None,
        help="Override path to proof_obligations.json",
    )
    parser.add_argument(
        "--module",
        action="append",
        default=[],
        help="Limit to module id (repeatable). Default: all modules.",
    )
    parser.add_argument(
        "--require-ledger",
        action="store_true",
        help="Fail if obligation_ledger.json is missing.",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write machine-readable report JSON.",
    )
    parser.add_argument(
        "--check-fact-graph",
        action="store_true",
        help="Fail if a closed fact was not signed by proof-verification.",
    )
    parser.add_argument(
        "--require-fact-graph",
        action="store_true",
        help="Fail if theory/fact_graph.json is missing.",
    )
    args = parser.parse_args()

    ws = args.workspace
    obl_path = args.obligations or (ws / "theory" / "proof_obligations.json")
    if not obl_path.is_file():
        print(f"ERROR: missing {obl_path}", file=sys.stderr)
        return 2

    data = load_json(obl_path)
    modules = data.get("modules") or []
    if not isinstance(modules, list) or not modules:
        print("ERROR: no modules in proof_obligations.json", file=sys.stderr)
        return 2

    want = set(args.module) if args.module else None
    errors: list[str] = []
    warnings: list[str] = []
    report_modules: list[dict] = []

    for mod in modules:
        if not isinstance(mod, dict):
            continue
        mid = mod.get("id")
        if not mid:
            continue
        if want is not None and mid not in want:
            continue

        rel_dir = mod.get("proof_dir") or f"theory/proofs/{mid}/"
        proof_dir = ws / rel_dir if not Path(rel_dir).is_absolute() else Path(rel_dir)
        # Normalize: obligations often store theory/proofs/M2/
        if not proof_dir.is_dir() and (ws / "theory" / "proofs" / mid).is_dir():
            proof_dir = ws / "theory" / "proofs" / mid

        expected_obs = [str(x) for x in (mod.get("obligations") or [])]
        md_files = md_proof_files(proof_dir)
        ledger_path = proof_dir / "obligation_ledger.json"

        entry = {
            "module": mid,
            "proof_dir": str(proof_dir.as_posix()),
            "md_files": [p.name for p in md_files],
            "has_ledger": ledger_path.is_file(),
            "obligations": expected_obs,
        }

        if not proof_dir.is_dir():
            errors.append(f"{mid}: missing proof_dir {proof_dir}")
            entry["ok"] = False
            report_modules.append(entry)
            continue

        if not md_files:
            errors.append(f"{mid}: no Markdown proof files in {proof_dir}")
        else:
            # Soft content check: obligation ids mentioned somewhere in md
            blob = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in md_files)
            for oid in expected_obs:
                if oid not in blob and oid.replace("LEM-", "").replace("THM-", "") not in blob:
                    warnings.append(
                        f"{mid}: obligation id {oid} not found in proof Markdown (advisory)"
                    )

        if ledger_path.is_file():
            try:
                ledger = load_json(ledger_path)
            except json.JSONDecodeError as exc:
                errors.append(f"{mid}: invalid JSON in obligation_ledger.json: {exc}")
            else:
                errors.extend(validate_ledger(ledger, mid, expected_obs))
        else:
            msg = f"{mid}: missing obligation_ledger.json"
            if args.require_ledger:
                errors.append(msg)
            else:
                warnings.append(msg + " (use --require-ledger to fail)")

        status_path = proof_dir / "status.json"
        if not status_path.is_file():
            warnings.append(f"{mid}: missing status.json (advisory)")

        entry["ok"] = not any(e.startswith(f"{mid}:") for e in errors)
        report_modules.append(entry)

    graph_file = graph_path(ws)
    if args.require_fact_graph and not graph_file.is_file():
        errors.append("fact_graph: missing theory/fact_graph.json")
    elif graph_file.is_file() and (args.check_fact_graph or args.require_fact_graph):
        try:
            graph = load_json(graph_file)
        except json.JSONDecodeError as exc:
            errors.append(f"fact_graph: invalid JSON: {exc}")
        else:
            errors.extend(f"fact_graph: {msg}" for msg in illegal_closures(graph))
    elif args.check_fact_graph and not graph_file.is_file():
        warnings.append("fact_graph: missing theory/fact_graph.json (advisory)")

    payload = {
        "schema_version": "1.0",
        "package": "proof-drafting",
        "checked_at": utc_now(),
        "workspace": str(ws.as_posix()),
        "require_ledger": bool(args.require_ledger),
        "modules": report_modules,
        "errors": errors,
        "warnings": warnings,
        "ok": len(errors) == 0,
    }

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    if errors:
        print(
            f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s), "
            f"{len(report_modules)} module(s)",
            file=sys.stderr,
        )
        return 1

    print(
        f"OK: coverage passed for {len(report_modules)} module(s) "
        f"({len(warnings)} warning(s))"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
