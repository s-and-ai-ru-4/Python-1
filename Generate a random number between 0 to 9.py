# Program to generate a random number between 0 and 9
"""Print one uniformly selected integer from the inclusive range 0 through 9."""

import random


def generate_number() -> int:
    """Return a random integer from 0 through 9, inclusive.

    Contract note: total zero-argument function with no failure or absent-result
    branch; 0 is the lowest valid boundary outcome within inclusive bounds [0, 9].
    """
    return random.randint(0, 9)


if __name__ == "__main__":
    print(generate_number())
