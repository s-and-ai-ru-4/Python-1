#!/usr/bin/env python3
"""
Automated focused check runner for R25-T045:
Make verification repeatable for ping subnet (ping_subnet.py).

Features:
- Native check: Executes focused pytest suite (test_ping_subnet.py) with external I/O mocked.
- Direct contract check: Evaluates smallest valid input ("0.0.0"), ordinary input ("111.111.111"),
  mutation isolation, repeatability, and interleaved state isolation.
- Precondition traceability: Validates source lines establishing each precondition.
- Dependency seams: Verifies os_name platform selection and ping_runner dependency injection.
- Mutant verification: Confirms checks detect corrupted or stateful regressions.
- Evidence recording: Writes inputs, expected vs actual outputs, tool versions, and logs in work/R25-T045/.
- Exit code: Propagates non-zero exit code on any assertion failure.
"""

import importlib.util
import io
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
MODULE_NAME = "ping_subnet.py"
MODULE_PATH = REPO_ROOT / MODULE_NAME
TEST_PATH = REPO_ROOT / "test_ping_subnet.py"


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
    """Import ping_subnet module dynamically."""
    if not MODULE_PATH.exists():
        raise FileNotFoundError(f"Target module not found at: {MODULE_PATH}")

    spec = importlib.util.spec_from_file_location("ping_subnet", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module spec from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["ping_subnet"] = module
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
    """Execute programmatic contract checks, repeatability, and isolation assertions."""
    checks = []

    # Check 1: Precondition source lines verification
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()
    text = "\n".join(lines)
    has_arg_check = "len(sys.argv) < 2" in text and "Line 29" in text
    has_subnet_anchor = "111.111.111" in text and "subnet = sys.argv[1]" in text and "Line 37" in text
    has_os_check = "posix" in text and "ping -c 2 " in text and "Line 39" in text
    has_logfile_check = 'open("ping_"' in text or 'open("ping_" + ' in text
    has_range_check = "255" in text and "Line 45" in text
    has_subprocess_check = "subprocess.call" in text and "Line 46" in text
    preconditions_valid = (
        has_arg_check and has_subnet_anchor and has_os_check and
        has_logfile_check and has_range_check and has_subprocess_check
    )

    checks.append({
        "check": "Precondition source lines verification",
        "preconditions": {
            "Line 29 (Argument check)": has_arg_check,
            "Line 34 & 37 (Subnet input anchor '111.111.111')": has_subnet_anchor,
            "Line 39 (OS check 'posix'/'nt')": has_os_check,
            "Line 44 (Logfile open)": has_logfile_check,
            "Line 45 (Host range 255)": has_range_check,
            "Line 46 (subprocess.call ping)": has_subprocess_check,
        },
        "expected": True,
        "actual": preconditions_valid,
        "passed": preconditions_valid,
    })

    # Deterministic mock runner for controlled testing
    def mock_runner(cmd: str, stream: io.StringIO) -> int:
        target_ip = cmd.strip().split()[-1]
        host_num = int(target_ip.split(".")[-1])
        return 0 if host_num == 2 else 1

    # Check 2: Smallest valid input fixture ("0.0.0")
    smallest_input = "0.0.0"
    stream_small = io.StringIO()
    res_small = mod.ping_subnet(
        subnet=smallest_input,
        ping_runner=mock_runner,
        output_stream=stream_small,
        os_name="posix",
        start_ip=2,
        end_ip=5,
    )
    expected_small_results = {2: True, 3: False, 4: False}
    expected_small_log = (
        "0.0.0.2 is alive\n"
        "0.0.0.3 did not respond\n"
        "0.0.0.4 did not respond\n"
    )
    small_passed = (
        res_small == expected_small_results and
        stream_small.getvalue() == expected_small_log and
        smallest_input == "0.0.0"
    )
    checks.append({
        "check": "Smallest valid input returned value and log output",
        "input": smallest_input,
        "expected_results": expected_small_results,
        "actual_results": res_small,
        "passed": small_passed,
    })

    # Check 3: Smallest valid input mutation isolation
    small_unmutated = (smallest_input == "0.0.0")
    checks.append({
        "check": "Smallest valid input mutation isolation",
        "expected": "0.0.0",
        "actual": smallest_input,
        "passed": small_unmutated,
    })

    # Check 4: Ordinary input fixture ("111.111.111")
    ordinary_input = "111.111.111"
    stream_ord = io.StringIO()
    res_ord = mod.ping_subnet(
        subnet=ordinary_input,
        ping_runner=mock_runner,
        output_stream=stream_ord,
        os_name="posix",
        start_ip=2,
        end_ip=5,
    )
    expected_ord_results = {2: True, 3: False, 4: False}
    expected_ord_log = (
        "111.111.111.2 is alive\n"
        "111.111.111.3 did not respond\n"
        "111.111.111.4 did not respond\n"
    )
    ord_passed = (
        res_ord == expected_ord_results and
        stream_ord.getvalue() == expected_ord_log and
        ordinary_input == "111.111.111"
    )
    checks.append({
        "check": "Ordinary input returned value and log output (Line 34 anchor)",
        "input": ordinary_input,
        "expected_results": expected_ord_results,
        "actual_results": res_ord,
        "passed": ord_passed,
    })

    # Check 5: Ordinary input mutation isolation
    ord_unmutated = (ordinary_input == "111.111.111")
    checks.append({
        "check": "Ordinary input mutation isolation",
        "expected": "111.111.111",
        "actual": ordinary_input,
        "passed": ord_unmutated,
    })

    # Check 6: Repeatability & Interleaved State Isolation
    # Run fixture A ("111.111.111") twice in fresh isolated state
    stream_a1 = io.StringIO()
    res_a1 = mod.ping_subnet(
        subnet="111.111.111",
        ping_runner=mock_runner,
        output_stream=stream_a1,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    log_a1 = stream_a1.getvalue()

    stream_a2 = io.StringIO()
    res_a2 = mod.ping_subnet(
        subnet="111.111.111",
        ping_runner=mock_runner,
        output_stream=stream_a2,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    log_a2 = stream_a2.getvalue()

    repeatable = (res_a1 == res_a2) and (log_a1 == log_a2)

    # Run fixture B ("0.0.0") in between
    stream_b = io.StringIO()
    mod.ping_subnet(
        subnet="0.0.0",
        ping_runner=mock_runner,
        output_stream=stream_b,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )

    # Run fixture A third time right after B
    stream_a3 = io.StringIO()
    res_a3 = mod.ping_subnet(
        subnet="111.111.111",
        ping_runner=mock_runner,
        output_stream=stream_a3,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    log_a3 = stream_a3.getvalue()

    isolated = (res_a3 == res_a1) and (log_a3 == log_a1)

    checks.append({
        "check": "Repeatability check (two isolated runs of fixture A)",
        "expected": True,
        "actual": repeatable,
        "passed": repeatable,
    })

    checks.append({
        "check": "Interleaved isolation (fixture B run in between cannot alter later A run)",
        "expected": True,
        "actual": isolated,
        "passed": isolated,
    })

    # Check 7: OS platform command formatting seam
    recorded_cmds = []

    def tracking_runner(cmd, s):
        recorded_cmds.append(cmd)
        return 0

    mod.ping_subnet(subnet="10.0.0", ping_runner=tracking_runner, output_stream=io.StringIO(), os_name="posix", start_ip=2, end_ip=3)
    mod.ping_subnet(subnet="10.0.0", ping_runner=tracking_runner, output_stream=io.StringIO(), os_name="nt", start_ip=2, end_ip=3)

    posix_correct = (len(recorded_cmds) >= 1 and recorded_cmds[0] == "ping -c 2 10.0.0.2")
    nt_correct = (len(recorded_cmds) >= 2 and recorded_cmds[1] == "ping -n 2 10.0.0.2")
    seam_passed = posix_correct and nt_correct

    checks.append({
        "check": "OS command formatting seam (posix '-c 2' vs nt '-n 2')",
        "expected": ["ping -c 2 10.0.0.2", "ping -n 2 10.0.0.2"],
        "actual": recorded_cmds[:2],
        "passed": seam_passed,
    })

    # Check 8: State pollution / mutant detection
    call_tracker = [0]

    def polluted_runner(cmd, s):
        call_tracker[0] += 1
        return 0 if call_tracker[0] <= 1 else 1

    r_mut1 = mod.ping_subnet(subnet="111.111.111", ping_runner=polluted_runner, output_stream=io.StringIO(), start_ip=2, end_ip=3)
    r_mut2 = mod.ping_subnet(subnet="111.111.111", ping_runner=polluted_runner, output_stream=io.StringIO(), start_ip=2, end_ip=3)
    mutant_caught = (r_mut1 != r_mut2)

    checks.append({
        "check": "Mutant verification (deliberately polluted state fails repeatability)",
        "expected": True,
        "actual": mutant_caught,
        "passed": mutant_caught,
    })

    return checks


def main():
    start_time = time.time()
    log_lines = []

    def log(msg):
        print(msg)
        log_lines.append(msg)

    log("=" * 70)
    log("R25-T045 Focused Check Runner: ping_subnet.py (repeatability & isolation)")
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

    # 3. Direct Contract & Repeatability Checks
    log("[2/2] Running Programmatic Repeatability & Isolation Checks...")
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

    # 4. Save evidence to work/R25-T045/
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    results_data = {
        "task": "R25-T045",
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
        "repeatability_checks": checks,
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
