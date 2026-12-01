#!/usr/bin/env python3
"""Scaffold a Lean project under theory/lean/.

New projects pin Lean/mathlib v4.35.0 and StatLean. An existing v4.24
project is left on its own toolchain and on `lean_packages/`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared_packages import ensure_packages_link  # noqa: E402


def module_ns(module_id: str) -> str:
    return module_id.replace("-", "").replace("_", "")


def render(text: str, mapping: dict[str, str]) -> str:
    out = text
    for k, v in mapping.items():
        out = out.replace("{{" + k + "}}", v)
    return out


def load_pin(skill_root: Path) -> dict:
    path = skill_root / "assets" / "v435-pin.json"
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize theory/lean Lake project.")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--package", type=str, default="QuantEL")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite lakefile/toolchain/root importer if they exist. Refuses v4.24 projects.",
    )
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parents[1]
    templates = skill_root / "assets" / "templates"
    pin = load_pin(skill_root)
    lean_root = args.workspace / "theory" / "lean"
    lean_root.mkdir(parents=True, exist_ok=True)

    toolchain_path = lean_root / "lean-toolchain"
    existing = toolchain_path.read_text(encoding="utf-8") if toolchain_path.is_file() else ""
    if existing and "v4.24" in existing and "v4.35" not in existing:
        if args.force:
            raise SystemExit(
                "refusing --force on a v4.24 project. Existing papers stay on "
                "lean_packages. New projects use v4.35.0."
            )
        print(f"keep existing v4.24 project at {lean_root}")
        shared = ensure_packages_link(lean_root)
        print(f"lean_root={lean_root.resolve()}")
        print(f"packages={shared}")
        return 0

    mapping = {
        "PACKAGE": args.package,
        "MODULE_ID": "M0-example",
        "MODULE_NS": "M0example",
        "OBLIGATION_ID": "LEM-L1",
        "DECL_NAME": "lemL1_skeleton",
        "MATHLIB_SCOPE": pin["mathlib_scope"],
        "MATHLIB_REV": pin["mathlib_rev"],
        "STATLEAN_NAME": pin["statlean_name"],
        "STATLEAN_GIT": pin["statlean_git"],
        "STATLEAN_REV": pin["statlean_rev"],
    }

    def write_if(path: Path, content: str) -> None:
        if path.exists() and not args.force:
            print(f"keep {path}")
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path}")

    toolchain = pin["toolchain"].strip() + "\n"
    lakefile = render((templates / "lakefile.toml").read_text(encoding="utf-8"), mapping)
    quantizer = render((templates / "Quantizer.lean").read_text(encoding="utf-8"), mapping)
    gitignore = ".lake/\n*.olean\nbuild_report.json\n"
    readme = (
        f"# {args.package} (Lean {pin['toolchain'].split(':')[-1]} + "
        f"mathlib {pin['mathlib_rev']} + StatLean)\n\n"
        "Hybrid formalization of Stage-1 obligations. Informal Markdown proofs "
        "under `theory/proofs/` remain authoritative for prose.\n\n"
        "Dependencies are the shared checkout at the repository root "
        "`lean_packages_v435/`. `theory/lean/.lake/packages` is a link to that "
        "directory. This project keeps only `theory/lean/.lake/build` "
        "(build outputs and the Lean incremental cache).\n\n"
        f"StatLean is pinned to `{pin['statlean_rev']}`, not `main`.\n"
        "Importing a StatLean declaration does not discharge a local `THM-*` "
        "and does not close the fact graph.\n\n"
        "```bash\nlake build\n```\n\n"
        "Do not run `lake update` here. It would move the shared package "
        "revisions for every v4.35 project.\n"
    )
    root_importer = f"import {args.package}.Quantizer\n"
    manifest_template = templates / "lake-manifest.v435.json"

    write_if(toolchain_path, toolchain)
    write_if(lean_root / "lakefile.toml", lakefile)
    write_if(lean_root / ".gitignore", gitignore)
    write_if(lean_root / "README.md", readme)
    write_if(lean_root / f"{args.package}.lean", root_importer)
    write_if(lean_root / args.package / "Quantizer.lean", quantizer)
    if manifest_template.is_file():
        write_if(
            lean_root / "lake-manifest.json",
            manifest_template.read_text(encoding="utf-8"),
        )
    else:
        print(
            "lake-manifest.v435.json is not in the skill templates yet. "
            "Run bootstrap_v435.py before the first lake build."
        )

    shared = ensure_packages_link(lean_root)
    print(f"lean_root={lean_root.resolve()}")
    print(f"packages={shared}")
    print("Next: lake build")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
