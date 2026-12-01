#!/usr/bin/env python3
"""Validate peer-review review_tracker.json for revision-loop use."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


SEVERITIES = {"critical", "major", "moderate", "minor"}
REMEDIES = {
    "rewrite",
    "reorganize",
    "new_theory",
    "new_experiment",
    "verification",
    "author_decision",
    "citation",
}
STATUSES = {
    "open",
    "in_progress",
    "addressed",
    "verified",
    "partially_addressed",
    "wontfix",
    "deferred",
    "superseded",
}
POSTURES = {
    "ready_for_external_review",
    "revise_before_submission",
    "substantial_development_required",
    "central_claim_not_established",
    "venue_or_framing_mismatch",
    "assessment_incomplete",
}


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    if data.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'")
    if data.get("package") != "peer-review":
        errors.append("package must be 'peer-review'")
    if not isinstance(data.get("round"), int) or data["round"] < 1:
        errors.append("round must be a positive integer")
    if data.get("recommendation_posture") not in POSTURES:
        errors.append(f"recommendation_posture must be one of {sorted(POSTURES)}")

    findings = data.get("findings")
    if not isinstance(findings, list) or not findings:
        errors.append("findings must be a non-empty array")
        return errors

    ids: set[str] = set()
    for i, f in enumerate(findings):
        path = f"findings[{i}]"
        if not isinstance(f, dict):
            errors.append(f"{path} must be an object")
            continue
        fid = f.get("id")
        if not isinstance(fid, str) or not fid.startswith("REV-"):
            errors.append(f"{path}.id must be a string starting with REV-")
        elif fid in ids:
            errors.append(f"duplicate finding id: {fid}")
        else:
            ids.add(fid)
        if f.get("severity") not in SEVERITIES:
            errors.append(f"{path}.severity invalid")
        if f.get("remedy_type") not in REMEDIES:
            errors.append(f"{path}.remedy_type invalid")
        if f.get("status") not in STATUSES:
            errors.append(f"{path}.status invalid")
        for field in ("title", "location", "concern", "edit_specification"):
            val = f.get(field)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{path}.{field} must be a non-empty string")

    seq = data.get("revision_sequence")
    if not isinstance(seq, list) or not seq:
        errors.append("revision_sequence must be a non-empty array")
    else:
        for item in seq:
            if item not in ids:
                errors.append(f"revision_sequence unknown id: {item}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate peer-review tracker JSON.")
    parser.add_argument("path", type=Path)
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
