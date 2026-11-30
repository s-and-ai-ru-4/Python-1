#!/usr/bin/env python3
"""
Automated focused check runner for R25-T042:
Define the supported boundaries of click (Polyline.py).

Features:
- Native check: Executes focused pytest suite (test_Polyline.py) with external I/O & GUI mocked.
- Direct contract regression check: Evaluates smallest valid input (0, 0), ordinary input (150, 100),
  boundary partitions, state transitions, and mutation isolation.
- Precondition traceability: Validates source lines establishing each precondition and data anchor.
- Boundary partition table: Asserts all supported boundaries and checks no arbitrary rejection rules.
- Evidence recording: Writes inputs, expected vs actual outputs, tool versions, and logs in work/R25-T042/.
- Exit code: Propagates non-zero exit code on any assertion failure.
"""

import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
MODULE_NAME = "Polyline.py"
MODULE_PATH = REPO_ROOT / MODULE_NAME
TEST_PATH = REPO_ROOT / "test_Polyline.py"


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
    """Import Polyline module dynamically."""
    if not MODULE_PATH.exists():
        raise FileNotFoundError(f"Target module not found at: {MODULE_PATH}")
    spec = importlib.util.spec_from_file_location("Polyline", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module spec from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["Polyline"] = module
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
    """Execute programmatic contract and boundary checks recording inputs and outputs."""
    checks = []

    # Reset module state
    mod.clear()
    assert mod.polyline == [], "Data anchor 1 failed"

    # Check 1: Precondition source lines and data anchors
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()
    has_anchor1 = any(line.strip() == "polyline = []" for line in lines[:10])
    has_click_def = any("def click(pos):" in line for line in lines[10:15])
    has_append = any("polyline.append(pos)" in line for line in lines[20:30])
    has_anchor2 = any("polyline = []" in line for line in lines[30:36])
    has_bounds = any("300, 200" in line for line in lines[40:])
    preconditions_valid = (has_anchor1 and has_click_def and has_append and has_anchor2 and has_bounds)

    checks.append({
        "check": "Precondition source lines & data anchors established",
        "anchors": [
            {"source_line": 9, "anchor": "polyline = [] (initial state fixture)"},
            {"source_line": 12, "anchor": "def click(pos): (handler interface definition)"},
            {"source_line": 26, "anchor": "polyline.append(pos) (observable mutation)"},
            {"source_line": 33, "anchor": "polyline = [] (clear state reset fixture)"},
            {"source_line": 45, "anchor": "create_frame('Echo click', 300, 200) (supported canvas boundary)"},
        ],
        "expected": True,
        "actual": preconditions_valid,
        "passed": preconditions_valid,
    })

    # Check 2: Smallest valid input - return value
    # Top-left origin coordinate: pos = (0, 0)
    mod.clear()
    input_smallest = (0, 0)
    actual_return_smallest = mod.click(input_smallest)
    checks.append({
        "check": "Smallest valid input (0, 0) returned value",
        "input": input_smallest,
        "expected": None,
        "actual": actual_return_smallest,
        "passed": actual_return_smallest is None,
        "source_precondition_line": 12,
    })

    # Check 3: Smallest valid input - observable mutation (tested separately)
    mod.clear()
    assert mod.polyline == []
    mod.click(input_smallest)
    actual_mutation_smallest = list(mod.polyline)
    checks.append({
        "check": "Smallest valid input (0, 0) observable mutation",
        "input": input_smallest,
        "expected_polyline": [(0, 0)],
        "actual_polyline": actual_mutation_smallest,
        "passed": actual_mutation_smallest == [(0, 0)],
        "source_precondition_line": 26,
    })

    # Check 4: Ordinary interior input - return value
    # Center of canvas: pos = (150, 100)
    mod.clear()
    input_ordinary = (150, 100)
    actual_return_ordinary = mod.click(input_ordinary)
    checks.append({
        "check": "Ordinary interior input (150, 100) returned value",
        "input": input_ordinary,
        "expected": None,
        "actual": actual_return_ordinary,
        "passed": actual_return_ordinary is None,
        "source_precondition_line": 12,
    })

    # Check 5: Ordinary interior input - observable mutation (tested separately)
    mod.clear()
    assert mod.polyline == []
    mod.click(input_ordinary)
    actual_mutation_ordinary = list(mod.polyline)
    checks.append({
        "check": "Ordinary interior input (150, 100) observable mutation",
        "input": input_ordinary,
        "expected_polyline": [(150, 100)],
        "actual_polyline": actual_mutation_ordinary,
        "passed": actual_mutation_ordinary == [(150, 100)],
        "source_precondition_line": 26,
    })

    # Check 6: Supported boundary table (corners and edges)
    boundary_cases = [
        ("top_left_origin", (0, 0)),
        ("bottom_right_max", (300, 200)),
        ("top_right_corner", (300, 0)),
        ("bottom_left_corner", (0, 200)),
        ("x_mid_y_zero", (150, 0)),
        ("x_zero_y_mid", (0, 100)),
        ("x_max_y_mid", (300, 100)),
        ("x_mid_y_max", (150, 200)),
    ]
    mod.clear()
    boundary_results = []
    for name, pt in boundary_cases:
        mod.clear()
        ret = mod.click(pt)
        passed_pt = (ret is None and mod.polyline == [pt])
        boundary_results.append({"case": name, "point": pt, "passed": passed_pt})

    all_boundaries_passed = all(b["passed"] for b in boundary_results)
    checks.append({
        "check": "Supported canvas boundary partition assertions",
        "boundary_table": boundary_results,
        "expected": True,
        "actual": all_boundaries_passed,
        "passed": all_boundaries_passed,
        "source_precondition_line": 45,
    })

    # Check 7: Exterior points (no arbitrary TypeError/RangeError imposed)
    exterior_cases = [(-1, 100), (150, -1), (301, 100), (150, 201)]
    mod.clear()
    exterior_passed = True
    for pt in exterior_cases:
        try:
            mod.click(pt)
            if mod.polyline[-1] != pt:
                exterior_passed = False
        except Exception:
            # Task rule: do not impose arbitrary rejection rules for undefined behaviors
            exterior_passed = False

    checks.append({
        "check": "Exterior points handled without arbitrary rejection rules",
        "inputs": exterior_cases,
        "expected": "Accepted without synthetic exceptions",
        "actual": "Preserved source contract" if exterior_passed else "Raised exception",
        "passed": exterior_passed,
    })

    # Check 8: State transition & clear() reset anchor
    mod.clear()
    mod.click((10, 20))
    mod.click((30, 40))
    state_after_clicks = list(mod.polyline)
    mod.clear()
    state_after_clear = list(mod.polyline)
    clear_passed = (state_after_clicks == [(10, 20), (30, 40)] and state_after_clear == [])
    checks.append({
        "check": "Sequential accumulation & clear() reset to anchor polyline = []",
        "state_after_clicks": state_after_clicks,
        "state_after_clear": state_after_clear,
        "expected_after_clear": [],
        "passed": clear_passed,
        "source_precondition_line": 33,
    })

    # Check 9: Canvas draw rendering contract
    class MockCanvas:
        def __init__(self):
            self.points = []
            self.lines = []

        def draw_point(self, pos, color):
            self.points.append((pos, color))

        def draw_line(self, pt1, pt2, width, color):
            self.lines.append((pt1, pt2, width, color))

    mod.clear()
    mod.click((100, 100))
    canvas_single = MockCanvas()
    mod.draw(canvas_single)

    mod.click((200, 150))
    canvas_double = MockCanvas()
    mod.draw(canvas_double)

    draw_contract_passed = (
        canvas_single.points == [((100, 100), "White")]
        and canvas_single.lines == []
        and len(canvas_double.lines) == 1
        and canvas_double.lines[0] == ((100, 100), (200, 150), 2, "White")
    )
    checks.append({
        "check": "Canvas draw contract (single point vs connecting lines)",
        "single_point_drawn": canvas_single.points,
        "lines_drawn": canvas_double.lines,
        "expected": True,
        "actual": draw_contract_passed,
        "passed": draw_contract_passed,
    })

    return checks


def main():
    start_time = time.time()
    log_lines = []

    def log(msg):
        print(msg)
        log_lines.append(msg)

    log("=" * 70)
    log("R25-T042 Focused Check Runner: Polyline.py (click boundary contract)")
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

    # 3. Direct Contract & Boundary Checks
    log("[2/2] Running Programmatic Boundary & Mutation Checks...")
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

    # 4. Save evidence to work/R25-T042/
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    results_data = {
        "task": "R25-T042",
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
        "boundary_checks": checks,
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
