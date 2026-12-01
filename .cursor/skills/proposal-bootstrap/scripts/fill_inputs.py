#!/usr/bin/env python3
"""Copy the proposal and download citation-map PDFs into workspace/inputs/."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

from proposal_lib import sha256_bytes, utc_now


UA = "proposal-bootstrap/1.0 (research workspace fill)"


def safe_stem(text: str) -> str:
    s = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in text)
    s = "_".join(p for p in s.split("_") if p)
    return s[:60] or "paper"


def dest_dir(inputs_dir: Path, dest: str) -> Path:
    if dest == "optional":
        return inputs_dir / "optional"
    return inputs_dir


def filename_for(item: dict, used: set[str]) -> str:
    dest = item.get("dest")
    arxiv = item.get("arxiv_id") or ""
    if dest == "reference":
        name = "reference_paper.pdf"
    elif arxiv:
        name = f"{arxiv.replace('/', '_')}.pdf"
    else:
        name = safe_stem(item.get("cite") or "paper") + ".pdf"
    if name in used:
        stem = Path(name).stem
        name = f"{stem}_{len(used)}.pdf"
    used.add(name)
    return name


def download_arxiv_pdf(arxiv_id: str, dest: Path, timeout: int = 60) -> tuple[str, str, int]:
    url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    dest.write_bytes(data)
    return url, sha256_bytes(data), len(data)


def try_download(item: dict, path: Path) -> tuple[str, str]:
    arxiv = (item.get("arxiv_id") or "").strip()
    if not arxiv:
        return "NEED_ID", "no arXiv id"
    try:
        url, digest, size = download_arxiv_pdf(arxiv, path)
        return "OK", f"{url} SHA-256 {digest[:8]}…{digest[-4:]} ({size} bytes)"
    except urllib.error.HTTPError as exc:
        return "FAIL", f"HTTP {exc.code} for arXiv:{arxiv}"
    except Exception as exc:  # noqa: BLE001
        return "FAIL", f"{type(exc).__name__}: {exc}"


def write_log(path: Path, rows: list[tuple[str, str, str, str]]) -> None:
    core = [r for r in rows if r[3] != "optional"]
    optional = [r for r in rows if r[3] == "optional"]
    lines = [
        f"# Input download log ({utc_now()})",
        "",
        "## Core (`inputs/`)",
        "",
        "| File | Source | Status |",
        "|---|---|---|",
    ]
    for file, source, status, _dest in core:
        lines.append(f"| `{file}` | {source} | {status} |")
    lines += [
        "",
        "## Optional (`inputs/optional/`)",
        "",
        "| File | Source | Status |",
        "|---|---|---|",
    ]
    if optional:
        for file, source, status, _dest in optional:
            lines.append(f"| `{file}` | {source} | {status} |")
    else:
        lines.append("| — | — | none |")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fill workspace/inputs from a proposal manifest")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--proposal", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--download", action="store_true", help="Fetch arXiv PDFs")
    parser.add_argument(
        "--alias-name",
        default="",
        help="Extra filename for the reference PDF (e.g. Yang_Srebro_Li_2026.pdf)",
    )
    args = parser.parse_args()

    ws = args.workspace
    inputs_dir = ws / "inputs"
    (inputs_dir / "optional").mkdir(parents=True, exist_ok=True)

    if not args.manifest.exists():
        print(f"ERROR: missing manifest {args.manifest}", file=sys.stderr)
        return 2
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))

    dest_proposal = inputs_dir / args.proposal.name
    shutil.copy2(args.proposal, dest_proposal)

    rows: list[tuple[str, str, str, str]] = [
        (dest_proposal.name, str(args.proposal), "OK (copied locked brief)", "core"),
    ]

    used: set[str] = {dest_proposal.name, "research_idea.md", "proposal_manifest.json"}
    ref_failed = False
    for item in manifest.get("citation_map") or []:
        dest = item.get("dest") or "optional"
        name = filename_for(item, used)
        folder = dest_dir(inputs_dir, dest)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        source = item.get("arxiv_id") or item.get("doi") or item.get("cite") or ""
        if not args.download:
            status = "SKIP (no --download)"
            if dest == "reference" and not item.get("arxiv_id") and not item.get("doi"):
                status = "NEED_ID"
                ref_failed = True
        else:
            code, detail = try_download(item, path)
            status = f"{code}: {detail}"
            if dest == "reference" and code != "OK":
                ref_failed = True
            if dest == "reference" and code == "OK" and args.alias_name:
                alias = folder / args.alias_name
                shutil.copy2(path, alias)
                rows.append((alias.name, source, "OK (alias of reference_paper.pdf)", dest))
        rows.append((name if dest != "optional" else f"optional/{name}", source, status, dest))

    write_log(inputs_dir / "DOWNLOAD_LOG.md", rows)
    print(f"Copied proposal → {dest_proposal}")
    print(f"Wrote {inputs_dir / 'DOWNLOAD_LOG.md'}")
    if ref_failed:
        print("ERROR: reference paper was not downloaded", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
