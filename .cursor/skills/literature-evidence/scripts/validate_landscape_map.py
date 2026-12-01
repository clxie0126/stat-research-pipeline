#!/usr/bin/env python3
"""Validate literature-evidence landscape_map.json contracts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


DEPTHS = {"narrow", "deep"}
COVERAGES = {"unassessed", "provisional", "decisive_subset"}
OVERLAP = {"clear", "adjacent", "crowded", "anticipated", "unknown"}
RECS = {"pursue", "narrow_claim", "defer", "kill_candidate"}
RELATIONS = {"reference", "cited_seed", "discovered", "user_supplied"}
EVIDENCE = {"metadata", "abstract", "decisive_content"}
VERIFY = {
    "verified",
    "not independently verified",
    "mismatch",
    "manual_needed",
}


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

    if data.get("schema_version") != "1.0":
        err(errors, "schema_version must be '1.0'")
    if data.get("package") != "literature-evidence":
        err(errors, "package must be 'literature-evidence'")

    meta = require_dict(errors, data.get("meta"), "meta")
    if meta is not None:
        depth = meta.get("depth")
        if depth not in DEPTHS:
            err(errors, f"meta.depth must be one of {sorted(DEPTHS)}")
        require_str(errors, meta.get("search_date"), "meta.search_date")

    coverage = data.get("coverage")
    if coverage not in COVERAGES:
        err(errors, f"coverage must be one of {sorted(COVERAGES)}")

    require_list(errors, data.get("sources_searched"), "sources_searched")

    bundles = require_list(errors, data.get("claim_bundles"), "claim_bundles")
    if bundles is not None and len(bundles) < 1:
        err(errors, "claim_bundles must contain at least one bundle")
    if bundles:
        for i, b in enumerate(bundles):
            bd = require_dict(errors, b, f"claim_bundles[{i}]")
            if bd is None:
                continue
            require_str(errors, bd.get("id"), f"claim_bundles[{i}].id")
            require_list(errors, bd.get("delta_ids"), f"claim_bundles[{i}].delta_ids")
            require_str(errors, bd.get("target"), f"claim_bundles[{i}].target")
            require_str(
                errors,
                bd.get("delta_vs_reference"),
                f"claim_bundles[{i}].delta_vs_reference",
            )

    comparator_ids: set[str] = set()
    comps = require_list(errors, data.get("comparators"), "comparators")
    if comps is not None:
        for i, c in enumerate(comps):
            cd = require_dict(errors, c, f"comparators[{i}]")
            if cd is None:
                continue
            cid = require_str(errors, cd.get("id"), f"comparators[{i}].id")
            if cid:
                if cid in comparator_ids:
                    err(errors, f"duplicate comparator id: {cid}")
                comparator_ids.add(cid)
            require_str(errors, cd.get("title"), f"comparators[{i}].title")
            rel = cd.get("relation")
            if rel not in RELATIONS:
                err(errors, f"comparators[{i}].relation invalid")
            ev = cd.get("evidence_coverage")
            if ev not in EVIDENCE:
                err(errors, f"comparators[{i}].evidence_coverage invalid")
            vs = cd.get("verification_status")
            if vs not in VERIFY:
                err(errors, f"comparators[{i}].verification_status invalid")

    require_list(errors, data.get("neighborhood"), "neighborhood")

    overlaps = require_list(errors, data.get("delta_overlap"), "delta_overlap")
    if overlaps is not None and len(overlaps) < 1:
        err(errors, "delta_overlap must contain at least one entry")
    if overlaps:
        seen_deltas: set[str] = set()
        for i, o in enumerate(overlaps):
            od = require_dict(errors, o, f"delta_overlap[{i}]")
            if od is None:
                continue
            did = require_str(errors, od.get("delta_id"), f"delta_overlap[{i}].delta_id")
            if did:
                if did in seen_deltas:
                    err(errors, f"duplicate delta_overlap for {did}")
                seen_deltas.add(did)
            status = od.get("overlap_status")
            if status not in OVERLAP:
                err(errors, f"delta_overlap[{i}].overlap_status invalid")
            rec = od.get("recommendation")
            if rec not in RECS:
                err(errors, f"delta_overlap[{i}].recommendation invalid")
            closest = od.get("closest_comparator_ids")
            if not isinstance(closest, list):
                err(errors, f"delta_overlap[{i}].closest_comparator_ids must be an array")
            elif comparator_ids:
                for cid in closest:
                    if cid not in comparator_ids:
                        err(
                            errors,
                            f"delta_overlap[{i}] references unknown comparator id {cid}",
                        )
            if status == "unknown":
                notes = od.get("notes")
                if not isinstance(notes, str) or not notes.strip():
                    err(
                        errors,
                        f"delta_overlap[{i}].notes required when overlap_status is unknown",
                    )

    handoff = require_dict(errors, data.get("handoff"), "handoff")
    if handoff is not None:
        if not isinstance(handoff.get("ready_for_delta_lock"), bool):
            err(errors, "handoff.ready_for_delta_lock must be a boolean")
        require_list(errors, handoff.get("blocking_delta_ids"), "handoff.blocking_delta_ids")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate literature-evidence landscape_map.json"
    )
    parser.add_argument("path", type=Path, help="Path to landscape_map.json")
    args = parser.parse_args()

    if not args.path.is_file():
        print(f"ERROR: file not found: {args.path}", file=sys.stderr)
        return 2

    try:
        data = json.loads(args.path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON: {e}", file=sys.stderr)
        return 2

    if not isinstance(data, dict):
        print("ERROR: root must be an object", file=sys.stderr)
        return 2

    errors = validate(data)
    if errors:
        print(f"INVALID: {args.path}")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"OK: {args.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
