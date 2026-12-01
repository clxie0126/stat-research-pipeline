#!/usr/bin/env python3
"""Validate patterned-prose DAI findings JSON ledgers."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


CATEGORIES = {
    "cliche",
    "cadence",
    "pipeline_jargon",
    "template_structure",
    "argument_chain",
    "terminology",
    "structure_alignment",
    "transition",
    "register",
    "precision",
    "diction",
    "grammar",
    "citation",
}
AI_FLAVOR = {"cliche", "cadence", "pipeline_jargon", "template_structure"}
STATUSES = {"open", "in_progress", "addressed", "verified", "wontfix", "deferred"}
ID_RE = re.compile(r"^(?:DAI-R\d+[PV]?-\d{2,}|DAI-GLOSS-\d{2,})$")
SCHEMA_VERSIONS = {"1.0", "1.1"}
SCOPE = {"abstract_and_main_body"}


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


def id_matches_round(fid: str, round_no: int) -> bool:
    if re.match(r"^DAI-GLOSS-\d{2,}$", fid):
        return True  # GLOSS hop ids are round-agnostic
    return re.match(rf"^DAI-R{round_no}[PV]?-\d{{2,}}$", fid) is not None


def validate(data: dict) -> list[str]:
    errors: list[str] = []

    if data.get("schema_version") not in SCHEMA_VERSIONS:
        err(errors, "schema_version must be '1.0' or '1.1'")
    if data.get("package") != "patterned-prose":
        err(errors, "package must be 'patterned-prose'")

    round_no = data.get("round")
    if not isinstance(round_no, int) or round_no < 0:
        err(errors, "round must be an integer >= 0 (0 = pre-review R0)")

    round_label = require_str(errors, data.get("round_label"), "round_label")
    if isinstance(round_label, str) and isinstance(round_no, int):
        expected = {f"R{round_no}", f"R{round_no}P", f"R{round_no}V"}
        if round_no == 0:
            expected.add("R0")
        if round_label == "GLOSS":
            pass  # authorized focused gloss hop (outside stopped review loop)
        elif round_label not in expected:
            err(
                errors,
                f"round_label {round_label!r} must be one of {sorted(expected)} or GLOSS",
            )

    require_str(errors, data.get("manuscript_path"), "manuscript_path")

    scope = data.get("scope")
    if scope is not None and scope not in SCOPE:
        err(errors, f"scope must be one of {sorted(SCOPE)}")

    excluded = data.get("excluded")
    if excluded is not None and not isinstance(excluded, list):
        err(errors, "excluded must be an array")

    require_str(errors, data.get("summary"), "summary", allow_empty=True)

    findings = require_list(errors, data.get("findings"), "findings")
    open_count = data.get("open_count")
    if open_count is not None and not (isinstance(open_count, int) and open_count >= 0):
        err(errors, "open_count must be an integer >= 0")
    escalate_count = data.get("escalate_count")
    if escalate_count is not None and not (
        isinstance(escalate_count, int) and escalate_count >= 0
    ):
        err(errors, "escalate_count must be an integer >= 0")

    seen: set[str] = set()
    computed_open = 0
    computed_escalate = 0
    if findings is not None:
        for i, item in enumerate(findings):
            path = f"findings[{i}]"
            f = require_dict(errors, item, path)
            if f is None:
                continue
            fid = require_str(errors, f.get("id"), f"{path}.id")
            if fid:
                if not ID_RE.match(fid):
                    err(errors, f"{path}.id must match DAI-R#_## or DAI-R#[PV]-## (got {fid})")
                if isinstance(round_no, int) and not id_matches_round(fid, round_no):
                    err(errors, f"{path}.id round prefix must match round={round_no}")
                if isinstance(round_label, str) and isinstance(round_no, int):
                    if round_label == "GLOSS":
                        prefix = "DAI-GLOSS-"
                    elif round_label.endswith("P"):
                        prefix = f"DAI-R{round_no}P-"
                    elif round_label.endswith("V"):
                        prefix = f"DAI-R{round_no}V-"
                    else:
                        prefix = f"DAI-R{round_no}-"
                    if not fid.startswith(prefix):
                        err(
                            errors,
                            f"{path}.id must start with {prefix} for round_label={round_label}",
                        )
                if fid in seen:
                    err(errors, f"duplicate finding id: {fid}")
                seen.add(fid)
            cat = f.get("category")
            if cat not in CATEGORIES:
                err(errors, f"{path}.category must be one of {sorted(CATEGORIES)}")
            for field in ("title", "location", "evidence", "concern", "edit_specification"):
                require_str(errors, f.get(field), f"{path}.{field}")
            spec = f.get("edit_specification")
            if isinstance(spec, str) and spec.strip() and len(spec.strip()) < 40:
                err(errors, f"{path}.edit_specification is too thin for a paragraph-level rewrite")
            sev = f.get("severity")
            if sev not in {None, "minor"}:
                err(errors, f"{path}.severity must be 'minor' (style findings are never major/critical)")
            if f.get("blocks_submission") not in {None, False}:
                err(errors, f"{path}.blocks_submission must be false")
            escalate = f.get("escalate_to_peer_review")
            if escalate not in {None, True, False}:
                err(errors, f"{path}.escalate_to_peer_review must be a boolean")
            if escalate is True and cat in AI_FLAVOR:
                err(
                    errors,
                    f"{path}.escalate_to_peer_review cannot be true for AI-flavor category {cat}",
                )
            status = f.get("status")
            if status not in STATUSES:
                err(errors, f"{path}.status must be one of {sorted(STATUSES)}")
            if status in {"open", "in_progress"}:
                computed_open += 1
                if escalate is True:
                    computed_escalate += 1

    if isinstance(open_count, int) and findings is not None and open_count != computed_open:
        err(errors, f"open_count={open_count} but computed open/in_progress={computed_open}")
    if isinstance(escalate_count, int) and findings is not None and escalate_count != computed_escalate:
        err(
            errors,
            f"escalate_count={escalate_count} but computed open escalate={computed_escalate}",
        )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate patterned-prose DAI findings JSON.")
    parser.add_argument("path", type=Path, help="Path to findings.json")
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

    n = len(data.get("findings") or [])
    open_n = data.get("open_count")
    if open_n is None:
        open_n = sum(
            1
            for f in data.get("findings") or []
            if isinstance(f, dict) and f.get("status") in {"open", "in_progress"}
        )
    esc_n = data.get("escalate_count")
    if esc_n is None:
        esc_n = sum(
            1
            for f in data.get("findings") or []
            if isinstance(f, dict)
            and f.get("status") in {"open", "in_progress"}
            and f.get("escalate_to_peer_review") is True
        )
    print(f"OK: {args.path} ({n} findings, {open_n} open, {esc_n} escalate)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
