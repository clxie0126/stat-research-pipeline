#!/usr/bin/env python3
"""Report and advance proof-orchestra loop_state.json."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

DRAFTING_SCRIPTS = Path(__file__).resolve().parents[2] / "proof-drafting" / "scripts"
if str(DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DRAFTING_SCRIPTS))

from fact_graph_lib import (  # noqa: E402
    dump_json,
    facts_by_id,
    graph_path,
    hop_first_phase,
    load_or_empty,
    mark_drafted,
    next_open_obligation,
    rebuild_graph,
)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_lean_status(workspace: Path, state: dict, inventory: dict | None, build: dict | None) -> None:
    out = workspace / "verification" / "lean_status.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    lake_ok = bool(state.get("lake_build_ok"))
    unreg = int(state.get("unregistered_sorry_count") or 0)
    missing = len((inventory or {}).get("missing_obligation_decls") or [])
    headline = int(state.get("headline_sorry_count") or 0)
    support = int(state.get("support_sorry_count") or 0)
    exp = lake_ok and unreg == 0 and missing == 0
    scan_path = workspace / "reports" / "proof" / "sorry_citation_scan.json"
    scan: dict | None = None
    if scan_path.is_file():
        try:
            scan = json.loads(scan_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            scan = None
    external_ok = bool(
        scan
        and scan.get("scope") == "package"
        and scan.get("applied") is True
        and int(scan.get("purged_count") or 0) == 0
        and not scan.get("blocked_by_prior_purge")
    )
    # A kept sorry names a locatable external result, including on THM-*.
    ms = exp and (external_ok or headline == 0)
    payload = {
        "schema_version": "1.0",
        "package": "lean-formalization",
        "workspace": str(workspace).replace("\\", "/"),
        "module": state.get("module"),
        "obligation": state.get("obligation"),
        "lean_formalization_complete": bool(
            state.get("phase") == "stopped" and state.get("stop_reason") == "module_complete"
        ),
        "lake_build_ok": lake_ok,
        "headline_sorry_count": headline,
        "support_sorry_count": support,
        "unregistered_sorry_count": unreg,
        "preserve_existing_gates": bool(state.get("preserve_existing_gates")),
        "allow_experiment_design_lean": exp if lake_ok else False,
        "allow_manuscript_handoff_lean": ms if lake_ok else False,
        "sorry_citation_scan": "reports/proof/sorry_citation_scan.json",
        "external_sorry_only": external_ok,
        "inventory": "theory/lean/sorry_inventory.json",
        "build_report": "theory/lean/build_report.json",
        "build_returncode": (build or {}).get("returncode"),
        "notes": (
            "Parallel to reports/readiness_status.json; informal allow_* left unchanged "
            "because preserve_existing_gates is true."
            if state.get("preserve_existing_gates")
            else "Lean gates may be copied into readiness_status by proof-verification when preserve_existing_gates is false."
        ),
        "updated_at": utc_now(),
    }
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}")


def sync_graph(workspace: Path) -> dict:
    graph = rebuild_graph(workspace, load_or_empty(workspace))
    dump_json(graph_path(workspace), graph)
    return graph


def finish_audit(state: dict, workspace: Path) -> None:
    """Advance one hop only after proof-verification signed the current fact."""
    hop = state.get("hop_unit") == "obligation" and state.get("obligation")
    if not hop:
        state["phase"] = "sorry_scan"
        state["stop_reason"] = None
        state.setdefault("history", []).append(
            {"at": utc_now(), "event": "audit_done_pending_sorry_scan"}
        )
        return

    graph = sync_graph(workspace)
    current = facts_by_id(graph).get(str(state["obligation"]), {})
    closure = current.get("closure")
    closer = current.get("closed_by")
    if closure == "blocked":
        state["phase"] = "stopped"
        state["stop_reason"] = "needs_user"
        state.setdefault("history", []).append(
            {
                "at": utc_now(),
                "event": "audit_blocked",
                "obligation": state.get("obligation"),
            }
        )
        print(
            f"WARN: {state.get('obligation')} is blocked; orchestra cannot close or skip.",
            file=sys.stderr,
        )
        return
    if closure != "closed" or closer != "proof-verification":
        state["phase"] = "stopped"
        state["stop_reason"] = "needs_user"
        state.setdefault("history", []).append(
            {
                "at": utc_now(),
                "event": "audit_unsigned",
                "obligation": state.get("obligation"),
                "closure": closure,
            }
        )
        print(
            "ERROR: current obligation is not signed closed by proof-verification "
            f"(closure={closure!r}, closed_by={closer!r}). Run close_facts.py.",
            file=sys.stderr,
        )
        return

    nxt = next_open_obligation(
        graph,
        module=state.get("module"),
        require_predecessors_closed=bool(state.get("require_predecessors_closed")),
    )
    if not nxt:
        state["phase"] = "sorry_scan"
        state["stop_reason"] = None
        state.setdefault("history", []).append(
            {
                "at": utc_now(),
                "event": "audit_done_pending_sorry_scan",
                "obligation": state.get("obligation"),
                "module_complete": False,
            }
        )
        return

    first = hop_first_phase(workspace, state.get("module"), nxt, graph)
    state["obligation"] = nxt
    state["phase"] = first
    state["stop_reason"] = None
    state["draft_skipped"] = first == "formalize"
    state.setdefault("history", []).append(
        {
            "at": utc_now(),
            "event": "hop_advance",
            "from_closed": current.get("id"),
            "obligation": nxt,
            "phase": first,
        }
    )
    print(f"advanced hop -> {nxt} phase={first}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Status / sync proof-orchestra loop.")
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, default=None)
    parser.add_argument("--build-report", type=Path, default=None)
    parser.add_argument("--mark-draft-done", action="store_true")
    parser.add_argument("--mark-formalize-done", action="store_true")
    parser.add_argument("--mark-build-done", action="store_true")
    parser.add_argument("--ok", action="store_true", help="With --mark-build-done: lake succeeded.")
    parser.add_argument("--missing-toolchain", action="store_true")
    parser.add_argument("--mark-repair-done", action="store_true")
    parser.add_argument("--mark-audit-done", action="store_true")
    parser.add_argument(
        "--mark-sorry-scan-done",
        action="store_true",
        help="After sorry_scan. --ok means every remaining sorry is an explicit external citation.",
    )
    parser.add_argument("--inventory-fail", action="store_true")
    parser.add_argument("--needs-user", action="store_true")
    parser.add_argument("--write-lean-status", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    if not args.state.exists():
        print(f"MISSING state: {args.state}")
        print("Run init_proof_loop.py after asking the user for max_repair_rounds.")
        return 2

    state = load_json(args.state)
    workspace = Path(state.get("workspace") or args.state.resolve().parents[2])
    inventory = load_json(args.inventory) if args.inventory and args.inventory.exists() else None
    build = load_json(args.build_report) if args.build_report and args.build_report.exists() else None

    if inventory:
        state["headline_sorry_count"] = inventory.get("headline_sorry_count")
        state["support_sorry_count"] = inventory.get("support_sorry_count")
        state["unregistered_sorry_count"] = len(inventory.get("unregistered_sorry") or [])

    if args.mark_draft_done:
        state["phase"] = "formalize"
        state["stop_reason"] = None
        oid = state.get("obligation")
        if state.get("hop_unit") == "obligation" and oid:
            graph = sync_graph(workspace)
            try:
                mark_drafted(graph, str(oid))
                dump_json(graph_path(workspace), graph)
            except (KeyError, ValueError) as exc:
                print(f"WARN: fact-graph draft mark skipped: {exc}", file=sys.stderr)
        state.setdefault("history", []).append(
            {"at": utc_now(), "event": "draft_done", "obligation": oid}
        )

    if args.mark_formalize_done:
        state["phase"] = "build"
        state["stop_reason"] = None
        state.setdefault("history", []).append(
            {"at": utc_now(), "event": "formalize_done", "obligation": state.get("obligation")}
        )

    if args.mark_build_done:
        if args.missing_toolchain:
            state["phase"] = "stopped"
            state["stop_reason"] = "missing_toolchain"
            state["lake_build_ok"] = False
        elif args.ok:
            state["lake_build_ok"] = True
            if args.inventory_fail:
                state["phase"] = "stopped"
                state["stop_reason"] = "inventory_fail"
            else:
                state["phase"] = "audit"
                state["stop_reason"] = None
        else:
            state["lake_build_ok"] = False
            used = int(state.get("repairs_used") or 0)
            cap = int(state.get("max_repair_rounds") or 0)
            if used >= cap:
                state["phase"] = "stopped"
                state["stop_reason"] = "max_repair_rounds"
            else:
                state["phase"] = "repair"
                state["stop_reason"] = None
        state.setdefault("history", []).append(
            {
                "at": utc_now(),
                "event": "build_done",
                "ok": bool(args.ok),
                "phase": state.get("phase"),
                "obligation": state.get("obligation"),
            }
        )

    if args.mark_repair_done:
        state["repairs_used"] = int(state.get("repairs_used") or 0) + 1
        state["phase"] = "build"
        state["stop_reason"] = None
        state.setdefault("history", []).append(
            {"at": utc_now(), "event": "repair_done", "repairs_used": state["repairs_used"]}
        )

    if args.needs_user:
        state["phase"] = "stopped"
        state["stop_reason"] = "needs_user"
        state.setdefault("history", []).append({"at": utc_now(), "event": "needs_user"})

    if args.mark_audit_done:
        finish_audit(state, workspace)

    if args.mark_sorry_scan_done:
        if state.get("phase") != "sorry_scan":
            print("ERROR: --mark-sorry-scan-done requires phase=sorry_scan", file=sys.stderr)
            return 2
        if args.ok:
            state["phase"] = "stopped"
            state["stop_reason"] = "module_complete"
        else:
            state["phase"] = "stopped"
            state["stop_reason"] = "sorry_purged"
            state["lake_build_ok"] = False
        state.setdefault("history", []).append(
            {
                "at": utc_now(),
                "event": "sorry_scan_done",
                "ok": bool(args.ok),
                "obligation": state.get("obligation"),
            }
        )

    state["updated_at"] = utc_now()

    if args.write:
        args.state.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.write_lean_status:
        write_lean_status(workspace, state, inventory, build)

    remaining = None
    if state.get("max_repair_rounds") is not None:
        remaining = max(0, int(state["max_repair_rounds"]) - int(state.get("repairs_used") or 0))

    print(f"phase={state.get('phase')} stop_reason={state.get('stop_reason')}")
    print(
        f"module={state.get('module')} obligation={state.get('obligation')} "
        f"hop_unit={state.get('hop_unit')} max_repair_rounds={state.get('max_repair_rounds')} "
        f"repairs_used={state.get('repairs_used')} repairs_remaining={remaining}"
    )
    print(
        f"lake_build_ok={state.get('lake_build_ok')} "
        f"headline_sorry={state.get('headline_sorry_count')} "
        f"support_sorry={state.get('support_sorry_count')} "
        f"unregistered={state.get('unregistered_sorry_count')}"
    )
    print(f"preserve_existing_gates={state.get('preserve_existing_gates')}")

    phase = state.get("phase")
    if phase == "ask_rounds":
        print("ACTION: ask user for max_repair_rounds (1-10; default=5)")
    elif phase == "draft":
        print("ACTION: run proof-drafting on the current obligation")
    elif phase == "formalize":
        print("ACTION: run lean-formalization focused on the current obligation")
    elif phase == "build":
        print("ACTION: check_lean_build.py then inventory_sorry.py")
    elif phase == "repair":
        print("ACTION: lean-formalization repair (kernel errors only)")
    elif phase == "audit":
        print("ACTION: proof-verification Pass5 then close_facts.py")
    elif phase == "sorry_scan":
        module = state.get("module") or ""
        print(
            "ACTION: scan_sorry_citations.py --apply"
            + (f" --module {module}" if module else "")
            + "; keep an explicit external citation, purge every other sorry in this module"
        )
    elif phase == "stopped":
        print(f"ACTION: loop stopped ({state.get('stop_reason')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
