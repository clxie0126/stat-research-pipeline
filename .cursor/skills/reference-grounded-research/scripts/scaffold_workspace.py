#!/usr/bin/env python3
"""Scaffold a reference-grounded-research workspace."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


DIRS = [
    "inputs",
    "inputs/optional",
    "digest",
    "delta",
    "exploration",
    "plans",
    "reports",
]

IDEA_STUB = """# Research Idea

## Target gap
- What does the reference paper leave open?

## Proposed change
- Assumption / estimator / theorem goal / experiment change

## Intended gain
- Rate, robustness, weaker conditions, finite-sample behavior, computation, etc.

## Why non-trivial
- Why is this more than a cosmetic rewrite?

## Verification path
- Theory obligations and/or experiments that could falsify the claim
"""

DIGEST_STUB = """# Reference Digest

## Bibliographic lock
- Title:
- Authors:
- Year:
- Venue:
- Identifier:
- Local path:

## Problem setting

## Notation and probability space

## Definitions

## Assumptions

## Main methods

## Main theorems / propositions

## Proof architecture (high level)

## Experiments

## Stated limitations

## Reusable assets

## Warnings
- 
"""

BOUNDARY_STUB = """# Contribution Boundary

## Inherited backbone

## Adapted pieces

## Novel pieces

## Out of scope

## Credit and citation duties
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def write_text(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        return
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, payload: object, force: bool) -> None:
    if path.exists() and not force:
        return
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def load_template(skill_root: Path) -> dict:
    template_path = skill_root / "assets" / "templates" / "DELTA_SPEC.json"
    return json.loads(template_path.read_text(encoding="utf-8"))


def scaffold(out_dir: Path, force: bool) -> None:
    skill_root = Path(__file__).resolve().parents[1]
    out_dir.mkdir(parents=True, exist_ok=True)

    for rel in DIRS:
        (out_dir / rel).mkdir(parents=True, exist_ok=True)

    write_text(out_dir / "inputs" / "research_idea.md", IDEA_STUB, force)
    write_text(out_dir / "digest" / "reference_digest.md", DIGEST_STUB, force)
    write_text(out_dir / "delta" / "contribution_boundary.md", BOUNDARY_STUB, force)

    write_json(
        out_dir / "digest" / "notation_map.json",
        {"symbols": [], "spaces": [], "warnings": []},
        force,
    )
    write_json(
        out_dir / "digest" / "method_skeleton.json",
        {
            "estimand": "",
            "procedure_steps": [],
            "tuning_parameters": [],
            "computational_notes": [],
            "baseline_comparators": [],
            "source_sections": [],
        },
        force,
    )
    write_json(
        out_dir / "digest" / "citation_seeds.json",
        {"core_citations": [], "expansion_queries": []},
        force,
    )

    delta_spec = load_template(skill_root)
    now = utc_now()
    delta_spec["meta"]["title"] = "TODO: short project title"
    delta_spec["meta"]["created_at"] = now
    delta_spec["meta"]["updated_at"] = now
    delta_spec["meta"]["notes"] = "Replace placeholders after ingest and idea normalization."
    delta_spec["deltas"][0].update(
        {
            "summary": "TODO: one-sentence delta summary",
            "keep": "TODO: what is inherited unchanged from the reference",
            "change": "TODO: exact assumption/method/experiment change",
            "why_nontrivial": "TODO: why this is more than a cosmetic rewrite",
            "depends_on_reference": ["TODO: Section/Theorem"],
            "success_criteria": ["TODO: measurable acceptance condition"],
            "failure_modes": ["TODO: how this delta can fail"],
            "theory_obligations": ["TODO: optional theorem/lemma statement"],
            "status": "proposed",
        }
    )
    delta_spec["claims"][0].update(
        {
            "statement": "TODO: claim-preserving statement of the target claim",
            "origin": "adapted",
            "evidence": {
                "reference_location": "TODO: Theorem/Section in reference paper",
                "delta_ids": ["DELTA-001"],
                "notes": "Replace after locking the reference claim.",
            },
            "status": "planned",
        }
    )
    delta_spec["contribution_boundary"].update(
        {
            "inherited_backbone": ["TODO"],
            "adapted_pieces": ["TODO"],
            "novel_pieces": [],
            "out_of_scope": [],
            "citation_duties": ["Cite the reference paper for all inherited backbone results."],
        }
    )
    write_json(out_dir / "delta" / "delta_spec.json", delta_spec, force)

    write_json(
        out_dir / "reports" / "readiness_status.json",
        {
            "ingest_complete": False,
            "delta_validated": False,
            "claims_labeled": False,
            "literature_evidence_complete": False,
            "user_confirmed": False,
            "ready_for_handoff": False,
            "updated_at": utc_now(),
        },
        force,
    )
    write_json(
        out_dir / "exploration" / "status.json",
        {
            "literature_evidence_complete": False,
            "depth": None,
            "coverage": "unassessed",
            "landscape_map": "exploration/landscape_map.json",
            "blocking_crowded_deltas": [],
            "updated_at": utc_now(),
        },
        force,
    )

    print(f"Workspace ready: {out_dir.resolve()}")
    print("Next:")
    print(f"  1. Add the reference paper under {out_dir / 'inputs'}")
    print(f"  2. Edit {out_dir / 'inputs' / 'research_idea.md'}")
    print("  3. Continue with the reference-grounded-research skill workflow")
    print("  4. After proposed deltas: run literature-evidence (Narrow/Deep)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scaffold a reference-grounded-research workspace."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("workspace/reference-grounded"),
        help="Workspace directory to create (default: workspace/reference-grounded)",
    )
    parser.add_argument(
        "--proposal",
        type=Path,
        default=None,
        help="Optional research_proposal_*.md; prefer proposal-bootstrap/scripts/bootstrap_workspace.py",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite stub files if they already exist",
    )
    args = parser.parse_args()
    scaffold(args.out, args.force)
    if args.proposal:
        print(
            "Proposal path recorded on CLI only. Run "
            "proposal-bootstrap/scripts/bootstrap_workspace.py --proposal "
            f"{args.proposal} --out {args.out}"
        )


if __name__ == "__main__":
    main()
