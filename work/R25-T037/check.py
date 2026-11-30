#!/usr/bin/env python3
"""Execute and assert the public calculator examples, without interactive I/O."""
import contextlib
import doctest
import importlib.util
import io
from pathlib import Path

source = Path(__file__).resolve().parents[2] / "simple_calculator.py"
spec = importlib.util.spec_from_file_location("simple_calculator", source)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

assert module.add(2, 3) == 5
assert module.add(2, 4) == 6
assert module.subtract(10, 4) == 6
assert module.multiply(3, 4) == 12
output = io.StringIO()
with contextlib.redirect_stdout(output):
    result = doctest.testmod(module, verbose=False)
assert result.failed == 0, f"{result.failed} documentation examples failed"
assert result.attempted >= 5, f"expected examples to execute; saw {result.attempted}"
print(f"{result.attempted} documentation examples and 4 explicit assertions passed")
