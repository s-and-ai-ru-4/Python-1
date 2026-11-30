#!/usr/bin/env python3
"""Focused check runner for R25-T048 (Secret message generator GUI by tkinter.py::show1)."""

import importlib.util
import json
import re
import subprocess
import sys
import types
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "Secret message generator GUI by tkinter.py"


class _FakeStringVar:
    def __init__(self, value=""):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value


class _FakeWidget:
    def __init__(self, *args, **kwargs):
        pass

    def place(self, *args, **kwargs):
        pass

    def geometry(self, *args, **kwargs):
        pass

    def title(self, *args, **kwargs):
        pass

    def mainloop(self):
        pass


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_secret_message_gui.py", "--tb=short"]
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
        "command": "pytest test_secret_message_gui.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def load_module_mocked():
    fake_tk = types.ModuleType("tkinter")
    fake_tk.Tk = _FakeWidget
    fake_tk.StringVar = _FakeStringVar
    fake_tk.Label = _FakeWidget
    fake_tk.Entry = _FakeWidget
    fake_tk.Button = _FakeWidget

    spec = importlib.util.spec_from_file_location("secret_message_gui", MODULE_PATH)
    mod = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"tkinter": fake_tk}):
        spec.loader.exec_module(mod)
    return mod


def run_fixture_checks():
    mod = load_module_mocked()
    results = []

    # 1. Smallest valid input: ""
    mod.name1.set("")
    ret_empty = mod.show1()
    actual_empty = {
        "return": ret_empty,
        "name1": mod.name1.get(),
        "result1": mod.result1.get(),
    }
    expected_empty = {"return": None, "name1": "", "result1": "SECRET MESSAGE IS:-\n"}
    assert actual_empty == expected_empty, f"empty failed: {actual_empty}"
    results.append(
        {
            "name": "smallest_valid_input",
            "input": "",
            "precondition": "Secret message generator GUI by tkinter.py line 65 (`data1 = name1.get()`), line 122 (`for x in data1:` 0 iterations)",
            "expected": expected_empty,
            "actual": actual_empty,
            "passed": True,
        }
    )

    # 2. Failure branch: unsupported character "1" -> KeyError at line 123 (`codes[x]`)
    mod.result1.set("PRIOR")
    mod.name1.set("1")
    raised = None
    try:
        mod.show1()
    except KeyError as exc:
        raised = f"KeyError({exc!r})"
    assert raised == "KeyError(KeyError('1'))", f"expected KeyError('1'), got {raised}"
    assert mod.name1.get() == "1" and mod.result1.get() == "PRIOR"
    results.append(
        {
            "name": "failure_branch_unsupported_char",
            "input": "1",
            "precondition": "Secret message generator GUI by tkinter.py line 123 (`lol1 = lol1 + codes[x]`)",
            "expected": {"exception": "KeyError('1')", "name1": "1", "result1": "PRIOR"},
            "actual": {"exception": raised, "name1": mod.name1.get(), "result1": mod.result1.get()},
            "passed": True,
        }
    )

    # 3. Ordinary valid input after failure: "abc"
    mod.name1.set("abc")
    ret_abc = mod.show1()
    actual_abc = {
        "return": ret_abc,
        "name1": mod.name1.get(),
        "result1": mod.result1.get(),
    }
    expected_abc = {"return": None, "name1": "", "result1": "SECRET MESSAGE IS:-\nzab"}
    assert actual_abc == expected_abc, f"ordinary after failure failed: {actual_abc}"
    results.append(
        {
            "name": "ordinary_input_after_failure",
            "input": "abc",
            "precondition": "Secret message generator GUI by tkinter.py lines 66-120 (`codes`), lines 122-126",
            "expected": expected_abc,
            "actual": actual_abc,
            "passed": True,
        }
    )

    return results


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
    report = {
        "task": "R25-T048",
        "module": "Secret message generator GUI by tkinter.py",
        "tool_versions": get_tool_versions(),
        "pytest": pytest_result,
        "fixture_checks": fixture_results,
    }
    report_path = WORK_DIR / "results.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"R25-T048 checks passed ({pytest_result['test_count']} pytest tests, {len(fixture_results)} fixture checks).")


if __name__ == "__main__":
    main()
