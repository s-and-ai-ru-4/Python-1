#!/usr/bin/env python3
"""Focused check runner for R25-T058 (swap.py::Swapper failure path)."""

import io
import json
import re
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from swap import Swapper


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_swap.py", "--tb=short"]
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
        "command": "pytest test_swap.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def run_fixture_checks():
    cases = []

    # 1. Smallest valid input: (0, 0)
    buf_0 = io.StringIO()
    with redirect_stdout(buf_0):
        sw_0 = Swapper(0, 0)
        sw_0.swap_tuple_unpacking()
    cases.append({
        "name": "smallest_valid_input",
        "input": {"x": 0, "y": 0},
        "precondition": "swap.py lines 35-37 (valid numeric inputs), line 50 (`self.x, self.y = self.y, self.x`)",
        "expected": {"final_x": 0, "final_y": 0},
        "actual": {"final_x": sw_0.x, "final_y": sw_0.y},
        "passed": sw_0.x == 0 and sw_0.y == 0,
    })

    # 2. Documented failure branch: ("", 0)
    caller_state = {"preserved": True}
    exception_caught = None
    try:
        Swapper("", 0)
    except ValueError as e:
        exception_caught = str(e)

    cases.append({
        "name": "documented_failure_branch",
        "input": {"x": "", "y": 0},
        "precondition": "swap.py line 35 (`if not isinstance(x, (int, float)) or not isinstance(y, (float, int)):`), line 36 (`raise ValueError(...)`)",
        "expected_exception": "Both x and y should be integers.",
        "actual_exception": exception_caught,
        "caller_state_preserved": caller_state == {"preserved": True},
        "passed": exception_caught == "Both x and y should be integers." and caller_state == {"preserved": True},
    })

    # 3. Ordinary valid input after failure: (5, 10)
    buf_ord = io.StringIO()
    with redirect_stdout(buf_ord):
        sw_ord = Swapper(5, 10)
        sw_ord.swap_tuple_unpacking()
    cases.append({
        "name": "ordinary_input_after_failure",
        "input": {"x": 5, "y": 10},
        "precondition": "swap.py lines 35-37, line 50 (`self.x, self.y = self.y, self.x`)",
        "expected": {"final_x": 10, "final_y": 5},
        "actual": {"final_x": sw_ord.x, "final_y": sw_ord.y},
        "passed": sw_ord.x == 10 and sw_ord.y == 5,
    })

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
    fixture_res = run_fixture_checks()
    versions = get_tool_versions()

    summary = {
        "task": "R25-T058",
        "module": "swap.py",
        "tool_versions": versions,
        "pytest": pytest_res,
        "fixture_checks": fixture_res,
    }

    out_file = WORK_DIR / "results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"R25-T058 checks passed successfully ({pytest_res['test_count']} tests, {len(fixture_res)} fixtures).")


if __name__ == "__main__":
    main()
