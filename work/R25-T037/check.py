#!/usr/bin/env python3
"""Execute and assert the public calculator examples, without interactive I/O."""
import contextlib
import doctest
import importlib.util
import io
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
source = REPO_ROOT / "simple_calculator.py"
spec = importlib.util.spec_from_file_location("simple_calculator", source)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

checks = [
    ("add(2, 3)", module.add(2, 3), 5),
    ("add(2, 4)", module.add(2, 4), 6),
    ("subtract(10, 4)", module.subtract(10, 4), 6),
    ("multiply(3, 4)", module.multiply(3, 4), 12),
]
for label, actual, expected in checks:
    assert actual == expected, f"{label}: expected {expected}, got {actual}"

output = io.StringIO()
with contextlib.redirect_stdout(output):
    doctest_result = doctest.testmod(module, verbose=False)
assert doctest_result.failed == 0, f"{doctest_result.failed} documentation examples failed"
assert doctest_result.attempted >= 7, f"expected >= 7 doctests; saw {doctest_result.attempted}"

cmd = [sys.executable, "-m", "unittest", "test_simple_calculator.py", "-v"]
proc = subprocess.run(cmd, cwd=str(REPO_ROOT), text=True, capture_output=True)
if proc.returncode != 0:
    raise RuntimeError(f"Native test failed (exit {proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
combined = proc.stdout + "\n" + proc.stderr
match = re.search(r"Ran (\d+) tests?", combined)
test_count = int(match.group(1)) if match else 0
assert test_count > 0, f"Expected nonzero test count, got output:\n{combined}"

evidence = {
    "task": "R25-T037",
    "target": "simple_calculator.py",
    "anchors_and_neighbor": [
        {"expr": label, "expected": expected, "actual": actual}
        for label, actual, expected in checks
    ],
    "doctest": {
        "attempted": doctest_result.attempted,
        "failed": doctest_result.failed,
    },
    "native_tests": {
        "command": " ".join(cmd),
        "test_count": test_count,
        "returncode": proc.returncode,
    },
    "tool_versions": {
        "python": sys.version,
        "platform": platform.platform(),
    },
}
(OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
print(f"{doctest_result.attempted} doctests, {len(checks)} assertions, and {test_count} unittest cases passed")
