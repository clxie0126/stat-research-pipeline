#!/usr/bin/env python3
"""Routing / init / extend unit checks for research-orchestra."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from review_loop import (
    ACCEPT,
    POLISH_DONE,
    POLISH_INITIAL,
    POLISH_NONE,
    POLISH_VERIFY,
    POLISH_VERIFY_REVIEW,
    STOP_MINOR,
    LoopError,
    apply_contribution_audit_done,
    apply_contribution_lean_done,
    apply_exit_audit_done,
    apply_extend,
    apply_init_to_existing,
    apply_review_done,
    apply_revise_done,
    finish_contribution_checkpoint,
    discover_workspace,
    ensure_loop_fields,
    last_completed_round,
    new_loop_state,
    next_review_round,
    qel_cycle8_start_state,
    repo_root,
    route_after_prose_apply,
    route_after_prose_audit,
    route_after_review,
    sync_review_pointer,
)


def run_self_test() -> int:
    failures: list[str] = []

    def check(name: str, cond: bool) -> None:
        if not cond:
            failures.append(name)

    _test_local_routing(check)
    _test_contribution_checkpoint(check)
    _test_exit_gate(check)
    _test_qel_global(check)
    _test_init_extend(check)
    _test_workspace_discovery(check)
    _test_venue_fork_manuscript_path(check)
    _test_live_qel_file_readonly(check)

    if failures:
        print("SELF-TEST FAIL:")
        for name in failures:
            print(f"- {name}")
        return 1
    print("SELF-TEST OK")
    return 0


def _test_local_routing(check) -> None:
    s = {
        "max_rounds": 3,
        "user_max_rounds": 3,
        "review_start_round": 1,
        "reviews_completed": 2,
        "current_review_round": 2,
        "polish_role": POLISH_NONE,
        "post_accept_bonus_granted": False,
        "history": [],
        "prose_round": 0,
    }
    route_after_review(s, 0, ACCEPT)
    check("accept-mid-budget-polish", s["phase"] == "prose_audit")
    check("accept-mid-no-bonus", s["max_rounds"] == 3 and not s["post_accept_bonus_granted"])
    check("accept-mid-label", s.get("prose_round_label") == "R2P")
    check("accept-mid-role", s["polish_role"] == POLISH_INITIAL)
    check("accept-mid-current-stays-label", s["current_review_round"] == 2)
    check("accept-mid-count-unchanged", s["reviews_completed"] == 2)

    s = {
        "max_rounds": 3,
        "user_max_rounds": 3,
        "review_start_round": 1,
        "reviews_completed": 3,
        "current_review_round": 3,
        "polish_role": POLISH_NONE,
        "post_accept_bonus_granted": False,
        "history": [],
        "prose_round": 0,
    }
    route_after_review(s, 0, ACCEPT)
    check("accept-at-cap-bonus", s["max_rounds"] == 4 and s["post_accept_bonus_granted"] is True)
    check("accept-at-cap-polish", s["phase"] == "prose_audit" and s["polish_role"] == POLISH_INITIAL)
    check("accept-at-cap-label", s.get("prose_round_label") == "R3P")

    s = {
        "max_rounds": 4,
        "user_max_rounds": 3,
        "review_start_round": 1,
        "reviews_completed": 4,
        "current_review_round": 4,
        "polish_role": POLISH_VERIFY_REVIEW,
        "post_accept_bonus_granted": True,
        "history": [],
    }
    route_after_review(s, 0, ACCEPT)
    check("verify-accept-exit", s["phase"] == "exit_audit" and s.get("contribution_label") == "E1")
    apply_exit_audit_done(s, _exit_clear_memo(s))
    check("verify-accept-stop", s["phase"] == "stopped" and s["stop_reason"] == "post_accept_verified")
    check("verify-accept-done", s["polish_role"] == POLISH_DONE)

    s = {
        "max_rounds": 3,
        "user_max_rounds": 3,
        "review_start_round": 1,
        "reviews_completed": 2,
        "current_review_round": 2,
        "polish_role": POLISH_NONE,
        "history": [],
    }
    route_after_review(s, 0, STOP_MINOR)
    check("minor-revises", s["phase"] == "revise" and s.get("stop_reason") is None)

    s = {
        "max_rounds": 3,
        "user_max_rounds": 3,
        "review_start_round": 1,
        "reviews_completed": 3,
        "current_review_round": 3,
        "polish_role": POLISH_NONE,
        "history": [],
    }
    route_after_review(s, 0, STOP_MINOR)
    check("minor-at-cap-exit", s["phase"] == "exit_audit" and s.get("exit_gate_origin") == "minor")
    apply_exit_audit_done(s, _exit_clear_memo(s))
    check("minor-at-cap-clear", s["phase"] == "stopped" and s["stop_reason"] == "exit_gate_clear")

    blocked_minor = {
        "max_rounds": 3,
        "user_max_rounds": 3,
        "review_start_round": 1,
        "reviews_completed": 3,
        "current_review_round": 3,
        "polish_role": POLISH_NONE,
        "history": [],
    }
    route_after_review(blocked_minor, 1, STOP_MINOR)
    check(
        "minor-with-blocking-at-cap",
        blocked_minor["phase"] == "stopped"
        and blocked_minor["stop_reason"] == "max_rounds_reached",
    )

    s = {
        "max_rounds": 3,
        "user_max_rounds": 3,
        "review_start_round": 1,
        "reviews_completed": 1,
        "current_review_round": 1,
        "polish_role": POLISH_NONE,
        "history": [],
    }
    route_after_review(s, 2, "major_revision")
    check("major-revises", s["phase"] == "revise")
    check("major-revise-action-label", last_completed_round(s) == 1)

    s = {
        "max_rounds": 4,
        "user_max_rounds": 3,
        "review_start_round": 1,
        "reviews_completed": 4,
        "current_review_round": 4,
        "polish_role": POLISH_VERIFY_REVIEW,
        "history": [],
    }
    route_after_review(s, 1, "major_revision")
    check("verify-major-at-cap", s["phase"] == "stopped" and s["stop_reason"] == "max_rounds_reached")
    check("verify-major-reset-role", s["polish_role"] == POLISH_NONE)

    s = {
        "polish_role": POLISH_INITIAL,
        "prose_round": 2,
        "prose_apply_this_hop": 0,
        "prose_r0_completed": True,
    }
    route_after_prose_audit(s, open_n=0, escalate=False, apply_used=0)
    check("p-clean-to-v", s["phase"] == "prose_audit" and s["polish_role"] == POLISH_VERIFY)
    check("p-clean-label", s.get("prose_round_label") == "R2V")

    s = {
        "polish_role": POLISH_INITIAL,
        "prose_round": 2,
        "prose_apply_this_hop": 0,
        "escalate_to_peer_review": False,
    }
    route_after_prose_audit(s, open_n=3, escalate=True, apply_used=0)
    check("p-escalate-apply", s["phase"] == "prose_apply" and s["escalate_to_peer_review"] is True)
    route_after_prose_apply(s)
    check("p-escalate-apply-then-review", s["phase"] == "review" and s["polish_role"] == POLISH_NONE)

    s = {
        "polish_role": POLISH_VERIFY,
        "prose_round": 2,
        "prose_apply_this_hop": 0,
    }
    route_after_prose_audit(s, open_n=0, escalate=False, apply_used=0)
    check("v-clean-to-verify-review", s["phase"] == "review" and s["polish_role"] == POLISH_VERIFY_REVIEW)

    s = {
        "polish_role": POLISH_INITIAL,
        "prose_round": 2,
        "prose_apply_this_hop": 0,
        "escalate_to_peer_review": False,
        "dai_open_count": 2,
    }
    route_after_prose_apply(s)
    check("p-apply-to-v", s["phase"] == "prose_audit" and s["polish_role"] == POLISH_VERIFY)

    s = {"polish_role": POLISH_NONE, "prose_round": 0, "prose_apply_this_hop": 0}
    route_after_prose_audit(s, open_n=0, escalate=False, apply_used=0)
    check("r0-clean-to-review", s["phase"] == "review" and s.get("prose_r0_completed") is True)

    s = new_loop_state(max_rounds=3, manuscript="manuscript/main.tex")
    apply_review_done(s, 1)
    check("local-mark-count-is-1", s["reviews_completed"] == 1)
    check("local-mark-current-is-1", s["current_review_round"] == 1)
    try:
        apply_review_done(s, 1)
        check("local-mark-wrong-round-raises", False)
    except LoopError:
        check("local-mark-wrong-round-raises", True)
    apply_review_done(s, 2)
    check("local-mark-second-count-2", s["reviews_completed"] == 2 and s["current_review_round"] == 2)


def _finish_major_round(state: dict, k: int, *, ai_flavor: bool = False) -> None:
    apply_review_done(state, k)
    state["last_recommendation"] = "major_revision"
    state["blocking_open_count"] = 1
    state["ai_flavor_open"] = ai_flavor
    route_after_review(state, 1, "major_revision")
    if state.get("phase") == "revise":
        apply_revise_done(state, k)


def _exit_clear_memo(state: dict, **overrides: object) -> dict:
    memo: dict = {
        "checkpoint": state.get("contribution_label"),
        "revises_completed": int(state.get("revises_completed") or 0),
        "reviews_completed": int(state.get("reviews_completed") or 0),
        "target_venue": "",
        "contribution_evaluation": (
            "The contribution is the rate bound already proved. "
            "Wording can still be tightened, and that is not a new claim."
        ),
        "meets_target_venue": "unset",
        "optimization_suggestions": ["Tighten the contribution paragraph without changing the theorem."],
        "major_change": False,
        "plan": [],
        "needs_lean": False,
        "lean_obligations": [],
    }
    memo.update(overrides)
    return memo


def _exit_major_memo(state: dict, **overrides: object) -> dict:
    memo = _exit_clear_memo(state)
    memo.update(
        {
            "target_venue": "Annals of Statistics",
            "meets_target_venue": "no",
            "venue_gap": "The journal bar needs a sharper theorem than the one currently proved.",
            "major_change": True,
            "plan": [
                {
                    "id": "OPT-1",
                    "action": "Align the contribution sentence after the new rate statement is proved.",
                    "owner_skill": "manuscript-writing",
                }
            ],
            "needs_lean": False,
            "lean_obligations": [],
        }
    )
    memo.update(overrides)
    return memo


def _contribution_memo(state: dict, **overrides: object) -> dict:
    memo: dict = {
        "checkpoint": state.get("contribution_label"),
        "revises_completed": state.get("revises_completed"),
        "reviews_completed": state.get("reviews_completed"),
        "target_venue": "Annals of Statistics",
        "contribution_evaluation": (
            "The rate bound is the contribution. The comparator class is still narrower "
            "than a top-journal reader will expect."
        ),
        "meets_target_venue": "no",
        "venue_gap": "The novelty against the journal bar is not yet sharp enough.",
        "optimization_suggestions": [
            "Restate the contribution against the journal bar without widening the theorem."
        ],
        "plan": [
            {
                "id": "OPT-1",
                "action": "Rewrite the contribution paragraph under claim-lock.",
                "owner_skill": "manuscript-writing",
            }
        ],
        "needs_lean": False,
        "lean_obligations": [],
    }
    memo.update(overrides)
    return memo


def _test_contribution_checkpoint(check) -> None:
    early = new_loop_state(max_rounds=20, manuscript="manuscript/main.tex")
    for k in range(1, 5):
        _finish_major_round(early, k)
    check("c4-still-review", early["phase"] == "review")
    check("c4-revises", early["revises_completed"] == 4)
    check("c4-no-label", early.get("contribution_label") is None)

    fifth = new_loop_state(max_rounds=20, manuscript="manuscript/main.tex")
    for k in range(1, 5):
        _finish_major_round(fifth, k)
    _finish_major_round(fifth, 5)
    check("c5-audit", fifth["phase"] == "contribution_audit")
    check("c5-label", fifth.get("contribution_label") == "C5")
    check("c5-milestone", fifth.get("contribution_milestone") == 5)
    check("c5-resume-review", fifth.get("contribution_resume_phase") == "review")
    check("c5-next-is-6", fifth.get("current_review_round") == 6)
    check("c5-count-still-5", fifth["reviews_completed"] == 5)
    check("c5-not-yet-consumed", fifth.get("contribution_checkpoint_at") == 0)

    prose = new_loop_state(max_rounds=20, manuscript="manuscript/main.tex")
    for k in range(1, 5):
        _finish_major_round(prose, k)
    _finish_major_round(prose, 5, ai_flavor=True)
    check("c5-prose-before-checkpoint", prose["phase"] == "prose_audit")
    check("c5-prose-label", prose.get("prose_round_label") == "R5")
    route_after_prose_audit(prose, open_n=0, escalate=False, apply_used=0)
    check("c5-after-prose-audit", prose["phase"] == "contribution_audit")
    check("c5-after-prose-label", prose.get("contribution_label") == "C5")

    accepted = new_loop_state(max_rounds=20, manuscript="manuscript/main.tex")
    for k in range(1, 5):
        _finish_major_round(accepted, k)
    apply_review_done(accepted, 5)
    accepted["last_recommendation"] = ACCEPT
    accepted["blocking_open_count"] = 0
    route_after_review(accepted, 0, ACCEPT)
    check("accept-skips-checkpoint", accepted["phase"] == "prose_audit")
    check("accept-skips-checkpoint-role", accepted.get("polish_role") == POLISH_INITIAL)
    check("accept-skips-checkpoint-revises", accepted["revises_completed"] == 4)

    capped = new_loop_state(max_rounds=5, manuscript="manuscript/main.tex")
    for k in range(1, 5):
        _finish_major_round(capped, k)
    apply_review_done(capped, 5)
    capped["last_recommendation"] = "major_revision"
    capped["blocking_open_count"] = 1
    route_after_review(capped, 1, "major_revision")
    check("cap5-checkpoint-before-stop", capped["phase"] == "contribution_audit")
    check("cap5-resume-stopped", capped.get("contribution_resume_phase") == "stopped")
    check("cap5-revises-still-4", capped["revises_completed"] == 4)
    check("cap5-reviews-5", capped["reviews_completed"] == 5)
    apply_contribution_audit_done(capped, _contribution_memo(capped))
    check("cap5-execute", capped["phase"] == "contribution_execute")
    finish_contribution_checkpoint(capped)
    check("cap5-then-stop", capped["phase"] == "stopped")
    check("cap5-stop-reason", capped.get("stop_reason") == "max_rounds_reached")
    check("cap5-consumed", capped.get("contribution_checkpoint_at") == 5)

    lean = new_loop_state(max_rounds=20, manuscript="manuscript/main.tex")
    for k in range(1, 6):
        _finish_major_round(lean, k)
    check("lean-at-audit", lean["phase"] == "contribution_audit")
    memo = _contribution_memo(
        lean,
        needs_lean=True,
        lean_obligations=["THM-rate"],
        plan=[
            {
                "id": "OPT-1",
                "action": "Close the rate theorem in Lean before citing it as proved.",
                "owner_skill": "proof-orchestra",
            },
            {
                "id": "OPT-2",
                "action": "After the fact closes, align the contribution sentence with the proved statement.",
                "owner_skill": "manuscript-writing",
            },
        ],
    )
    apply_contribution_audit_done(lean, memo)
    check("lean-breakthrough", lean["phase"] == "proof_breakthrough")
    check("lean-obligations", lean.get("contribution_lean_obligations") == ["THM-rate"])
    try:
        finish_contribution_checkpoint(lean)
        check("lean-blocks-execute-first", False)
    except LoopError:
        check("lean-blocks-execute-first", True)
    try:
        apply_review_done(lean, 6)
        check("lean-blocks-next-review", False)
    except LoopError as exc:
        check("lean-blocks-next-review", "contribution checkpoint" in str(exc))
    apply_contribution_lean_done(lean, "blocked")
    check("lean-blocked-to-execute", lean["phase"] == "contribution_execute")
    check("lean-status-blocked", lean.get("contribution_lean_status") == "blocked")
    held_reviews = lean["reviews_completed"]
    finish_contribution_checkpoint(lean)
    check("lean-resumes-review", lean["phase"] == "review")
    check("lean-resumes-r6", lean.get("current_review_round") == 6)
    check("lean-does-not-count-as-review", lean["reviews_completed"] == held_reviews)
    check("lean-milestone-consumed", lean.get("contribution_checkpoint_at") == 5)

    no_venue = new_loop_state(max_rounds=20, manuscript="manuscript/main.tex")
    for k in range(1, 6):
        _finish_major_round(no_venue, k)
    try:
        apply_contribution_audit_done(
            no_venue,
            _contribution_memo(no_venue, target_venue="", meets_target_venue="yes"),
        )
        check("unset-venue-cannot-meet", False)
    except LoopError as exc:
        check("unset-venue-cannot-meet", "unset" in str(exc))
    apply_contribution_audit_done(
        no_venue,
        _contribution_memo(no_venue, target_venue=""),
        venue_fallback="Journal of the American Statistical Association",
    )
    check("venue-fallback-stored", no_venue.get("target_venue") == "Journal of the American Statistical Association")
    check(
        "venue-fallback-judged",
        no_venue.get("contribution_meets_target_venue") == "no",
    )


def _arm_verify_accept(state: dict, reviews: int, current: int, max_rounds: int) -> None:
    state["reviews_completed"] = reviews
    state["current_review_round"] = current
    state["phase"] = "review"
    state["polish_role"] = POLISH_VERIFY_REVIEW
    state["max_rounds"] = max_rounds
    state["post_accept_bonus_granted"] = True
    state["last_recommendation"] = ACCEPT
    state["blocking_open_count"] = 0


def _test_exit_gate(check) -> None:
    mid = new_loop_state(max_rounds=3, manuscript="manuscript/main.tex")
    mid["reviews_completed"] = 1
    mid["current_review_round"] = 1
    mid["phase"] = "review"
    mid["polish_role"] = POLISH_NONE
    route_after_review(mid, 0, STOP_MINOR)
    check("exit-minor-with-budget-revises", mid["phase"] == "revise")

    first = new_loop_state(max_rounds=2, manuscript="manuscript/main.tex")
    _arm_verify_accept(first, reviews=2, current=2, max_rounds=2)
    route_after_review(first, 0, ACCEPT)
    check("exit-accept-phase", first["phase"] == "exit_audit")
    check("exit-accept-label", first.get("contribution_label") == "E1")
    check("exit-accept-origin", first.get("exit_gate_origin") == "accept")
    held_n = first["user_max_rounds"]
    apply_exit_audit_done(first, _exit_major_memo(first))
    check("exit-major-executes", first["phase"] == "contribution_execute")
    finish_contribution_checkpoint(first)
    check("exit-restart-prose", first["phase"] == "prose_audit" and first.get("prose_round_label") == "R0")
    check("exit-restart-start", first["review_start_round"] == 3 and first["current_review_round"] == 3)
    check("exit-restart-counts", first["reviews_completed"] == 0 and first["revises_completed"] == 0)
    check("exit-restart-reuses-n", first["max_rounds"] == held_n and first["post_accept_bonus_granted"] is False)
    check("exit-restart-count", first.get("exit_gate_restarts") == 1)
    check("exit-restart-cycle", first.get("cycle") == 2)

    _arm_verify_accept(first, reviews=2, current=4, max_rounds=3)
    route_after_review(first, 0, ACCEPT)
    check("exit-second-label", first.get("contribution_label") == "E2")
    apply_exit_audit_done(
        first,
        _exit_major_memo(
            first,
            needs_lean=True,
            lean_obligations=["THM-rate"],
            plan=[
                {
                    "id": "OPT-1",
                    "action": "Prove the sharper rate before citing it.",
                    "owner_skill": "proof-orchestra",
                }
            ],
        ),
    )
    check("exit-second-lean", first["phase"] == "proof_breakthrough")
    apply_contribution_lean_done(first, "blocked")
    try:
        finish_contribution_checkpoint(first)
        check("exit-blocked-does-not-restart", False)
    except LoopError as exc:
        check("exit-blocked-does-not-restart", "blocked" in str(exc))
    check("exit-blocked-stays", first["phase"] == "contribution_execute" and first.get("exit_gate_restarts") == 1)
    apply_contribution_lean_done(first, "returned")
    finish_contribution_checkpoint(first)
    check("exit-second-restart", first["phase"] == "prose_audit" and first.get("exit_gate_restarts") == 2)
    check("exit-third-cycle", first.get("cycle") == 3 and first["review_start_round"] == 5)

    cleared = new_loop_state(max_rounds=2, manuscript="manuscript/main.tex")
    cleared["reviews_completed"] = 2
    cleared["revises_completed"] = 1
    cleared["current_review_round"] = 2
    cleared["phase"] = "review"
    cleared["polish_role"] = POLISH_NONE
    route_after_review(cleared, 0, STOP_MINOR)
    apply_exit_audit_done(cleared, _exit_clear_memo(cleared))
    check("exit-minor-clear-stop", cleared["phase"] == "stopped" and cleared["stop_reason"] == "exit_gate_clear")
    check("exit-minor-clear-no-restart", cleared.get("exit_gate_restarts") == 0)
    try:
        apply_init_to_existing(dict(cleared), max_rounds=3, manuscript="manuscript/main.tex")
        check("exit-clear-refuses-init", False)
    except LoopError as exc:
        check("exit-clear-refuses-init", "finished loop" in str(exc))


def _test_qel_global(check) -> None:
    s = qel_cycle8_start_state()
    ensure_loop_fields(s)
    check("qel-start-next-is-14", next_review_round(s) == 14)
    check("qel-start-count-0", s["reviews_completed"] == 0)

    apply_review_done(s, 14)
    s["last_recommendation"] = "major_revision"
    s["blocking_open_count"] = 2
    s["ai_flavor_open"] = False
    route_after_review(s, 2, "major_revision")
    check("qel-r14-count-1-not-14", s["reviews_completed"] == 1)
    check("qel-r14-current-14", s["current_review_round"] == 14)
    check("qel-r14-revise", s["phase"] == "revise")
    check("qel-r14-last-completed-14", last_completed_round(s) == 14)

    apply_revise_done(s, 14)
    sync_review_pointer(s)
    check("qel-after-revise-count-still-1", s["reviews_completed"] == 1)
    check("qel-after-revise-revises-1-not-14", s["revises_completed"] == 1)
    check("qel-after-revise-next-15", s["phase"] == "review" and s["current_review_round"] == 15)
    check("qel-revise-does-not-stop-on-label", s.get("stop_reason") is None)

    apply_review_done(s, 15)
    s["last_recommendation"] = ACCEPT
    s["blocking_open_count"] = 0
    route_after_review(s, 0, ACCEPT)
    check("qel-r15-count-2-not-15", s["reviews_completed"] == 2)
    check("qel-r15-current-15", s["current_review_round"] == 15)
    check("qel-r15-bonus", s["max_rounds"] == 3 and s["post_accept_bonus_granted"] is True)
    check("qel-r15p-label", s.get("prose_round_label") == "R15P")
    check("qel-r15p-not-r2p", s.get("prose_round_label") != "R2P")
    check("qel-r15-polish", s["phase"] == "prose_audit" and s["polish_role"] == POLISH_INITIAL)

    route_after_prose_audit(s, open_n=2, escalate=False, apply_used=0)
    check("qel-r15p-apply", s["phase"] == "prose_apply")
    route_after_prose_apply(s)
    check("qel-r15v-label", s.get("prose_round_label") == "R15V" and s["polish_role"] == POLISH_VERIFY)
    route_after_prose_audit(s, open_n=0, escalate=False, apply_used=0)
    sync_review_pointer(s)
    check("qel-verify-phase", s["phase"] == "review" and s["polish_role"] == POLISH_VERIFY_REVIEW)
    check("qel-verify-round-16", s["current_review_round"] == 16)
    check("qel-verify-count-still-2", s["reviews_completed"] == 2)

    apply_review_done(s, 16)
    route_after_review(s, 0, ACCEPT)
    check("qel-r16-count-3-not-16", s["reviews_completed"] == 3)
    check("qel-r16-current-16", s["current_review_round"] == 16)
    check("qel-r16-exit", s["phase"] == "exit_audit" and s.get("contribution_label") == "E8")
    apply_exit_audit_done(s, _exit_clear_memo(s))
    check("qel-verified", s["phase"] == "stopped" and s["stop_reason"] == "post_accept_verified")
    check("qel-polish-done", s["polish_role"] == POLISH_DONE)

    snap_current = s["current_review_round"]
    snap_count = s["reviews_completed"]
    sync_review_pointer(s)
    check("qel-status-does-not-smash-current", s["current_review_round"] == snap_current == 16)
    check("qel-status-does-not-smash-count", s["reviews_completed"] == snap_count == 3)

    try:
        apply_review_done(dict(s), 16)
        check("qel-cannot-remark-16-as-count", False)
    except LoopError:
        check("qel-cannot-remark-16-as-count", True)

    try:
        s17 = dict(s)
        apply_review_done(s17, 17)
        check("qel-verified-blocks-next-mark", False)
    except LoopError as exc:
        check("qel-verified-blocks-next-mark", "finished loop" in str(exc))

    frozen = qel_cycle8_start_state()
    frozen.update(
        {
            "reviews_completed": 0,
            "current_review_round": 14,
            "phase": "review",
        }
    )
    try:
        apply_review_done(frozen, 1)
        check("qel-rejects-local-index-1", False)
    except LoopError as exc:
        check("qel-rejects-local-index-1", "expected scientific round 14" in str(exc))


def _test_init_extend(check) -> None:
    finished = qel_cycle8_start_state()
    finished.update(
        {
            "reviews_completed": 3,
            "revises_completed": 1,
            "current_review_round": 16,
            "phase": "stopped",
            "stop_reason": "post_accept_verified",
            "last_recommendation": ACCEPT,
            "blocking_open_count": 0,
            "polish_role": POLISH_DONE,
            "post_accept_bonus_granted": True,
            "max_rounds": 3,
            "prose_round_label": "R15V",
            "prose_round": 15,
        }
    )
    try:
        apply_init_to_existing(
            dict(finished),
            max_rounds=3,
            manuscript=finished["manuscript_path"],
        )
        check("init-refuses-post-accept-verified", False)
    except LoopError as exc:
        check("init-refuses-post-accept-verified", "finished loop" in str(exc))

    at_cap = dict(finished)
    at_cap.update(
        {
            "stop_reason": "max_rounds_reached",
            "last_recommendation": "major_revision",
            "blocking_open_count": 1,
            "polish_role": POLISH_NONE,
            "phase": "stopped",
        }
    )
    try:
        apply_init_to_existing(
            dict(at_cap),
            max_rounds=4,
            manuscript=at_cap["manuscript_path"],
        )
        check("init-refuses-max-rounds-use-extend", False)
    except LoopError as exc:
        check("init-refuses-max-rounds-use-extend", "--extend" in str(exc))

    running = qel_cycle8_start_state()
    try:
        apply_init_to_existing(running, max_rounds=3, manuscript=running["manuscript_path"])
        check("init-refuses-in-progress", False)
    except LoopError as exc:
        check("init-refuses-in-progress", "already running" in str(exc))

    try:
        apply_extend(dict(finished), 4)
        check("extend-refuses-verified", False)
    except LoopError as exc:
        check("extend-refuses-verified", "finished loop" in str(exc))

    try:
        apply_extend(dict(at_cap), 3)
        check("extend-3-not-enough-after-3-reviews", False)
    except LoopError as exc:
        check("extend-3-not-enough-after-3-reviews", "does not add a scientific slot" in str(exc))

    extended = dict(at_cap)
    apply_extend(extended, 4)
    check("extend-user-max-4", extended["user_max_rounds"] == 4)
    check("extend-max-equals-new-n", extended["max_rounds"] == 4)
    check("extend-does-not-regrant-bonus", extended["post_accept_bonus_granted"] is True)
    check("extend-goes-revise", extended["phase"] == "revise")
    check("extend-revise-label-16", extended["current_review_round"] == 16)
    check("extend-count-still-3", extended["reviews_completed"] == 3)
    check("extend-clears-stop", extended["stop_reason"] is None)

    already_revised = dict(at_cap)
    already_revised["revises_completed"] = 3
    apply_extend(already_revised, 4)
    check("extend-already-revised-to-review", already_revised["phase"] == "review")
    check("extend-next-is-17", already_revised["current_review_round"] == 17)

    ask = new_loop_state(max_rounds=3, manuscript="manuscript/main.tex")
    ask["phase"] = "ask_rounds"
    ask["max_rounds"] = None
    ask["user_max_rounds"] = None
    apply_init_to_existing(ask, max_rounds=2, manuscript="ws/manuscript/main.tex")
    check("init-ask-starts-r0", ask["phase"] == "prose_audit" and ask["max_rounds"] == 2)

    fresh = new_loop_state(
        max_rounds=2,
        manuscript="workspace/quantization-EL/manuscript/main.tex",
        review_start_round_n=17,
        cycle=9,
    )
    check("new-cycle-start-17", fresh["current_review_round"] == 17 and fresh["review_start_round"] == 17)
    check("new-cycle-count-0", fresh["reviews_completed"] == 0)
    check("new-cycle-global", fresh["round_numbering"] == "global")


def _test_workspace_discovery(check) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        qel = root / "workspace" / "quantization-EL"
        (qel / "reports" / "peer-review").mkdir(parents=True)
        (qel / "reports" / "peer-review" / "loop_state.json").write_text(
            json.dumps({"phase": "stopped"}), encoding="utf-8"
        )
        other = root / "workspace" / "reference-grounded"
        (other / "manuscript").mkdir(parents=True)
        (other / "manuscript" / "main.tex").write_text("% empty\n", encoding="utf-8")
        found = discover_workspace(root)
        check("discover-prefers-state-then-qel", found == qel)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        only = root / "workspace" / "paper-b"
        (only / "reports" / "peer-review").mkdir(parents=True)
        (only / "reports" / "peer-review" / "loop_state.json").write_text("{}", encoding="utf-8")
        found = discover_workspace(root)
        check("discover-unique-state", found == only)


def _test_venue_fork_manuscript_path(check) -> None:
    from review_loop import paths_for_workspace

    with tempfile.TemporaryDirectory() as tmp:
        fork = Path(tmp) / "submissions" / "stat"
        fork.mkdir(parents=True)
        (fork / "venue_profile.json").write_text("{}", encoding="utf-8")
        paths = paths_for_workspace(fork)
        check("venue-fork-uses-root-tex", paths["manuscript"] == fork / "main.tex")

    with tempfile.TemporaryDirectory() as tmp:
        paper = Path(tmp) / "workspace" / "paper"
        (paper / "manuscript").mkdir(parents=True)
        (paper / "manuscript" / "main.tex").write_text("% generic\n", encoding="utf-8")
        paths = paths_for_workspace(paper)
        check("generic-uses-nested-tex", paths["manuscript"] == paper / "manuscript" / "main.tex")


def _test_live_qel_file_readonly(check) -> None:
    path = repo_root() / "workspace" / "quantization-EL" / "reports" / "peer-review" / "loop_state.json"
    if not path.is_file():
        path = repo_root() / "done" / "quantization-EL" / "reports" / "peer-review" / "loop_state.json"
    if not path.is_file():
        check("live-qel-present", False)
        return
    state = json.loads(path.read_text(encoding="utf-8"))
    ensure_loop_fields(state)
    start = int(state.get("review_start_round") or 0)
    count = int(state.get("reviews_completed") or 0)
    expected_last = start + count - 1
    check("live-qel-valid-start", start >= 1)
    check("live-qel-has-reviews", count >= 1)
    check("live-qel-current-is-last", int(state.get("current_review_round") or 0) == expected_last)
    check("live-qel-last-derived", last_completed_round(state) == expected_last)
    check("live-qel-next-derived", next_review_round(state) == start + count)
    check("live-qel-stopped-verified", state.get("stop_reason") == "post_accept_verified")
    snap = int(state["current_review_round"])
    sync_review_pointer(state)
    check("live-qel-sync-leaves-current", state["current_review_round"] == snap)
    try:
        apply_init_to_existing(
            dict(state),
            max_rounds=3,
            manuscript=str(state.get("manuscript_path") or ""),
        )
        check("live-qel-init-refused", False)
    except LoopError:
        check("live-qel-init-refused", True)


if __name__ == "__main__":
    raise SystemExit(run_self_test())
