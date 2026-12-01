#!/usr/bin/env python3
"""After proving, keep only sorry items that cite a clear external source.

A sorry may stay when `citation` (or, if that field is empty, `reason`)
names a locatable external result: a Mathlib or StatLean declaration, an
arXiv id, a DOI, or a year plus a numbered theorem, lemma, proposition, or
corollary. Every other sorry, including a named idea with no locator, is
removed from the Lean source. This script does not write a replacement proof.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inventory_sorry import SORRY_RE, module_obligations, scan_file  # noqa: E402

MATHLIB_RE = re.compile(r"Mathlib(?:\.[A-Za-z][A-Za-z0-9_']*){2,}")
STATLEAN_RE = re.compile(r"StatLean(?:\.[A-Za-z][A-Za-z0-9_']*){2,}")
ARXIV_RE = re.compile(r"arXiv:\s*\d{4}\.\d{4,5}(?:v\d+)?", re.IGNORECASE)
DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+\b")
YEAR_RE = re.compile(r"(?:19|20)\d{2}")
NUMBERED_RE = re.compile(
    r"(?:Theorem|Lemma|Proposition|Corollary)\s+[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*",
    re.IGNORECASE,
)
LOCATORS = (MATHLIB_RE, STATLEAN_RE, ARXIV_RE, DOI_RE)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def locator_in(text: str) -> str:
    for pattern in LOCATORS:
        match = pattern.search(text)
        if match:
            return match.group(0).strip()
    if YEAR_RE.search(text) and NUMBERED_RE.search(text):
        year = YEAR_RE.search(text)
        numbered = NUMBERED_RE.search(text)
        assert year is not None and numbered is not None
        return f"{year.group(0)} {numbered.group(0)}"
    return ""


def external_locator(hit: dict) -> str:
    """Return the locator, or '' when the source is missing or vague.

    A non-empty `citation` is the claimed source. A vague citation does not
    fall back to `reason`. `reason` is read only when `citation` is empty.
    """
    citation = str(hit.get("citation") or "").strip()
    if citation:
        return locator_in(citation)
    return locator_in(str(hit.get("reason") or "").strip())


def classify(hit: dict) -> dict:
    locator = external_locator(hit)
    row = {
        "file": hit.get("file", ""),
        "line": hit.get("line"),
        "meta_line": hit.get("meta_line"),
        "obligation_id": hit.get("obligation_id", ""),
        "reason": hit.get("reason", ""),
        "citation": hit.get("citation", ""),
        "informal_step": hit.get("informal_step", ""),
        "locator": locator,
    }
    row["disposition"] = "keep" if locator else "purge"
    if not locator:
        row["reject_reason"] = (
            "not an explicit external citation"
            if not (hit.get("citation") or hit.get("reason"))
            else "source is not a locatable external result"
        )
    return row


def strip_sorry_line(line: str) -> str | None:
    """Drop every `sorry` token on the code side of `--`.

    `SORRY_RE` is `(prefix)sorry(suffix)`. Group 2 is the character after
    `sorry`, so the token itself is `code[match.end(1):match.start(2)]`.
    """
    code, sep, comment = line.partition("--")
    if not SORRY_RE.search(code):
        return line
    while True:
        match = SORRY_RE.search(code)
        if not match:
            break
        code = code[: match.end(1)] + code[match.start(2) :]
    if code.strip() == "":
        return None
    return code + (sep + comment if sep else "")


def purge_file(path: Path, rows: list[dict]) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    drop: set[int] = set()
    edits: dict[int, str | None] = {}
    for row in rows:
        sorry_i = int(row["line"]) - 1
        meta_i = int(row["meta_line"]) - 1 if row.get("meta_line") else None
        if meta_i is not None and 0 <= meta_i < len(lines) and "sorry-meta" in lines[meta_i]:
            drop.add(meta_i)
        if 0 <= sorry_i < len(lines):
            edits[sorry_i] = strip_sorry_line(lines[sorry_i])
    kept: list[str] = []
    for i, line in enumerate(lines):
        if i in drop:
            continue
        if i in edits:
            replacement = edits[i]
            if replacement is None:
                continue
            kept.append(replacement)
            continue
        kept.append(line)
    text = "\n".join(kept)
    if path.read_text(encoding="utf-8").endswith("\n") or text:
        text += "\n"
    path.write_text(text, encoding="utf-8")


def collect(lean_root: Path) -> list[dict]:
    skip = {".lake", "vendor"}
    files = [p for p in sorted(lean_root.rglob("*.lean")) if skip.isdisjoint(p.parts)]
    rows: list[dict] = []
    for path in files:
        hits, _decls = scan_file(path)
        rows.extend(classify(hit) for hit in hits)
    return rows


def block_path(workspace: Path) -> Path:
    return workspace / "reports" / "proof" / "sorry_purge_block.json"


def load_block(workspace: Path) -> dict | None:
    path = block_path(workspace)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"at": "", "ids": [], "corrupt": True}
    return data if isinstance(data, dict) else {"at": "", "ids": [], "corrupt": True}


def write_block(workspace: Path, rows: list[dict]) -> dict:
    payload = {
        "schema_version": "1.0",
        "at": utc_now(),
        "count": len(rows),
        "ids": sorted({str(row.get("obligation_id") or "") for row in rows}),
    }
    path = block_path(workspace)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def lake_rebuilt_after(lean_root: Path, at: str) -> bool:
    """True when a successful lake report is strictly newer than the purge."""
    if not at:
        return False
    path = lean_root / "build_report.json"
    if not path.is_file():
        return False
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    if report.get("lake_build_ok") is not True:
        return False
    return str(report.get("updated_at") or "") > at


def write_report(
    path: Path,
    workspace: Path,
    lean_root: Path,
    rows: list[dict],
    applied: bool,
    scope: str,
    blocked: dict | None = None,
) -> dict:
    kept = [row for row in rows if row["disposition"] == "keep"]
    purged = [row for row in rows if row["disposition"] == "purge"]
    report = {
        "schema_version": "1.0",
        "package": "lean-formalization",
        "workspace": str(workspace).replace("\\", "/"),
        "lean_root": str(lean_root).replace("\\", "/"),
        "scope": scope,
        "applied": applied,
        "kept": kept,
        "purged": purged,
        "kept_count": len(kept),
        "purged_count": len(purged),
        "blocked_by_prior_purge": bool(blocked),
        "prior_purge": blocked or None,
        "updated_at": utc_now(),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Keep only explicit external sorry citations.")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument(
        "--module",
        type=str,
        default="",
        help="Only sorrys whose obligation_id belongs to this module. Empty means the whole package.",
    )
    parser.add_argument("--lean-root", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Delete sorry items that are not explicit external citations.",
    )
    args = parser.parse_args()

    workspace = args.workspace.resolve()
    lean_root = (args.lean_root or (workspace / "theory" / "lean")).resolve()
    out = args.out or (workspace / "reports" / "proof" / "sorry_citation_scan.json")
    rows = collect(lean_root)
    scope = "package"
    if args.module:
        scope = args.module
        obl_path = workspace / "theory" / "proof_obligations.json"
        if not obl_path.is_file():
            print(f"ERROR: missing {obl_path}", file=sys.stderr)
            return 2
        obligations = json.loads(obl_path.read_text(encoding="utf-8"))
        known = [
            mod.get("id")
            for mod in (obligations.get("modules") or [])
            if isinstance(mod, dict)
        ]
        if args.module not in known:
            print(f"ERROR: module {args.module} is not in {obl_path}", file=sys.stderr)
            return 2
        allowed = {item.upper() for item in module_obligations(obligations, args.module)}
        rows = [row for row in rows if str(row.get("obligation_id") or "").upper() in allowed]
    purged = [row for row in rows if row["disposition"] == "purge"]
    if args.apply and purged:
        by_file: dict[str, list[dict]] = {}
        for row in purged:
            by_file.setdefault(row["file"], []).append(row)
        for file_name, file_rows in by_file.items():
            purge_file(Path(file_name), file_rows)
            print(f"purged {len(file_rows)} sorry in {file_name}")
        write_block(workspace, purged)
        prior = None
    else:
        prior = load_block(workspace)
        if (
            args.apply
            and not purged
            and prior
            and lake_rebuilt_after(lean_root, str(prior.get("at") or ""))
        ):
            block_path(workspace).unlink(missing_ok=True)
            prior = None
    report = write_report(
        out,
        workspace,
        lean_root,
        rows,
        args.apply,
        scope,
        prior if prior and not purged else None,
    )
    print(f"wrote {out}")
    print(f"kept={report['kept_count']} purged={report['purged_count']}")
    if report["purged_count"]:
        print("FAIL: sorry items without an explicit external source were not kept")
        return 1
    if report["blocked_by_prior_purge"]:
        print(
            "FAIL: a previous purge left holes. Re-prove them and rerun lake build "
            "before this scan can pass."
        )
        return 1
    print("OK: every sorry is an explicit external citation, or there are none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
