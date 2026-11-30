#!/usr/bin/env python3
"""Focused checks for the divisor-candidate readability refactor in gcd.py."""
import subprocess
import sys


def run_case(a: int, b: int, expected: int) -> None:
    result = subprocess.run(
        [sys.executable, "gcd.py"],
        input=f"{a}\n{b}\n",
        text=True,
        capture_output=True,
        check=True,
    )
    actual = result.stdout.strip().split(" = ")[-1]
    assert actual == str(expected), f"gcd({a}, {b}): expected {expected}, got {actual}"


run_case(54, 24, 6)
run_case(17, 13, 1)
run_case(9, 9, 9)
print("3 focused gcd.py checks passed")
