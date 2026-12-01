"""Focused regression tests executing worked examples in simple_calculator.py."""

import contextlib
import doctest
import io
import unittest

import simple_calculator


class TestSimpleCalculatorExamples(unittest.TestCase):
    """Verify worked examples, doctests, and anchor contracts."""

    def test_anchor_operations(self) -> None:
        self.assertEqual(simple_calculator.add(2, 3), 5)
        self.assertEqual(simple_calculator.add(2, 4), 6)
        self.assertEqual(simple_calculator.subtract(10, 4), 6)
        self.assertEqual(simple_calculator.multiply(3, 4), 12)

    def test_doctests_execute_and_pass(self) -> None:
        stdout_buffer = io.StringIO()
        with contextlib.redirect_stdout(stdout_buffer):
            result = doctest.testmod(simple_calculator, verbose=False)
        self.assertEqual(result.failed, 0)
        self.assertGreaterEqual(result.attempted, 7)

    def test_add_preserves_caller_values(self) -> None:
        x_val = 2
        y_val = 3
        self.assertEqual(simple_calculator.add(x_val, y_val), 5)
        self.assertEqual((x_val, y_val), (2, 3))


if __name__ == "__main__":
    unittest.main()
