#!/usr/bin/env python3
"""Fill `<repo>/lean_packages_v435` once, from the pinned StatLean commit.

Runs `lake update` only in `<repo>/_bootstrap_v435`, then moves that
checkout to the shared tree and junctions the bootstrap project at it.
Does not read or write any paper under `workspace/` or `done/`, and does
not run `lake update` against `lean_packages/`.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared_packages import V435_DIR, _make_link, _same_dir, find_repo_root  # noqa: E402


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_pin() -> dict:
    path = skill_root() / "assets" / "v435-pin.json"
    return json.loads(path.read_text(encoding="utf-8"))


def render(text: str, mapping: dict[str, str]) -> str:
    out = text
    for key, value in mapping.items():
        out = out.replace("{{" + key + "}}", value)
    return out


def with_git_on_path(env: dict[str, str]) -> dict[str, str]:
    git = shutil.which("git") or shutil.which("git.exe")
    if git:
        return env
    extra = Path(r"C:\Program Files\Git\cmd")
    if (extra / "git.exe").is_file():
        env["PATH"] = str(extra) + os.pathsep + env.get("PATH", "")
    return env


def run(cmd: list[str], cwd: Path, env: dict[str, str]) -> None:
    print(" ".join(cmd), flush=True)
    proc = subprocess.run(cmd, cwd=str(cwd), env=env)
    if proc.returncode != 0:
        raise SystemExit(f"command failed ({proc.returncode}): {' '.join(cmd)}")


def preseed_mathlib(packages: Path, repo: Path, pin: dict, env: dict[str, str]) -> None:
    """Clone mathlib with the existing v4.24 checkout as a local object cache.

    `lake update` still resolves and checks out the pinned revision. Borrowed
    objects are copied into the new clone so `lean_packages_v435` does not
    depend on `lean_packages`.
    """
    dest = packages / "mathlib"
    if (dest / ".git").is_dir():
        print(f"keep preseeded {dest}")
        return
    reference = repo / "lean_packages" / "mathlib"
    if not (reference / ".git").exists() and not (reference / ".git").is_file():
        print("no local mathlib reference; lake update will clone it")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "git",
        "clone",
        "--progress",
        "--reference-if-able",
        str(reference),
        "--dissociate",
        "--branch",
        pin["mathlib_rev"],
        pin["mathlib_git"],
        str(dest),
    ]
    print(" ".join(cmd), flush=True)
    proc = subprocess.run(cmd, env=env)
    if proc.returncode != 0:
        if dest.exists():
            shutil.rmtree(dest, ignore_errors=True)
        print("mathlib preseed failed; lake update will clone it")


def locked_mathlib_rev(manifest: Path) -> str:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    for pkg in data.get("packages", []):
        if pkg.get("name") == "mathlib":
            return str(pkg.get("rev") or "")
    raise SystemExit(f"no mathlib package in {manifest}")


def place_tree(downloaded: Path, dest: Path) -> None:
    if (dest / "mathlib").is_dir() and (dest / "StatLean").is_dir():
        print(f"keep existing {dest}")
        return
    if not (downloaded / "mathlib").is_dir():
        raise SystemExit(f"lake update did not produce {downloaded / 'mathlib'}")
    if not (downloaded / "StatLean").is_dir():
        names = sorted(p.name for p in downloaded.iterdir())
        raise SystemExit(f"StatLean checkout missing under {downloaded}. Found: {names}")
    if dest.exists():
        if any(dest.iterdir()):
            raise SystemExit(
                f"{dest} exists without a complete mathlib+StatLean checkout. "
                "Refusing to overwrite it."
            )
        dest.rmdir()
    try:
        downloaded.rename(dest)
    except OSError as exc:
        _make_link(dest, downloaded)
        print(f"junction {dest} -> {downloaded} ({exc})")
        return
    print(f"moved {downloaded} -> {dest}")


def main() -> int:
    pin = load_pin()
    root = find_repo_root(Path(__file__).resolve())
    dest = root / V435_DIR
    work = root / "_bootstrap_v435"
    templates = skill_root() / "assets" / "templates"
    mapping = {
        "PACKAGE": "V435Bootstrap",
        "MATHLIB_SCOPE": pin["mathlib_scope"],
        "MATHLIB_REV": pin["mathlib_rev"],
        "STATLEAN_NAME": pin["statlean_name"],
        "STATLEAN_GIT": pin["statlean_git"],
        "STATLEAN_REV": pin["statlean_rev"],
    }

    work.mkdir(parents=True, exist_ok=True)
    (work / "lean-toolchain").write_text(pin["toolchain"].strip() + "\n", encoding="utf-8")
    lakefile = render((templates / "lakefile.toml").read_text(encoding="utf-8"), mapping)
    (work / "lakefile.toml").write_text(lakefile, encoding="utf-8")
    (work / "V435Bootstrap.lean").write_text(
        "import V435Bootstrap.Smoke\n", encoding="utf-8"
    )
    smoke = work / "V435Bootstrap" / "Smoke.lean"
    smoke.parent.mkdir(parents=True, exist_ok=True)
    if not smoke.exists():
        smoke.write_text(
            "import Mathlib.Data.Real.Archimedean\nimport Mathlib.Algebra.Order.Floor.Ring\n",
            encoding="utf-8",
        )

    env = with_git_on_path(os.environ.copy())
    lake = shutil.which("lake") or shutil.which("lake.exe")
    if not lake:
        raise SystemExit("lake not on PATH. Install elan and reopen the shell.")

    packages = work / ".lake" / "packages"
    already = (dest / "mathlib").is_dir() and (dest / "StatLean").is_dir()
    if not already:
        if packages.exists() and _same_dir(packages, dest):
            raise SystemExit(
                f"{packages} already points at {dest}, but that tree is incomplete. "
                "Remove the junction and retry so lake update can clone into the project."
            )
        preseed_mathlib(packages, root, pin, env)
        run([lake, "update"], work, env)
        if not packages.is_dir():
            raise SystemExit(f"missing {packages} after lake update")
        place_tree(packages, dest)

    if packages.exists() or packages.is_symlink():
        if not _same_dir(packages, dest):
            raise SystemExit(f"{packages} is not the shared tree. Remove it and retry.")
        print(f"keep packages link {packages} -> {dest}")
    else:
        _make_link(packages, dest)
        print(f"linked {packages} -> {dest}")

    cache = dest / "mathlib" / ".lake" / "build" / "lib" / "lean" / "Mathlib.olean"
    if not cache.is_file():
        run([lake, "exe", "cache", "get"], work, env)
    else:
        print(f"keep mathlib build cache {cache}")

    manifest = work / "lake-manifest.json"
    if not manifest.is_file():
        raise SystemExit(f"missing {manifest}")
    got = locked_mathlib_rev(manifest)
    expect = pin["mathlib_locked_rev"]
    if got != expect:
        raise SystemExit(
            f"mathlib resolved to {got}, StatLean pins {expect}. "
            "Refusing to publish this checkout."
        )
    template_out = templates / "lake-manifest.v435.json"
    template_out.write_text(manifest.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"wrote {template_out}")
    print(f"shared={dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
