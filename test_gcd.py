"""Focused regression tests for gcd.py with mocked interactive I/O."""

import contextlib
import io
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

GCD_PATH = str(Path(__file__).resolve().parent / "gcd.py")


def _run_gcd_script(a: str, b: str) -> str:
    """Execute gcd.py with mocked input() calls and return captured stdout."""
    stdout_buffer = io.StringIO()
    with (
        patch("builtins.input", side_effect=[a, b]),
        contextlib.redirect_stdout(stdout_buffer),
    ):
        runpy.run_path(GCD_PATH, run_name="__main__")
    return stdout_buffer.getvalue().strip()


class TestGcdScript(unittest.TestCase):
    """Lock down the public input/output contract of gcd.py."""

    def test_composite_pair_54_24(self) -> None:
        output = _run_gcd_script("54", "24")
        self.assertEqual(output, "GCD of 54 and 24 = 6")

    def test_coprime_pair_17_13(self) -> None:
        output = _run_gcd_script("17", "13")
        self.assertEqual(output, "GCD of 17 and 13 = 1")

    def test_equal_pair_9_9(self) -> None:
        output = _run_gcd_script("9", "9")
        self.assertEqual(output, "GCD of 9 and 9 = 9")

    def test_argument_order_symmetry(self) -> None:
        output = _run_gcd_script("24", "54")
        self.assertEqual(output, "GCD of 24 and 54 = 6")

    def test_zero_argument_returns_unaccepted_sentinel(self) -> None:
        # Lines 10-11 initialize gcd = -1 and require candidate <= a and candidate <= b,
        # so zero is not accepted as a positive divisor search pair.
        output = _run_gcd_script("0", "5")
        self.assertEqual(output, "GCD of 0 and 5 = -1")


if __name__ == "__main__":
    unittest.main()
