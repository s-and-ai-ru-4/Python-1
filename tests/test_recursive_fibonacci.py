import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "recursive-fibonacci.py"


def _load_fib_module():
    spec = importlib.util.spec_from_file_location("recursive_fibonacci", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestRecursiveFibonacci(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = _load_fib_module()

    def test_smallest_supported_inputs(self):
        self.assertEqual(self.module.fib(0), 0)
        self.assertEqual(self.module.fib(1), 1)

    def test_repeated_value_boundary(self):
        # Zero-based Fibonacci has repeated value 1 at indices 1 and 2.
        self.assertEqual(self.module.fib(1), 1)
        self.assertEqual(self.module.fib(2), 1)

    def test_ordinary_fixture_inputs(self):
        expected = {0: 0, 1: 1, 2: 1, 5: 5, 10: 55}
        for idx, want in expected.items():
            with self.subTest(n=idx):
                self.assertEqual(self.module.fib(idx), want)

    def test_no_observable_mutation_or_io(self):
        with (
            patch("builtins.input", side_effect=AssertionError("unexpected input()")),
            patch("builtins.print", side_effect=AssertionError("unexpected print()")),
        ):
            first = self.module.fib(5)
            second = self.module.fib(5)
        self.assertEqual(first, 5)
        self.assertEqual(second, 5)


if __name__ == "__main__":
    unittest.main()
