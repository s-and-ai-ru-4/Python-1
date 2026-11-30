#!/usr/bin/env python3
"""Focused check and mutation-resistance runner for R25-T050 (multiple_comditions.py)."""

import builtins
import io
import json
import re
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "multiple_comditions.py"


class _EndOfInputs(BaseException):
    """Sentinel raised from mocked print after input exhaustion."""


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_multiple_comditions.py", "--tb=short"]
    proc = subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    combined = proc.stdout + ("\n" + proc.stderr if proc.stderr else "")
    match = re.search(r"(\d+)\s+passed", combined)
    passed_count = int(match.group(1)) if match else 0
    if proc.returncode != 0 or passed_count <= 0:
        print(combined, file=sys.stderr)
        raise AssertionError(
            f"Pytest check failed (returncode={proc.returncode}, passed={passed_count})"
        )
    return {
        "command": "pytest test_multiple_comditions.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def run_module_mocked(inputs, target_path=MODULE_PATH):
    it = iter(inputs)
    exhausted = False
    buf = io.StringIO()
    real_print = builtins.print

    def fake_input(_prompt=""):
        nonlocal exhausted
        try:
            return next(it)
        except StopIteration:
            exhausted = True
            raise EOFError

    def fake_print(*args, **kwargs):
        if exhausted:
            raise _EndOfInputs()
        kwargs["file"] = buf
        return real_print(*args, **kwargs)

    with (
        patch.object(builtins, "input", side_effect=fake_input),
        patch.object(builtins, "print", side_effect=fake_print),
    ):
        try:
            runpy.run_path(str(target_path), run_name="__main__")
        except _EndOfInputs:
            pass

    return buf.getvalue()


def run_fixture_and_mutation_checks():
    cases = [
        {
            "name": "smallest_valid_input",
            "input": ["1"],
            "precondition": "multiple_comditions.py line 3 (`int(input(...))`), line 4 (`if user == 1:`), line 5",
            "expected_stdout": "in first if\n",
        },
        {
            "name": "ordinary_input",
            "input": ["2"],
            "precondition": "multiple_comditions.py line 6 (`elif user == 2:`), line 7",
            "expected_stdout": "in second if\n",
        },
    ]

    fixture_results = []
    for case in cases:
        actual = run_module_mocked(case["input"])
        passed = actual == case["expected_stdout"]
        fixture_results.append({**case, "actual_stdout": actual, "passed": passed})
        assert passed, f"{case['name']}: expected {case['expected_stdout']!r}, got {actual!r}"

    # Mutation check in a temporary copy (original stays clean)
    original_src = MODULE_PATH.read_text(encoding="utf-8")
    mutated_src = original_src.replace("elif user == 2:", "elif user >= 2:", 1)
    assert mutated_src != original_src, "Failed to construct one-line mutant"

    with tempfile.TemporaryDirectory() as tmpdir:
        mutant_path = Path(tmpdir) / "multiple_comditions_mutant.py"
        mutant_path.write_text(mutated_src, encoding="utf-8")

        distinguishing_input = ["3"]
        expected_stdout = "in third if\n"
        original_stdout = run_module_mocked(distinguishing_input, MODULE_PATH)
        mutant_stdout = run_module_mocked(distinguishing_input, mutant_path)

    assert original_stdout == expected_stdout, (
        f"Original failed: expected {expected_stdout!r}, got {original_stdout!r}"
    )
    assert mutant_stdout != expected_stdout, (
        f"Mutant survived! Expected != {expected_stdout!r}, got {mutant_stdout!r}"
    )

    mutation_result = {
        "protected_line": "line 6 (`elif user == 2:`)",
        "mutant_change": "`elif user == 2:` -> `elif user >= 2:` (tested in temporary copy only)",
        "distinguishing_input": distinguishing_input,
        "expected_stdout": expected_stdout,
        "original_stdout": original_stdout,
        "mutant_stdout": mutant_stdout,
        "original_passed": True,
        "mutant_killed": True,
    }
    return fixture_results, mutation_result


def get_tool_versions():
    pytest_ver = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return {
        "python": sys.version.split()[0],
        "pytest": pytest_ver,
    }


def main():
    pytest_result = run_pytest_check()
    fixture_results, mutation_result = run_fixture_and_mutation_checks()
    report = {
        "task": "R25-T050",
        "module": "multiple_comditions.py",
        "tool_versions": get_tool_versions(),
        "pytest": pytest_result,
        "fixture_checks": fixture_results,
        "mutation_check": mutation_result,
    }
    report_path = WORK_DIR / "results.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"R25-T050 checks passed ({pytest_result['test_count']} pytest tests, "
        f"{len(fixture_results)} fixture checks, 1 mutant killed)."
    )


if __name__ == "__main__":
    main()
