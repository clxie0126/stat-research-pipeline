#!/usr/bin/env python3
"""Print the next open obligation hop for proof-orchestra."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

DRAFTING_SCRIPTS = Path(__file__).resolve().parents[2] / "proof-drafting" / "scripts"
if str(DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DRAFTING_SCRIPTS))

from fact_graph_lib import (  # noqa: E402
    dump_json,
    graph_path,
    load_or_empty,
    next_open_obligation,
    rebuild_graph,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pick the next obligation hop.")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--module", default=None)
    parser.add_argument("--require-predecessors-closed", action="store_true")
    parser.add_argument("--write-graph", action="store_true")
    args = parser.parse_args()

    ws = args.workspace.resolve()
    graph = rebuild_graph(ws, load_or_empty(ws))
    if args.write_graph:
        dump_json(graph_path(ws), graph)
    nxt = next_open_obligation(
        graph,
        module=args.module,
        require_predecessors_closed=args.require_predecessors_closed,
    )
    if nxt is None:
        print("next_obligation=")
        print("STATUS: no open obligation")
        return 0
    fact = next(f for f in graph["facts"] if f["id"] == nxt)
    print(f"next_obligation={nxt}")
    print(f"module={fact.get('module')}")
    print(f"closure={fact.get('closure')}")
    print(f"depends_on={','.join(fact.get('depends_on') or [])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
