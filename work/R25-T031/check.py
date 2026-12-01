"""Focused check runner for R25-T031 (recursive-fibonacci.py: fib)."""

from __future__ import annotations

import importlib.util
import io
import json
import platform
import re
import subprocess
import sys
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "recursive-fibonacci.py"
TEST_FILE = "test_recursive_fibonacci.py"
RESULTS_PATH = WORK_DIR / "results.json"

FIXTURE = [
    {"input": 0, "expected": 0, "category": "smallest_supported"},
    {"input": 1, "expected": 1, "category": "repeated_value_boundary"},
    {"input": 2, "expected": 1, "category": "repeated_value_boundary"},
    {"input": 5, "expected": 5, "category": "ordinary"},
    {"input": 10, "expected": 55, "category": "ordinary"},
]


def load_fib_module():
    spec = importlib.util.spec_from_file_location("recursive_fibonacci", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load module from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_focused_tests() -> tuple[list[str], int, int, str]:
    """Run focused unit tests and return (command, returncode, test_count, output)."""
    if importlib.util.find_spec("pytest") is not None:
        cmd = [sys.executable, "-m", "pytest", "--tb=short", TEST_FILE]
        proc = subprocess.run(
            cmd,
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        combined = proc.stdout + proc.stderr
        match = re.search(r"(\d+)\s+passed", combined)
        test_count = int(match.group(1)) if match else 0
        return cmd, proc.returncode, test_count, combined

    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        str(REPO_ROOT),
        "-p",
        TEST_FILE,
        "-v",
    ]
    proc = subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    combined = proc.stdout + proc.stderr
    match = re.search(r"Ran\s+(\d+)\s+tests?", combined)
    test_count = int(match.group(1)) if match else 0
    return cmd, proc.returncode, test_count, combined


def get_tool_versions() -> dict[str, str]:
    versions = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
    }
    if importlib.util.find_spec("pytest") is not None:
        import pytest

        versions["pytest"] = pytest.__version__
    return versions


def main() -> int:
    cmd, returncode, test_count, test_output = run_focused_tests()

    module = load_fib_module()
    before_globals = sorted(module.__dict__.keys())
    fixture_results = []

    with (
        mock.patch("builtins.print") as mock_print,
        mock.patch("builtins.input") as mock_input,
        mock.patch("sys.stdout", new_callable=io.StringIO) as fake_stdout,
    ):
        for case in FIXTURE:
            actual = module.fib(case["input"])
            matched = actual == case["expected"]
            fixture_results.append(
                {
                    "input": case["input"],
                    "expected": case["expected"],
                    "actual": actual,
                    "match": matched,
                    "category": case["category"],
                }
            )
            if not matched:
                raise AssertionError(
                    f"fib({case['input']}): expected={case['expected']}, actual={actual}"
                )

    after_globals = sorted(module.__dict__.keys())
    mutated = before_globals != after_globals
    io_mock_check = {
        "print_called": mock_print.called,
        "input_called": mock_input.called,
        "stdout": fake_stdout.getvalue(),
    }

    passed = (
        returncode == 0
        and test_count > 0
        and all(item["match"] for item in fixture_results)
        and not mutated
        and not io_mock_check["print_called"]
        and not io_mock_check["input_called"]
        and io_mock_check["stdout"] == ""
    )

    report = {
        "task": "R25-T031",
        "target_module": "recursive-fibonacci.py",
        "target_symbol": "fib",
        "command": " ".join(cmd),
        "returncode": returncode,
        "test_count": test_count,
        "tool_versions": get_tool_versions(),
        "fixture_results": fixture_results,
        "mutation_check": {
            "before_globals": before_globals,
            "after_globals": after_globals,
            "mutated": mutated,
        },
        "io_mock_check": io_mock_check,
        "status": "passed" if passed else "failed",
    }
    RESULTS_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(test_output.rstrip())
    print(f"Saved check results to {RESULTS_PATH}")
    print(f"Command: {' '.join(cmd)}")
    print(f"Test count: {test_count}")

    if not passed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
