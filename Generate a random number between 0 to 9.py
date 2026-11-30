# Program to generate a random number between 0 and 9
"""Print one uniformly selected integer from the inclusive range 0 through 9."""

import random


def generate_number() -> int:
    """Return a random integer from 0 through 9, inclusive."""
    return random.randint(0, 9)


if __name__ == "__main__":
    print(generate_number())
