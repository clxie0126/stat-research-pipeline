#!/usr/bin/env python3
"""Validate reference-grounded-research delta_spec.json contracts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


DEPTHS = {"triage", "focused", "full"}
FAMILIES = {
    "assumption_relaxation",
    "regime_extension",
    "new_estimator",
    "rate_improvement",
    "identifiability_change",
    "computational_acceleration",
    "experiment_extension",
    "robustness_analysis",
    "other",
}
DELTA_STATUSES = {"proposed", "accepted", "blocked", "deferred"}
ACCEPTANCE_BASES = {"research_proposal", "user_lock", "landscape"}
RISK_LEVELS = {"low", "medium", "high"}
ORIGINS = {"inherited", "adapted", "novel", "aspirational"}
CLAIM_STATUSES = {"locked", "planned", "blocked", "ready_for_handoff"}


def err(errors: list[str], msg: str) -> None:
    errors.append(msg)


def require_dict(errors: list[str], obj: Any, path: str) -> dict | None:
    if not isinstance(obj, dict):
        err(errors, f"{path} must be an object")
        return None
    return obj


def require_list(errors: list[str], obj: Any, path: str) -> list | None:
    if not isinstance(obj, list):
        err(errors, f"{path} must be an array")
        return None
    return obj


def require_str(errors: list[str], obj: Any, path: str, allow_empty: bool = False) -> str | None:
    if not isinstance(obj, str):
        err(errors, f"{path} must be a string")
        return None
    if not allow_empty and not obj.strip():
        err(errors, f"{path} must be a non-empty string")
        return None
    return obj


def validate(data: dict) -> list[str]:
    errors: list[str] = []

    meta = require_dict(errors, data.get("meta"), "meta")
    if meta is not None:
        depth = meta.get("depth")
        if depth not in DEPTHS:
            err(errors, f"meta.depth must be one of {sorted(DEPTHS)}")
        ref = require_dict(errors, meta.get("reference_paper"), "meta.reference_paper")
        if ref is not None:
            require_str(errors, ref.get("path"), "meta.reference_paper.path")
        require_str(errors, meta.get("research_idea_path"), "meta.research_idea_path")
        if "research_proposal_path" in meta and meta.get("research_proposal_path") not in (None, ""):
            require_str(errors, meta.get("research_proposal_path"), "meta.research_proposal_path")

    deltas = require_list(errors, data.get("deltas"), "deltas")
    claims = require_list(errors, data.get("claims"), "claims")
    boundary = require_dict(errors, data.get("contribution_boundary"), "contribution_boundary")
    handoff = require_dict(errors, data.get("handoff"), "handoff")

    delta_ids: set[str] = set()
    claim_ids: set[str] = set()

    if deltas is not None:
        if len(deltas) == 0:
            err(errors, "deltas must contain at least one item")
        for i, item in enumerate(deltas):
            path = f"deltas[{i}]"
            d = require_dict(errors, item, path)
            if d is None:
                continue
            did = require_str(errors, d.get("id"), f"{path}.id")
            if did:
                if did in delta_ids:
                    err(errors, f"duplicate delta id: {did}")
                delta_ids.add(did)
            family = d.get("family")
            if family not in FAMILIES:
                err(errors, f"{path}.family must be one of {sorted(FAMILIES)}")
            for field in ("summary", "keep", "change", "why_nontrivial"):
                require_str(errors, d.get(field), f"{path}.{field}")
            if not isinstance(d.get("depends_on_reference"), list):
                err(errors, f"{path}.depends_on_reference must be an array")
            claim_ref = require_list(errors, d.get("claim_ids"), f"{path}.claim_ids")
            if claim_ref is not None and len(claim_ref) == 0:
                err(errors, f"{path}.claim_ids must reference at least one claim")
            theory = require_list(errors, d.get("theory_obligations"), f"{path}.theory_obligations")
            experiment = require_list(
                errors, d.get("experiment_obligations"), f"{path}.experiment_obligations"
            )
            success = require_list(errors, d.get("success_criteria"), f"{path}.success_criteria")
            failure = require_list(errors, d.get("failure_modes"), f"{path}.failure_modes")
            if d.get("risk_level") not in RISK_LEVELS:
                err(errors, f"{path}.risk_level must be one of {sorted(RISK_LEVELS)}")
            status = d.get("status")
            if status not in DELTA_STATUSES:
                err(errors, f"{path}.status must be one of {sorted(DELTA_STATUSES)}")
            basis = d.get("acceptance_basis", None)
            if basis not in (None, ""):
                if basis not in ACCEPTANCE_BASES:
                    err(
                        errors,
                        f"{path}.acceptance_basis must be one of {sorted(ACCEPTANCE_BASES)} or null",
                    )
            if status == "accepted":
                if success is not None and len(success) == 0:
                    err(errors, f"{path}.success_criteria must be non-empty when status=accepted")
                if failure is not None and len(failure) == 0:
                    err(errors, f"{path}.failure_modes must be non-empty when status=accepted")
                has_obligation = (theory and len(theory) > 0) or (experiment and len(experiment) > 0)
                if not has_obligation:
                    err(
                        errors,
                        f"{path} accepted deltas need theory_obligations and/or experiment_obligations",
                    )

    if claims is not None:
        if len(claims) == 0:
            err(errors, "claims must contain at least one item")
        for i, item in enumerate(claims):
            path = f"claims[{i}]"
            c = require_dict(errors, item, path)
            if c is None:
                continue
            cid = require_str(errors, c.get("id"), f"{path}.id")
            if cid:
                if cid in claim_ids:
                    err(errors, f"duplicate claim id: {cid}")
                claim_ids.add(cid)
            require_str(errors, c.get("statement"), f"{path}.statement")
            origin = c.get("origin")
            if origin not in ORIGINS:
                err(errors, f"{path}.origin must be one of {sorted(ORIGINS)}")
            status = c.get("status")
            if status not in CLAIM_STATUSES:
                err(errors, f"{path}.status must be one of {sorted(CLAIM_STATUSES)}")
            evidence = require_dict(errors, c.get("evidence"), f"{path}.evidence")
            vpath = require_dict(errors, c.get("verification_path"), f"{path}.verification_path")
            depends = require_list(errors, c.get("depends_on"), f"{path}.depends_on")

            if evidence is not None:
                loc = evidence.get("reference_location")
                delta_refs = require_list(
                    errors, evidence.get("delta_ids"), f"{path}.evidence.delta_ids"
                )
                if origin in {"inherited", "adapted"}:
                    require_str(
                        errors,
                        loc,
                        f"{path}.evidence.reference_location",
                    )
                if origin in {"adapted", "novel"} and delta_refs is not None and len(delta_refs) == 0:
                    err(errors, f"{path}.evidence.delta_ids must be non-empty for origin={origin}")

            if vpath is not None:
                theory = require_list(errors, vpath.get("theory"), f"{path}.verification_path.theory")
                experiment = require_list(
                    errors, vpath.get("experiment"), f"{path}.verification_path.experiment"
                )
                if origin == "novel":
                    if not ((theory and len(theory) > 0) or (experiment and len(experiment) > 0)):
                        err(
                            errors,
                            f"{path} novel claims need a non-empty verification_path",
                        )
                if origin == "aspirational" and status == "ready_for_handoff":
                    err(errors, f"{path} aspirational claims cannot be ready_for_handoff")
                if status == "ready_for_handoff" and origin == "novel":
                    if not ((theory and len(theory) > 0) or (experiment and len(experiment) > 0)):
                        err(
                            errors,
                            f"{path} ready_for_handoff novel claims need verification_path",
                        )

            if depends is None:
                pass

    # Cross-reference ids after both collections are gathered.
    if deltas is not None:
        for i, item in enumerate(deltas):
            if not isinstance(item, dict):
                continue
            for cid in item.get("claim_ids") or []:
                if cid not in claim_ids:
                    err(errors, f"deltas[{i}].claim_ids unknown claim id: {cid}")

    if claims is not None:
        for i, item in enumerate(claims):
            if not isinstance(item, dict):
                continue
            evidence = item.get("evidence") or {}
            for did in evidence.get("delta_ids") or []:
                if did not in delta_ids:
                    err(errors, f"claims[{i}].evidence.delta_ids unknown delta id: {did}")
            for dep in item.get("depends_on") or []:
                if dep not in claim_ids:
                    err(errors, f"claims[{i}].depends_on unknown claim id: {dep}")

    if boundary is not None:
        for key in (
            "inherited_backbone",
            "adapted_pieces",
            "novel_pieces",
            "out_of_scope",
            "citation_duties",
        ):
            if not isinstance(boundary.get(key), list):
                err(errors, f"contribution_boundary.{key} must be an array")

    if handoff is not None:
        for key in (
            "literature_evidence",
            "theory_specification",
            "experiment_design",
            "manuscript_writing",
        ):
            if not isinstance(handoff.get(key), bool):
                err(errors, f"handoff.{key} must be a boolean")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a reference-grounded-research delta_spec.json file."
    )
    parser.add_argument("path", type=Path, help="Path to delta_spec.json")
    args = parser.parse_args()

    if not args.path.exists():
        print(f"ERROR: file not found: {args.path}", file=sys.stderr)
        return 2

    try:
        data = json.loads(args.path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
        return 2

    if not isinstance(data, dict):
        print("ERROR: top-level value must be an object", file=sys.stderr)
        return 2

    errors = validate(data)
    if errors:
        print(f"FAIL: {len(errors)} issue(s) in {args.path}")
        for message in errors:
            print(f"- {message}")
        return 1

    print(f"OK: {args.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
