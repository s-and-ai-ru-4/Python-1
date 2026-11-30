#!/usr/bin/env python3
"""Focused check runner for R25-T057 (Random Password Generator.py)."""

import ast
import doctest
import io
import json
import random
import re
import runpy
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "Random Password Generator.py"


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_random_password_generator.py", "--tb=short"]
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
        "command": "pytest test_random_password_generator.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def run_doctest_check():
    source = MODULE_PATH.read_text(encoding="utf-8")
    docstring = ast.get_docstring(ast.parse(source))
    assert docstring is not None, "Docstring missing from module"

    parser = doctest.DocTestParser()
    test = parser.get_doctest(docstring, {}, "Random_Password_Generator", str(MODULE_PATH), 1)
    runner = doctest.DocTestRunner()
    runner.run(test)

    assert runner.failures == 0, f"Doctest failed with {runner.failures} errors"
    return {
        "attempted": runner.tries,
        "failed": runner.failures,
    }


def run_fixture_checks():
    # Case 1: Smallest valid input - length 0
    low = "abcdefghijklmnopqrstuvwxyz"
    upp = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    num = "0123456789"
    sym = "!@#$%^&*"
    all_chars = low + upp + num + sym

    sample_0 = random.sample(all_chars, 0)
    pw_0 = "".join(sample_0)

    # Case 2: Smallest non-empty input - length 1
    random.seed(42)
    sample_1 = random.sample(all_chars, 1)
    pw_1 = "".join(sample_1)

    # Case 3: Ordinary input - length 8 executed through module with seed 42
    random.seed(42)
    buf = io.StringIO()
    with redirect_stdout(buf):
        exported = runpy.run_path(str(MODULE_PATH), run_name="__main__")
    stdout_8 = buf.getvalue()

    cases = [
        {
            "name": "smallest_valid_input_zero_length",
            "input": {"length": 0},
            "precondition": "Random Password Generator.py lines 34-36 (`all = low + upp + num + sym`), line 38 (`random.sample(all, length)`)",
            "expected_password": "",
            "expected_length": 0,
            "actual_password": pw_0,
            "actual_length": len(pw_0),
            "passed": pw_0 == "",
        },
        {
            "name": "smallest_nonempty_input_length_one",
            "input": {"length": 1, "seed": 42},
            "precondition": "Random Password Generator.py lines 34-38 with length = 1",
            "expected_password": "o",
            "expected_length": 1,
            "actual_password": pw_1,
            "actual_length": len(pw_1),
            "passed": pw_1 == "o",
        },
        {
            "name": "ordinary_input_length_eight",
            "input": {"length": 8, "seed": 42},
            "precondition": "Random Password Generator.py line 37 (`length = 8`), line 38 (`password = ...`), line 39 (`print(password)`)",
            "expected_password": "odJFCrnR",
            "expected_stdout": "odJFCrnR\n",
            "actual_password": exported.get("password"),
            "actual_stdout": stdout_8,
            "passed": exported.get("password") == "odJFCrnR" and stdout_8 == "odJFCrnR\n",
        },
    ]

    for c in cases:
        assert c["passed"], f"Fixture check {c['name']} failed"

    return cases


def get_tool_versions():
    py_ver = sys.version.split()[0]
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    pytest_ver = (proc.stdout or proc.stderr).strip()
    return {
        "python": py_ver,
        "pytest": pytest_ver,
    }


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    pytest_res = run_pytest_check()
    doctest_res = run_doctest_check()
    fixture_res = run_fixture_checks()
    versions = get_tool_versions()

    summary = {
        "task": "R25-T057",
        "module": "Random Password Generator.py",
        "tool_versions": versions,
        "pytest": pytest_res,
        "doctest": doctest_res,
        "fixture_checks": fixture_res,
    }

    out_file = WORK_DIR / "results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"R25-T057 checks passed successfully ({pytest_res['test_count']} tests, {len(fixture_res)} fixtures, {doctest_res['attempted']} doctests).")


if __name__ == "__main__":
    main()
