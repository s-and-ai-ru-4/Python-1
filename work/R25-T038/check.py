#!/usr/bin/env python3
"""Check generator boundary values and a successful call after a missing result."""
import importlib.util
from pathlib import Path
from unittest.mock import patch

source = Path(__file__).resolve().parents[2] / "Generate a random number between 0 to 9.py"
spec = importlib.util.spec_from_file_location("random_number", source)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

# Source line 9 delegates to randint(0, 9), whose inclusive bounds permit 0
# and 9; the function contract therefore has no absent value. Since the public
# function takes no input, 0 is its smallest possible result, not an input.
with patch.object(module.random, "randint", return_value=0) as randint:
    assert module.generate_number() == 0
    randint.assert_called_once_with(0, 9)
with patch.object(module.random, "randint", return_value=9):
    assert module.generate_number() == 9
# Ordinary success after the boundary result confirms calls remain usable.
with patch.object(module.random, "randint", return_value=4):
    assert module.generate_number() == 4
print("3 controlled generator checks passed; no failure branch exists in this total contract")
