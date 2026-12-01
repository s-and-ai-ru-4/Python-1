import io
import random
import unittest
from unittest.mock import patch

import new_pattern


class TestNewPatternInvariant(unittest.TestCase):
    def test_source_anchors_and_neighbor(self):
        self.assertEqual(new_pattern.pattern(0), "")
        self.assertEqual(new_pattern.pattern(1), "@    $")
        self.assertEqual(new_pattern.pattern(2), "@@    $\n@    $$")
        self.assertEqual(new_pattern.pattern(3), "@@@    $\n@@    $$\n@    $$$")

    def test_100_bounded_cases_invariant_and_repeatability(self):
        rng = random.Random(42)
        for _ in range(100):
            n = rng.randint(0, 30)
            with patch("builtins.input", return_value=str(n)), patch("sys.stdout", new_callable=io.StringIO) as out1:
                new_pattern.main()
            with patch("builtins.input", return_value=str(n)), patch("sys.stdout", new_callable=io.StringIO) as out2:
                new_pattern.main()

            self.assertEqual(out1.getvalue(), out2.getvalue())
            output = out1.getvalue().rstrip("\n")
            if n == 0:
                self.assertEqual(output, "")
            else:
                rows = output.split("\n")
                self.assertEqual(len(rows), n)
                for k, row in enumerate(rows):
                    self.assertEqual(row, f"{'@' * (n - k)}    {'$' * (k + 1)}")


if __name__ == "__main__":
    unittest.main()
