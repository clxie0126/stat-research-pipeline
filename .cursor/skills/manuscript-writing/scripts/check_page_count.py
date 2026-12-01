#!/usr/bin/env python3
"""Check PDF page count against a minimum (default 30)."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def page_count(pdf_path: Path) -> int:
    try:
        from pypdf import PdfReader

        return len(PdfReader(str(pdf_path)).pages)
    except Exception:
        pass

    data = pdf_path.read_bytes()
    # Compressed PDFs often hide /Type /Page; try raw markers then /Count.
    n = len(re.findall(rb"/Type\s*/Page[^s]", data))
    if n > 0:
        return n
    counts = [int(x) for x in re.findall(rb"/Count\s+(\d+)", data)]
    if counts:
        return max(counts)
    raise RuntimeError(f"Could not determine page count for {pdf_path}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Check PDF page count")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--min-pages", type=int, default=30)
    args = ap.parse_args()
    if not args.pdf.is_file():
        print(f"ERROR: missing PDF: {args.pdf}", file=sys.stderr)
        return 2
    n = page_count(args.pdf)
    print(f"pages={n} min={args.min_pages} file={args.pdf}")
    if n < args.min_pages:
        print(f"FAIL: need at least {args.min_pages} pages", file=sys.stderr)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
