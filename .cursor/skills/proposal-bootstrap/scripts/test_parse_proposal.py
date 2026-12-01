#!/usr/bin/env python3
"""Gold-sample parse checks for the two exemplar research proposals."""

from __future__ import annotations

import sys
from pathlib import Path

from proposal_lib import blocking_conflicts, parse_proposal
from validate_manifest import validate_manifest


HERE = Path(__file__).resolve()


def repo_root() -> Path:
    for p in HERE.parents:
        if (p / "research_proposal_softmax_VC.md").exists():
            return p
    raise SystemExit(f"ERROR: could not find repo root from {HERE}")


REPO = repo_root()


def ids(manifest: dict) -> set[str]:
    return {c["id"] for c in manifest["claims"]}


def seed_ids(manifest: dict) -> set[str]:
    return {s["obligation_id"] for s in manifest["proof_draft_index"]}


def require(cond: bool, msg: str, errors: list[str]) -> None:
    if not cond:
        errors.append(msg)


def test_softmax(errors: list[str]) -> None:
    path = REPO / "research_proposal_softmax_VC.md"
    text = path.read_text(encoding="utf-8")
    man = parse_proposal(text, path)
    ve = validate_manifest(man)
    require(not ve, f"softmax manifest invalid: {ve}", errors)
    require(man["slug"] == "softmax-VC", f"softmax slug={man['slug']}", errors)
    require(man["base_paper"]["arxiv_id"] == "2606.09731", "softmax base arxiv", errors)
    require(man["experiments"]["present"] is False, "softmax should have no Experiments ##", errors)
    require(man["depth_default"] == "focused", "softmax depth", errors)
    have = ids(man)
    for oid in (
        "THM-A-PRIME",
        "THM-B-PRIME",
        "COR-A-DPRIME",
        "COR-C-PRIME",
        "THM-D-PRIME",
        "LEM-S1",
        "LEM-S2",
        "LEM-S3",
    ):
        require(oid in have, f"softmax missing {oid}; have {sorted(have)}", errors)
    dprime = next(c for c in man["claims"] if c["id"] == "THM-D-PRIME")
    require(dprime["optional"] is True, "THM-D-PRIME should be optional", errors)
    arxivs = {p.get("arxiv_id") for p in man["citation_map"]}
    require("2504.12175" in arxivs, "Jiao arxiv", errors)
    require("2602.20555" in arxivs, "Lai arxiv", errors)
    seeds = seed_ids(man)
    require("THM-A-PRIME" in seeds, "seed A′", errors)
    require("LEM-S1" in seeds or "LEM-S2" in seeds, f"seed S.1/S.2; {seeds}", errors)
    kinds = {c["kind"] for c in blocking_conflicts(man)}
    require(
        "class_language_mismatch" in kinds,
        f"expected F_soft vs F_quant block; {blocking_conflicts(man)}",
        errors,
    )


def test_sh(errors: list[str]) -> None:
    path = REPO / "research_proposal_SH_shift_quant.md"
    text = path.read_text(encoding="utf-8")
    bare = parse_proposal(text, path)
    kinds = {c["kind"] for c in blocking_conflicts(bare)}
    require(
        "missing_base_identifier" in kinds,
        "SH without override should block on missing base id",
        errors,
    )
    man = parse_proposal(text, path, base_arxiv="1708.06633")
    ve = validate_manifest(man)
    require(not ve, f"SH manifest invalid: {ve}", errors)
    require(man["base_paper"]["arxiv_id"] == "1708.06633", "SH base arxiv override", errors)
    require(man["experiments"]["present"] is True, "SH Experiments section", errors)
    require(len(man["experiments"]["items"]) >= 4, "SH experiment items", errors)
    require(man["depth_default"] == "full", "SH depth", errors)
    have = ids(man)
    for oid in ("THM-A", "THM-B", "THM-C", "THM-D", "THM-E", "PROP-F", "THM-G"):
        require(oid in have, f"SH missing {oid}; have {sorted(have)}", errors)
    thm_e = next(c for c in man["claims"] if c["id"] == "THM-E")
    prop_f = next(c for c in man["claims"] if c["id"] == "PROP-F")
    require(thm_e["optional"] is True, "THM-E optional", errors)
    require(prop_f["optional"] is True, "PROP-F optional", errors)
    arxivs = {p.get("arxiv_id") for p in man["citation_map"]}
    for aid in ("2605.24854", "2206.13280", "2410.06378", "2603.05897"):
        require(aid in arxivs, f"SH missing cite {aid}", errors)
    dest_by_arxiv = {p.get("arxiv_id"): p.get("dest") for p in man["citation_map"]}
    require(dest_by_arxiv.get("2605.24854") == "core", "Wang should be core (Method)", errors)
    seeds = seed_ids(man)
    require("THM-A" in seeds and "THM-G" in seeds, f"SH seeds {seeds}", errors)
    leftover = [c for c in blocking_conflicts(man) if c["kind"] != "missing_base_identifier"]
    require(not leftover, f"SH unexpected blocks: {leftover}", errors)


