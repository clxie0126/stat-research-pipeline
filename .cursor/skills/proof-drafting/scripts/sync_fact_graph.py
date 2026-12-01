#!/usr/bin/env python3
"""Rebuild theory/fact_graph.json and cascade-reopen on statement hash drift."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from fact_graph_lib import (  # noqa: E402
    dump_json,
    graph_path,
    illegal_closures,
    load_or_empty,
    mark_drafted,
    next_open_obligation,
    rebuild_graph,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync the obligation fact graph.")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument(
        "--mark-drafted",
        metavar="OID",
        help="Set one obligation to drafted (proof-drafting only; cannot close).",
    )
    parser.add_argument("--draft-status", default=None)
    parser.add_argument("--module", default=None, help="Used with --print-next.")
    parser.add_argument("--print-next", action="store_true")
    parser.add_argument(
        "--require-predecessors-closed",
        action="store_true",
        help="With --print-next, skip facts whose lemma/theorem deps are not closed.",
    )
    parser.add_argument("--check-closer", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ws = args.workspace.resolve()
    previous = load_or_empty(ws)
    graph = rebuild_graph(ws, previous)

    if args.mark_drafted:
        try:
            mark_drafted(graph, args.mark_drafted, args.draft_status)
        except (KeyError, ValueError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    closer_errors = illegal_closures(graph)
    if args.check_closer or closer_errors:
        for err in closer_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        if closer_errors:
            return 1

    out = graph_path(ws)
    if args.dry_run:
        print(f"DRY-RUN would write {out}")
    else:
        dump_json(out, graph)
        print(f"wrote {out}")

    n_closed = sum(1 for f in graph["facts"] if f.get("closure") == "closed")
    n_reopen = len(graph.get("reopened") or [])
    print(
        f"facts={len(graph['facts'])} closed={n_closed} "
        f"reopened={n_reopen} edges={len(graph['edges'])}"
    )
    if graph.get("reopened"):
        print("reopened: " + ", ".join(graph["reopened"]))

    if args.print_next:
        nxt = next_open_obligation(
            graph,
            module=args.module,
            require_predecessors_closed=args.require_predecessors_closed,
        )
        print(f"next_obligation={nxt or ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
