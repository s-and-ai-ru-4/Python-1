# Program to generate a random number between 0 and 9
"""Generate a uniformly selected integer from 0 through 9.

Importing this module intentionally produces no printed result; running it as a
script prints one result through the guarded command-line entry point.
"""

import random


def generate_number() -> int:
    """Return a random integer from 0 through 9, inclusive.

    Contract note: total zero-argument function with no failure or absent-result
    branch; 0 is the lowest valid boundary outcome within inclusive bounds [0, 9].
    """
    return random.randint(0, 9)


if __name__ == "__main__":
    print(generate_number())