def test_oodd(errors: list[str]) -> None:
    path = REPO / "Research_Proposal_OoDD_HT_NP.md"
    if not path.exists():
        errors.append("missing Research_Proposal_OoDD_HT_NP.md")
        return
    text = path.read_text(encoding="utf-8")
    bare = parse_proposal(text, path)
    kinds = {c["kind"] for c in blocking_conflicts(bare)}
    require(
        "missing_base_identifier" in kinds,
        "OoDD without override should block on missing base id",
        errors,
    )
    man = parse_proposal(text, path, base_arxiv="2210.12767")
    ve = validate_manifest(man)
    require(not ve, f"OoDD manifest invalid: {ve}", errors)
    require(man["slug"] == "OoDD-HT-NP", f"OoDD slug={man['slug']}", errors)
    require(man["base_paper"]["arxiv_id"] == "2210.12767", "OoDD base arxiv override", errors)
    require("Hypothesis Testing" in (man.get("working_title") or ""), "OoDD working title", errors)
    require(man["experiments"]["present"] is True, "OoDD 实验计划 should count", errors)
    require(len(man["experiments"]["items"]) >= 2, "OoDD experiment items", errors)
    require(man["depth_default"] == "full", "OoDD depth", errors)
    have = ids(man)
    for oid in (
        "THM-A1",
        "THM-A2",
        "COR-A3",
        "COR-A4",
        "THM-B1",
        "THM-B2",
        "THM-B3",
        "THM-B4",
        "THM-C1",
        "THM-C2",
        "THM-C3",
        "THM-C4",
        "THM-D1",
        "THM-D2",
        "THM-E1",
        "THM-E2",
        "THM-E3-PRIME",
    ):
        require(oid in have, f"OoDD missing {oid}; have {sorted(have)}", errors)
    arxivs = {p.get("arxiv_id") for p in man["citation_map"]}
    require("2501.08821" in arxivs, "Garov arxiv", errors)
    require("2406.12915" in arxivs, "GROD arxiv", errors)
    require("2210.12767" in arxivs, "base Zhang-Wischik in citation map", errors)
    seeds = seed_ids(man)
    for oid in ("THM-A1", "THM-A2", "THM-B1", "THM-E3-PRIME"):
        require(oid in seeds, f"OoDD seed {oid}; {seeds}", errors)
    leftover = [c for c in blocking_conflicts(man) if c["kind"] != "missing_base_identifier"]
    require(not leftover, f"OoDD unexpected blocks: {leftover}", errors)
    rqs = {r["id"] for r in man.get("research_questions") or []}
    require("RQ1" in rqs, f"OoDD RQs {rqs}", errors)


def main() -> int:
    errors: list[str] = []
    if not (REPO / "research_proposal_softmax_VC.md").exists():
        print(f"ERROR: repo root not found from {REPO}", file=sys.stderr)
        return 2
    test_softmax(errors)
    test_sh(errors)
    test_oodd(errors)
    if errors:
        print(f"FAIL: {len(errors)} check(s)")
        for e in errors:
            print(f"- {e}")
        return 1
    print("OK: proposal parse gold samples")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
