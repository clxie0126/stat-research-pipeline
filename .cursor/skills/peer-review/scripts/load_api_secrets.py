#!/usr/bin/env python3
"""Load API keys from the repo's gitignored .cursor/secrets/*.env files.

Existing process environment variables always win. Scripts call this so
novelty search works without a manual `export` when the secrets files exist.
"""

from __future__ import annotations

import os
from pathlib import Path


def _parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return values
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip().lstrip("\ufeff")
        val = val.strip().strip("'").strip('"')
        if key:
            values[key] = val
    return values


def secrets_dir() -> Path | None:
    """Return `.cursor/secrets` walking up from this file or cwd."""
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        candidate = parent / "secrets"
        if candidate.is_dir() and (parent / "skills").is_dir():
            return candidate
    cwd = Path.cwd().resolve()
    for parent in [cwd, *cwd.parents]:
        candidate = parent / ".cursor" / "secrets"
        if candidate.is_dir():
            return candidate
    return None


def load_project_secrets(*names: str) -> None:
    """Populate os.environ from matching `.env` files if the keys are unset."""
    root = secrets_dir()
    if root is None:
        return
    files = [root / f"{name}.env" for name in names] if names else sorted(root.glob("*.env"))
    for path in files:
        if not path.is_file():
            continue
        for key, val in _parse_env_file(path).items():
            if key not in os.environ or not str(os.environ.get(key, "")).strip():
                os.environ[key] = val


def get_secret(*env_names: str, files: tuple[str, ...] = ()) -> str | None:
    """Return the first non-empty env value, loading project secrets first."""
    load_project_secrets(*files)
    for name in env_names:
        val = (os.environ.get(name) or "").strip()
        if val:
            return val
    return None
