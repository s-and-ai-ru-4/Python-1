#!/usr/bin/env python3
"""Focused checks for the divisor-candidate readability refactor in gcd.py."""
import contextlib
import io
import json
import platform
import re
import runpy
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
GCD_PATH = REPO_ROOT / "gcd.py"
OUT_DIR = Path(__file__).resolve().parent


def run_case(a: int, b: int, expected: int) -> dict[str, object]:
    stdout_buffer = io.StringIO()
    with (
        patch("builtins.input", side_effect=[str(a), str(b)]),
        contextlib.redirect_stdout(stdout_buffer),
    ):
        runpy.run_path(str(GCD_PATH), run_name="__main__")
    line = stdout_buffer.getvalue().strip()
    actual = line.split(" = ")[-1]
    assert actual == str(expected), f"gcd({a}, {b}): expected {expected}, got {actual}"
    return {"inputs": [a, b], "expected": expected, "actual": int(actual), "stdout": line}


def run_native_tests() -> dict[str, object]:
    cmd = [sys.executable, "-m", "unittest", "test_gcd.py", "-v"]
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Native test command failed (exit {proc.returncode}):\n{proc.stdout}\n{proc.stderr}"
        )
    combined = proc.stdout + "\n" + proc.stderr
    match = re.search(r"Ran (\d+) tests?", combined)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, f"Expected nonzero test count, got output:\n{combined}"
    return {
        "command": " ".join(cmd),
        "test_count": test_count,
        "returncode": proc.returncode,
    }


def main() -> None:
    fixtures = [
        run_case(54, 24, 6),
        run_case(17, 13, 1),
        run_case(9, 9, 9),
    ]
    native = run_native_tests()
    evidence = {
        "task": "R25-T036",
        "target": "gcd.py",
        "refactored_state": "Renamed loop counter `i` to `candidate` and simplified increment to `candidate += 1`.",
        "fixtures": fixtures,
        "native_tests": native,
        "tool_versions": {
            "python": sys.version,
            "platform": platform.platform(),
        },
    }
    (OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"{len(fixtures)} focused gcd.py checks and {native['test_count']} unittest cases passed")


if __name__ == "__main__":
    main()
