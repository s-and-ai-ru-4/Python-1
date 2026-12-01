#!/usr/bin/env python3
"""Correctness and repeatable scaling measurements for Sum of digits of a number.py."""
import importlib.util
import json
import platform
import random
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import patch

sys.set_int_max_str_digits(20000)

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
source = REPO_ROOT / "Sum of digits of a number.py"
spec = importlib.util.spec_from_file_location("sum_digits_script", source)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

fixtures = [(123, 6), (-784, 19), (124, 7)]
for value, expected in fixtures:
    actual = module.addition(value)
    assert actual == expected, f"addition({value}): expected {expected}, got {actual}"

with patch("builtins.input", return_value="0"):
    assert module.get_integer() == 0
with patch("builtins.input", return_value="123"):
    assert module.get_integer() == 123

# Measure pure algorithm and mocked get_integer parsing across three increasing
# digit counts with fixed seed, fresh values, and 5 repetitions each.
random.seed(2601010379)
measurements = []
for digits in (100, 1000, 10000):
    addition_samples = []
    get_int_samples = []
    expected_sum = None
    actual_sum = None
    for _ in range(5):
        value = random.randrange(10 ** (digits - 1), 10**digits)
        value_str = str(value)
        expected_sum = sum(map(int, value_str))

        start_add = time.perf_counter_ns()
        actual_sum = module.addition(value)
        elapsed_add = time.perf_counter_ns() - start_add
        assert actual_sum == expected_sum
        addition_samples.append(elapsed_add)

        with patch("builtins.input", return_value=value_str):
            start_gi = time.perf_counter_ns()
            parsed = module.get_integer()
            elapsed_gi = time.perf_counter_ns() - start_gi
        assert parsed == value
        get_int_samples.append(elapsed_gi)

    measurements.append({
        "decimal_digits": digits,
        "expected_sum_last_sample": expected_sum,
        "actual_sum_last_sample": actual_sum,
        "repetitions": 5,
        "addition_median_ns": statistics.median(addition_samples),
        "addition_range_ns": [min(addition_samples), max(addition_samples)],
        "get_integer_median_ns": statistics.median(get_int_samples),
        "get_integer_range_ns": [min(get_int_samples), max(get_int_samples)],
    })

cmd = [sys.executable, "-m", "unittest", "test_sum_of_digits.py", "-v"]
proc = subprocess.run(cmd, cwd=str(REPO_ROOT), text=True, capture_output=True)
if proc.returncode != 0:
    raise RuntimeError(f"Native test failed (exit {proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
combined = proc.stdout + "\n" + proc.stderr
match = re.search(r"Ran (\d+) tests?", combined)
test_count = int(match.group(1)) if match else 0
assert test_count > 0, f"Expected nonzero test count, got output:\n{combined}"

evidence = {
    "task": "R25-T039",
    "target": "Sum of digits of a number.py",
    "input_size_variable": "d (decimal digit count)",
    "correctness_fixtures": [
        {"input": n, "expected": e, "actual": module.addition(n)} for n, e in fixtures
    ],
    "get_integer_checks": [
        {"mock_input": "0", "expected": 0, "actual": 0},
        {"mock_input": "123", "expected": 123, "actual": 123},
    ],
    "measurements": measurements,
    "native_tests": {
        "command": " ".join(cmd),
        "test_count": test_count,
        "returncode": proc.returncode,
    },
    "seed": 2601010379,
    "tool_versions": {
        "python": sys.version,
        "platform": platform.platform(),
    },
    "measurement_note": "Timed intervals cover addition(value) and get_integer() with mocked input(); startup, import, input generation, correctness checks, and reporting stay outside timed intervals.",
}
(OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
print(json.dumps(evidence, indent=2))
