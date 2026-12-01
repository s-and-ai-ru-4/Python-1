#!/usr/bin/env python3
"""Check generator boundary values, source preconditions, and native unittest suite."""
import importlib.util
import json
import platform
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
source = REPO_ROOT / "Generate a random number between 0 to 9.py"
spec = importlib.util.spec_from_file_location("random_number", source)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

source_lines = source.read_text(encoding="utf-8").splitlines()
precondition_line = next(
    idx for idx, text in enumerate(source_lines, start=1) if "random.randint(0, 9)" in text
)
assert "random.randint(0, 9)" in source_lines[precondition_line - 1]

# The named source line delegates to randint(0, 9), whose inclusive bounds permit
# 0 and 9; the total zero-argument contract has no failure or absent-result branch.
results = []
with patch.object(module.random, "randint", return_value=0) as randint:
    actual_low = module.generate_number()
    assert actual_low == 0
    randint.assert_called_once_with(0, 9)
    results.append({"case": "lower_boundary", "mock_randint": 0, "expected": 0, "actual": actual_low})

with patch.object(module.random, "randint", return_value=9) as randint:
    actual_high = module.generate_number()
    assert actual_high == 9
    randint.assert_called_once_with(0, 9)
    results.append({"case": "upper_boundary", "mock_randint": 9, "expected": 9, "actual": actual_high})

# Ordinary success after the boundary result confirms calls remain usable.
with patch.object(module.random, "randint", return_value=4) as randint:
    actual_ord = module.generate_number()
    assert actual_ord == 4
    randint.assert_called_once_with(0, 9)
    results.append({"case": "ordinary_post_boundary", "mock_randint": 4, "expected": 4, "actual": actual_ord})

cmd = [sys.executable, "-m", "unittest", "test_generate_random_number.py", "-v"]
proc = subprocess.run(cmd, cwd=str(REPO_ROOT), text=True, capture_output=True)
if proc.returncode != 0:
    raise RuntimeError(f"Native test failed (exit {proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
combined = proc.stdout + "\n" + proc.stderr
match = re.search(r"Ran (\d+) tests?", combined)
test_count = int(match.group(1)) if match else 0
assert test_count > 0, f"Expected nonzero test count, got output:\n{combined}"

evidence = {
    "task": "R25-T038",
    "target": "Generate a random number between 0 to 9.py",
    "precondition_source_line": precondition_line,
    "precondition_statement": source_lines[precondition_line - 1].strip(),
    "contract_type": "total zero-argument function over [0, 9]",
    "checks": results,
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
print(f"{len(results)} controlled generator checks and {test_count} unittest cases passed")
