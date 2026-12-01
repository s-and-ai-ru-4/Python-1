#!/usr/bin/env python3
"""Check the absent-output import path, generator bounds, and unittest suite."""
import contextlib
import importlib.util
import io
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
import_output = io.StringIO()
with contextlib.redirect_stdout(import_output):
    spec.loader.exec_module(module)

source_lines = source.read_text(encoding="utf-8").splitlines()
precondition_line = next(
    idx for idx, text in enumerate(source_lines, start=1) if "random.randint(0, 9)" in text
)
assert "random.randint(0, 9)" in source_lines[precondition_line - 1]
empty_output_line = next(
    idx for idx, text in enumerate(source_lines, start=1) if 'if __name__ == "__main__":' in text
)
assert 'if __name__ == "__main__":' in source_lines[empty_output_line - 1]

# Importing follows the absent-output path at the guarded CLI line. The normal
# generator call immediately afterward must still succeed.
assert import_output.getvalue() == ""
results = [{
    "case": "module_import_has_no_generated_output",
    "source_line": empty_output_line,
    "expected": "",
    "actual": import_output.getvalue(),
}]
with patch.object(module.random, "randint", return_value=4) as randint:
    actual_after_empty = module.generate_number()
    assert actual_after_empty == 4
    randint.assert_called_once_with(0, 9)
    results.append({
        "case": "ordinary_call_after_empty_import_output",
        "source_line": precondition_line,
        "mock_randint": 4,
        "expected": 4,
        "actual": actual_after_empty,
    })

# The generator return statement delegates to randint(0, 9), whose inclusive
# bounds permit the smallest and largest results, 0 and 9.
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

with patch.object(module.random, "randint", return_value=4) as randint:
    actual_ord = module.generate_number()
    assert actual_ord == 4
    randint.assert_called_once_with(0, 9)
    results.append({"case": "ordinary_call", "mock_randint": 4, "expected": 4, "actual": actual_ord})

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
    "absent_output_source_line": empty_output_line,
    "absent_output_statement": source_lines[empty_output_line - 1].strip(),
    "absent_output_case": "import emits no generated number; a normal call succeeds afterward",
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
