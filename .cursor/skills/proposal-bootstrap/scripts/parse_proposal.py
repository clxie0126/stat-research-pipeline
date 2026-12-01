#!/usr/bin/env python3
"""Parse a research proposal Markdown file into proposal_manifest.json."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from proposal_lib import blocking_conflicts, parse_proposal, write_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse research_proposal_*.md")
    parser.add_argument("proposal", type=Path, help="Path to research_proposal_*.md")
    parser.add_argument(
        "-o",
        "--out",
        type=Path,
        default=None,
        help="Output JSON (default: stdout)",
    )
    parser.add_argument("--base-arxiv", default="", help="Override base-paper arXiv id")
    parser.add_argument("--base-doi", default="", help="Override base-paper DOI")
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
    if args.out:
        write_json(args.out, manifest)
        print(f"Wrote {args.out}")
    else:
        import json

        print(json.dumps(manifest, ensure_ascii=False, indent=2))

    blocks = blocking_conflicts(manifest)
    if blocks:
        print(f"BLOCKING: {len(blocks)} conflict(s)", file=sys.stderr)
        for item in blocks:
            print(f"- {item['id']} {item['kind']}: {item['message']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
