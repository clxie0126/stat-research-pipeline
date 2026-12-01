#!/usr/bin/env python3
"""Scaffold a workspace from a research proposal and fill inputs (not theory-spec)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from proposal_lib import (
    blocking_conflicts,
    parse_proposal,
    seed_index_from_manifest,
    utc_now,
    write_json,
)


HERE = Path(__file__).resolve().parent
SKILL_ROOT = HERE.parent
RGR_SCAFFOLD = (
    SKILL_ROOT.parent / "reference-grounded-research" / "scripts" / "scaffold_workspace.py"
)


def run(cmd: list[str]) -> int:
    print("+", " ".join(cmd))
    return subprocess.call(cmd)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create workspace/<slug> from a research_proposal_*.md (inputs + seeds only)."
    )
    parser.add_argument("--proposal", type=Path, required=True)
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Workspace directory (default: workspace/<slug>)",
    )
    parser.add_argument("--slug", default="", help="Override workspace slug")
    parser.add_argument("--base-arxiv", default="")
    parser.add_argument("--base-doi", default="")
    parser.add_argument("--download", action="store_true")
    parser.add_argument(
        "--allow-conflicts",
        action="store_true",
        help="Continue writing files when blocking conflicts exist (agent must not use this silently)",
    )
    parser.add_argument("--force-idea", action="store_true")
    args = parser.parse_args()

    if not args.proposal.exists():
        print(f"ERROR: not found: {args.proposal}", file=sys.stderr)
        return 2

    text = args.proposal.read_text(encoding="utf-8")
    manifest = parse_proposal(
        text,
        args.proposal.resolve(),
        base_arxiv=args.base_arxiv,
        base_doi=args.base_doi,
    )
    slug = args.slug or manifest["slug"]
    out = args.out or Path("workspace") / slug
    blocks = blocking_conflicts(manifest)

    if not RGR_SCAFFOLD.exists():
        print(f"ERROR: missing scaffold {RGR_SCAFFOLD}", file=sys.stderr)
        return 2
    code = run([sys.executable, str(RGR_SCAFFOLD), "--out", str(out)])
    if code != 0:
        return code

    inputs = out / "inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    (out / "plans").mkdir(parents=True, exist_ok=True)
    (out / "reports").mkdir(parents=True, exist_ok=True)

    man_path = inputs / "proposal_manifest.json"
    write_json(man_path, manifest)
    seed_path = out / "plans" / "proof_seed_index.json"
    write_json(seed_path, seed_index_from_manifest(manifest, f"inputs/{args.proposal.name}"))

    fill_cmd = [
        sys.executable,
        str(HERE / "fill_inputs.py"),
        "--workspace",
        str(out),
        "--proposal",
        str(args.proposal),
        "--manifest",
        str(man_path),
    ]
    if args.download:
        fill_cmd.append("--download")
    code = run(fill_cmd)
    if code != 0 and not args.allow_conflicts:
        # still write idea + status so the agent can report
        pass

    idea_path = inputs / "research_idea.md"
    distill_cmd = [
        sys.executable,
        str(HERE / "distill_research_idea.py"),
        "--manifest",
        str(man_path),
        "--out",
        str(idea_path),
        "--proposal-name",
        args.proposal.name,
    ]
    distill_cmd.append("--force")  # replace scaffold stub; this hop owns the distilled idea
    run(distill_cmd)

    val = run(
        [
            sys.executable,
            str(HERE / "validate_manifest.py"),
            str(man_path),
        ]
    )
    run(
        [
            sys.executable,
            str(HERE / "validate_manifest.py"),
            str(seed_path),
            "--kind",
            "seed_index",
        ]
    )

    status = {
        "package": "proposal-bootstrap",
        "proposal_path": str(args.proposal).replace("\\", "/"),
        "workspace": str(out).replace("\\", "/"),
        "slug": slug,
        "conflicts_blocking": [c["id"] for c in blocks],
        "conflicts": manifest.get("conflicts") or [],
        "inputs_filled": True,
        "theory_plan": False,
        "theory_specification_complete": False,
        "literature_evidence": False,
        "next": "stop_for_conflicts" if blocks and not args.allow_conflicts else "reference-grounded-research",
        "updated_at": utc_now(),
    }
    write_json(out / "reports" / "bootstrap_status.json", status)

    run(
        [
            sys.executable,
            str(HERE / "check_pipeline.py"),
            "--workspace",
            str(out),
            "--write",
            "--record-decision",
            "policy",
            "--applied",
            "auto_continue_recommended",
            "--halt-class",
            "proceed",
            "--reason",
            "bootstrap init",
        ]
    )

    print(f"Workspace: {out.resolve()}")
    print(f"Manifest: {man_path}")
    print(f"Seeds: {seed_path}")
    if blocks:
        print(f"BLOCKING conflicts: {len(blocks)}")
        for item in blocks:
            print(f"  - {item['id']} {item['kind']}: {item['message']}")
        if not args.allow_conflicts:
            print("Stop and ask the user. Do not write theory/statements.")
            return 1
    if val != 0:
        return val
    return 0 if code == 0 else code


if __name__ == "__main__":
    raise SystemExit(main())
