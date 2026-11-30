#!/usr/bin/env python3
"""Focused check runner for R25-T047 (friday.py)."""

import ast
import builtins
import doctest
import importlib
import io
import json
import os
import re
import subprocess
import sys
import types
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_friday.py", "--tb=short"]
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
        "command": "pytest test_friday.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def run_friday_mocked(inputs):
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    spoken = []
    commands = []
    fake_pyttsx3 = types.ModuleType("pyttsx3")
    fake_pyttsx3.speak = lambda text: spoken.append(text)
    it = iter(inputs)

    def fake_input():
        try:
            return next(it)
        except StopIteration:
            raise EOFError

    buf = io.StringIO()
    with (
        patch.dict(sys.modules, {"pyttsx3": fake_pyttsx3}),
        patch.object(builtins, "input", side_effect=fake_input),
        patch.object(os, "system", side_effect=lambda cmd: commands.append(cmd) or 0),
        redirect_stdout(buf),
    ):
        try:
            if "friday" in sys.modules:
                importlib.reload(sys.modules["friday"])
            else:
                importlib.import_module("friday")
        except EOFError:
            pass
    return buf.getvalue(), spoken, commands


def run_fixture_and_doctest_checks():
    cases = [
        {
            "name": "smallest_valid_input",
            "input": [""],
            "precondition": "friday.py line 40 (`var = 1`), line 42 (`while var > 0:`), line 45 (`x = input()`), line 46 (`\"notepad\" in x` False)",
            "expected_stdout": "How can I help you Sir : anything more\nHow can I help you Sir : ",
            "expected_spoken": ["How can I help you Sir", "How can I help you Sir"],
            "expected_commands": [],
        },
        {
            "name": "ordinary_input",
            "input": ["open notepad"],
            "precondition": "friday.py line 42 (`while var > 0:`), lines 46-48 (`\"notepad\" in x` and `\"open\" in x` True -> lines 49-50 execute)",
            "expected_stdout": "How can I help you Sir : anything more\nHow can I help you Sir : ",
            "expected_spoken": [
                "How can I help you Sir",
                "Here it is , sir",
                "How can I help you Sir",
            ],
            "expected_commands": ["notepad"],
        },
    ]

    results = []
    for case in cases:
        actual_stdout, actual_spoken, actual_commands = run_friday_mocked(case["input"])
        passed = (
            actual_stdout == case["expected_stdout"]
            and actual_spoken == case["expected_spoken"]
            and actual_commands == case["expected_commands"]
        )
        results.append(
            {
                **case,
                "actual_stdout": actual_stdout,
                "actual_spoken": actual_spoken,
                "actual_commands": actual_commands,
                "passed": passed,
            }
        )
        assert passed, f"{case['name']} failed: {results[-1]}"

    source = (REPO_ROOT / "friday.py").read_text(encoding="utf-8")
    docstring = ast.get_docstring(ast.parse(source))
    assert docstring is not None, "friday.py missing module docstring"
    parser = doctest.DocTestParser()
    test = parser.get_doctest(docstring, {}, "friday.__doc__", "friday.py", 1)
    runner = doctest.DocTestRunner(optionflags=doctest.NORMALIZE_WHITESPACE)
    dt_result = runner.run(test)
    assert dt_result.attempted > 0 and dt_result.failed == 0, (
        f"Doctest failed: attempted={dt_result.attempted}, failed={dt_result.failed}"
    )

    return results, {"attempted": dt_result.attempted, "failed": dt_result.failed}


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
    fixture_results, doctest_result = run_fixture_and_doctest_checks()
    report = {
        "task": "R25-T047",
        "module": "friday.py",
        "tool_versions": get_tool_versions(),
        "pytest": pytest_result,
        "doctest": doctest_result,
        "fixture_checks": fixture_results,
    }
    report_path = WORK_DIR / "results.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"R25-T047 checks passed ({pytest_result['test_count']} pytest tests, "
        f"{doctest_result['attempted']} doctest examples, {len(fixture_results)} fixture checks)."
    )


if __name__ == "__main__":
    main()
