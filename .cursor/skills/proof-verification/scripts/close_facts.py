#!/usr/bin/env python3
"""Close or block fact-graph obligations. Only proof-verification may call this."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

DRAFTING_SCRIPTS = Path(__file__).resolve().parents[2] / "proof-drafting" / "scripts"
if str(DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DRAFTING_SCRIPTS))

from fact_graph_lib import (  # noqa: E402
    close_fact,
    dump_json,
    graph_path,
    load_or_empty,
    rebuild_graph,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sign a fact closed or blocked after proof-verification."
    )
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--obligation", required=True)
    parser.add_argument("--verdict", choices=("closed", "blocked"), required=True)
    parser.add_argument("--notes", default=None)
    parser.add_argument(
        "--closer",
        default="proof-verification",
        help="Must stay proof-verification. Other skills must not call this script.",
    )
    args = parser.parse_args()

    ws = args.workspace.resolve()
    graph = rebuild_graph(ws, load_or_empty(ws))
    try:
        close_fact(
            graph,
            args.obligation,
            closer=args.closer,
            verdict=args.verdict,
            notes=args.notes,
        )
    except (KeyError, PermissionError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    out = graph_path(ws)
    dump_json(out, graph)
    fact = next(f for f in graph["facts"] if f["id"] == args.obligation)
    print(f"wrote {out}")
    print(
        f"obligation={args.obligation} closure={fact.get('closure')} "
        f"closed_by={fact.get('closed_by')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
