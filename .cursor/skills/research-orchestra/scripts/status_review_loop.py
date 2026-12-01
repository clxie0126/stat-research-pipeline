#!/usr/bin/env python3
"""Report and optionally advance review-revise loop_state.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from review_loop import (  # noqa: E402
    LoopError,
    ai_flavor_from_findings,
    apply_contribution_audit_done,
    apply_contribution_lean_done,
    apply_exit_audit_done,
    apply_extend,
    apply_review_done,
    apply_revise_done,
    finish_contribution_checkpoint,
    blocking_open_after_review,
    dai_open_count,
    discover_workspace,
    dump_json,
    ensure_loop_fields,
    escalate_from_findings,
    format_status,
    load_json,
    paths_for_workspace,
    posix,
    route_after_prose_apply,
    route_after_prose_audit,
    route_after_review,
    sync_review_pointer,
    utc_now,
    workspace_from_state_path,
)
from test_review_loop import run_self_test  # noqa: E402


def resolve_paths(args: argparse.Namespace) -> tuple[Path, Path, Path]:
    if args.state is not None:
        state_path = args.state
        ws = args.workspace.resolve() if args.workspace else workspace_from_state_path(state_path)
    else:
        ws = args.workspace.resolve() if args.workspace else discover_workspace()
        state_path = paths_for_workspace(ws)["state"]
    paths = paths_for_workspace(ws)
    tracker = args.tracker if args.tracker is not None else paths["tracker"]
    return ws, state_path, tracker


def auto_dai_findings(ws: Path, state: dict, explicit: Path | None) -> Path | None:
    if explicit is not None:
        return explicit
    label = state.get("prose_round_label")
    if not label:
        return None
    cand = paths_for_workspace(ws)["prose_root"] / str(label) / "findings.json"
    return cand if cand.is_file() else None


def venue_fallback_for(ws: Path) -> str:
    profile = ws / "venue_profile.json"
    if not profile.is_file():
        return ""
    try:
        data = load_json(profile)
    except (OSError, json.JSONDecodeError):
        return ""
    venue = data.get("venue") if isinstance(data, dict) else ""
    return str(venue).strip() if isinstance(venue, str) else ""


def auto_exit_memo(ws: Path, state: dict, explicit: Path | None) -> Path | None:
    if explicit is not None:
        return explicit
    label = state.get("contribution_label")
    if not label:
        return None
    cand = paths_for_workspace(ws)["review_root"] / str(label) / "exit_checkpoint.json"
    return cand if cand.is_file() else None


def auto_contribution_memo(ws: Path, state: dict, explicit: Path | None) -> Path | None:
    if explicit is not None:
        return explicit
    label = state.get("contribution_label")
    if not label:
        return None
    cand = paths_for_workspace(ws)["review_root"] / str(label) / "contribution_checkpoint.json"
    return cand if cand.is_file() else None


def auto_review_findings(ws: Path, k: int, explicit: Path | None) -> Path | None:
    if explicit is not None:
        return explicit
    cand = paths_for_workspace(ws)["review_root"] / f"R{k}" / "review_findings.json"
    return cand if cand.is_file() else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Status / sync review-revise loop.")
    parser.add_argument(
        "--workspace",
        type=Path,
        default=None,
        help="Paper workspace root (default: discover unique/live workspace).",
    )
    parser.add_argument(
        "--state",
        type=Path,
        default=None,
        help="loop_state.json (default: {workspace}/reports/peer-review/loop_state.json).",
    )
    parser.add_argument(
        "--tracker",
        type=Path,
        default=None,
        help="revision_tracker.json (default: {workspace}/reports/peer-review/revision_tracker.json).",
    )
    parser.add_argument(
        "--findings",
        type=Path,
        help="review_findings.json (default: {workspace}/reports/peer-review/R{k}/review_findings.json).",
    )
    parser.add_argument(
        "--dai-findings",
        type=Path,
        help="DAI findings.json (default: {workspace}/reports/patterned-prose/{prose_round_label}/findings.json).",
    )
    parser.add_argument(
        "--sync-from-tracker",
        action="store_true",
        help="Pull recommendation/blocking counts from tracker into loop_state.",
    )
    parser.add_argument(
        "--mark-review-done",
        type=int,
        metavar="K",
        help="Scientific round *label* K finished (count += 1; K is not stored as the count).",
    )
    parser.add_argument(
        "--mark-revise-done",
        type=int,
        metavar="K",
        help="Revise hop for scientific round *label* K finished (revises_completed is a count).",
    )
    parser.add_argument(
        "--mark-prose-audit-done",
        action="store_true",
        help="Current prose audit finished; route to apply, R{k}V, or review.",
    )
    parser.add_argument(
        "--mark-prose-apply-done",
        action="store_true",
        help="DAI apply + passing claim-lock; route to R{k}V, verify review, or review.",
    )
    parser.add_argument(
        "--mark-exit-audit-done",
        action="store_true",
        help="Exit checkpoint memo is written. No major change stops; a major change executes.",
    )
    parser.add_argument(
        "--exit-memo",
        type=Path,
        default=None,
        help=(
            "exit_checkpoint.json "
            "(default: reports/peer-review/{contribution_label}/exit_checkpoint.json)."
        ),
    )
    parser.add_argument(
        "--mark-contribution-audit-done",
        action="store_true",
        help="Contribution checkpoint memo is written; route to Lean or plan execution.",
    )
    parser.add_argument(
        "--contribution-memo",
        type=Path,
        default=None,
        help=(
            "contribution_checkpoint.json "
            "(default: reports/peer-review/{contribution_label}/contribution_checkpoint.json)."
        ),
    )
    parser.add_argument(
        "--mark-contribution-lean-done",
        action="store_true",
        help="Proof-orchestra handoff finished; continue plan execution.",
    )
    parser.add_argument(
        "--lean-status",
        choices=("returned", "blocked"),
        default=None,
        help="returned: named obligations closed. blocked: honest proof-orchestra stop.",
    )
    parser.add_argument(
        "--mark-contribution-execute-done",
        action="store_true",
        help="Contribution plan executed under claim-lock; resume review or the deferred cap stop.",
    )
    parser.add_argument(
        "--extend",
        type=int,
        metavar="M",
        help="Raise user_max_rounds to M (1-20) after max_rounds_reached. Refuses terminal stops.",
    )
    parser.add_argument("--write", action="store_true", help="Persist updates to --state.")
    parser.add_argument("--self-test", action="store_true", help="Run routing unit checks and exit.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    ws, state_path, tracker_path = resolve_paths(args)

    if not state_path.exists():
        print(f"MISSING state: {posix(state_path)}")
        print("Run init_review_loop.py --workspace <ws> after asking the user for max_rounds.")
        return 2

    state = load_json(state_path)
    ensure_loop_fields(state)
    tracker = load_json(tracker_path) if tracker_path.exists() else None

    try:
        if args.extend is not None:
            if args.sync_from_tracker and tracker is not None:
                state["last_recommendation"] = tracker.get(
                    "recommendation_latest", state.get("last_recommendation")
                )
                state["blocking_open_count"] = blocking_open_after_review(tracker)
            apply_extend(state, args.extend)

        if args.sync_from_tracker and tracker is not None and args.extend is None:
            state["last_recommendation"] = tracker.get(
                "recommendation_latest", state.get("last_recommendation")
            )
            state["blocking_open_count"] = blocking_open_after_review(tracker)

        if args.mark_review_done is not None:
            k = args.mark_review_done
            findings_path = auto_review_findings(ws, k, args.findings)
            review_findings = load_json(findings_path) if findings_path and findings_path.exists() else None
            apply_review_done(state, k)
            if review_findings is not None:
                state["ai_flavor_open"] = ai_flavor_from_findings(review_findings)
            if args.sync_from_tracker and tracker is not None:
                state["last_recommendation"] = tracker.get(
                    "recommendation_latest", state.get("last_recommendation")
                )
                state["blocking_open_count"] = blocking_open_after_review(tracker)
            state.setdefault("history", []).append(
                {
                    "at": utc_now(),
                    "event": "review_done",
                    "round": k,
                    "ai_flavor_open": state.get("ai_flavor_open"),
                    "polish_role_before": state.get("polish_role"),
                }
            )
            route_after_review(
                state,
                state.get("blocking_open_count"),
                state.get("last_recommendation"),
            )

        if args.mark_revise_done is not None:
            k = args.mark_revise_done
            apply_revise_done(state, k)
            state.setdefault("history", []).append(
                {"at": utc_now(), "event": "revise_done", "round": k}
            )

        if args.mark_prose_audit_done:
            dai_path = auto_dai_findings(ws, state, args.dai_findings)
            dai_findings = load_json(dai_path) if dai_path and dai_path.exists() else None
            if dai_findings is not None:
                state["dai_open_count"] = dai_open_count(dai_findings)
                state["escalate_to_peer_review"] = escalate_from_findings(dai_findings)
            open_n = int(state.get("dai_open_count") or 0)
            apply_used = int(state.get("prose_apply_this_hop") or 0)
            escalate = bool(state.get("escalate_to_peer_review"))
            state.setdefault("history", []).append(
                {
                    "at": utc_now(),
                    "event": "prose_audit_done",
                    "prose_round": state.get("prose_round"),
                    "prose_round_label": state.get("prose_round_label"),
                    "polish_role": state.get("polish_role"),
                    "dai_open_count": open_n,
                    "escalate_to_peer_review": escalate,
                }
            )
            route_after_prose_audit(state, open_n, escalate, apply_used)

        contribution_marks = sum(
            1
            for flag in (
                args.mark_contribution_audit_done,
                args.mark_contribution_lean_done,
                args.mark_contribution_execute_done,
                args.mark_exit_audit_done,
            )
            if flag
        )
        if contribution_marks > 1:
            raise LoopError("Pass only one contribution or exit mark per invocation")

        if args.mark_exit_audit_done:
            memo_path = auto_exit_memo(ws, state, args.exit_memo)
            if memo_path is None or not memo_path.is_file():
                label = state.get("contribution_label")
                raise LoopError(
                    "Missing exit checkpoint memo. Write "
                    f"reports/peer-review/{label}/exit_checkpoint.json first."
                )
            apply_exit_audit_done(
                state,
                load_json(memo_path),
                venue_fallback=venue_fallback_for(ws),
            )

        if args.mark_contribution_audit_done:
            memo_path = auto_contribution_memo(ws, state, args.contribution_memo)
            if memo_path is None or not memo_path.is_file():
                label = state.get("contribution_label")
                raise LoopError(
                    "Missing contribution checkpoint memo. Write "
                    f"reports/peer-review/{label}/contribution_checkpoint.json first."
                )
            apply_contribution_audit_done(
                state,
                load_json(memo_path),
                venue_fallback=venue_fallback_for(ws),
            )

        if args.mark_contribution_lean_done:
            if args.lean_status is None:
                raise LoopError("--mark-contribution-lean-done requires --lean-status")
            apply_contribution_lean_done(state, args.lean_status)

        if args.mark_contribution_execute_done:
            finish_contribution_checkpoint(state)

        if args.mark_prose_apply_done:
            state.setdefault("history", []).append(
                {
                    "at": utc_now(),
                    "event": "prose_apply_done",
                    "prose_round": state.get("prose_round"),
                    "prose_round_label": state.get("prose_round_label"),
                    "polish_role": state.get("polish_role"),
                }
            )
            route_after_prose_apply(state)

        sync_review_pointer(state)
        state["updated_at"] = utc_now()
    except LoopError as exc:
        print(f"ERROR: {exc}")
        print(format_status(state))
        return 2

    if args.write:
        dump_json(state_path, state)

    print(format_status(state))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
