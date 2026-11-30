#!/usr/bin/env python3
"""Focused check runner and complexity experiment for R25-T049 (totaldigits.py)."""

import builtins
import importlib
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


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_totaldigits.py", "--tb=short"]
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
        "command": "pytest test_totaldigits.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def run_totaldigits_mocked(raw_input):
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    buf = io.StringIO()
    with patch.object(builtins, "input", return_value=raw_input), redirect_stdout(buf):
        if "totaldigits" in sys.modules:
            mod = importlib.reload(sys.modules["totaldigits"])
        else:
            mod = importlib.import_module("totaldigits")
    return mod.N, mod.count, buf.getvalue()


def run_fixture_checks():
    cases = [
        {
            "name": "smallest_valid_input",
            "input": "0",
            "precondition": "totaldigits.py line 3 (`N = int(input(...))`), line 4 (`count = len(str(N))`), line 6 (`print(count)`)",
            "expected_n": 0,
            "expected_count": 1,
            "expected_stdout": "1\n",
        },
        {
            "name": "ordinary_input",
            "input": "0012345",
            "precondition": "totaldigits.py line 3 (`int(...)` strips leading zeros), line 4 (`count = len(str(N))`), line 6 (`print(count)`)",
            "expected_n": 12345,
            "expected_count": 5,
            "expected_stdout": "5\n",
        },
    ]

    results = []
    for case in cases:
        actual_n, actual_count, actual_stdout = run_totaldigits_mocked(case["input"])
        passed = (
            actual_n == case["expected_n"]
            and actual_count == case["expected_count"]
            and actual_stdout == case["expected_stdout"]
        )
        results.append(
            {
                **case,
                "actual_n": actual_n,
                "actual_count": actual_count,
                "actual_stdout": actual_stdout,
                "passed": passed,
            }
        )
        assert passed, f"{case['name']} failed: {results[-1]}"
    return results


def run_complexity_experiment():
    """Measure len(str(N)) across 3 increasing digit counts d with 5 reps each."""
    rng = random.Random(42)
    sizes = [500, 1000, 2000]
    repetitions = 5
    measurements = []

    for d in sizes:
        timings_ns = []
        for _ in range(repetitions):
            # Build a fresh d-digit integer outside the timed interval
            first_digit = str(rng.randint(1, 9))
            rest_digits = "".join(str(rng.randint(0, 9)) for _ in range(d - 1))
            n_val = int(first_digit + rest_digits)

            t0 = time.perf_counter_ns()
            count = len(str(n_val))
            t1 = time.perf_counter_ns()

            # Correctness check outside the timed interval; no wall-clock pass/fail threshold
            assert count == d, f"Expected {d} digits, got {count}"
            timings_ns.append(t1 - t0)

        measurements.append(
            {
                "digit_count_d": d,
                "repetitions": repetitions,
                "timings_ns": timings_ns,
                "median_ns": statistics.median(timings_ns),
                "min_ns": min(timings_ns),
                "max_ns": max(timings_ns),
                "range_ns": max(timings_ns) - min(timings_ns),
                "all_correct": True,
            }
        )

    return {
        "input_size_variable": "d (number of decimal digits of N)",
        "seed": 42,
        "isolated_operation": "len(str(N)) excluding input(), int(), print(), and startup",
        "measurements": measurements,
    }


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
    experiment = run_complexity_experiment()
    report = {
        "task": "R25-T049",
        "module": "totaldigits.py",
        "tool_versions": get_tool_versions(),
        "pytest": pytest_result,
        "fixture_checks": fixture_results,
        "complexity_experiment": experiment,
    }
    report_path = WORK_DIR / "results.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"R25-T049 checks passed ({pytest_result['test_count']} pytest tests, "
        f"{len(fixture_results)} fixture checks, {len(experiment['measurements'])} size levels)."
    )


if __name__ == "__main__":
    main()
