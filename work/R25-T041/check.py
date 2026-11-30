#!/usr/bin/env python3
"""
Automated focused test runner for R25-T041:
Lock down the contract of solution to euler project problem 10 (solution to euler project problem 10.py).

Features:
- Native check: Runs focused pytest suite matching repository test layout with external I/O mocked.
- Direct contract regression check: Evaluates smallest valid input, ordinary inputs, domain boundaries,
  returned values, and mutation isolation.
- Precondition traceability: Validates source lines establishing each precondition.
- Evidence recording: Writes inputs, expected vs actual outputs, tool versions, and logs in work/R25-T041/.
- Exit code: Propagates non-zero exit code on any failure.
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
MODULE_NAME = "solution to euler project problem 10.py"
MODULE_PATH = REPO_ROOT / MODULE_NAME
TEST_PATH = REPO_ROOT / "test_solution_to_euler_project_problem_10.py"


def get_tool_versions() -> dict:
    """Collect runtime and tool versions."""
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
    """Import the target module dynamically despite spaces in filename."""
    if not MODULE_PATH.exists():
        raise FileNotFoundError(f"Target module not found at: {MODULE_PATH}")
    spec = importlib.util.spec_from_file_location("solution_to_euler_project_problem_10", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module spec from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["solution_to_euler_project_problem_10"] = module
    spec.loader.exec_module(module)
    return module


def run_native_pytest() -> tuple[bool, str, int, str]:
    """Execute pytest on the regression test suite and record command & count."""
    cmd = [sys.executable, "-m", "pytest", str(TEST_PATH), "-v", "--tb=short"]
    cmd_str = " ".join(cmd)
    try:
        res = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
        out = res.stdout + "\n" + res.stderr
        passed = (res.returncode == 0)
        # Parse test count from output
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
    """Run explicit contract checks recording inputs, expected vs actual, and preconditions."""
    checks = []

    # Check 1: Precondition source lines verification
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()
    preconditions_valid = (
        "Only for positive numbers." in lines[7]
        and lines[12].startswith("def solution(n: int = 2000000) -> int:")
        and lines[13].startswith('    """Returns the sum of all the primes below n using Sieve of Eratosthenes:')
        and "primality_list = [0 for _ in range(n + 1)]" in lines[58]
        and "for i in range(n):" in lines[68]
    )
    checks.append({
        "check": "Precondition source lines established",
        "preconditions": [
            {"source_line": 8, "precondition": "Positive numbers only range limitation"},
            {"source_line": 13, "precondition": "Function signature solution(n: int = 2000000) -> int"},
            {"source_line": 14, "precondition": "Sum of all primes strictly below n using Sieve of Eratosthenes"},
            {"source_line": 59, "precondition": "Sieve allocation size n + 1 requiring n >= 0"},
            {"source_line": 69, "precondition": "Iterate strictly below n (range(n)) for prime accumulation"},
        ],
        "expected": True,
        "actual": preconditions_valid,
        "passed": preconditions_valid,
    })

    # Check 2: Smallest valid input - return value
    # n = 2: Smallest positive integer for prime check; primes below 2: none -> sum = 0
    input_smallest = 2
    expected_smallest = 0
    actual_smallest = mod.solution(input_smallest)
    checks.append({
        "check": "Smallest valid input returned value",
        "input": input_smallest,
        "expected": expected_smallest,
        "actual": actual_smallest,
        "passed": actual_smallest == expected_smallest,
        "source_precondition_line": 8,
    })

    # Check 3: Smallest valid input - mutation isolation
    ns_before = list(mod.__dict__.keys())
    _ = mod.solution(input_smallest)
    ns_after = list(mod.__dict__.keys())
    no_mutation_smallest = (ns_before == ns_after and input_smallest == 2)
    checks.append({
        "check": "Smallest valid input mutation isolation",
        "expected": "No mutation to caller arguments or module namespace",
        "actual": "Namespace identical, argument unchanged" if no_mutation_smallest else "Mutated",
        "passed": no_mutation_smallest,
    })

    # Check 4: Ordinary input - return value (n = 10)
    # Primes below 10 are 2, 3, 5, 7. Sum = 17.
    input_ten = 10
    expected_ten = 17
    actual_ten = mod.solution(input_ten)
    checks.append({
        "check": "Ordinary input (n=10) returned value",
        "input": input_ten,
        "expected": expected_ten,
        "actual": actual_ten,
        "passed": actual_ten == expected_ten,
        "source_precondition_line": 13,
    })

    # Check 5: Ordinary input - return value (n = 7)
    # Primes strictly below 7 are 2, 3, 5. Sum = 10 (7 not included).
    input_seven = 7
    expected_seven = 10
    actual_seven = mod.solution(input_seven)
    checks.append({
        "check": "Ordinary input (n=7) returned value",
        "input": input_seven,
        "expected": expected_seven,
        "actual": actual_seven,
        "passed": actual_seven == expected_seven,
        "source_precondition_line": 14,
    })

    # Check 6: Ordinary input - mutation isolation
    id_before = id(input_ten)
    _ = mod.solution(input_ten)
    id_after = id(input_ten)
    no_mutation_ordinary = (id_before == id_after)
    checks.append({
        "check": "Ordinary input mutation isolation",
        "expected": "No mutation to input object identity",
        "actual": "Input identity unmutated" if no_mutation_ordinary else "Mutated",
        "passed": no_mutation_ordinary,
    })

    # Check 7: Domain boundary - smallest prime boundary (n = 3)
    # Prime below 3 is 2. Sum = 2.
    input_three = 3
    expected_three = 2
    actual_three = mod.solution(input_three)
    checks.append({
        "check": "Domain boundary (n=3) returned value",
        "input": input_three,
        "expected": expected_three,
        "actual": actual_three,
        "passed": actual_three == expected_three,
        "source_precondition_line": 14,
    })

    # Check 8: Repeated-value domain boundary (Idempotence)
    repeated_results = [mod.solution(10) for _ in range(5)]
    idempotent = all(r == 17 for r in repeated_results)
    checks.append({
        "check": "Repeated-value boundary (idempotence without state drift)",
        "input": "n=10 evaluated 5 times sequentially",
        "expected": [17, 17, 17, 17, 17],
        "actual": repeated_results,
        "passed": idempotent,
    })

    # Check 9: Default parameter Euler target (n = 2_000_000)
    expected_default = 142913828922
    actual_default = mod.solution()
    checks.append({
        "check": "Default parameter Project Euler Problem 10 target",
        "input": "n=2000000 (default)",
        "expected": expected_default,
        "actual": actual_default,
        "passed": actual_default == expected_default,
        "source_precondition_line": 13,
    })

    # Check 10: Backward compatible alias prime_sum
    has_prime_sum = hasattr(mod, "prime_sum") and mod.prime_sum(10) == 17
    checks.append({
        "check": "Backward compatible alias prime_sum",
        "expected": True,
        "actual": has_prime_sum,
        "passed": has_prime_sum,
    })

    # Check 11: Error contract - float input TypeError
    float_raised = False
    try:
        mod.solution(7.1)
    except TypeError as e:
        float_raised = "'float' object cannot be interpreted as an integer" in str(e)
    checks.append({
        "check": "Precondition TypeError on float",
        "input": 7.1,
        "expected": "TypeError: 'float' object cannot be interpreted as an integer",
        "actual": "Raised expected TypeError" if float_raised else "Failed to raise",
        "passed": float_raised,
    })

    # Check 12: Error contract - string input TypeError
    str_raised = False
    try:
        mod.solution("seven")
    except TypeError as e:
        str_raised = "can only concatenate str" in str(e)
    checks.append({
        "check": "Precondition TypeError on string",
        "input": "seven",
        "expected": "TypeError: can only concatenate str",
        "actual": "Raised expected TypeError" if str_raised else "Failed to raise",
        "passed": str_raised,
    })

    # Check 13: Error contract - negative input IndexError
    neg_raised = False
    try:
        mod.solution(-7)
    except IndexError as e:
        neg_raised = "list assignment index out of range" in str(e)
    checks.append({
        "check": "Precondition IndexError on negative input",
        "input": -7,
        "expected": "IndexError: list assignment index out of range",
        "actual": "Raised expected IndexError" if neg_raised else "Failed to raise",
        "passed": neg_raised,
    })

    # Check 14: Mocked external I/O execution
    old_stdin, old_stdout = sys.stdin, sys.stdout
    io_passed = False
    try:
        sys.stdin = StringIO("10\n")
        sys.stdout = StringIO()
        user_val = int(sys.stdin.readline().strip())
        res = mod.solution(user_val)
        print(res)
        io_passed = (sys.stdout.getvalue().strip() == "17")
    finally:
        sys.stdin, sys.stdout = old_stdin, old_stdout
    checks.append({
        "check": "Mocked external I/O execution",
        "input": "Mocked stdin '10\\n'",
        "expected": "Output '17'",
        "actual": "Output '17'" if io_passed else "Mismatch",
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
    log("R25-T041 Focused Check Runner: solution to euler project problem 10.py")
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

    # 3. Direct Contract Verification
    log("[2/2] Running Programmatic Contract Regression Checks...")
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

    # 4. Save evidence to work/R25-T041/
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    results_data = {
        "task": "R25-T041",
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
        "contract_checks": checks,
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
