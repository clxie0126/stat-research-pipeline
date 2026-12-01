#!/usr/bin/env python3
"""Validate peer-review review_findings.json ledgers."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


SEVERITIES = {"critical", "major", "minor", "typo"}
REMEDIES = {
    "rewrite",
    "reanalysis",
    "new_theory",
    "new_experiment",
    "verification",
    "author_decision",
}
STATUSES = {"open", "in_progress", "addressed", "verified", "wontfix", "deferred"}
RECOMMENDATIONS = {
    "accept",
    "minor_revision",
    "major_revision",
    "reject",
    "revise_before_external_review",
}
REVIEW_MODES = {"full", "triage", "re-review", "readiness_memo", "focused"}
NOVELTY_COVERAGE = {"assessed", "provisional", "unassessed"}
PROVENANCE = {
    "manuscript_assertion",
    "manuscript_demonstration",
    "reviewer_inference",
    "verified_external",
}
SUPPORT_STATUS = {
    "established",
    "partially_supported",
    "challenged",
    "not_established",
    "unassessed",
}
CATEGORIES = {
    "validity",
    "novelty",
    "evidence",
    "exposition",
    "citation",
    "broad_interest",
    "theory",
    "writing",
    "patterned_prose",
    "other",
}
ID_RE = re.compile(r"^REV-R\d+-\d{2,}$")
SCHEMA_VERSIONS = {"1.0", "1.1"}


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

    schema = data.get("schema_version")
    if schema not in SCHEMA_VERSIONS:
        err(errors, f"schema_version must be one of {sorted(SCHEMA_VERSIONS)}")

    round_no = data.get("round")
    if not isinstance(round_no, int) or round_no < 1:
        err(errors, "round must be an integer >= 1")

    require_str(errors, data.get("round_label"), "round_label")
    require_str(errors, data.get("manuscript_path"), "manuscript_path")
    rec = data.get("recommendation")
    if rec not in RECOMMENDATIONS:
        err(errors, f"recommendation must be one of {sorted(RECOMMENDATIONS)}")

    # venue_lens is deprecated; ignore if present, do not require it.
    mode = data.get("review_mode")
    if mode is not None and mode not in REVIEW_MODES:
        err(errors, f"review_mode must be one of {sorted(REVIEW_MODES)}")

    novelty = data.get("novelty_coverage")
    if novelty is not None and novelty not in NOVELTY_COVERAGE:
        err(errors, f"novelty_coverage must be one of {sorted(NOVELTY_COVERAGE)}")

    if "scorecard" in data and data["scorecard"] is not None:
        scorecard = require_list(errors, data.get("scorecard"), "scorecard")
        if scorecard is not None:
            for i, item in enumerate(scorecard):
                path = f"scorecard[{i}]"
                s = require_dict(errors, item, path)
                if s is None:
                    continue
                require_str(errors, s.get("dimension"), f"{path}.dimension")
                score = s.get("score")
                if score != "N/A" and not (isinstance(score, int) and 1 <= score <= 5):
                    err(errors, f"{path}.score must be an int 1-5 or 'N/A'")

    findings = require_list(errors, data.get("findings"), "findings")
    if findings is not None and len(findings) == 0:
        err(errors, "findings must contain at least one item for a full review ledger")

    seen: set[str] = set()
    if findings is not None:
        for i, item in enumerate(findings):
            path = f"findings[{i}]"
            f = require_dict(errors, item, path)
            if f is None:
                continue
            fid = require_str(errors, f.get("id"), f"{path}.id")
            if fid:
                if not ID_RE.match(fid):
                    err(errors, f"{path}.id must match REV-R#_## (got {fid})")
                else:
                    id_round = int(re.match(r"^REV-R(\d+)-", fid).group(1))
                    # Re-review ledgers keep prior REV ids. New defects still use this round.
                    carried = (
                        isinstance(round_no, int)
                        and data.get("review_mode") == "re-review"
                        and id_round < round_no
                    )
                    if isinstance(round_no, int) and id_round != round_no and not carried:
                        err(errors, f"{path}.id round prefix must match round={round_no}")
                if fid in seen:
                    err(errors, f"duplicate finding id: {fid}")
                seen.add(fid)
            sev = f.get("severity")
            if sev not in SEVERITIES:
                err(errors, f"{path}.severity must be one of {sorted(SEVERITIES)}")
            for field in (
                "title",
                "location",
                "evidence",
                "concern",
                "why_it_matters",
                "edit_specification",
            ):
                require_str(errors, f.get(field), f"{path}.{field}")
            remedy = f.get("remedy_type")
            if remedy not in REMEDIES:
                err(errors, f"{path}.remedy_type must be one of {sorted(REMEDIES)}")
            status = f.get("status")
            if status not in STATUSES:
                err(errors, f"{path}.status must be one of {sorted(STATUSES)}")
            if not isinstance(f.get("blocks_submission"), bool):
                err(errors, f"{path}.blocks_submission must be a boolean")
            if not isinstance(f.get("related_claim_ids", []), list):
                err(errors, f"{path}.related_claim_ids must be an array")
            if not isinstance(f.get("related_iss_ids", []), list):
                err(errors, f"{path}.related_iss_ids must be an array")
            if not isinstance(f.get("related_publications", []), list):
                err(errors, f"{path}.related_publications must be an array")

            cat = f.get("category")
            if cat is not None and cat not in CATEGORIES:
                err(errors, f"{path}.category must be one of {sorted(CATEGORIES)}")
            if cat == "patterned_prose":
                if sev not in {None, "minor"}:
                    err(errors, f"{path}.severity must be 'minor' when category is patterned_prose")
                if f.get("blocks_submission") not in {None, False}:
                    err(errors, f"{path}.blocks_submission must be false when category is patterned_prose")
                spec = f.get("edit_specification")
                if isinstance(spec, str) and "patterned-prose" not in spec.lower() and "patterned_prose" not in spec.lower():
                    err(
                        errors,
                        f"{path}.edit_specification must name skill patterned-prose",
                    )

            ev = f.get("evidence_status")
            if ev is not None:
                evd = require_dict(errors, ev, f"{path}.evidence_status")
                if evd is not None:
                    prov = evd.get("provenance")
                    if prov not in PROVENANCE:
                        err(
                            errors,
                            f"{path}.evidence_status.provenance must be one of {sorted(PROVENANCE)}",
                        )
                    supp = evd.get("support_status")
                    if supp not in SUPPORT_STATUS:
                        err(
                            errors,
                            f"{path}.evidence_status.support_status must be one of {sorted(SUPPORT_STATUS)}",
                        )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate peer-review findings JSON.")
    parser.add_argument("path", type=Path, help="Path to review_findings.json")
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

    blocking = sum(
        1
        for f in data.get("findings", [])
        if isinstance(f, dict) and f.get("blocks_submission") and f.get("status") == "open"
    )
    print(f"OK: {args.path} ({len(data.get('findings', []))} findings, {blocking} blocking open)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
