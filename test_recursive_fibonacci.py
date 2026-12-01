import importlib.util
import io
import unittest
from pathlib import Path
from unittest import mock

MODULE_PATH = Path(__file__).with_name("recursive-fibonacci.py")


def load_fib_module():
    spec = importlib.util.spec_from_file_location("recursive_fibonacci", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class TestRecursiveFibonacci(unittest.TestCase):
    """Focused contract regression tests for fib in recursive-fibonacci.py."""

    @classmethod
    def setUpClass(cls):
        cls.module = load_fib_module()
        cls.fib = staticmethod(cls.module.fib)

    def test_smallest_supported_input_zero(self):
        expected = 0
        actual = self.fib(0)
        self.assertIsInstance(actual, int)
        self.assertEqual(
            actual,
            expected,
            f"fib(0): expected={expected}, actual={actual}",
        )

    def test_repeated_value_boundary_one_and_two(self):
        cases = [(1, 1), (2, 1)]
        for index, expected in cases:
            with self.subTest(index=index):
                actual = self.fib(index)
                self.assertEqual(
                    actual,
                    expected,
                    f"fib({index}): expected={expected}, actual={actual}",
                )

    def test_ordinary_inputs_five_and_ten(self):
        cases = [(5, 5), (10, 55)]
        for index, expected in cases:
            with self.subTest(index=index):
                actual = self.fib(index)
                self.assertEqual(
                    actual,
                    expected,
                    f"fib({index}): expected={expected}, actual={actual}",
                )

    def test_full_stated_fixture_sequence(self):
        indices = [0, 1, 2, 5, 10]
        expected = [0, 1, 1, 5, 55]
        actual = [self.fib(i) for i in indices]
        self.assertEqual(
            actual,
            expected,
            f"fixture {indices}: expected={expected}, actual={actual}",
        )

    def test_repeated_calls_are_idempotent_without_module_mutation(self):
        before_keys = set(self.module.__dict__.keys())
        first_actual = self.fib(5)
        second_actual = self.fib(5)
        after_keys = set(self.module.__dict__.keys())

        self.assertEqual(
            first_actual,
            5,
            f"first fib(5): expected=5, actual={first_actual}",
        )
        self.assertEqual(
            second_actual,
            5,
            f"second fib(5): expected=5, actual={second_actual}",
        )
        self.assertEqual(
            after_keys,
            before_keys,
            f"module globals mutated: expected={before_keys}, actual={after_keys}",
        )

    def test_no_external_io_side_effects(self):
        with (
            mock.patch("builtins.print") as mock_print,
            mock.patch("builtins.input") as mock_input,
            mock.patch("sys.stdout", new_callable=io.StringIO) as fake_stdout,
        ):
            actual = self.fib(10)

        self.assertEqual(actual, 55, f"fib(10): expected=55, actual={actual}")
        mock_print.assert_not_called()
        mock_input.assert_not_called()
        self.assertEqual(fake_stdout.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
