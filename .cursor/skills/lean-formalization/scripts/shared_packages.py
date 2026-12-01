"""Point theory/lean/.lake/packages at the shared package tree for its toolchain.

v4.24 projects use `<repo>/lean_packages`. v4.35 projects use
`<repo>/lean_packages_v435`. The project's own `lean-toolchain` selects the
tree. This module does not clone packages and does not run `lake update`.
"""

from __future__ import annotations

import ctypes
import os
import subprocess
import sys
from pathlib import Path

V424_DIR = "lean_packages"
V435_DIR = "lean_packages_v435"


def read_project_toolchain(start: Path) -> str:
    """Return the nearest project `lean-toolchain` (a directory with a lakefile)."""
    resolved = start.resolve()
    for directory in [resolved, *resolved.parents]:
        toolchain = directory / "lean-toolchain"
        has_lakefile = (directory / "lakefile.toml").is_file() or (
            directory / "lakefile.lean"
        ).is_file()
        if toolchain.is_file() and has_lakefile:
            return toolchain.read_text(encoding="utf-8")
    return ""


def shared_dirname_for_toolchain(toolchain: str) -> str:
    text = toolchain.strip()
    if not text:
        return V424_DIR
    if "v4.35" in text:
        return V435_DIR
    if "v4.24" in text:
        return V424_DIR
    raise SystemExit(
        f"unsupported lean-toolchain {text!r}. "
        "v4.24 projects use lean_packages; v4.35 projects use lean_packages_v435."
    )


def find_repo_root(start: Path) -> Path:
    """Walk parents for the repo that already holds the v4.24 mathlib checkout."""
    resolved = start.resolve()
    for directory in [resolved, *resolved.parents]:
        if (directory / V424_DIR / "mathlib").is_dir():
            return directory
    raise SystemExit(
        "shared lean_packages not found above "
        f"{start}. Expected <repo>/lean_packages with a mathlib checkout."
    )


def find_shared_packages(start: Path) -> Path:
    """Return the shared package directory selected by `start`'s lean-toolchain."""
    root = find_repo_root(start)
    dirname = shared_dirname_for_toolchain(read_project_toolchain(start))
    shared = root / dirname
    if dirname == V424_DIR and not (shared / "mathlib").is_dir():
        raise SystemExit(
            f"{shared} has no mathlib checkout. v4.24 projects stay on this tree."
        )
    if dirname == V435_DIR:
        shared.mkdir(parents=True, exist_ok=True)
    return shared


def _is_link(path: Path) -> bool:
    if hasattr(path, "is_junction"):
        try:
            if path.is_junction():
                return True
        except OSError:
            return True
    if path.is_symlink():
        return True
    if os.name != "nt" or not path.exists():
        return False
    attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
    if attrs == 0xFFFFFFFF:
        return False
    return bool(attrs & 0x400)


def _same_dir(left: Path, right: Path) -> bool:
    try:
        return os.path.normcase(str(left.resolve())) == os.path.normcase(str(right.resolve()))
    except OSError:
        return False


def _remove_link(path: Path) -> None:
    if os.name == "nt":
        os.rmdir(path)
        return
    path.unlink()


def _make_link(link: Path, target: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    target.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        proc = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.returncode != 0:
            detail = (proc.stdout or "") + (proc.stderr or "")
            raise SystemExit(f"failed to junction {link} -> {target}\n{detail}")
        return
    link.symlink_to(target, target_is_directory=True)


def ensure_packages_link(lean_root: Path) -> Path:
    """Make `lean_root/.lake/packages` a link to the toolchain's shared tree.

    Does not clone or run `lake update`. A real package directory is left in
    place and reported, so a private checkout is not deleted implicitly.
    """
    shared = find_shared_packages(lean_root)
    link = lean_root / ".lake" / "packages"
    if link.exists() or link.is_symlink() or _is_link(link):
        if _is_link(link) and _same_dir(link, shared):
            print(f"keep packages link {link} -> {shared}")
            return shared
        if _is_link(link):
            _remove_link(link)
        elif link.is_dir() and not any(link.iterdir()):
            link.rmdir()
        else:
            raise SystemExit(
                f"{link} is a real package directory. Dependencies live in "
                f"{shared}. Remove this private checkout, then retry."
            )
    _make_link(link, shared)
    if not _same_dir(link, shared):
        raise SystemExit(f"packages link {link} does not point at {shared}")
    print(f"linked {link} -> {shared}")
    return shared


def mathlib_build_cache(shared: Path) -> Path:
    return shared / "mathlib" / ".lake" / "build"


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: shared_packages.py <theory/lean>", file=sys.stderr)
        return 2
    ensure_packages_link(Path(sys.argv[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
