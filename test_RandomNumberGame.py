import itertools
import unittest
from unittest.mock import patch

import RandomNumberGame


def reference_get_players(n: int, inputs_iter) -> list[str]:
    """Independent reference: take the next n items from inputs_iter."""
    return list(itertools.islice(inputs_iter, n))


class TestGetPlayers(unittest.TestCase):
    def test_anchor_and_neighboring_input(self):
        # Source anchor: 1 player "Alice" -> ["Alice"]
        with patch("builtins.input", side_effect=["Alice"]):
            self.assertEqual(RandomNumberGame.get_players(1), ["Alice"])

        # Neighboring input: 2 players ["Alice", "Bob"]
        with patch("builtins.input", side_effect=["Alice", "Bob"]):
            self.assertEqual(RandomNumberGame.get_players(2), ["Alice", "Bob"])

    def test_twenty_small_valid_inputs_match_reference(self):
        for n in range(20):
            names = [f"Player{i}" for i in range(n)]
            expected = reference_get_players(n, iter(names))
            with patch("builtins.input", side_effect=names):
                actual = RandomNumberGame.get_players(n)
            self.assertEqual(actual, expected)

    def test_repeated_runs_fresh_inputs_consistent(self):
        for _ in range(2):
            with patch("builtins.input", side_effect=["Alice", "Bob", "Carol"]):
                self.assertEqual(RandomNumberGame.get_players(3), ["Alice", "Bob", "Carol"])


if __name__ == "__main__":
    unittest.main()
