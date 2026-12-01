#!/usr/bin/env python3
"""Shared review-revise loop helpers (round model, routing, workspace, extend)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


CAP = 20
DEFAULT_N = 3
CONTRIBUTION_EVERY = 5
SCHEMA_VERSION = "1.5"

STOP_MINOR = "minor_revision"
ACCEPT = "accept"
POLISH_NONE = "none"
POLISH_INITIAL = "post_accept_initial"
POLISH_VERIFY = "post_accept_verify"
POLISH_VERIFY_REVIEW = "verify_review"
POLISH_DONE = "done"

TERMINAL_STOP_REASONS = frozenset(
    {"post_accept_verified", "exit_gate_clear", "ready_enough", "blocking_cleared"}
)
EXTENDABLE_STOP_REASONS = frozenset({"max_rounds_reached"})

CONTRIBUTION_PHASES = frozenset(
    {"contribution_audit", "proof_breakthrough", "contribution_execute"}
)
PLAN_OWNERS = frozenset(
    {"manuscript-writing", "proof-orchestra", "experiment-runner"}
)

GATE_PHASES = CONTRIBUTION_PHASES | {"exit_audit"}

IN_PROGRESS_PHASES = frozenset(
    {"prose_audit", "prose_apply", "review", "revise"} | GATE_PHASES
)


class LoopError(ValueError):
    """User-facing loop mutation error (wrong round, illegal init/extend)."""


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def load_template() -> dict:
    path = skill_root() / "assets" / "templates" / "loop_state.json"
    return json.loads(path.read_text(encoding="utf-8"))


def discover_workspace(repo: Path | None = None) -> Path:
    """Find the live paper workspace. Prefer a unique loop_state, then quantization-EL."""
    root = repo if repo is not None else repo_root()
    ws_root = root / "workspace"
    with_state: list[Path] = []
    with_ms: list[Path] = []
    if ws_root.is_dir():
        for child in sorted(p for p in ws_root.iterdir() if p.is_dir()):
            if (child / "reports" / "peer-review" / "loop_state.json").is_file():
                with_state.append(child)
            elif (child / "manuscript" / "main.tex").is_file():
                with_ms.append(child)
    if len(with_state) == 1:
        return with_state[0]
    if len(with_state) > 1:
        for preferred in ("quantization-EL", "reference-grounded"):
            for cand in with_state:
                if cand.name == preferred:
                    return cand
        return with_state[0]
    if len(with_ms) == 1:
        return with_ms[0]
    for preferred in ("quantization-EL", "reference-grounded"):
        cand = ws_root / preferred
        if cand.is_dir():
            return cand
    return ws_root / "quantization-EL"


def workspace_from_state_path(state_path: Path) -> Path:
    """.../ws/reports/peer-review/loop_state.json → ws."""
    return state_path.resolve().parent.parent.parent


def manuscript_tex_for_workspace(ws: Path) -> Path:
    """Generic papers use manuscript/main.tex; venue forks use main.tex at the fork root."""
    root_tex = ws / "main.tex"
    nested = ws / "manuscript" / "main.tex"
    if root_tex.is_file() or (ws / "venue_profile.json").is_file():
        return root_tex
    return nested


def paths_for_workspace(ws: Path) -> dict[str, Path]:
    return {
        "workspace": ws,
        "state": ws / "reports" / "peer-review" / "loop_state.json",
        "tracker": ws / "reports" / "peer-review" / "revision_tracker.json",
        "manuscript": manuscript_tex_for_workspace(ws),
        "prose_root": ws / "reports" / "patterned-prose",
        "review_root": ws / "reports" / "peer-review",
    }


def posix(path: Path | str) -> str:
    return str(path).replace("\\", "/")


def review_start_round(state: dict) -> int:
    raw = state.get("review_start_round")
    if raw is not None:
        return int(raw)
    return infer_review_start_round(state)


def infer_review_start_round(state: dict) -> int:
    completed = int(state.get("reviews_completed") or 0)
    current = state.get("current_review_round")
    phase = state.get("phase")
    if current is None:
        return 1
    current_i = int(current)
    if completed <= 0:
        return current_i if current_i >= 1 else 1
    if phase == "review":
        start = current_i - completed
    else:
        start = current_i - completed + 1
    return start if start >= 1 else 1


def next_review_round(state: dict) -> int:
    return review_start_round(state) + int(state.get("reviews_completed") or 0)


def last_completed_round(state: dict) -> int | None:
    completed = int(state.get("reviews_completed") or 0)
    if completed <= 0:
        return None
    return review_start_round(state) + completed - 1


def polish_round_k(state: dict) -> int:
    """Scientific round label for R{k}P / R{k}V (the accept round, not the count)."""
    last = last_completed_round(state)
    if last is not None:
        return last
    cur = int(state.get("current_review_round") or 0)
    if cur > 0:
        return cur
    return int(state.get("reviews_completed") or 0)


def user_n(state: dict) -> int | None:
    raw = state.get("user_max_rounds")
    if raw is None:
        raw = state.get("max_rounds")
    if raw is None:
        return None
    return int(raw)


def ensure_loop_fields(state: dict) -> None:
    state.setdefault("prose_r0_completed", False)
    state.setdefault("prose_round", 0)
    state.setdefault("prose_round_label", "R0")
    state.setdefault("ai_flavor_open", False)
    state.setdefault("dai_open_count", None)
    state.setdefault("prose_apply_this_hop", 0)
    state.setdefault("polish_role", POLISH_NONE)
    state.setdefault("escalate_to_peer_review", False)
    state.setdefault("post_accept_bonus_granted", False)
    state.setdefault("cycle", None)
    state.setdefault("contribution_checkpoint_every", CONTRIBUTION_EVERY)
    state.setdefault("contribution_checkpoint_at", 0)
    state.setdefault("contribution_checkpoints_completed", 0)
    state.setdefault("contribution_label", None)
    state.setdefault("contribution_milestone", None)
    state.setdefault("contribution_resume_phase", None)
    state.setdefault("contribution_resume_stop_reason", None)
    state.setdefault("contribution_needs_lean", False)
    state.setdefault("contribution_lean_status", None)
    state.setdefault("contribution_lean_obligations", [])
    state.setdefault("contribution_meets_target_venue", None)
    state.setdefault("target_venue", None)
    state.setdefault("checkpoint_kind", None)
    state.setdefault("exit_gate_restarts", 0)
    state.setdefault("exit_gate_origin", None)
    state.setdefault("major_change", None)
    if state.get("user_max_rounds") is None and state.get("max_rounds") is not None:
        state["user_max_rounds"] = state["max_rounds"]
    if state.get("review_start_round") is None:
        state["review_start_round"] = infer_review_start_round(state)
    start = int(state["review_start_round"])
    if state.get("round_numbering") is None:
        state["round_numbering"] = "global" if start > 1 else "local"
    if state.get("current_review_round") is None:
        if state.get("phase") == "review":
            state["current_review_round"] = next_review_round(state)
        else:
            state["current_review_round"] = last_completed_round(state) or start
    if state.get("schema_version") in {None, "1.0", "1.1", "1.2", "1.3", "1.4"}:
        state["schema_version"] = SCHEMA_VERSION


def sync_review_pointer(state: dict) -> None:
    """When entering/holding phase=review, current label is start + count (never count+1)."""
    if state.get("phase") == "review":
        state["current_review_round"] = next_review_round(state)


def blocking_open_after_review(tracker: dict | None) -> int | None:
    if not tracker:
        return None
    findings = tracker.get("findings")
    if not isinstance(findings, list):
        if "blocking_open_count" in tracker:
            return int(tracker["blocking_open_count"])
        return None
    return sum(
        1
        for f in findings
        if isinstance(f, dict)
        and f.get("blocks_submission")
        and f.get("status") in {"open", "in_progress"}
    )


def ai_flavor_from_findings(data: dict | None) -> bool:
    if not data or not isinstance(data.get("findings"), list):
        return False
    for f in data["findings"]:
        if not isinstance(f, dict):
            continue
        if f.get("category") == "patterned_prose":
            return True
        if f.get("points_to_skill") == "patterned-prose":
            return True
        spec = str(f.get("edit_specification") or "").lower()
        if "patterned-prose" in spec or "patterned_prose" in spec:
            return True
    return False


def dai_open_count(data: dict | None) -> int | None:
    if not data or not isinstance(data.get("findings"), list):
        if isinstance(data, dict) and isinstance(data.get("open_count"), int):
            return data["open_count"]
        return None
    return sum(
        1
        for f in data["findings"]
        if isinstance(f, dict) and f.get("status") in {"open", "in_progress"}
    )


def escalate_from_findings(data: dict | None) -> bool:
    if not data or not isinstance(data.get("findings"), list):
        return False
    return any(
        isinstance(f, dict)
        and f.get("escalate_to_peer_review") is True
        and f.get("status") in {"open", "in_progress"}
        for f in data["findings"]
    )


def grant_post_accept_bonus_if_needed(state: dict) -> None:
    n = user_n(state)
    if n is None:
        return
    state.setdefault("user_max_rounds", n)
    reviews = int(state.get("reviews_completed") or 0)
    if state.get("post_accept_bonus_granted"):
        return
    if reviews >= n:
        state["max_rounds"] = n + 1
        state["post_accept_bonus_granted"] = True
        state.setdefault("history", []).append(
            {
                "at": utc_now(),
                "event": "post_accept_bonus",
                "user_max_rounds": n,
                "max_rounds": state["max_rounds"],
            }
        )


def set_prose_label(state: dict, label: str, round_k: int) -> None:
    state["prose_round"] = round_k
    state["prose_round_label"] = label
    state["prose_apply_this_hop"] = 0


def enter_post_accept_polish(state: dict) -> None:
    grant_post_accept_bonus_if_needed(state)
    k = polish_round_k(state)
    state["phase"] = "prose_audit"
    state["polish_role"] = POLISH_INITIAL
    state["stop_reason"] = None
    state["escalate_to_peer_review"] = False
    set_prose_label(state, f"R{k}P", k)


def _at_scientific_cap(state: dict) -> bool:
    max_rounds = state.get("max_rounds")
    if max_rounds is None:
        return False
    return int(state.get("reviews_completed") or 0) >= int(max_rounds)


def _fresh_milestone(count: int, last: int) -> bool:
    return count > 0 and count % CONTRIBUTION_EVERY == 0 and count > last


def contribution_milestone_due(state: dict) -> int | None:
    """Milestone 5/10/15/20 that should pause the loop, or None.

    After a revise hop the count is ``revises_completed``. A cap stop that
    skips that revise still counts ``reviews_completed`` when it is the milestone.
    """
    if state.get("phase") in GATE_PHASES:
        return None
    if (state.get("polish_role") or POLISH_NONE) != POLISH_NONE:
        return None
    last = int(state.get("contribution_checkpoint_at") or 0)
    phase = state.get("phase")
    revises = int(state.get("revises_completed") or 0)
    reviews = int(state.get("reviews_completed") or 0)
    candidates: list[int] = []
    if phase == "review" and _fresh_milestone(revises, last):
        candidates.append(revises)
    elif phase == "stopped" and state.get("stop_reason") == "max_rounds_reached":
        if _fresh_milestone(revises, last):
            candidates.append(revises)
        if _fresh_milestone(reviews, last):
            candidates.append(reviews)
    if not candidates:
        return None
    return max(candidates)


def maybe_enter_contribution_checkpoint(state: dict) -> None:
    """Divert the next scientific review, or a cap stop, into a contribution checkpoint."""
    milestone = contribution_milestone_due(state)
    if milestone is None:
        return
    phase = state.get("phase")
    if phase == "stopped":
        resume = "stopped"
        reason = "max_rounds_reached"
    elif phase == "review" and _at_scientific_cap(state):
        resume = "stopped"
        reason = "max_rounds_reached"
    elif phase == "review":
        resume = "review"
        reason = None
        state["current_review_round"] = next_review_round(state)
    else:
        return
    state["phase"] = "contribution_audit"
    state["stop_reason"] = None
    state["contribution_resume_phase"] = resume
    state["contribution_resume_stop_reason"] = reason
    state["contribution_milestone"] = int(milestone)
    state["contribution_label"] = f"C{int(milestone)}"
    state["checkpoint_kind"] = "periodic"
    state["contribution_needs_lean"] = False
    state["contribution_lean_status"] = None
    state["contribution_lean_obligations"] = []
    state["contribution_meets_target_venue"] = None


def _require_matching_count(value: object, expected: int, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise LoopError(f"memo {field} must be an integer")
    if value != expected:
        raise LoopError(f"memo {field} must match loop_state ({expected})")


def _require_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise LoopError(f"{field} is required")
    return value.strip()


def _require_text_list(value: object, field: str) -> list[str]:
    if not isinstance(value, list) or not value:
        raise LoopError(f"{field} must be a non-empty list of strings")
    out: list[str] = []
    for i, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            raise LoopError(f"{field}[{i}] must be a non-empty string")
        out.append(item.strip())
    return out


def apply_contribution_audit_done(
    state: dict,
    memo: dict,
    *,
    venue_fallback: str = "",
) -> None:
    """Record the contribution memo and route to Lean or to plan execution."""
    ensure_loop_fields(state)
    if state.get("phase") != "contribution_audit":
        raise LoopError(
            f"--mark-contribution-audit-done requires phase=contribution_audit "
            f"(got {state.get('phase')})"
        )
    if not isinstance(memo, dict):
        raise LoopError("contribution checkpoint memo must be a JSON object")
    label = state.get("contribution_label")
    if memo.get("checkpoint") != label:
        raise LoopError(f"memo checkpoint {memo.get('checkpoint')!r} != {label}")
    _require_matching_count(
        memo.get("revises_completed"),
        int(state.get("revises_completed") or 0),
        "revises_completed",
    )
    _require_matching_count(
        memo.get("reviews_completed"),
        int(state.get("reviews_completed") or 0),
        "reviews_completed",
    )
    _require_text(memo.get("contribution_evaluation"), "contribution_evaluation")
    _require_text_list(memo.get("optimization_suggestions"), "optimization_suggestions")
    plan = memo.get("plan")
    if not isinstance(plan, list) or not plan:
        raise LoopError("plan must be a non-empty list")
    owners: list[str] = []
    for i, item in enumerate(plan):
        if not isinstance(item, dict):
            raise LoopError(f"plan[{i}] must be an object")
        _require_text(item.get("id"), f"plan[{i}].id")
        _require_text(item.get("action"), f"plan[{i}].action")
        owner = item.get("owner_skill")
        if owner not in PLAN_OWNERS:
            raise LoopError(
                f"plan[{i}].owner_skill must be one of {', '.join(sorted(PLAN_OWNERS))}"
            )
        owners.append(str(owner))
    needs_lean = memo.get("needs_lean")
    if not isinstance(needs_lean, bool):
        raise LoopError("needs_lean must be a boolean")
    obligations = memo.get("lean_obligations") or []
    if needs_lean:
        if "proof-orchestra" not in owners:
            raise LoopError("needs_lean requires a plan item owned by proof-orchestra")
        obligations = _require_text_list(obligations, "lean_obligations")
    elif "proof-orchestra" in owners or obligations:
        raise LoopError(
            "proof-orchestra items require needs_lean=true and lean_obligations"
        )
    else:
        obligations = []
    venue = memo.get("target_venue")
    if not isinstance(venue, str) or not venue.strip():
        venue = state.get("target_venue") or venue_fallback or ""
    else:
        venue = venue.strip()
    meets = memo.get("meets_target_venue")
    if venue:
        state["target_venue"] = venue
        if meets not in {"yes", "no"}:
            raise LoopError(
                "meets_target_venue must be yes or no when a target venue is set"
            )
        if meets == "no":
            _require_text(memo.get("venue_gap"), "venue_gap")
    else:
        if meets not in {None, "unset"}:
            raise LoopError(
                "meets_target_venue must be unset when no target venue is on file"
            )
        meets = "unset"
    state["contribution_meets_target_venue"] = meets
    state["contribution_needs_lean"] = needs_lean
    state["contribution_lean_obligations"] = obligations
    if needs_lean:
        state["phase"] = "proof_breakthrough"
        state["contribution_lean_status"] = None
    else:
        state["phase"] = "contribution_execute"
        state["contribution_lean_status"] = "not_needed"
    state.setdefault("history", []).append(
        {
            "at": utc_now(),
            "event": "contribution_audit_done",
            "label": label,
            "needs_lean": needs_lean,
            "meets_target_venue": meets,
            "target_venue": state.get("target_venue"),
        }
    )


def apply_contribution_lean_done(state: dict, status: str) -> None:
    """Record that the Lean handoff returned or is honestly blocked."""
    ensure_loop_fields(state)
    if status not in {"returned", "blocked"}:
        raise LoopError("--lean-status must be returned or blocked")
    phase = state.get("phase")
    retry_exit = (
        phase == "contribution_execute"
        and state.get("checkpoint_kind") == "exit"
        and state.get("contribution_lean_status") == "blocked"
        and status == "returned"
    )
    if phase != "proof_breakthrough" and not retry_exit:
        raise LoopError(
            f"--mark-contribution-lean-done requires phase=proof_breakthrough "
            f"(got {phase})"
        )
    state["contribution_lean_status"] = status
    state["phase"] = "contribution_execute"
    state.setdefault("history", []).append(
        {
            "at": utc_now(),
            "event": "contribution_lean_done",
            "label": state.get("contribution_label"),
            "lean_status": status,
            "obligations": list(state.get("contribution_lean_obligations") or []),
        }
    )


def finish_contribution_checkpoint(state: dict) -> None:
    """Close the checkpoint and resume the deferred review or cap stop."""
    ensure_loop_fields(state)
    if state.get("phase") != "contribution_execute":
        extra = ""
        if state.get("phase") == "proof_breakthrough":
            extra = " Mark the Lean handoff first."
        raise LoopError(
            f"--mark-contribution-execute-done requires phase=contribution_execute "
            f"(got {state.get('phase')}).{extra}"
        )
    needs = bool(state.get("contribution_needs_lean"))
    lean_status = state.get("contribution_lean_status")
    if needs and lean_status not in {"returned", "blocked"}:
        raise LoopError("Lean breakthrough has not been marked returned or blocked")
    if not needs and lean_status not in {None, "not_needed"}:
        raise LoopError(f"unexpected contribution_lean_status={lean_status}")
    if state.get("checkpoint_kind") == "exit":
        if lean_status == "blocked":
            raise LoopError(
                "Exit-gate Lean handoff is blocked. Stay in contribution_execute; "
                "the next cycle starts only after --lean-status returned."
            )
        restart_cycle_after_exit(state)
        return
    milestone = int(state.get("contribution_milestone") or 0)
    state["contribution_checkpoint_at"] = milestone
    state["contribution_checkpoints_completed"] = (
        int(state.get("contribution_checkpoints_completed") or 0) + 1
    )
    state["contribution_needs_lean"] = False
    resume = state.get("contribution_resume_phase") or "review"
    reason = state.get("contribution_resume_stop_reason")
    state["contribution_resume_phase"] = None
    state["contribution_resume_stop_reason"] = None
    if resume == "stopped" or _at_scientific_cap(state):
        state["phase"] = "stopped"
        state["stop_reason"] = reason or "max_rounds_reached"
    else:
        state["phase"] = "review"
        state["stop_reason"] = None
        state["polish_role"] = POLISH_NONE
        state["current_review_round"] = next_review_round(state)
    state["checkpoint_kind"] = None
    state.setdefault("history", []).append(
        {
            "at": utc_now(),
            "event": "contribution_execute_done",
            "label": state.get("contribution_label"),
            "milestone": milestone,
            "lean_status": lean_status,
            "phase": state.get("phase"),
            "stop_reason": state.get("stop_reason"),
        }
    )


def exit_cycle_index(state: dict) -> int:
    raw = state.get("cycle")
    if raw is None:
        return 1
    return int(raw)


def enter_exit_audit(state: dict, origin: str) -> None:
    """Pause a finished accept/minor loop for the one exit contribution review."""
    ensure_loop_fields(state)
    if state.get("cycle") is None:
        state["cycle"] = 1
    cycle_n = exit_cycle_index(state)
    state["phase"] = "exit_audit"
    state["stop_reason"] = None
    state["polish_role"] = POLISH_NONE
    state["checkpoint_kind"] = "exit"
    state["exit_gate_origin"] = origin
    state["major_change"] = None
    state["contribution_milestone"] = cycle_n
    state["contribution_label"] = f"E{cycle_n}"
    state["contribution_needs_lean"] = False
    state["contribution_lean_status"] = None
    state["contribution_lean_obligations"] = []
    state["contribution_resume_phase"] = None
    state["contribution_resume_stop_reason"] = None


def _close_exit_without_major(state: dict) -> None:
    origin = state.get("exit_gate_origin")
    state["phase"] = "stopped"
    state["major_change"] = False
    state["checkpoint_kind"] = None
    state["contribution_needs_lean"] = False
    if origin == "accept":
        state["stop_reason"] = "post_accept_verified"
        state["polish_role"] = POLISH_DONE
    else:
        state["stop_reason"] = "exit_gate_clear"
        state["polish_role"] = POLISH_NONE
    state.setdefault("history", []).append(
        {
            "at": utc_now(),
            "event": "exit_audit_clear",
            "label": state.get("contribution_label"),
            "origin": origin,
            "stop_reason": state.get("stop_reason"),
        }
    )


def apply_exit_audit_done(
    state: dict,
    memo: dict,
    *,
    venue_fallback: str = "",
) -> None:
    """Record the exit memo. No major change stops; a major change executes."""
    ensure_loop_fields(state)
    if state.get("phase") != "exit_audit":
        raise LoopError(
            f"--mark-exit-audit-done requires phase=exit_audit (got {state.get('phase')})"
        )
    if not isinstance(memo, dict):
        raise LoopError("exit checkpoint memo must be a JSON object")
    label = state.get("contribution_label")
    if memo.get("checkpoint") != label:
        raise LoopError(f"memo checkpoint {memo.get('checkpoint')!r} != {label}")
    _require_matching_count(
        memo.get("revises_completed"),
        int(state.get("revises_completed") or 0),
        "revises_completed",
    )
    _require_matching_count(
        memo.get("reviews_completed"),
        int(state.get("reviews_completed") or 0),
        "reviews_completed",
    )
    _require_text(memo.get("contribution_evaluation"), "contribution_evaluation")
    _require_text_list(memo.get("optimization_suggestions"), "optimization_suggestions")
    major = memo.get("major_change")
    if not isinstance(major, bool):
        raise LoopError("major_change must be a boolean")
    venue = memo.get("target_venue")
    if not isinstance(venue, str) or not venue.strip():
        venue = state.get("target_venue") or venue_fallback or ""
    else:
        venue = venue.strip()
    meets = memo.get("meets_target_venue")
    if venue:
        state["target_venue"] = venue
        if meets not in {"yes", "no"}:
            raise LoopError(
                "meets_target_venue must be yes or no when a target venue is set"
            )
        if meets == "no":
            _require_text(memo.get("venue_gap"), "venue_gap")
    else:
        if meets not in {None, "unset"}:
            raise LoopError(
                "meets_target_venue must be unset when no target venue is on file"
            )
        meets = "unset"
    state["contribution_meets_target_venue"] = meets
    if not major:
        plan = memo.get("plan") or []
        needs_lean = memo.get("needs_lean")
        obligations = memo.get("lean_obligations") or []
        if plan or needs_lean or obligations:
            raise LoopError(
                "major_change=false records suggestions only; "
                "do not attach a plan or a Lean handoff"
            )
        _close_exit_without_major(state)
        return
    plan = memo.get("plan")
    if not isinstance(plan, list) or not plan:
        raise LoopError("major_change=true requires a non-empty plan")
    owners: list[str] = []
    for i, item in enumerate(plan):
        if not isinstance(item, dict):
            raise LoopError(f"plan[{i}] must be an object")
        _require_text(item.get("id"), f"plan[{i}].id")
        _require_text(item.get("action"), f"plan[{i}].action")
        owner = item.get("owner_skill")
        if owner not in PLAN_OWNERS:
            raise LoopError(
                f"plan[{i}].owner_skill must be one of {', '.join(sorted(PLAN_OWNERS))}"
            )
        owners.append(str(owner))
    needs_lean = memo.get("needs_lean")
    if not isinstance(needs_lean, bool):
        raise LoopError("needs_lean must be a boolean")
    obligations = memo.get("lean_obligations") or []
    if needs_lean:
        if "proof-orchestra" not in owners:
            raise LoopError("needs_lean requires a plan item owned by proof-orchestra")
        obligations = _require_text_list(obligations, "lean_obligations")
    elif "proof-orchestra" in owners or obligations:
        raise LoopError(
            "proof-orchestra items require needs_lean=true and lean_obligations"
        )
    else:
        obligations = []
    state["major_change"] = True
    state["contribution_needs_lean"] = needs_lean
    state["contribution_lean_obligations"] = obligations
    if needs_lean:
        state["phase"] = "proof_breakthrough"
        state["contribution_lean_status"] = None
    else:
        state["phase"] = "contribution_execute"
        state["contribution_lean_status"] = "not_needed"
    state.setdefault("history", []).append(
        {
            "at": utc_now(),
            "event": "exit_audit_major",
            "label": label,
            "origin": state.get("exit_gate_origin"),
            "needs_lean": needs_lean,
            "meets_target_venue": meets,
            "target_venue": state.get("target_venue"),
        }
    )


def restart_cycle_after_exit(state: dict) -> None:
    """Open the next review cycle after an executed exit-gate major change."""
    ensure_loop_fields(state)
    n = user_n(state)
    if n is None:
        raise LoopError("cannot restart a cycle without user_max_rounds")
    start = next_review_round(state)
    state["exit_gate_restarts"] = int(state.get("exit_gate_restarts") or 0) + 1
    state["cycle"] = exit_cycle_index(state) + 1
    state["review_start_round"] = start
    state["round_numbering"] = "global" if start > 1 else "local"
    state["reviews_completed"] = 0
    state["revises_completed"] = 0
    state["current_review_round"] = start
    state["user_max_rounds"] = n
    state["max_rounds"] = n
    state["post_accept_bonus_granted"] = False
    state["phase"] = "prose_audit"
    state["stop_reason"] = None
    state["polish_role"] = POLISH_NONE
    state["prose_r0_completed"] = False
    state["prose_round"] = 0
    state["prose_round_label"] = "R0"
    state["prose_apply_this_hop"] = 0
    state["ai_flavor_open"] = False
    state["dai_open_count"] = None
    state["escalate_to_peer_review"] = False
    state["last_recommendation"] = None
    state["blocking_open_count"] = None
    state["checkpoint_kind"] = None
    state["exit_gate_origin"] = None
    state["major_change"] = None
    state["contribution_label"] = None
    state["contribution_milestone"] = None
    state["contribution_checkpoint_at"] = 0
    state["contribution_checkpoints_completed"] = 0
    state["contribution_needs_lean"] = False
    state["contribution_lean_status"] = None
    state["contribution_lean_obligations"] = []
    state["contribution_resume_phase"] = None
    state["contribution_resume_stop_reason"] = None
    state["contribution_meets_target_venue"] = None
    state.setdefault("history", []).append(
        {
            "at": utc_now(),
            "event": "exit_cycle_restart",
            "review_start_round": start,
            "cycle": state["cycle"],
            "exit_gate_restarts": state["exit_gate_restarts"],
            "max_rounds": n,
        }
    )


def route_after_review(state: dict, blocking: int | None, recommendation: str | None) -> None:
    _route_after_review(state, blocking, recommendation)
    maybe_enter_contribution_checkpoint(state)


def _route_after_review(state: dict, blocking: int | None, recommendation: str | None) -> None:
    polish_role = state.get("polish_role") or POLISH_NONE
    rec = recommendation
    blocking_n = blocking if blocking is not None else state.get("blocking_open_count")

    if blocking_n == 0 and rec == ACCEPT:
        if polish_role == POLISH_VERIFY_REVIEW:
            enter_exit_audit(state, "accept")
            return
        enter_post_accept_polish(state)
        return

    # Non-accept recommendations, including minor_revision with no blockers,
    # stay in the revise loop until the budget is used. A clean minor at the
    # cap is an exit audit, not an immediate stop.

    if polish_role == POLISH_VERIFY_REVIEW:
        state["polish_role"] = POLISH_NONE

    if blocking_n == 0 and rec == STOP_MINOR and _at_scientific_cap(state):
        enter_exit_audit(state, "minor")
        return

    max_rounds = state.get("max_rounds")
    reviews = int(state.get("reviews_completed") or 0)
    if max_rounds is not None and reviews >= int(max_rounds):
        state["phase"] = "stopped"
        state["stop_reason"] = "max_rounds_reached"
        return

    state["phase"] = "revise"
    state["stop_reason"] = None


def route_after_prose_audit(state: dict, open_n: int, escalate: bool, apply_used: int) -> None:
    _route_after_prose_audit(state, open_n, escalate, apply_used)
    maybe_enter_contribution_checkpoint(state)


def _route_after_prose_audit(state: dict, open_n: int, escalate: bool, apply_used: int) -> None:
    role = state.get("polish_role") or POLISH_NONE
    state["escalate_to_peer_review"] = bool(escalate)
    need_apply = open_n > 0 and apply_used == 0
    k = int(state.get("prose_round") or 0)

    def to_review_after_r0() -> None:
        state["phase"] = "review"
        if k == 0:
            state["prose_r0_completed"] = True
        state["ai_flavor_open"] = False

    if role == POLISH_INITIAL:
        if escalate:
            if need_apply:
                state["phase"] = "prose_apply"
            else:
                state["phase"] = "review"
                state["polish_role"] = POLISH_NONE
            return
        if need_apply:
            state["phase"] = "prose_apply"
            return
        state["phase"] = "prose_audit"
        state["polish_role"] = POLISH_VERIFY
        set_prose_label(state, f"R{k}V", k)
        return

    if role == POLISH_VERIFY:
        if escalate:
            if need_apply:
                state["phase"] = "prose_apply"
            else:
                state["phase"] = "review"
                state["polish_role"] = POLISH_NONE
            return
        if need_apply:
            state["phase"] = "prose_apply"
            return
        state["phase"] = "review"
        state["polish_role"] = POLISH_VERIFY_REVIEW
        state["ai_flavor_open"] = False
        return

    if need_apply:
        state["phase"] = "prose_apply"
        return
    to_review_after_r0()


def route_after_prose_apply(state: dict) -> None:
    _route_after_prose_apply(state)
    maybe_enter_contribution_checkpoint(state)


def _route_after_prose_apply(state: dict) -> None:
    role = state.get("polish_role") or POLISH_NONE
    escalate = bool(state.get("escalate_to_peer_review"))
    k = int(state.get("prose_round") or 0)
    state["prose_apply_this_hop"] = 1
    if not escalate:
        state["dai_open_count"] = 0
    state["ai_flavor_open"] = False
    if k == 0:
        state["prose_r0_completed"] = True

    if role == POLISH_INITIAL and not escalate:
        state["phase"] = "prose_audit"
        state["polish_role"] = POLISH_VERIFY
        set_prose_label(state, f"R{k}V", k)
        return
    if role in {POLISH_INITIAL, POLISH_VERIFY} and escalate:
        state["phase"] = "review"
        state["polish_role"] = POLISH_NONE
        return
    if role == POLISH_VERIFY:
        state["phase"] = "review"
        state["polish_role"] = POLISH_VERIFY_REVIEW
        return

    state["phase"] = "review"


def apply_review_done(state: dict, k: int) -> None:
    """Record that scientific review *label* K finished. Count += 1; never store K as the count."""
    ensure_loop_fields(state)
    if state.get("phase") in GATE_PHASES:
        raise LoopError(
            f"Refusing --mark-review-done during {state.get('phase')}; "
            "finish the contribution checkpoint or exit audit first."
        )
    if state.get("phase") == "stopped" and state.get("stop_reason") in TERMINAL_STOP_REASONS:
        raise LoopError(
            f"Refusing --mark-review-done on a finished loop "
            f"(stop_reason={state.get('stop_reason')})."
        )
    expected = next_review_round(state)
    if int(k) != expected:
        raise LoopError(
            f"--mark-review-done {k} != expected scientific round {expected} "
            f"(review_start_round={review_start_round(state)}, "
            f"reviews_completed={state.get('reviews_completed')})"
        )
    state["reviews_completed"] = int(state.get("reviews_completed") or 0) + 1
    state["current_review_round"] = int(k)


def apply_revise_done(state: dict, k: int) -> None:
    """Record a revise hop for scientific round *label* K. revises_completed is a count."""
    ensure_loop_fields(state)
    if state.get("phase") in GATE_PHASES:
        raise LoopError(
            f"Refusing --mark-revise-done during {state.get('phase')}; "
            "finish the contribution checkpoint or exit audit first."
        )
    last = last_completed_round(state)
    if last is None:
        raise LoopError("--mark-revise-done requires a completed scientific review")
    if int(k) != last:
        raise LoopError(
            f"--mark-revise-done {k} != last completed review {last} "
            f"(review_start_round={review_start_round(state)}, "
            f"reviews_completed={state.get('reviews_completed')})"
        )
    state["revises_completed"] = int(state.get("revises_completed") or 0) + 1
    state["stop_reason"] = None
    state["prose_apply_this_hop"] = 0
    if state.get("ai_flavor_open"):
        state["phase"] = "prose_audit"
        state["polish_role"] = POLISH_NONE
        set_prose_label(state, f"R{k}", int(k))
        state["current_review_round"] = int(k)
    else:
        state["phase"] = "review"
        max_rounds = state.get("max_rounds")
        completed = int(state.get("reviews_completed") or 0)
        if max_rounds is not None and completed >= int(max_rounds):
            state["phase"] = "stopped"
            state["stop_reason"] = "max_rounds_reached"
            state["current_review_round"] = int(k)
        else:
            state["current_review_round"] = int(k) + 1
    maybe_enter_contribution_checkpoint(state)


def apply_extend(state: dict, new_user_max: int) -> None:
    ensure_loop_fields(state)
    if state.get("phase") != "stopped":
        raise LoopError(f"--extend requires phase=stopped (got {state.get('phase')})")
    stop_reason = state.get("stop_reason")
    if stop_reason in TERMINAL_STOP_REASONS:
        raise LoopError(
            f"Refusing to extend a finished loop (stop_reason={stop_reason}). "
            "Start a new cycle with init_review_loop.py --force --review-start-round K."
        )
    if stop_reason not in EXTENDABLE_STOP_REASONS:
        raise LoopError(
            f"--extend is only for stop_reason=max_rounds_reached (got {stop_reason})"
        )
    if not (1 <= int(new_user_max) <= CAP):
        raise LoopError(f"--extend M must be in 1..{CAP} (got {new_user_max})")
    old_user = user_n(state)
    if old_user is not None and int(new_user_max) <= int(old_user):
        raise LoopError(
            f"--extend M must be > current user_max_rounds={old_user} (got {new_user_max})"
        )
    completed = int(state.get("reviews_completed") or 0)
    new_max = int(new_user_max)
    if completed >= new_max:
        raise LoopError(
            f"new cap {new_max} does not add a scientific slot "
            f"(reviews_completed={completed})"
        )
    state["user_max_rounds"] = int(new_user_max)
    state["max_rounds"] = new_max
    state["max_rounds_cap"] = CAP
    state["stop_reason"] = None
    blocking = int(state.get("blocking_open_count") or 0)
    last = last_completed_round(state)
    revises = int(state.get("revises_completed") or 0)
    needs_revise = blocking > 0 and revises < completed
    if needs_revise:
        state["phase"] = "revise"
        if last is not None:
            state["current_review_round"] = last
    else:
        state["phase"] = "review"
        state["current_review_round"] = next_review_round(state)
    state.setdefault("history", []).append(
        {
            "at": utc_now(),
            "event": "extend",
            "user_max_rounds": state["user_max_rounds"],
            "max_rounds": state["max_rounds"],
            "phase": state["phase"],
        }
    )


def new_loop_state(
    *,
    max_rounds: int,
    manuscript: str,
    review_start_round_n: int = 1,
    cycle: int | None = None,
) -> dict:
    if not (1 <= max_rounds <= CAP):
        raise LoopError(f"--max-rounds must be in 1..{CAP} (got {max_rounds})")
    if review_start_round_n < 1:
        raise LoopError(f"--review-start-round must be >= 1 (got {review_start_round_n})")
    state = load_template()
    now = utc_now()
    numbering = "global" if review_start_round_n > 1 else "local"
    state.update(
        {
            "schema_version": SCHEMA_VERSION,
            "manuscript_path": manuscript,
            "max_rounds": max_rounds,
            "user_max_rounds": max_rounds,
            "max_rounds_cap": CAP,
            "default_rounds_if_user_says_default": DEFAULT_N,
            "reviews_completed": 0,
            "revises_completed": 0,
            "review_start_round": review_start_round_n,
            "round_numbering": numbering,
            "cycle": cycle,
            "current_review_round": review_start_round_n,
            "phase": "prose_audit",
            "last_recommendation": None,
            "blocking_open_count": None,
            "stop_reason": None,
            "prose_r0_completed": False,
            "prose_round": 0,
            "prose_round_label": "R0",
            "ai_flavor_open": False,
            "dai_open_count": None,
            "prose_apply_this_hop": 0,
            "polish_role": POLISH_NONE,
            "escalate_to_peer_review": False,
            "post_accept_bonus_granted": False,
            "contribution_checkpoint_every": CONTRIBUTION_EVERY,
            "contribution_checkpoint_at": 0,
            "contribution_checkpoints_completed": 0,
            "contribution_label": None,
            "contribution_milestone": None,
            "contribution_resume_phase": None,
            "contribution_resume_stop_reason": None,
            "contribution_needs_lean": False,
            "contribution_lean_status": None,
            "contribution_lean_obligations": [],
            "contribution_meets_target_venue": None,
            "target_venue": None,
            "checkpoint_kind": None,
            "exit_gate_restarts": 0,
            "exit_gate_origin": None,
            "major_change": None,
            "history": [
                {
                    "at": now,
                    "event": "init",
                    "max_rounds": max_rounds,
                    "review_start_round": review_start_round_n,
                }
            ],
            "created_at": now,
            "updated_at": now,
        }
    )
    return state


def apply_init_to_existing(
    state: dict,
    *,
    max_rounds: int,
    manuscript: str,
    review_start_round_n: int | None = None,
) -> dict:
    """Update an existing file without --force. Refuses terminal / in-progress / max-cap stops."""
    ensure_loop_fields(state)
    phase = state.get("phase")
    stop_reason = state.get("stop_reason")
    if phase in IN_PROGRESS_PHASES:
        raise LoopError(
            f"Loop already running (phase={phase}). "
            "Use status_review_loop.py, or --force to reset."
        )
    if phase == "stopped" and stop_reason in TERMINAL_STOP_REASONS:
        raise LoopError(
            f"Refusing to reopen a finished loop (stop_reason={stop_reason}). "
            "Use --force --review-start-round K to start a new cycle."
        )
    if phase == "stopped" and stop_reason in EXTENDABLE_STOP_REASONS:
        raise LoopError(
            "Loop stopped at max_rounds_reached. "
            "Use status_review_loop.py --extend M, not init."
        )
    if phase == "stopped":
        raise LoopError(
            f"Loop is stopped ({stop_reason}). "
            "Use --extend, --force, or a human decision; init will not reopen it."
        )
    if phase not in {None, "ask_rounds"}:
        raise LoopError(f"Cannot init while phase={phase}")
    if not (1 <= max_rounds <= CAP):
        raise LoopError(f"--max-rounds must be in 1..{CAP} (got {max_rounds})")
    state["max_rounds"] = max_rounds
    state["user_max_rounds"] = max_rounds
    state["max_rounds_cap"] = CAP
    state["manuscript_path"] = manuscript
    if review_start_round_n is not None:
        state["review_start_round"] = int(review_start_round_n)
        state["round_numbering"] = "global" if int(review_start_round_n) > 1 else "local"
        if int(state.get("reviews_completed") or 0) == 0:
            state["current_review_round"] = int(review_start_round_n)
    if state.get("prose_r0_completed"):
        state["phase"] = "review"
        state["current_review_round"] = next_review_round(state)
    else:
        state["phase"] = "prose_audit"
        state["prose_round"] = 0
        state["prose_round_label"] = "R0"
        state["prose_apply_this_hop"] = 0
    state["stop_reason"] = None
    state["updated_at"] = utc_now()
    state.setdefault("history", []).append(
        {
            "at": state["updated_at"],
            "event": "set_max_rounds",
            "max_rounds": max_rounds,
        }
    )
    return state


def action_line(state: dict) -> str:
    phase = state.get("phase")
    role = state.get("polish_role") or POLISH_NONE
    label = state.get("prose_round_label") or (
        "R0" if int(state.get("prose_round") or 0) == 0 else f"R{state.get('prose_round')}"
    )
    if phase == "ask_rounds":
        return "ACTION: ask user for max_rounds (1-20; default=3), then init_review_loop.py"
    if phase == "prose_audit":
        extra = ""
        if role == POLISH_INITIAL:
            extra = " (post-accept polish: coherence+language+AI)"
        elif role == POLISH_VERIFY:
            extra = " (post-accept verify audit: coherence+language+AI)"
        else:
            extra = " (expanded: coherence+language+AI)"
        return f"ACTION: run patterned-prose audit for {label}{extra}"
    if phase == "prose_apply":
        return f"ACTION: manuscript-writing DAI apply + claim-lock for {label}"
    if phase == "review":
        k = state.get("current_review_round")
        if role == POLISH_VERIFY_REVIEW:
            return f"ACTION: run peer-review verify after polish for R{k}"
        return f"ACTION: run peer-review for R{k}"
    if phase == "revise":
        k = last_completed_round(state) or state.get("current_review_round")
        return (
            f"ACTION: run manuscript-writing revision for R{k} "
            f"+ author_response_R{k}.md"
        )
    if phase == "exit_audit":
        label = state.get("contribution_label")
        venue = state.get("target_venue") or "unset"
        return (
            f"ACTION: write exit checkpoint {label} "
            f"(academic contribution, target venue={venue}, major_change) "
            f"to reports/peer-review/{label}/exit_checkpoint.json; "
            "do not edit the manuscript"
        )
    if phase == "contribution_audit":
        label = state.get("contribution_label")
        venue = state.get("target_venue") or "unset"
        return (
            f"ACTION: write contribution checkpoint {label} "
            f"(academic contribution, target venue={venue}, optimization plan) "
            f"to reports/peer-review/{label}/contribution_checkpoint.json; "
            "do not edit the manuscript"
        )
    if phase == "proof_breakthrough":
        obligations = ", ".join(state.get("contribution_lean_obligations") or [])
        return (
            f"ACTION: hand off to proof-orchestra for Lean breakthrough "
            f"{state.get('contribution_label')} ({obligations}); "
            "do not invent the proof in the review loop"
        )
    if phase == "contribution_execute":
        label = state.get("contribution_label")
        if state.get("checkpoint_kind") == "exit" and state.get("contribution_lean_status") == "blocked":
            return (
                f"ACTION: exit plan {label} is blocked on Lean; "
                "stay here until the obligation is closed, then mark lean returned"
            )
        if state.get("checkpoint_kind") == "exit":
            return (
                f"ACTION: execute exit plan {label} under claim-lock; "
                "a finished plan starts the next review cycle"
            )
        return (
            f"ACTION: execute contribution plan {label} "
            "under claim-lock; do not invent theorems or simulation numbers"
        )
    if phase == "stopped":
        reason = state.get("stop_reason")
        if reason in TERMINAL_STOP_REASONS:
            return (
                f"ACTION: loop stopped ({reason}); "
                "ask once whether to open the humanizer fork (do not auto-run; do not start venue-adaptation)"
            )
        return f"ACTION: loop stopped ({reason})"
    return f"ACTION: unknown phase {phase}"


def format_status(state: dict) -> str:
    remaining = None
    if state.get("max_rounds") is not None:
        remaining = max(0, int(state["max_rounds"]) - int(state.get("reviews_completed") or 0))
    lines = [
        f"phase={state.get('phase')} stop_reason={state.get('stop_reason')}",
        (
            f"max_rounds={state.get('max_rounds')} user_max_rounds={state.get('user_max_rounds')} "
            f"reviews_completed={state.get('reviews_completed')} "
            f"revises_completed={state.get('revises_completed')} "
            f"next_review=R{state.get('current_review_round')}"
        ),
        (
            f"review_start_round={state.get('review_start_round')} "
            f"round_numbering={state.get('round_numbering')} "
            f"cycle={state.get('cycle')}"
        ),
        (
            f"last_recommendation={state.get('last_recommendation')} "
            f"blocking_open_count={state.get('blocking_open_count')}"
        ),
        (
            f"prose_r0_completed={state.get('prose_r0_completed')} "
            f"prose_round={state.get('prose_round')} prose_round_label={state.get('prose_round_label')} "
            f"ai_flavor_open={state.get('ai_flavor_open')} dai_open_count={state.get('dai_open_count')} "
            f"prose_apply_this_hop={state.get('prose_apply_this_hop')}"
        ),
        (
            f"polish_role={state.get('polish_role')} escalate_to_peer_review={state.get('escalate_to_peer_review')} "
            f"post_accept_bonus_granted={state.get('post_accept_bonus_granted')}"
        ),
        (
            f"contribution_checkpoint_at={state.get('contribution_checkpoint_at')} "
            f"contribution_label={state.get('contribution_label')} "
            f"contribution_needs_lean={state.get('contribution_needs_lean')} "
            f"contribution_lean_status={state.get('contribution_lean_status')} "
            f"target_venue={state.get('target_venue')} "
            f"meets_target_venue={state.get('contribution_meets_target_venue')}"
        ),
        (
            f"checkpoint_kind={state.get('checkpoint_kind')} "
            f"exit_gate_origin={state.get('exit_gate_origin')} "
            f"major_change={state.get('major_change')} "
            f"exit_gate_restarts={state.get('exit_gate_restarts')}"
        ),
        f"reviews_remaining={remaining}",
        action_line(state),
    ]
    return "\n".join(lines)


def qel_cycle8_start_state() -> dict:
    """In-memory start of quantization-EL cycle 8 (R14 first scientific review)."""
    return {
        "schema_version": SCHEMA_VERSION,
        "package": "research-orchestra",
        "loop": "review_revise",
        "cycle": 8,
        "round_numbering": "global",
        "review_start_round": 14,
        "manuscript_path": "workspace/quantization-EL/manuscript/main.tex",
        "max_rounds": 2,
        "user_max_rounds": 2,
        "max_rounds_cap": 10,
        "reviews_completed": 0,
        "revises_completed": 0,
        "current_review_round": 14,
        "phase": "review",
        "last_recommendation": None,
        "blocking_open_count": None,
        "stop_reason": None,
        "prose_r0_completed": True,
        "prose_round": 0,
        "prose_round_label": "R0",
        "ai_flavor_open": False,
        "dai_open_count": None,
        "prose_apply_this_hop": 0,
        "polish_role": POLISH_NONE,
        "escalate_to_peer_review": False,
        "post_accept_bonus_granted": False,
        "contribution_checkpoint_every": CONTRIBUTION_EVERY,
        "contribution_checkpoint_at": 0,
        "contribution_checkpoints_completed": 0,
        "contribution_label": None,
        "contribution_milestone": None,
        "contribution_resume_phase": None,
        "contribution_resume_stop_reason": None,
        "contribution_needs_lean": False,
        "contribution_lean_status": None,
        "contribution_lean_obligations": [],
        "contribution_meets_target_venue": None,
        "target_venue": None,
        "checkpoint_kind": None,
        "exit_gate_restarts": 0,
        "exit_gate_origin": None,
        "major_change": None,
        "history": [],
    }
