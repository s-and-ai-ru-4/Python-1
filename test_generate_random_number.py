"""Focused regression tests for Generate a random number between 0 to 9.py."""

import contextlib
import importlib.util
import io
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

SOURCE_PATH = (
    Path(__file__).resolve().parent / "Generate a random number between 0 to 9.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("random_number_0_9", SOURCE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


class TestGenerateRandomNumber(unittest.TestCase):
    """Cover the silent import path and total-contract boundaries."""

    def test_import_has_no_output_then_generator_succeeds(self) -> None:
        # Line 20, if __name__ == main, keeps the CLI print absent when imported.
        # Importing is the valid empty-output path; a call remains usable after.
        stdout_buffer = io.StringIO()
        with contextlib.redirect_stdout(stdout_buffer):
            module = _load_module()
        self.assertEqual(stdout_buffer.getvalue(), "")

        with patch.object(module.random, "randint", return_value=4) as mock_randint:
            self.assertEqual(module.generate_number(), 4)
            mock_randint.assert_called_once_with(0, 9)

    def test_smallest_and_largest_boundary_results(self) -> None:
        module = _load_module()
        # Line 17, return random.randint(0, 9), establishes inclusive bounds [0, 9].
        with patch.object(module.random, "randint", return_value=0) as mock_randint:
            self.assertEqual(module.generate_number(), 0)
            mock_randint.assert_called_once_with(0, 9)

        with patch.object(module.random, "randint", return_value=9) as mock_randint:
            self.assertEqual(module.generate_number(), 9)
            mock_randint.assert_called_once_with(0, 9)

    def test_ordinary_call_succeeds_after_boundary(self) -> None:
        module = _load_module()
        with patch.object(module.random, "randint", side_effect=[0, 4]) as mock_randint:
            self.assertEqual(module.generate_number(), 0)
            self.assertEqual(module.generate_number(), 4)
            self.assertEqual(mock_randint.call_count, 2)

    def test_cli_entry_point_prints_selected_number(self) -> None:
        stdout_buffer = io.StringIO()
        with (
            patch("random.randint", return_value=7),
            contextlib.redirect_stdout(stdout_buffer),
        ):
            runpy.run_path(str(SOURCE_PATH), run_name="__main__")
        self.assertEqual(stdout_buffer.getvalue().strip(), "7")


if __name__ == "__main__":
    unittest.main()
