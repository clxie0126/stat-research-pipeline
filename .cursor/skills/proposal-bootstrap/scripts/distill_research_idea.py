#!/usr/bin/env python3
"""Draft inputs/research_idea.md from a proposal manifest (locks; not a rewrite of theorems)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from proposal_lib import utc_now


def md_escape(text: str) -> str:
    return (text or "").replace("\n", " ").strip()


def stage1_ids(manifest: dict) -> list[str]:
    ids = []
    for rec in manifest.get("claims") or []:
        if rec.get("positioning_only"):
            continue
        ids.append(rec["id"] + (" (optional)" if rec.get("optional") else ""))
    return ids


def render(manifest: dict, proposal_name: str) -> str:
    base = manifest.get("base_paper") or {}
    rqs = manifest.get("research_questions") or []
    rq_line = " ".join(f"**{r.get('id')}.** {md_escape(r.get('text'))}" for r in rqs) or "(none parsed)"
    claims = [
        c
        for c in manifest.get("claims") or []
        if not c.get("positioning_only")
    ]
    claim_bullets = []
    for rec in claims:
        opt = " (optional)" if rec.get("optional") else ""
        title = md_escape(rec.get("title"))
        claim_bullets.append(f"- **{rec['id']}**{opt}: {title}")
    extras = manifest.get("added_ingredients") or []
    extra_txt = " ".join(extras)
    out_of_scope = []
    for rec in manifest.get("claims") or []:
        if rec.get("positioning_only"):
            out_of_scope.append(f"{rec['id']}: positioning only")
    experiments = manifest.get("experiments") or {}
    if experiments.get("present"):
        exp_lock = (
            "**Designed, not run in Stage-1.** Write `plans/experiment_plan.md` "
            "from the proposal Experiments section. Do not run `experiment-runner` "
            "or invent numbers."
        )
    else:
        exp_lock = (
            "**Empty.** Stage-1 is theory only. Do not write an executable "
            "`plans/experiment_plan.md`, do not run `experiment-runner`, "
            "and do not invent numbers."
        )
    arxiv = base.get("arxiv_id") or ""
    doi = base.get("doi") or ""
    ident = f"arXiv:{arxiv}" if arxiv else (f"DOI:{doi}" if doi else "(identifier pending user confirm)")
    conflicts = manifest.get("conflicts") or []
    conflict_note = ""
    if conflicts:
        conflict_note = (
            "\n## Parser conflicts (do not silently resolve)\n\n"
            + "\n".join(
                f"- `{c.get('id')}` ({c.get('severity')}/{c.get('kind')}): {c.get('message')}"
                for c in conflicts
            )
            + "\n"
        )
    optional_cites = [
        f"{it.get('cite')} ({it.get('arxiv_id') or 'no id'})"
        for it in manifest.get("citation_map") or []
        if it.get("dest") == "optional"
    ]
    core_cites = [
        f"{it.get('cite')} ({it.get('arxiv_id') or 'no id'})"
        for it in manifest.get("citation_map") or []
        if it.get("dest") == "core"
    ]
    lines = [
        "# Research Idea",
        "",
        f"User locks ({utc_now()[:10]}, distilled from `{proposal_name}`). "
        "Do not silently change these. If this file conflicts with the proposal "
        "or a later verbal lock, **stop and ask**.",
        "",
        "| Lock | Choice |",
        "|---|---|",
        f"| Main reference | {md_escape(base.get('cite'))} {ident}, `inputs/reference_paper.pdf` |",
        f"| Paper identity | {md_escape(manifest.get('working_title'))}. Added: {md_escape(extra_txt) or '(see proposal)'} |",
        f"| Idea source | `{proposal_name}` is the locked brief (copied under `inputs/`). "
        "This file is a distilled lock. On conflict, stop and ask; do not overwrite either file silently. |",
        f"| Stage-1 theory | **All §4 claims including optional**, except positioning-only remarks. "
        + ", ".join(stage1_ids(manifest))
        + " |",
        f"| Research questions | {rq_line} |",
        f"| Experiments | {exp_lock} |",
        f"| Optional inputs | {'; '.join(optional_cites) or 'none parsed'} |",
        f"| Core supporting PDFs | {'; '.join(core_cites) or 'none parsed'} |",
        "",
        f"External brief: `{proposal_name}`.",
        "",
        "## Target gap",
        "",
        "(Copied from proposal Motivation; refine during ingest, do not strengthen.)",
        "",
        "## Proposed change",
        "",
        extra_txt or "(see proposal §2 / added ingredients)",
        "",
        "## Stage-1 obligations",
        "",
    ]
    lines.extend(claim_bullets or ["- (none parsed)"])
    lines += [
        "",
        "## Verification path",
        "",
        "Prove or honestly block every Stage-1 obligation. "
        "Use `plans/proof_seed_index.json` in `proof-drafting` (`seed_later`). "
        "Do not mark claims `ready_for_handoff` until `proof-verification` closes the facts.",
        "",
        "## Out of scope",
        "",
    ]
    if out_of_scope:
        lines.extend(f"- {x}" for x in out_of_scope)
    else:
        lines.append("- Positioning remarks only, if any; see proposal risks / v1 non-goals.")
    lines += ["", conflict_note]
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Distill research_idea.md from a manifest")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--proposal-name", default="research_proposal.md")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing research_idea.md",
    )
    args = parser.parse_args()
    if not args.manifest.exists():
        print(f"ERROR: missing {args.manifest}", file=sys.stderr)
        return 2
    if args.out.exists() and not args.force:
        print(f"ERROR: {args.out} exists (pass --force after user confirm)", file=sys.stderr)
        return 2
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(manifest, args.proposal_name), encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
