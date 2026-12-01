#!/usr/bin/env python3
"""Initialize or reset the review-revise loop_state.json."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from review_loop import (  # noqa: E402
    CAP,
    LoopError,
    apply_init_to_existing,
    discover_workspace,
    dump_json,
    load_json,
    new_loop_state,
    paths_for_workspace,
    posix,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Initialize review-revise loop state. "
        "Will not reopen a finished or in-progress loop unless --force."
    )
    parser.add_argument(
        "--workspace",
        type=Path,
        default=None,
        help="Paper workspace root (default: discover unique/live workspace).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="loop_state.json path (default: {workspace}/reports/peer-review/loop_state.json).",
    )
    parser.add_argument("--max-rounds", type=int, required=True, help="1..20")
    parser.add_argument(
        "--manuscript",
        type=str,
        default=None,
        help="Manuscript path stored in state (default: manuscript/main.tex, or main.tex on a venue fork).",
    )
    parser.add_argument(
        "--review-start-round",
        type=int,
        default=None,
        help="First scientific review label (default 1 on new loops). "
        "Use 17 to continue after R16. Omitted on an existing ask_rounds file so the stored start is kept.",
    )
    parser.add_argument(
        "--cycle",
        type=int,
        default=None,
        help="Optional cycle counter (metadata only).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing state (resets counters). Required to leave post_accept_verified or exit_gate_clear.",
    )
    args = parser.parse_args()

    if not (1 <= args.max_rounds <= CAP):
        raise SystemExit(f"--max-rounds must be in 1..{CAP} (got {args.max_rounds})")

    ws = args.workspace.resolve() if args.workspace else discover_workspace()
    out = args.out if args.out is not None else paths_for_workspace(ws)["state"]
    manuscript = args.manuscript or posix(paths_for_workspace(ws)["manuscript"])

    try:
        if out.exists() and not args.force:
            state = apply_init_to_existing(
                load_json(out),
                max_rounds=args.max_rounds,
                manuscript=manuscript,
                review_start_round_n=args.review_start_round,
            )
        else:
            state = new_loop_state(
                max_rounds=args.max_rounds,
                manuscript=manuscript,
                review_start_round_n=args.review_start_round or 1,
                cycle=args.cycle,
            )
    except LoopError as exc:
        print(f"ERROR: {exc}")
        return 2

    dump_json(out, state)
    print(f"Wrote {posix(out.resolve())}")
    print(
        f"max_rounds={state['max_rounds']} phase={state['phase']} "
        f"prose_r0_completed={state.get('prose_r0_completed')} "
        f"review_start_round={state.get('review_start_round')} "
        f"current_review_round={state.get('current_review_round')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
