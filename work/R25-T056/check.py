#!/usr/bin/env python3
"""Focused check runner for R25-T056 (smart_file_organizer.py::create_folder)."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import smart_file_organizer as sfo


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_smart_file_organizer.py", "--tb=short"]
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
        "command": "pytest test_smart_file_organizer.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def run_fixture_checks():
    temp_dir = tempfile.mkdtemp(prefix="sai_t056_")
    try:
        # Case 1: Smallest valid input - single char folder "a"
        target_small = os.path.join(temp_dir, "a")
        assert not os.path.exists(target_small)
        ret_small = sfo.create_folder(target_small)
        created_small = os.path.isdir(target_small)

        # Case 2: Ordinary input - nested path "Documents/2026"
        target_ord = os.path.join(temp_dir, "Documents", "2026")
        assert not os.path.exists(target_ord)
        ret_ord = sfo.create_folder(target_ord)
        created_ord = os.path.isdir(target_ord)

        # Case 3: Idempotent no-op on existing folder
        ret_existing = sfo.create_folder(target_small)

        results = [
            {
                "name": "smallest_valid_input",
                "input": "a",
                "precondition": "smart_file_organizer.py line 42 (`_folder_needs_creation`) and line 51 (`os.makedirs`)",
                "expected_return": None,
                "expected_folder_created": True,
                "actual_return": ret_small,
                "actual_folder_created": created_small,
                "passed": ret_small is None and created_small is True,
            },
            {
                "name": "ordinary_input",
                "input": "Documents/2026",
                "precondition": "smart_file_organizer.py line 42 (`_folder_needs_creation`) and line 51 (`os.makedirs(folder_path)`)",
                "expected_return": None,
                "expected_folder_created": True,
                "actual_return": ret_ord,
                "actual_folder_created": created_ord,
                "passed": ret_ord is None and created_ord is True,
            },
            {
                "name": "existing_folder_noop",
                "input": "a (already created)",
                "precondition": "smart_file_organizer.py line 42 (`_folder_needs_creation` evaluates False)",
                "expected_return": None,
                "expected_folder_created": True,
                "actual_return": ret_existing,
                "actual_folder_created": True,
                "passed": ret_existing is None,
            },
        ]

        for res in results:
            assert res["passed"], f"Fixture check {res['name']} failed"

        return results
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def get_tool_versions():
    py_ver = sys.version.split()[0]
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    pytest_ver = (proc.stdout or proc.stderr).strip()
    return {
        "python": py_ver,
        "pytest": pytest_ver,
    }


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    pytest_res = run_pytest_check()
    fixture_res = run_fixture_checks()
    versions = get_tool_versions()

    summary = {
        "task": "R25-T056",
        "module": "smart_file_organizer.py",
        "tool_versions": versions,
        "pytest": pytest_res,
        "fixture_checks": fixture_res,
    }

    out_file = WORK_DIR / "results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"R25-T056 checks passed successfully ({pytest_res['test_count']} tests, {len(fixture_res)} fixtures).")


if __name__ == "__main__":
    main()
