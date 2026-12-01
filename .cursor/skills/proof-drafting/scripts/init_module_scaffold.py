#!/usr/bin/env python3
"""Scaffold theory/proofs/<module>/ from proof_obligations.json templates."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def render_proof_md(module_id: str, obligations: list[str], depends: str) -> str:
    rows = "\n".join(
        f"| `{oid}` | `PROVABLE_AS_STATED` | |" for oid in obligations
    ) or "| | | |"
    return f"""# Module: `{module_id}`

**Module:** `{module_id}`  
**Proof status:** `drafting`  
**Depends on:** {depends}  
**Stage locks:** (see `theory/proof_obligations.json` → `locks`)

---

## Claim inventory

| Obligation | Status | Notes |
|---|---|---|
{rows}

---

## Assumptions

- (copy from `theory/assumptions.md` as needed)

## Notation

- (copy from `theory/notation_freeze.md` as needed)

## Proof strategy

(to be filled)

## Dependency map

1. (to be filled)

---

## Proof

(to be filled per obligation)

---

## Corrections or missing assumptions

- 

## Open risks

- 
"""


def build_ledger(module_id: str, obligations: list[str], now: str, legacy: bool) -> dict:
    obs_entries = []
    steps = []
    for i, oid in enumerate(obligations, start=1):
        obs_entries.append(
            {
                "id": oid,
                "status": "PROVABLE_AS_STATED",
                "corrected_claim": None,
                "blockage": None,
            }
        )
        steps.append(
            {
                "id": f"S{i}",
                "obligation_id": oid,
                "summary": (
                    f"{'Legacy backfill' if legacy else 'Scaffold'} stub for {oid}; "
                    "re-rate closures in proof-verification"
                ),
                "closure": "CLOSED-LOCAL",
                "citation": None,
                "applicability": None,
                "suggested_use_tag": "B",
                "notes": "legacy_backfill" if legacy else "scaffold",
            }
        )
    return {
        "schema_version": "1.0",
        "package": "proof-drafting",
        "module": module_id,
        "updated_at": now,
        "overall_status": "PROVABLE_AS_STATED",
        "obligations": obs_entries,
        "steps": steps,
        "awaiting_user": False,
        "awaiting_user_reason": None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create empty proof.md / ledger / status for a module"
    )
    parser.add_argument(
        "--workspace",
        type=Path,
        default=Path("workspace/reference-grounded"),
    )
    parser.add_argument("--module", required=True, help="Module id, e.g. M2")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite proof.md / ledger / status if present",
    )
    parser.add_argument(
        "--legacy-backfill",
        action="store_true",
        help=(
            "If proofs already exist, only create missing ledger/status "
            "with CLOSED-LOCAL stubs per obligation (for W2 wiring)."
        ),
    )
    args = parser.parse_args()

    ws = args.workspace
    obl_path = ws / "theory" / "proof_obligations.json"
    if not obl_path.is_file():
        raise SystemExit(f"missing {obl_path}")

    data = load_json(obl_path)
    mod = next(
        (
            m
            for m in data.get("modules") or []
            if isinstance(m, dict) and m.get("id") == args.module
        ),
        None,
    )
    if not mod:
        raise SystemExit(f"module {args.module!r} not in proof_obligations.json")

    rel = mod.get("proof_dir") or f"theory/proofs/{args.module}/"
    proof_dir = ws / rel
    proof_dir.mkdir(parents=True, exist_ok=True)

    obligations = [str(x) for x in (mod.get("obligations") or [])]
    now = utc_now()
    existing_md = [
        p
        for p in proof_dir.glob("*.md")
        if p.name.lower() != "readme.md"
    ]

    proof_md = proof_dir / "proof.md"
    if args.legacy_backfill and existing_md:
        print(f"keep existing proof Markdown under {proof_dir}")
    elif proof_md.exists() and not args.force:
        print(f"skip proof.md (exists): {proof_md}")
    else:
        depends = ", ".join(mod.get("flags") or []) or "(see module_schedule)"
        proof_md.write_text(
            render_proof_md(args.module, obligations, depends),
            encoding="utf-8",
        )
        print(f"wrote {proof_md}")

    ledger_path = proof_dir / "obligation_ledger.json"
    if ledger_path.exists() and not args.force:
        print(f"skip ledger (exists): {ledger_path}")
    else:
        ledger = build_ledger(
            args.module, obligations, now, legacy=bool(args.legacy_backfill)
        )
        ledger_path.write_text(
            json.dumps(ledger, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"wrote {ledger_path}")

    status_path = proof_dir / "status.json"
    if status_path.exists() and not args.force:
        print(f"skip status (exists): {status_path}")
    else:
        status = {
            "schema_version": "1.0",
            "module": args.module,
            "status": "draft_proved" if args.legacy_backfill else "drafting",
            "overall_provability": (
                "PROVABLE_AS_STATED" if args.legacy_backfill else None
            ),
            "obligations_done": list(obligations) if args.legacy_backfill else [],
            "obligations_blocked": [],
            "awaiting_user": False,
            "updated_at": now,
            "notes": "legacy_backfill" if args.legacy_backfill else "scaffold",
        }
        status_path.write_text(
            json.dumps(status, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"wrote {status_path}")

    print(f"OK: scaffold ready at {proof_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
