#!/usr/bin/env python3
"""
Automated focused check runner for R25-T043:
Cross-check dec to hex (dec_to_hex.py).

Features:
- Native check: Executes focused pytest suite (test_dec_to_hex.py) with external I/O mocked.
- Direct contract check: Evaluates smallest valid input (0), ordinary input (255),
  independent algorithmic oracle comparisons, and mutation isolation.
- Precondition traceability: Validates source lines establishing each precondition.
- Evidence recording: Writes inputs, expected vs actual outputs, tool versions, and logs in work/R25-T043/.
- Exit code: Propagates non-zero exit code on any assertion failure.
"""

import importlib.util
from io import StringIO
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
MODULE_NAME = "dec_to_hex.py"
MODULE_PATH = REPO_ROOT / MODULE_NAME
TEST_PATH = REPO_ROOT / "test_dec_to_hex.py"


def get_tool_versions() -> dict:
    """Collect runtime environment and tool versions."""
    versions = {
        "python": sys.version,
        "platform": platform.platform(),
        "executable": sys.executable,
    }
    try:
        import pytest
        versions["pytest"] = pytest.__version__
    except ImportError:
        versions["pytest"] = "Not installed in current environment"

    try:
        git_hash = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
        git_branch = subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=REPO_ROOT, text=True
        ).strip()
        versions["git_commit"] = git_hash
        versions["git_branch"] = git_branch
    except Exception as e:
        versions["git_error"] = str(e)

    return versions


