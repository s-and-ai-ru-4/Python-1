#!/usr/bin/env python3
"""Focused check runner and complexity experiment for R25-T059 (Type_of_angles_of_triangle.py)."""

import builtins
import io
import json
import random
import re
import statistics
import subprocess
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import Type_of_angles_of_triangle as tat


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_type_of_angles_of_triangle.py", "--tb=short"]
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
        "command": "pytest test_type_of_angles_of_triangle.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def _run_with_inputs(inputs):
    it = iter(inputs)
    buf = io.StringIO()
    with patch.object(builtins, "input", side_effect=lambda _p="": next(it)), redirect_stdout(buf):
        ret = tat.angle_type()
    return ret, buf.getvalue()


def run_fixture_checks():
    cases = []

    # 1. Smallest valid input: [60, 60, 60]
    ret_acute, out_acute = _run_with_inputs(["60", "60", "60"])
    cases.append({
        "name": "smallest_valid_input_acute",
        "input": ["60", "60", "60"],
        "precondition": "Type_of_angles_of_triangle.py line 6 (`angles = []`), lines 8-12 (`myDict`), line 54 (sum == 180), line 64 (`angle1 < 90 and angle2 < 90 and angle3 < 90`)",
        "expected_return": None,
        "expected_triangle_type": "Acute Angle Triangle",
        "actual_return": ret_acute,
        "passed": ret_acute is None and "Acute Angle Triangle" in out_acute,
    })

    # 2. Ordinary valid input: [90, 45, 45]
    ret_right, out_right = _run_with_inputs(["90", "45", "45"])
    cases.append({
        "name": "ordinary_input_right",
        "input": ["90", "45", "45"],
        "precondition": "Type_of_angles_of_triangle.py line 54 (sum == 180), line 61 (`angle1 == 90 or angle2 == 90 or angle3 == 90`)",
        "expected_return": None,
        "expected_triangle_type": "Right Angle Triangle",
        "actual_return": ret_right,
        "passed": ret_right is None and "Right Angle Triangle" in out_right,
    })

    for c in cases:
        assert c["passed"], f"Fixture check {c['name']} failed"

    return cases


def _classify_core(a1, a2, a3, my_dict):
    """Isolated algorithmic core from Type_of_angles_of_triangle.py lines 54-68."""
    sum_of_angles = a1 + a2 + a3
    if sum_of_angles != 180:
        return -1
    if a1 == 90 or a2 == 90 or a3 == 90:
        return my_dict["Has a right angle (90°)"]
    elif a1 < 90 and a2 < 90 and a3 < 90:
        return my_dict["All angles are less than 90°."]
    elif a1 > 90 or a2 > 90 or a3 > 90:
        return my_dict["Has an angle more than 90°"]
    return None


def run_complexity_experiment():
    random.seed(42)
    my_dict = {
        "All angles are less than 90°.": "Acute Angle Triangle",
        "Has a right angle (90°)": "Right Angle Triangle",
        "Has an angle more than 90°": "Obtuse Angle triangle",
    }

    base_cases = [
        (60, 60, 60, "Acute Angle Triangle"),
        (90, 45, 45, "Right Angle Triangle"),
        (120, 30, 30, "Obtuse Angle triangle"),
        (50, 50, 50, -1),
    ]

    sizes = [200, 1000, 5000]
    repetitions = 5
    measurements = []

    for n in sizes:
        batch = [base_cases[i % len(base_cases)] for i in range(n)]

        # Correctness check outside timed loop
        all_correct = True
        for a1, a2, a3, expected in batch:
            if _classify_core(a1, a2, a3, my_dict) != expected:
                all_correct = False
                break
        assert all_correct, f"Correctness check failed for batch size {n}"

        timings_ns = []
        for _ in range(repetitions):
            start = time.perf_counter_ns()
            for a1, a2, a3, _ in batch:
                _classify_core(a1, a2, a3, my_dict)
            duration = time.perf_counter_ns() - start
            timings_ns.append(duration)

        median_ns = int(statistics.median(timings_ns))
        min_ns = min(timings_ns)
        max_ns = max(timings_ns)

        measurements.append({
            "batch_size_N": n,
            "repetitions": repetitions,
            "timings_ns": timings_ns,
            "median_ns": median_ns,
            "min_ns": min_ns,
            "max_ns": max_ns,
            "range_ns": max_ns - min_ns,
            "all_correct": all_correct,
        })

    return {
        "input_size_variable": "N (batch size of triangle evaluations)",
        "single_call_complexity": "O(1) time and O(1) auxiliary space",
        "seed": 42,
        "isolated_operation": "Algorithmic classification logic lines 54-68 excluding console I/O",
        "measurements": measurements,
    }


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
    complexity_res = run_complexity_experiment()
    versions = get_tool_versions()

    summary = {
        "task": "R25-T059",
        "module": "Type_of_angles_of_triangle.py",
        "tool_versions": versions,
        "pytest": pytest_res,
        "fixture_checks": fixture_res,
        "complexity_experiment": complexity_res,
    }

    out_file = WORK_DIR / "results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"R25-T059 checks passed successfully ({pytest_res['test_count']} tests, {len(fixture_res)} fixtures, {len(complexity_res['measurements'])} complexity sizes).")


if __name__ == "__main__":
    main()
