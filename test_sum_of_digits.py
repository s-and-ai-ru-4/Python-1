"""Focused regression tests for Sum of digits of a number.py."""

import contextlib
import doctest
import importlib.util
import io
from pathlib import Path
import unittest
from unittest.mock import patch

SOURCE_PATH = Path(__file__).resolve().parent / "Sum of digits of a number.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("sum_of_digits_mod", SOURCE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


class TestSumOfDigits(unittest.TestCase):
    """Verify addition(), get_integer(), doctests, and multi-digit scaling regression."""

    def test_addition_anchors_and_neighbor(self) -> None:
        module = _load_module()
        self.assertEqual(module.addition(123), 6)
        self.assertEqual(module.addition(-784), 19)
        self.assertEqual(module.addition(124), 7)
        self.assertEqual(module.addition(0), 0)

    def test_addition_representative_large_integer(self) -> None:
        module = _load_module()
        # 10^99 + 5 has 100 decimal digits: one '1', ninety-eight '0's, and one '5'.
        self.assertEqual(module.addition(10**99 + 5), 6)

    def test_get_integer_valid_and_retry_paths(self) -> None:
        module = _load_module()
        with patch("builtins.input", return_value="123"):
            self.assertEqual(module.get_integer(), 123)

        stdout_buffer = io.StringIO()
        with (
            patch("builtins.input", side_effect=["abc", "124"]),
            contextlib.redirect_stdout(stdout_buffer),
        ):
            self.assertEqual(module.get_integer(), 124)
        self.assertIn("enter integer only", stdout_buffer.getvalue())

        stdout_buffer = io.StringIO()
        with (
            patch("builtins.input", side_effect=["x", "y", "z"]),
            contextlib.redirect_stdout(stdout_buffer),
        ):
            self.assertIsNone(module.get_integer())

    def test_doctests_pass(self) -> None:
        module = _load_module()
        result = doctest.testmod(module, verbose=False)
        self.assertEqual(result.failed, 0)
        self.assertGreaterEqual(result.attempted, 2)


if __name__ == "__main__":
    unittest.main()
