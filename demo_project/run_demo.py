#!/usr/bin/env python3
"""Run and optionally compare the safe demo's reproducible JSON output."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


REPO_ROOT = Path(__file__).resolve().parents[1]
DEMO_ROOT = REPO_ROOT / "demo_project"
EXPECTED_ROOT = DEMO_ROOT / "expected"
COMMANDS = {
    "health": ["health", "demo_project"],
    "audit": ["audit", "demo_project"],
    "duplicates": ["duplicates", "demo_project"],
    "advanced": ["advanced", "demo_project", "--profile", "MEDIUM"],
}


def run(command: list[str], staged_demo: Path) -> dict:
    env = os.environ.copy()
    python_path = env.get("PYTHONPATH")
    env["PYTHONPATH"] = (
        str(REPO_ROOT / "python")
        if not python_path
        else str(REPO_ROOT / "python") + os.pathsep + python_path
    )
    command = command.copy()
    command[1] = str(staged_demo)
    completed = subprocess.run(
        [sys.executable, "-m", "nbtk", *command],
        cwd=REPO_ROOT,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    result = json.loads(completed.stdout)
    if command[0] == "advanced":
        result["root"] = "<ROOT>"
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="compare current output with committed expected JSON",
    )
    args = parser.parse_args()
    EXPECTED_ROOT.mkdir(parents=True, exist_ok=True)
    failed = False
    with tempfile.TemporaryDirectory(prefix="northbound-demo-") as temp:
        staged_demo = Path(temp) / "demo_project"
        shutil.copytree(
            DEMO_ROOT,
            staged_demo,
            ignore=shutil.ignore_patterns("expected", "run_demo.py", "__pycache__"),
        )
        for name, command in COMMANDS.items():
            current = run(command, staged_demo)
            expected_path = EXPECTED_ROOT / f"{name}.json"
            if args.check:
                if not expected_path.exists():
                    print(f"MISSING {expected_path.relative_to(REPO_ROOT)}")
                    failed = True
                    continue
                expected = json.loads(expected_path.read_text(encoding="utf-8"))
                if current != expected:
                    print(f"MISMATCH {expected_path.relative_to(REPO_ROOT)}")
                    failed = True
                else:
                    print(f"OK {expected_path.relative_to(REPO_ROOT)}")
            else:
                expected_path.write_text(
                    json.dumps(current, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
                print(f"WROTE {expected_path.relative_to(REPO_ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
