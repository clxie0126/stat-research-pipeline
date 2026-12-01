#!/usr/bin/env python3
"""Forward OpenAlex discovery to the peer-review academic_search client.

Does not modify peer-review files. Exists so blueprint-phase searches have a
stable entry point under literature-evidence.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    skill_root = Path(__file__).resolve().parents[1]
    repo_skills = skill_root.parent
    target = repo_skills / "peer-review" / "scripts" / "academic_search.py"

    if not target.is_file():
        print(
            f"ERROR: OpenAlex client not found at {target}. "
            "Expected peer-review/scripts/academic_search.py to remain available.",
            file=sys.stderr,
        )
        return 2

    cmd = [sys.executable, str(target), *sys.argv[1:]]
    try:
        completed = subprocess.run(cmd, check=False)
    except OSError as e:
        print(f"ERROR: failed to launch academic_search.py: {e}", file=sys.stderr)
        return 1
    return int(completed.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
