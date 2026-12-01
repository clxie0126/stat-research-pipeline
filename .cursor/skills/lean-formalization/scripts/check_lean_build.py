#!/usr/bin/env python3
"""Run `lake build` in theory/lean and write a JSON report. Never fake success."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared_packages import ensure_packages_link, mathlib_build_cache  # noqa: E402


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def which_lake() -> str | None:
    return shutil.which("lake") or shutil.which("lake.exe")


def install_notes() -> str:
    if sys.platform.startswith("win"):
        return (
            "Lean/lake not found. Install elan, then reopen the shell:\n"
            "  Invoke-WebRequest -Uri https://elan.lean-lang.org/elan-init.ps1 -OutFile elan-init.ps1\n"
            "  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass\n"
            "  .\\elan-init.ps1 -y\n"
        )
    return (
        "Lean/lake not found. Install elan:\n"
        "  curl https://elan.lean-lang.org/elan-init.sh -sSf | sh\n"
        "Then restart the shell.\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Check lake build for theory/lean.")
    parser.add_argument("--lean-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--timeout-sec", type=int, default=3600)
    parser.add_argument(
        "--update",
        action="store_true",
        help=(
            "Ensure theory/lean/.lake/packages links to the shared tree for "
            "this lean-toolchain (v4.24 → lean_packages, v4.35 → "
            "lean_packages_v435) before build. Does not run lake update. "
            "Runs `lake exe cache get` only when that tree's mathlib build "
            "cache is missing."
        ),
    )
    args = parser.parse_args()

    lean_root = args.lean_root.resolve()
    out = args.out or (lean_root / "build_report.json")

    report: dict = {
        "schema_version": "1.0",
        "package": "lean-formalization",
        "lean_root": str(lean_root),
        "lake_build_ok": False,
        "missing_toolchain": False,
        "returncode": None,
        "stdout_tail": "",
        "stderr_tail": "",
        "errors": [],
        "updated_at": utc_now(),
    }

    def dump() -> None:
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {out}")

    if not (lean_root / "lakefile.toml").exists() and not (lean_root / "lakefile.lean").exists():
        report["errors"] = [f"no lakefile under {lean_root}"]
        dump()
        print("FAIL: missing lakefile")
        return 2

    lake = which_lake()
    if not lake:
        report["missing_toolchain"] = True
        report["errors"] = ["lake not on PATH"]
        dump()
        print(install_notes())
        return 2

    env = os.environ.copy()
    env.setdefault("LEAN_ABORT_ON_PANIC", "1")

    def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            cmd,
            cwd=str(lean_root),
            env=env,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=args.timeout_sec,
        )

    try:
        shared = ensure_packages_link(lean_root)
        if args.update and not mathlib_build_cache(shared).is_dir():
            cmd = [lake, "exe", "cache", "get"]
            print(" ".join(cmd))
            print(f"cache writes into {shared}, not this project")
            proc = run(cmd)
            if proc.returncode != 0:
                report["returncode"] = proc.returncode
                report["stdout_tail"] = (proc.stdout or "")[-8000:]
                report["stderr_tail"] = (proc.stderr or "")[-8000:]
                report["errors"] = [f"{' '.join(cmd)} failed"]
                dump()
                print(report["stderr_tail"] or report["stdout_tail"])
                return 1

        print(f"{lake} build")
        proc = run([lake, "build"])
    except subprocess.TimeoutExpired:
        report["errors"] = [f"lake timed out after {args.timeout_sec}s"]
        dump()
        print("FAIL: timeout")
        return 1
    except FileNotFoundError:
        report["missing_toolchain"] = True
        report["errors"] = ["lake executable disappeared"]
        dump()
        print(install_notes())
        return 2

    stdout = proc.stdout or ""
    stderr = proc.stderr or ""
    combined = stdout + "\n" + stderr
    errors = [
        line.strip()
        for line in combined.splitlines()
        if "error:" in line.lower() or line.strip().startswith("error")
    ]
    report["returncode"] = proc.returncode
    report["stdout_tail"] = stdout[-8000:]
    report["stderr_tail"] = stderr[-8000:]
    report["errors"] = errors[:50]
    report["lake_build_ok"] = proc.returncode == 0
    dump()

    if proc.returncode != 0:
        print("FAIL: lake build")
        print(stderr[-2000:] or stdout[-2000:])
        return 1
    print("OK: lake build")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
