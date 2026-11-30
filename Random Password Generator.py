"""Random Password Generator (`Random Password Generator.py`).

Decisive state transition:
    Combines four distinct character pools (`low`, `upp`, `num`, `sym`) into a
    single 70-character pool `all`. The decisive state transition occurs when
    `random.sample(all, length)` selects `length` distinct characters without replacement,
    which `"".join(...)` converts into the final `password` string.

Worked example (with random.seed fixed for determinism):
    >>> import random
    >>> random.seed(42)
    >>> low = "abcdefghijklmnopqrstuvwxyz"
    >>> upp = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    >>> num = "0123456789"
    >>> sym = "!@#$%^&*"
    >>> pool = low + upp + num + sym
    >>> len(pool)
    70
    >>> length = 8
    >>> sample = random.sample(pool, length)
    >>> sample
    ['o', 'd', 'J', 'F', 'C', 'r', 'n', 'R']
    >>> password = "".join(sample)
    >>> password
    'odJFCrnR'
"""

import random

low = "abcdefghijklmnopqrstuvwxyz"
upp = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
num = "0123456789"
sym = "!@#$%^&*"

all = low + upp + num + sym
length = 8
password = "".join(random.sample(all, length))
print(password)
