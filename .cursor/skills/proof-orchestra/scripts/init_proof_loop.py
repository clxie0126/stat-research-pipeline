#!/usr/bin/env python3
"""Initialize or update reports/proof/loop_state.json (per-obligation hops)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

CAP = 10
DEFAULT_N = 5

DRAFTING_SCRIPTS = Path(__file__).resolve().parents[2] / "proof-drafting" / "scripts"
if str(DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DRAFTING_SCRIPTS))

from fact_graph_lib import (  # noqa: E402
    dump_json,
    facts_by_id,
    graph_path,
    hop_first_phase,
    load_or_empty,
    next_open_obligation,
    rebuild_graph,
)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_hop(
    workspace: Path,
    module: str | None,
    obligation: str | None,
    require_preds: bool,
) -> tuple[str, str | None, dict]:
    graph = rebuild_graph(workspace, load_or_empty(workspace))
    dump_json(graph_path(workspace), graph)
    by_id = facts_by_id(graph)
    if obligation:
        if obligation not in by_id:
            raise SystemExit(f"unknown obligation {obligation}")
        fact = by_id[obligation]
        fact_mod = fact.get("module")
        if module and fact_mod and fact_mod != module:
            raise SystemExit(f"{obligation} belongs to {fact_mod}, not {module}")
        return obligation, fact_mod or module, graph
    nxt = next_open_obligation(
        graph,
        module=module,
        require_predecessors_closed=require_preds,
    )
    if not nxt:
        scope = f" in module {module}" if module else ""
        raise SystemExit(f"no open obligation{scope}")
    return nxt, by_id[nxt].get("module") or module, graph


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize proof-orchestra loop state.")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--module", type=str, default=None)
    parser.add_argument("--obligation", type=str, default=None)
    parser.add_argument("--max-repair-rounds", type=int, required=True)
    parser.add_argument("--preserve-existing-gates", action="store_true")
    parser.add_argument("--require-predecessors-closed", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if not (1 <= args.max_repair_rounds <= CAP):
        raise SystemExit(f"--max-repair-rounds must be in 1..{CAP}")

    skill_root = Path(__file__).resolve().parents[1]
    workspace = args.workspace.resolve()
    out = workspace / "reports" / "proof" / "loop_state.json"
    out.parent.mkdir(parents=True, exist_ok=True)

    oid, module, graph = resolve_hop(
        workspace,
        args.module,
        args.obligation,
        args.require_predecessors_closed,
    )
    first_phase = hop_first_phase(workspace, module, oid, graph)
    rel_graph = "theory/fact_graph.json"

    if out.exists() and not args.force:
        state = load_json(out)
        state["max_repair_rounds"] = args.max_repair_rounds
        state["module"] = module
        state["obligation"] = oid
        state["hop_unit"] = "obligation"
        state["fact_graph"] = rel_graph
        state["workspace"] = str(workspace).replace("\\", "/")
        state["require_predecessors_closed"] = bool(args.require_predecessors_closed) or bool(
            state.get("require_predecessors_closed")
        )
        state["preserve_existing_gates"] = bool(args.preserve_existing_gates) or bool(
            state.get("preserve_existing_gates")
        )
        if state.get("phase") in {None, "ask_rounds", "stopped"}:
            state["phase"] = first_phase
            state["stop_reason"] = None
            state["draft_skipped"] = first_phase == "formalize"
        state["updated_at"] = utc_now()
        state.setdefault("history", []).append(
            {
                "at": state["updated_at"],
                "event": "set_max_repair_rounds",
                "max_repair_rounds": args.max_repair_rounds,
                "module": module,
                "obligation": oid,
            }
        )
    else:
        state = load_json(skill_root / "assets" / "templates" / "loop_state.json")
        now = utc_now()
        state.update(
            {
                "workspace": str(workspace).replace("\\", "/"),
                "module": module,
                "obligation": oid,
                "hop_unit": "obligation",
                "fact_graph": rel_graph,
                "max_repair_rounds": args.max_repair_rounds,
                "max_repair_rounds_cap": CAP,
                "default_rounds_if_user_says_default": DEFAULT_N,
                "repairs_used": 0,
                "phase": first_phase,
                "draft_skipped": first_phase == "formalize",
                "lake_build_ok": None,
                "headline_sorry_count": None,
                "support_sorry_count": None,
                "unregistered_sorry_count": None,
                "preserve_existing_gates": bool(args.preserve_existing_gates),
                "require_predecessors_closed": bool(args.require_predecessors_closed),
                "stop_reason": None,
                "history": [
                    {
                        "at": now,
                        "event": "init",
                        "max_repair_rounds": args.max_repair_rounds,
                        "module": module,
                        "obligation": oid,
                        "phase": first_phase,
                    }
                ],
                "created_at": now,
                "updated_at": now,
            }
        )

    out.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")
    print(
        f"module={state['module']} obligation={state.get('obligation')} "
        f"phase={state['phase']} max_repair_rounds={state['max_repair_rounds']} "
        f"draft_skipped={state.get('draft_skipped')} hop_unit={state.get('hop_unit')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
