#!/usr/bin/env python3
"""Claim-lock check after a DAI / venue-voice rewrite of main.tex.

Compares a pre-rewrite snapshot to the current manuscript. Style may change;
labels, display math, theorem-like bodies (normalized), table numbers, and a
fixed list of lock phrases must not disappear or mutate.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


# Remarks are reader-facing prose (status, interpretation) and may be restyled
# under DAI apply. Theorem/lemma/assumption/definition bodies stay locked.
ENVS = (
    "theorem",
    "lemma",
    "proposition",
    "corollary",
    "assumption",
    "definition",
    "condition",
)

LOCK_PHRASES = (
    r"in probability",
    r"in distribution",
    r"almost surely",
    r"\ba\.s\.",
    r"with probability",
    r"for every",
    r"for all",
    r"there exists",
    r"\boracle\b",
    r"\bfeasible\b",
    r"O_P",
    r"o_P",
)

APPENDIX_CUT = re.compile(
    r"\\appendix\b|\\begin\{appendix\}|\\section\*\{Appendix",
    re.IGNORECASE,
)
COMMENT = re.compile(r"(?<!\\)%[^\n]*")
LABEL_RE = re.compile(r"\\label\{([^{}]+)\}")
DISPLAY_EQ = re.compile(
    r"\\begin\{(?:equation\*?|align\*?|gather\*?|multline\*?)\}(.*?)\\end\{(?:equation\*?|align\*?|gather\*?|multline\*?)\}",
    re.DOTALL,
)
DISPLAY_BRAK = re.compile(r"\\\[(.*?)\\\]", re.DOTALL)
TABULAR = re.compile(r"\\begin\{tabular\}.*?\\end\{tabular\}", re.DOTALL)
NUMBER = re.compile(r"(?<![A-Za-z\\])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def strip_comments(tex: str) -> str:
    return COMMENT.sub("", tex)


def main_body(tex: str) -> str:
    tex = strip_comments(tex)
    m = APPENDIX_CUT.search(tex)
    if m:
        tex = tex[: m.start()]
    return tex


def normalize_math(s: str) -> str:
    s = re.sub(r"\s+", "", s)
    return s


def extract_labels(tex: str) -> list[str]:
    return LABEL_RE.findall(tex)


def extract_display_math(tex: str) -> list[str]:
    blocks = [normalize_math(m) for m in DISPLAY_EQ.findall(tex)]
    blocks.extend(normalize_math(m) for m in DISPLAY_BRAK.findall(tex))
    return blocks


def strip_optional_title(body: str) -> str:
    """Drop amsthm optional titles so DAI title cleanups do not fail the lock."""
    s = body.lstrip()
    if not s.startswith("["):
        return body
    depth = 0
    for i, ch in enumerate(s):
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return s[i + 1 :]
    return body


def normalize_ledger_refs(body: str) -> str:
    """Treat LEM-/THM- ledger codes and Lemma/Theorem \\ref as equivalent."""
    body = re.sub(r"LEM-([A-Za-z0-9]+)", r"LEMMAREF:\1", body)
    body = re.sub(r"THM-([A-Za-z0-9]+)", r"THMREF:\1", body)
    body = re.sub(r"Lemma~\\ref\{lem:([^}]+)\}", r"LEMMAREF:\1", body)
    body = re.sub(r"Theorem~\\ref\{thm:([^}]+)\}", r"THMREF:\1", body)
    # Venue -ise spelling in locked bodies must not fail the lock.
    body = re.sub(r"maximise", "maximize", body, flags=re.IGNORECASE)
    body = re.sub(r"maximiser", "maximizer", body, flags=re.IGNORECASE)
    body = re.sub(r"minimiser", "minimizer", body, flags=re.IGNORECASE)
    body = re.sub(r"analyse", "analyze", body, flags=re.IGNORECASE)
    body = re.sub(r"organised", "organized", body, flags=re.IGNORECASE)
    body = re.sub(r"generalised", "generalized", body, flags=re.IGNORECASE)
    # TA-POWER-MON may be rewritten as a named condition under DAI apply.
    body = re.sub(
        r"power-monotonicity\s+supplement\s*\(TA-POWER-MON\)",
        "power-monotonicity-condition",
        body,
        flags=re.IGNORECASE,
    )
    body = re.sub(
        r"power-monotonicity\s+condition",
        "power-monotonicity-condition",
        body,
        flags=re.IGNORECASE,
    )
    body = re.sub(r"\bTA-POWER-MON\b", "power-monotonicity-condition", body)
    return body


def extract_envs(tex: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for name in ENVS:
        pattern = re.compile(
            rf"\\begin\{{{name}\*?\}}(.*?)\\end\{{{name}\*?\}}",
            re.DOTALL | re.IGNORECASE,
        )
        for i, body in enumerate(pattern.findall(tex), start=1):
            lab = LABEL_RE.search(body)
            key = lab.group(1) if lab else f"{name}#{i}"
            body = normalize_ledger_refs(strip_optional_title(body))
            out[key] = normalize_math(body)
    return out


def extract_table_numbers(tex: str) -> list[str]:
    nums: list[str] = []
    for block in TABULAR.findall(tex):
        nums.extend(NUMBER.findall(block))
    return nums


def phrase_counts(tex: str) -> dict[str, int]:
    lower = tex
    counts: dict[str, int] = {}
    for pat in LOCK_PHRASES:
        counts[pat] = len(re.findall(pat, lower, flags=re.IGNORECASE))
    return counts


def snapshot(path: Path) -> dict:
    tex = main_body(path.read_text(encoding="utf-8"))
    return {
        "labels": extract_labels(tex),
        "math": extract_display_math(tex),
        "envs": extract_envs(tex),
        "table_numbers": extract_table_numbers(tex),
        "phrases": phrase_counts(tex),
    }


def compare(before: dict, after: dict) -> dict:
    removed_labels = sorted(set(before["labels"]) - set(after["labels"]))
    before_math = before["math"]
    after_math = after["math"]
    removed_math: list[str] = []
    after_bag = list(after_math)
    for block in before_math:
        if block in after_bag:
            after_bag.remove(block)
        else:
            removed_math.append(block[:80])

    changed_envs: list[str] = []
    for key, body in before["envs"].items():
        if key not in after["envs"]:
            changed_envs.append(f"missing:{key}")
        elif after["envs"][key] != body:
            changed_envs.append(f"changed:{key}")

    missing_phrases: list[str] = []
    for pat, n in before["phrases"].items():
        if after["phrases"].get(pat, 0) < n:
            missing_phrases.append(
                f"{pat}: {n} -> {after['phrases'].get(pat, 0)}"
            )

    before_nums = before["table_numbers"]
    after_nums = after["table_numbers"]
    numeric_mismatches: list[str] = []
    if before_nums != after_nums:
        numeric_mismatches.append(
            f"table number sequence changed ({len(before_nums)} -> {len(after_nums)})"
        )

    fail = bool(
        removed_labels or removed_math or changed_envs or missing_phrases or numeric_mismatches
    )
    return {
        "removed_labels": removed_labels,
        "removed_math": removed_math,
        "changed_envs": changed_envs,
        "missing_lock_phrases": missing_phrases,
        "numeric_mismatches": numeric_mismatches,
        "verdict": "FAIL" if fail else "PASS",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Claim-lock check after DAI apply.")
    parser.add_argument("--before", type=Path, required=True, help="Snapshot tex (pre-rewrite)")
    parser.add_argument("--after", type=Path, required=True, help="Current manuscript/main.tex")
    parser.add_argument("--out", type=Path, help="Write claim_lock.json")
    parser.add_argument("--round-label", default="R0")
    args = parser.parse_args()

    for path in (args.before, args.after):
        if not path.exists():
            print(f"ERROR: file not found: {path}", file=sys.stderr)
            return 2

    result = compare(snapshot(args.before), snapshot(args.after))
    payload = {
        "schema_version": "1.0",
        "package": "patterned-prose",
        "round_label": args.round_label,
        "before_path": str(args.before).replace("\\", "/"),
        "after_path": str(args.after).replace("\\", "/"),
        **result,
        "notes": "",
    }

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.out}")

    print(f"verdict={payload['verdict']}")
    for key in (
        "removed_labels",
        "removed_math",
        "changed_envs",
        "missing_lock_phrases",
        "numeric_mismatches",
    ):
        items = payload[key]
        if items:
            print(f"{key}:")
            for item in items:
                print(f"  - {item}")

    return 1 if payload["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
