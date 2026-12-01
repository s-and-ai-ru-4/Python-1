import unittest
from unittest.mock import patch

import simpleInterest


class TestSimpleInterest(unittest.TestCase):
    def test_smallest_valid_boundary(self):
        # Line 1-3: float/int inputs; smallest non-negative boundary (0.0, 0, 0.0) -> 0.0
        self.assertEqual(simpleInterest.simpleInterest(0.0, 0, 0.0), 0.0)

    def test_ordinary_input(self):
        # Line 4: (1000.0 * 2 * 5.0) / 100 == 100.0
        self.assertEqual(simpleInterest.simpleInterest(1000.0, 2, 5.0), 100.0)

    def test_single_zero_boundary(self):
        self.assertEqual(simpleInterest.simpleInterest(500.0, 0, 4.5), 0.0)
        self.assertEqual(simpleInterest.simpleInterest(0.0, 3, 4.5), 0.0)
        self.assertEqual(simpleInterest.simpleInterest(500.0, 3, 0.0), 0.0)

    def test_no_external_io_side_effects(self):
        with patch("builtins.print") as mock_print, patch("builtins.input") as mock_input:
            result = simpleInterest.simpleInterest(250.0, 4, 2.5)
        self.assertEqual(result, 25.0)
        mock_print.assert_not_called()
        mock_input.assert_not_called()


if __name__ == "__main__":
    unittest.main()
