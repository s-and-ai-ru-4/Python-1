#!/usr/bin/env python3
"""Focused verification runner for R25-T031 (recursive-fibonacci.py)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "recursive-fibonacci.py"
TEST_PATH = REPO_ROOT / "tests" / "test_recursive_fibonacci.py"


def load_module():
    spec = importlib.util.spec_from_file_location("recursive_fibonacci", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    module = load_module()
    fixture = [(0, 0), (1, 1), (2, 1), (5, 5), (10, 55)]
    cases = []
    all_passed = True

    for n, expected in fixture:
        actual = module.fib(n)
        passed = actual == expected
        all_passed = all_passed and passed
        cases.append(
            {
                "input": n,
                "expected": expected,
                "actual": actual,
                "passed": passed,
            }
        )

    # Purity / repeatability check (observable mutation separate from return value)
    first_call = module.fib(10)
    second_call = module.fib(10)
    purity_passed = first_call == 55 and second_call == 55
    all_passed = all_passed and purity_passed

    native_cmd = [sys.executable, "-m", "unittest", str(TEST_PATH), "-v"]
    proc = subprocess.run(
        native_cmd,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    native_passed = proc.returncode == 0
    all_passed = all_passed and native_passed

    git_version = subprocess.check_output(["git", "--version"], text=True).strip()
    results = {
        "task": "R25-T031",
        "module": "recursive-fibonacci.py",
        "symbol": "fib",
        "tool_versions": {
            "python": platform.python_version(),
            "git": git_version,
        },
        "fixture_results": cases,
        "purity_check": {
            "input": 10,
            "first_call": first_call,
            "second_call": second_call,
            "passed": purity_passed,
        },
        "native_check": {
            "command": " ".join(native_cmd),
            "returncode": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "passed": native_passed,
        },
        "overall_passed": all_passed,
    }
    (WORK_DIR / "results.json").write_text(json.dumps(results, indent=2) + "\n")

    print(f"Fixture cases: {sum(c['passed'] for c in cases)}/{len(cases)} passed")
    print(f"Native unittest exit code: {proc.returncode}")
    if not all_passed:
        print(proc.stderr, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