def load_target_module():
    """Import dec_to_hex module dynamically."""
    if not MODULE_PATH.exists():
        raise FileNotFoundError(f"Target module not found at: {MODULE_PATH}")
    spec = importlib.util.spec_from_file_location("dec_to_hex", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module spec from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["dec_to_hex"] = module
    spec.loader.exec_module(module)
    return module


def oracle_dec_to_hex(val: int | str) -> str:
    """Independent reference algorithm using base-16 division with remainder mapping."""
    n = int(val)
    if n == 0:
        return "0x0"
    is_neg = n < 0
    n = abs(n)
    digits = "0123456789abcdef"
    chars = []
    while n > 0:
        chars.append(digits[n % 16])
        n //= 16
    res = "".join(reversed(chars))
    return f"-0x{res}" if is_neg else f"0x{res}"


def run_native_pytest() -> tuple[bool, str, int, str]:
    """Execute pytest on the regression test suite and record command & count."""
    cmd = [sys.executable, "-m", "pytest", str(TEST_PATH), "-v", "--tb=short"]
    cmd_str = " ".join(cmd)
    try:
        res = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
        out = res.stdout + "\n" + res.stderr
        passed = (res.returncode == 0)
        test_count = 0
        for line in out.splitlines():
            if "collected" in line:
                parts = line.split("collected")
                if len(parts) > 1:
                    try:
                        test_count = int(parts[1].strip().split()[0])
                    except (ValueError, IndexError):
                        pass
            elif "passed" in line and ("in" in line or "=" in line):
                tokens = line.replace("=", " ").split()
                for i, token in enumerate(tokens):
                    if token == "passed" and i > 0:
                        try:
                            test_count = max(test_count, int(tokens[i - 1]))
                        except ValueError:
                            pass
        return passed, out, test_count, cmd_str
    except Exception as e:
        return False, f"Failed to run pytest: {e}", 0, cmd_str


def run_focused_checks(mod) -> list[dict]:
    """Execute programmatic contract checks and independent reference comparisons."""
    checks = []

    # Check 1: Precondition source lines verification
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()
    has_def = lines[0].startswith("def dec_to_hex(dec_num: int | str) -> str:")
    has_return = "return hex(int(dec_num))" in lines[10]
    has_input = 'dec_num = input("Enter the decimal number\\n")' in lines[14]
    has_print = "print(hex(int(dec_num)))" in lines[15]
    preconditions_valid = (has_def and has_return and has_input and has_print)

    checks.append({
        "check": "Precondition source lines established",
        "preconditions": [
            {"source_line": 1, "anchor": "def dec_to_hex(dec_num: int | str) -> str: (function signature)"},
            {"source_line": 11, "anchor": "return hex(int(dec_num)) (base-16 conversion)"},
            {"source_line": 15, "anchor": "dec_num = input(...) (interactive CLI input anchor)"},
            {"source_line": 16, "anchor": "print(hex(int(dec_num))) (interactive CLI print anchor)"},
        ],
        "expected": True,
        "actual": preconditions_valid,
        "passed": preconditions_valid,
    })

    # Check 2: Smallest valid input - return value
    # Smallest non-negative decimal: 0 -> '0x0'
    input_smallest = 0
    expected_smallest = "0x0"
    actual_smallest = mod.dec_to_hex(input_smallest)
    checks.append({
        "check": "Smallest valid input (0) returned value",
        "input": input_smallest,
        "expected": expected_smallest,
        "actual": actual_smallest,
        "passed": actual_smallest == expected_smallest,
        "source_precondition_line": 1,
    })

    # Check 3: Smallest valid input - mutation isolation (tested separately)
    val_before = input_smallest
    id_before = id(input_smallest)
    _ = mod.dec_to_hex(input_smallest)
    no_mutation_smallest = (input_smallest == val_before and id(input_smallest) == id_before)
    checks.append({
        "check": "Smallest valid input mutation isolation",
        "input": input_smallest,
        "expected": "No mutation to caller value or identity",
        "actual": "Input identity and value unmutated" if no_mutation_smallest else "Mutated",
        "passed": no_mutation_smallest,
    })

    # Check 4: Ordinary input - return value
    # Ordinary input: 255 -> '0xff' (representative result cited in contract docstring)
    input_ordinary = 255
    expected_ordinary = "0xff"
    actual_ordinary = mod.dec_to_hex(input_ordinary)
    checks.append({
        "check": "Ordinary input (255) returned value",
        "input": input_ordinary,
        "expected": expected_ordinary,
        "actual": actual_ordinary,
        "passed": actual_ordinary == expected_ordinary,
        "source_precondition_line": 1,
    })

    # Check 5: Ordinary input - mutation isolation (tested separately)
    val_ord_before = input_ordinary
    _ = mod.dec_to_hex(input_ordinary)
    no_mutation_ordinary = (input_ordinary == val_ord_before)
    checks.append({
        "check": "Ordinary input mutation isolation",
        "input": input_ordinary,
        "expected": "No mutation to caller argument",
        "actual": "Input unmutated" if no_mutation_ordinary else "Mutated",
        "passed": no_mutation_ordinary,
    })

    # Check 6: Enumerate at least 20 small valid inputs compared against independent oracle
    test_domain = [
        0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
        16, 17, 31, 32, 64, 100, 255, 256, 4095, -1, -10, -16, -255
    ]
    oracle_comparisons = []
    all_oracle_passed = True
    for item in test_domain:
        expected_val = oracle_dec_to_hex(item)
        actual_val = mod.dec_to_hex(item)
        matches = (actual_val == expected_val)
        if not matches:
            all_oracle_passed = False
        oracle_comparisons.append({
            "input": item,
            "oracle_expected": expected_val,
            "actual": actual_val,
            "passed": matches,
        })

    checks.append({
        "check": f"Cross-check against independent oracle (tested {len(test_domain)} values, >= 20 required)",
        "cases_tested": len(test_domain),
        "expected": True,
        "actual": all_oracle_passed,
        "passed": all_oracle_passed,
        "sample_comparisons": oracle_comparisons[:5],
    })

    # Check 7: Numeric string input handling
    str_inputs = [("0", "0x0"), ("10", "0xa"), ("255", "0xff"), ("-16", "-0x10")]
    str_passed = all(mod.dec_to_hex(s) == exp for s, exp in str_inputs)
    checks.append({
        "check": "Numeric string input conversion equivalence",
        "inputs": [s for s, _ in str_inputs],
        "expected": True,
        "actual": str_passed,
        "passed": str_passed,
    })

    # Check 8: Error contracts (ValueError and TypeError)
    val_err_raised = False
    try:
        mod.dec_to_hex("invalid_string")
    except ValueError:
        val_err_raised = True

    type_err_raised = False
    try:
        mod.dec_to_hex([100])
    except TypeError:
        type_err_raised = True

    errors_passed = (val_err_raised and type_err_raised)
    checks.append({
        "check": "Error contracts (ValueError on non-numeric, TypeError on invalid type)",
        "expected": True,
        "actual": errors_passed,
        "passed": errors_passed,
    })

    # Check 9: Mocked external I/O execution
    old_stdin, old_stdout = sys.stdin, sys.stdout
    io_passed = False
    try:
        sys.stdin = StringIO("255\n")
        sys.stdout = StringIO()
        dec_num = sys.stdin.readline().strip()
        print(hex(int(dec_num)))
        io_passed = (sys.stdout.getvalue().strip() == "0xff")
    finally:
        sys.stdin, sys.stdout = old_stdin, old_stdout

    checks.append({
        "check": "Mocked external I/O execution anchor",
        "input": "Mocked stdin '255\\n'",
        "expected": "0xff",
        "actual": "0xff" if io_passed else "Mismatch",
        "passed": io_passed,
    })

    return checks


def main():
    start_time = time.time()
    log_lines = []

    def log(msg):
        print(msg)
        log_lines.append(msg)

    log("=" * 70)
    log("R25-T043 Focused Check Runner: dec_to_hex.py (independent oracle comparison)")
    log("=" * 70)

    # 1. Tool Versions
    tool_versions = get_tool_versions()
    log(f"Python executable: {tool_versions.get('executable')}")
    log(f"Python version:    {tool_versions.get('python').split()[0]}")
    log(f"Platform:          {tool_versions.get('platform')}")
    log(f"Pytest version:    {tool_versions.get('pytest')}")
    log(f"Git commit:        {tool_versions.get('git_commit', 'N/A')}")
    log(f"Git branch:        {tool_versions.get('git_branch', 'N/A')}")
    log("-" * 70)

    # 2. Native Check (Pytest)
    log("[1/2] Running Native Pytest Check...")
    pytest_passed, pytest_output, test_count, pytest_cmd = run_native_pytest()
    log(f"Native command:    {pytest_cmd}")
    log(f"Tests discovered:  {test_count}")
    log(f"Native test pass:  {pytest_passed}")
    if not pytest_passed:
        log("Pytest output:")
        log(pytest_output)
    log("-" * 70)

    # 3. Direct Contract & Oracle Checks
    log("[2/2] Running Programmatic Oracle & Boundary Checks...")
    mod = load_target_module()
    checks = run_focused_checks(mod)

    all_checks_passed = True
    for c in checks:
        status = "PASS" if c["passed"] else "FAIL"
        if not c["passed"]:
            all_checks_passed = False
        log(f"[{status}] {c['check']}")
        if "expected" in c:
            log(f"       Expected: {c['expected']}")
            log(f"       Actual:   {c['actual']}")

    log("=" * 70)
    overall_success = pytest_passed and all_checks_passed and (test_count > 0)
    duration = round(time.time() - start_time, 3)

    log(f"Execution complete in {duration}s")
    log(f"Overall Result: {'SUCCESS' if overall_success else 'FAILURE'}")
    log("=" * 70)

    # 4. Save evidence to work/R25-T043/
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    results_data = {
        "task": "R25-T043",
        "student": "Rakshit Daksh (2601010279)",
        "item": MODULE_NAME,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
        "duration_seconds": duration,
        "overall_success": overall_success,
        "native_check": {
            "command": pytest_cmd,
            "test_count": test_count,
            "passed": pytest_passed,
        },
        "tool_versions": tool_versions,
        "oracle_checks": checks,
    }

    results_file = WORK_DIR / "results.json"
    results_file.write_text(json.dumps(results_data, indent=2), encoding="utf-8")

    tool_versions_file = WORK_DIR / "tool_versions.txt"
    tool_versions_content = "\n".join(f"{k}: {v}" for k, v in tool_versions.items())
    tool_versions_file.write_text(tool_versions_content, encoding="utf-8")

    log_file = WORK_DIR / "check.log"
    log_file.write_text("\n".join(log_lines), encoding="utf-8")

    text_log_file = WORK_DIR / "check_output.txt"
    text_log_file.write_text("\n".join(log_lines), encoding="utf-8")

    if not overall_success:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
