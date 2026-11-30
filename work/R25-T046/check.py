#!/usr/bin/env python3
"""Focused check runner for R25-T046 (string_rotation.rotate)."""

import builtins
import importlib
import io
import json
import re
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_string_rotation.py", "--tb=short"]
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
        "command": "pytest test_string_rotation.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def load_module_mocked():
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    with patch.object(builtins, "input", return_value=""), redirect_stdout(io.StringIO()):
        if "string_rotation" in sys.modules:
            return importlib.reload(sys.modules["string_rotation"])
        return importlib.import_module("string_rotation")


def run_fixture_checks():
    mod = load_module_mocked()
    cases = [
        {
            "name": "smallest_valid_input",
            "input": "",
            "precondition": "string_rotation.py line 9 (`if len(a) == 0:`) and line 10 (`return print([])`)",
            "expected_stdout": "[]\n",
            "expected_return": None,
        },
        {
            "name": "ordinary_input",
            "input": "Tie",
            "precondition": "string_rotation.py line 8 (`a = list(n)`), line 9 (`len(a) == 0` is False), line 11 (`l = []`), line 12 (`for _ in range(len(a)):`)",
            "expected_stdout": "['ieT', 'eTi', 'Tie']\n",
            "expected_return": None,
        },
    ]

    results = []
    for case in cases:
        buf = io.StringIO()
        with redirect_stdout(buf):
            actual_return = mod.rotate(case["input"])
        actual_stdout = buf.getvalue()

        passed = (
            actual_return == case["expected_return"]
            and actual_stdout == case["expected_stdout"]
        )
        results.append(
            {
                **case,
                "actual_stdout": actual_stdout,
                "actual_return": actual_return,
                "passed": passed,
            }
        )
        assert actual_return == case["expected_return"], (
            f"{case['name']}: expected return {case['expected_return']!r}, got {actual_return!r}"
        )
        assert actual_stdout == case["expected_stdout"], (
            f"{case['name']}: expected stdout {case['expected_stdout']!r}, got {actual_stdout!r}"
        )
    return results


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
    fixture_results = run_fixture_checks()
    report = {
        "task": "R25-T046",
        "module": "string_rotation.py",
        "tool_versions": get_tool_versions(),
        "pytest": pytest_result,
        "fixture_checks": fixture_results,
    }
    report_path = WORK_DIR / "results.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"R25-T046 checks passed ({pytest_result['test_count']} pytest tests, {len(fixture_results)} fixture checks).")
    print(f"Saved evidence to {report_path}")


if __name__ == "__main__":
    main()
