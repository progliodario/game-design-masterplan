"""Run only reference test modules affected by the current Git change set.

The full cross-platform matrix remains a milestone/release gate. This runner is
the fast push-time tier; unknown Python changes fail safe to the full suite.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
REFERENCE_ROOT = ROOT / "prototype" / "reference_sim"
MODULE_PATTERNS = {
    "kernel": "test_kernel.py",
    "save-store": "test_save_store.py",
    "scenario": "test_scenarios.py",
}
ALL_TARGETS = ("kernel", "save-store", "scenario", "scripts")
ZERO_SHA = "0" * 40


def select_test_targets(paths: Iterable[str]) -> tuple[str, ...]:
    """Map changed repository paths to the smallest relevant unittest groups."""
    targets: set[str] = set()
    for raw_path in paths:
        path = raw_path.replace("\\", "/").lstrip("./")
        if not path:
            continue
        if path.startswith("prototype/reference_sim/tests/"):
            filename = Path(path).name
            matched = next(
                (name for name, pattern in MODULE_PATTERNS.items() if filename == pattern),
                None,
            )
            if matched is None:
                targets.update(("kernel", "save-store", "scenario"))
            else:
                targets.add(matched)
            continue
        if path == "prototype/reference_sim/src/lifesim/save_store.py":
            targets.add("save-store")
            continue
        if path.startswith("prototype/reference_sim/src/lifesim/"):
            targets.add("kernel")
            continue
        if path == "prototype/reference_sim/run_demo.py":
            targets.add("scenario")
            continue
        if path.startswith("scripts/") and path.endswith(".py"):
            targets.add("scripts")
            continue
        if path.endswith(".py") and not path.startswith(
            ("docs/", "benchmarks/", "prototype/reference_sim/content/")
        ):
            targets.update(ALL_TARGETS)

    return tuple(name for name in ALL_TARGETS if name in targets)


def changed_paths(base_sha: str, head_sha: str) -> list[str]:
    if not re.fullmatch(r"[0-9a-f]{40}", base_sha or ""):
        raise ValueError("base SHA must be a full 40-character commit ID")
    if not re.fullmatch(r"[0-9a-f]{40}", head_sha or ""):
        raise ValueError("head SHA must be a full 40-character commit ID")
    if base_sha == ZERO_SHA:
        raise ValueError("zero base SHA has no comparable parent")
    result = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=ACDMRT", base_sha, head_sha, "--"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return [line for line in result.stdout.splitlines() if line.strip()]


def run_target(target: str) -> int:
    if target == "scripts":
        command = [
            sys.executable, "-m", "unittest", "discover",
            "-s", "scripts/tests", "-p", "test_*.py", "-v",
        ]
        cwd = ROOT
        env = os.environ.copy()
    else:
        command = [
            sys.executable, "-m", "unittest", "discover",
            "-s", "tests", "-p", MODULE_PATTERNS[target], "-v",
        ]
        cwd = REFERENCE_ROOT
        env = os.environ.copy()
        source_path = str(REFERENCE_ROOT / "src")
        env["PYTHONPATH"] = source_path + (
            os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
        )
    print(f"\n=== Targeted verification: {target} ===", flush=True)
    return subprocess.run(command, cwd=cwd, env=env, check=False).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="full base commit SHA from the push event")
    parser.add_argument("--head", required=True, help="full head commit SHA from the push event")
    args = parser.parse_args()

    try:
        if args.base == ZERO_SHA:
            targets = ALL_TARGETS
            print("Initial push has no parent; selecting all test modules.")
        else:
            targets = select_test_targets(changed_paths(args.base, args.head))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"Could not determine a safe targeted test set: {exc}; selecting all modules.")
        targets = ALL_TARGETS

    if not targets:
        print("Documentation/configuration-only change: no reference unittest module selected.")
        return 0

    print("Selected test groups: " + ", ".join(targets), flush=True)
    for target in targets:
        if run_target(target) != 0:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
