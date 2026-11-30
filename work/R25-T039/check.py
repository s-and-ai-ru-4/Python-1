#!/usr/bin/env python3
"""Correctness and repeatable scaling measurements for addition(num)."""
import importlib.util
import json
import platform
import random
import statistics
import sys
import time
from pathlib import Path

sys.set_int_max_str_digits(20000)

source = Path(__file__).resolve().parents[2] / "Sum of digits of a number.py"
spec = importlib.util.spec_from_file_location("sum_digits_script", source)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

fixtures = [(123, 6), (-784, 19), (124, 7)]
for value, expected in fixtures:
    actual = module.addition(value)
    assert actual == expected, f"addition({value}): expected {expected}, got {actual}"

# Measure the pure function only; data generation, import, checks, and reporting
# stay outside the timed interval. Digit counts increase by powers of ten.
random.seed(2601010379)
measurements = []
for digits in (100, 1000, 10000):
    value = random.randrange(10 ** (digits - 1), 10**digits)
    expected = sum(map(int, str(value)))
    assert module.addition(value) == expected
    samples = []
    for _ in range(5):
        start = time.perf_counter_ns()
        actual = module.addition(value)
        elapsed = time.perf_counter_ns() - start
        assert actual == expected
        samples.append(elapsed)
    measurements.append({
        "decimal_digits": digits,
        "expected_sum": expected,
        "actual_sum": actual,
        "repetitions": len(samples),
        "median_ns": statistics.median(samples),
        "range_ns": [min(samples), max(samples)],
    })

evidence = {
    "function": "addition(num)",
    "correctness_fixtures": [{"input": n, "expected": e, "actual": module.addition(n)} for n, e in fixtures],
    "measurements": measurements,
    "seed": 2601010379,
    "python": sys.version,
    "platform": platform.platform(),
    "measurement_note": "Function call only; process startup, import, input generation, correctness checks, and output excluded.",
}
out = Path(__file__).resolve().parent
(out / "results.json").write_text(json.dumps(evidence, indent=2) + "\n")
print(json.dumps(evidence, indent=2))
