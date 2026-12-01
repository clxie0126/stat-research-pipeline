#!/usr/bin/env python3
"""Scan Lean sources for sorry + obligation decls; classify THM-* vs LEM-*."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path


META_RE = re.compile(
    r"--\s*sorry-meta:\s*(.+)$",
    re.IGNORECASE,
)
OBL_DOC_RE = re.compile(
    r"obligation:\s*((?:LEM|THM|PROP|COR)-[A-Za-z0-9-]+)",
    re.IGNORECASE,
)
SORRY_RE = re.compile(r"(^|[^A-Za-z_])sorry([^A-Za-z_]|$)")
KEY_RE = re.compile(r"([A-Za-z_]+)\s*=\s*([^;]+)")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def parse_meta(blob: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in KEY_RE.finditer(blob):
        out[m.group(1).strip()] = m.group(2).strip().strip('"').strip("'")
    return out


def strip_block_comments(text: str) -> str:
    return re.sub(r"/-.*?-/s", " ", text, flags=re.DOTALL)


def is_line_comment_only(line: str) -> bool:
    s = line.strip()
    return s.startswith("--")


def module_obligations(obligations: dict, module_id: str) -> list[str]:
    for mod in obligations.get("modules") or []:
        if isinstance(mod, dict) and mod.get("id") == module_id:
            obs = mod.get("obligations") or []
            return [str(x) for x in obs]
    return []


def classify(oid: str) -> str:
    if oid.upper().startswith("THM-"):
        return "headline"
    return "support"


def scan_file(path: Path) -> tuple[list[dict], set[str]]:
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    last_meta: dict[str, str] | None = None
    last_meta_line = -10
    sorry_hits: list[dict] = []
    decls: set[str] = set()

    # obligation tags from doc comments (may be in /- ... -/)
    for m in OBL_DOC_RE.finditer(raw):
        decls.add(m.group(1).upper().replace("LEM-", "LEM-").replace("THM-", "THM-"))
        decls.add(m.group(1))

    for i, line in enumerate(lines):
        mm = META_RE.search(line)
        if mm:
            last_meta = parse_meta(mm.group(1))
            last_meta_line = i
            continue
        if is_line_comment_only(line):
            continue
        # skip sorry inside block comments: crude — if line contains `/-` skip
        code = line.split("--", 1)[0]
        if not SORRY_RE.search(code):
            continue
        meta = last_meta if (i - last_meta_line) <= 3 else None
        oid = (meta or {}).get("obligation_id", "")
        sorry_hits.append(
            {
                "file": str(path).replace("\\", "/"),
                "line": i + 1,
                "obligation_id": oid,
                "reason": (meta or {}).get("reason", ""),
                "informal_step": (meta or {}).get("informal_step", ""),
                "citation": (meta or {}).get("citation", ""),
                "meta_line": (last_meta_line + 1) if meta else None,
                "registered": bool(meta and oid and (meta or {}).get("reason") and (meta or {}).get("informal_step")),
                "kind": classify(oid) if oid else "unknown",
            }
        )
        last_meta = None
    return sorry_hits, decls


def main() -> int:
    parser = argparse.ArgumentParser(description="Inventory Lean sorry vs obligations.")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--module", type=str, required=True)
    parser.add_argument("--lean-root", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--require-meta", action="store_true")
    parser.add_argument("--require-decls", action="store_true")
    args = parser.parse_args()

    workspace = args.workspace.resolve()
    lean_root = (args.lean_root or (workspace / "theory" / "lean")).resolve()
    out = args.out or (lean_root / "sorry_inventory.json")
    obl_path = workspace / "theory" / "proof_obligations.json"
    obligations = json.loads(obl_path.read_text(encoding="utf-8")) if obl_path.exists() else {}
    expected = module_obligations(obligations, args.module)

    skip_parts = {".lake", "vendor"}
    lean_files = sorted(lean_root.rglob("*.lean"))
    lean_files = [p for p in lean_files if skip_parts.isdisjoint(p.parts)]

    hits: list[dict] = []
    decls: set[str] = set()
    for p in lean_files:
        h, d = scan_file(p)
        hits.extend(h)
        decls |= d

    unreg = [h for h in hits if not h["registered"]]
    headline = [h for h in hits if h.get("kind") == "headline" and h["registered"]]
    support = [h for h in hits if h.get("kind") == "support" and h["registered"]]
    missing = [oid for oid in expected if oid not in decls and oid.upper() not in {x.upper() for x in decls}]

    inventory = {
        "schema_version": "1.0",
        "package": "lean-formalization",
        "workspace": str(workspace).replace("\\", "/"),
        "lean_root": str(lean_root).replace("\\", "/"),
        "module": args.module,
        "lake_build_ok": None,
        "headline_sorry": headline,
        "support_sorry": support,
        "headline_sorry_count": len(headline),
        "support_sorry_count": len(support),
        "unregistered_sorry": unreg,
        "missing_obligation_decls": missing,
        "closed_decls": sorted(decls),
        "updated_at": utc_now(),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    print(
        f"headline_sorry={len(headline)} support_sorry={len(support)} "
        f"unregistered={len(unreg)} missing_decls={len(missing)}"
    )

    fail = False
    if args.require_meta and unreg:
        print("FAIL: unregistered sorry")
        fail = True
    if args.require_decls and missing:
        print("FAIL: missing obligation decls:", ", ".join(missing))
        fail = True
    return 1 if fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
