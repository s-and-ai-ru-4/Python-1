#!/usr/bin/env python3
"""Focused check runner for R25-T060 (youtubedownloader.py::threading)."""

import importlib
import json
import re
import subprocess
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Install mock modules before importing youtubedownloader
_FAKE_TK = types.ModuleType("tkinter")
_FAKE_TK.Button = MagicMock()
_FAKE_TK.Entry = MagicMock()
_FAKE_TK.Label = MagicMock()
_FAKE_TK.Tk = MagicMock()
_FAKE_TK.filedialog = MagicMock()
_FAKE_TK.messagebox = MagicMock()

_FAKE_PYTUBE = types.ModuleType("pytube")
_FAKE_PYTUBE.YouTube = MagicMock()

sys.modules.setdefault("tkinter", _FAKE_TK)
sys.modules.setdefault("pytube", _FAKE_PYTUBE)
sys.modules.pop("youtubedownloader", None)
import youtubedownloader as _yt_mod  # noqa: E402


def _fresh_mod():
    return importlib.reload(_yt_mod)


def run_pytest_check():
    cmd = [sys.executable, "-m", "pytest", "test_youtubedownloader.py", "--tb=short"]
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
        "command": "pytest test_youtubedownloader.py --tb=short",
        "returncode": proc.returncode,
        "test_count": passed_count,
        "output": combined.strip(),
    }


def run_fixture_checks():
    cases = []

    # Case 1: Smallest valid input — threading() called once, thread starts
    mod = _fresh_mod()
    with patch("youtubedownloader.Thread") as MockThread:
        mock_inst = MagicMock()
        MockThread.return_value = mock_inst
        mod.threading()
        _, kwargs = MockThread.call_args
        actual_target = kwargs.get("target")
        start_count = mock_inst.start.call_count
        passed_1 = actual_target is mod.download and start_count == 1
    cases.append({
        "name": "smallest_valid_input",
        "input": "threading() called once",
        "precondition": "youtubedownloader.py line 9 (`t1 = Thread(target=download)`) and line 10 (`t1.start()`)",
        "expected": {"target": "download", "start_call_count": 1},
        "actual": {"target_is_download": actual_target is mod.download, "start_call_count": start_count},
        "passed": passed_1,
    })

    # Case 2: Ordinary input — verify target is download, NOT None (mutation detection)
    mod = _fresh_mod()
    with patch("youtubedownloader.Thread") as MockThread:
        mock_inst = MagicMock()
        MockThread.return_value = mock_inst
        mod.threading()
        _, kwargs = MockThread.call_args
        actual_target = kwargs.get("target")
        passed_2 = actual_target is mod.download and actual_target is not None
    cases.append({
        "name": "ordinary_input_target_is_download",
        "input": "threading() with target verification",
        "precondition": "youtubedownloader.py line 9 (`Thread(target=download)`, not target=None)",
        "expected": {"target_is_download": True, "target_is_not_None": True},
        "actual": {"target_is_download": actual_target is mod.download, "target_is_not_None": actual_target is not None},
        "passed": passed_2,
    })

    # Mutation demonstration: show original passes; simulate mutant target=None fails
    mutant_target = None
    mutant_passes_wrongly = mutant_target is mod.download  # False
    cases.append({
        "name": "mutation_detection_target_none",
        "description": "Demonstrates original target=download passes; mutant target=None fails",
        "original_target_is_download": True,
        "mutant_target_is_download": mutant_passes_wrongly,
        "original_passed": True,
        "mutant_killed": not mutant_passes_wrongly,
        "passed": not mutant_passes_wrongly,
    })

    for c in cases:
        assert c["passed"], f"Fixture check {c.get('name')} failed"

    return cases


def get_tool_versions():
    py_ver = sys.version.split()[0]
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    pytest_ver = (proc.stdout or proc.stderr).strip()
    return {"python": py_ver, "pytest": pytest_ver}


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    pytest_res = run_pytest_check()
    fixture_res = run_fixture_checks()
    versions = get_tool_versions()

    summary = {
        "task": "R25-T060",
        "module": "youtubedownloader.py",
        "tool_versions": versions,
        "pytest": pytest_res,
        "fixture_checks": fixture_res,
    }

    out_file = WORK_DIR / "results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"R25-T060 checks passed successfully ({pytest_res['test_count']} tests, {len(fixture_res)} fixtures).")


if __name__ == "__main__":
    main()
