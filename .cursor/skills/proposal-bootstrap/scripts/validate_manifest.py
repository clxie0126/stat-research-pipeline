#!/usr/bin/env python3
"""Validate proposal_manifest.json / proof_seed_index.json contracts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


DESTS = {"reference", "core", "optional"}
SEVERITIES = {"block", "warning"}
KINDS = {"theorem", "lemma", "corollary", "proposition", "remark"}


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


def require_str(errors: list[str], obj: Any, path: str, allow_empty: bool = False) -> None:
    if not isinstance(obj, str):
        err(errors, f"{path} must be a string")
        return
    if not allow_empty and not obj.strip():
        err(errors, f"{path} must be a non-empty string")


def validate_manifest(data: dict) -> list[str]:
    errors: list[str] = []
    if data.get("schema_version") != "1.0":
        err(errors, "schema_version must be '1.0'")
    if data.get("package") != "proposal-bootstrap":
        err(errors, "package must be 'proposal-bootstrap'")
    require_str(errors, data.get("slug"), "slug")
    require_str(errors, data.get("working_title"), "working_title")
    base = require_dict(errors, data.get("base_paper"), "base_paper")
    if base is not None:
        require_str(errors, base.get("cite"), "base_paper.cite", allow_empty=True)
        if not isinstance(base.get("arxiv_id"), str):
            err(errors, "base_paper.arxiv_id must be a string")
        if not isinstance(base.get("doi"), str):
            err(errors, "base_paper.doi must be a string")

    cmap = require_list(errors, data.get("citation_map"), "citation_map")
    if cmap is not None:
        ref_count = 0
        for i, item in enumerate(cmap):
            d = require_dict(errors, item, f"citation_map[{i}]")
            if d is None:
                continue
            require_str(errors, d.get("role"), f"citation_map[{i}].role")
            require_str(errors, d.get("cite"), f"citation_map[{i}].cite")
            dest = d.get("dest")
            if dest not in DESTS:
                err(errors, f"citation_map[{i}].dest must be one of {sorted(DESTS)}")
            if dest == "reference":
                ref_count += 1
        if ref_count < 1:
            err(errors, "citation_map needs at least one dest=reference row")

    claims = require_list(errors, data.get("claims"), "claims")
    seen: set[str] = set()
    if claims is not None:
        if len(claims) == 0:
            err(errors, "claims must be non-empty")
        for i, item in enumerate(claims):
            c = require_dict(errors, item, f"claims[{i}]")
            if c is None:
                continue
            require_str(errors, c.get("id"), f"claims[{i}].id")
            cid = c.get("id")
            if isinstance(cid, str):
                if cid in seen:
                    err(errors, f"duplicate claim id: {cid}")
                seen.add(cid)
            if c.get("kind") not in KINDS:
                err(errors, f"claims[{i}].kind must be one of {sorted(KINDS)}")
            if not isinstance(c.get("optional"), bool):
                err(errors, f"claims[{i}].optional must be a boolean")

    ex = require_dict(errors, data.get("experiments"), "experiments")
    if ex is not None:
        if not isinstance(ex.get("present"), bool):
            err(errors, "experiments.present must be a boolean")
        if not isinstance(ex.get("items"), list):
            err(errors, "experiments.items must be an array")

    if data.get("depth_default") not in {"focused", "full"}:
        err(errors, "depth_default must be focused or full")

    seeds = require_list(errors, data.get("proof_draft_index"), "proof_draft_index")
    if seeds is not None:
        for i, item in enumerate(seeds):
            s = require_dict(errors, item, f"proof_draft_index[{i}]")
            if s is None:
                continue
            require_str(errors, s.get("obligation_id"), f"proof_draft_index[{i}].obligation_id")

    conflicts = require_list(errors, data.get("conflicts"), "conflicts")
    if conflicts is not None:
        for i, item in enumerate(conflicts):
            c = require_dict(errors, item, f"conflicts[{i}]")
            if c is None:
                continue
            if c.get("severity") not in SEVERITIES:
                err(errors, f"conflicts[{i}].severity must be block or warning")
            require_str(errors, c.get("kind"), f"conflicts[{i}].kind")
            require_str(errors, c.get("message"), f"conflicts[{i}].message")

    return errors


def validate_seed_index(data: dict) -> list[str]:
    errors: list[str] = []
    if data.get("schema_version") != "1.0":
        err(errors, "schema_version must be '1.0'")
    if data.get("policy") != "seed_later":
        err(errors, "policy must be 'seed_later'")
    seeds = require_list(errors, data.get("seeds"), "seeds")
    if seeds is not None:
        for i, item in enumerate(seeds):
            s = require_dict(errors, item, f"seeds[{i}]")
            if s is None:
                continue
            require_str(errors, s.get("obligation_id"), f"seeds[{i}].obligation_id")
            require_str(errors, s.get("source"), f"seeds[{i}].source")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate proposal bootstrap JSON")
    parser.add_argument("path", type=Path)
    parser.add_argument(
        "--kind",
        choices=["manifest", "seed_index", "auto"],
        default="auto",
    )
    args = parser.parse_args()
    if not args.path.exists():
        print(f"ERROR: not found: {args.path}", file=sys.stderr)
        return 2
    try:
        data = json.loads(args.path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
        return 2
    if not isinstance(data, dict):
        print("ERROR: top-level must be an object", file=sys.stderr)
        return 2

    kind = args.kind
    if kind == "auto":
        kind = "seed_index" if data.get("policy") == "seed_later" else "manifest"

    errors = validate_seed_index(data) if kind == "seed_index" else validate_manifest(data)
    if errors:
        print(f"FAIL: {len(errors)} issue(s) in {args.path}")
        for message in errors:
            print(f"- {message}")
        return 1
    print(f"OK: {args.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
