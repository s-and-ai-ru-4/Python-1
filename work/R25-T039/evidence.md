# R25-T039 evidence

- Source: `Sum of digits of a number.py`; `get_integer()` reads up to 3 inputs (`O(1)` retry cap) and parses positive decimal strings via `int()`; `addition(num)` sums decimal digits via `% 10` and `// 10` without mutating caller inputs.
- Anchors & neighbor: `addition(123) -> 6`, `addition(-784) -> 19`, neighboring `addition(124) -> 7`; `get_integer()` verified with mocked `input()` for `"0" -> 0`, `"123" -> 123`, invalid-then-valid retry, and 3-failure `None`.
- Complexity claim vs. observation: with input-size variable `d` (decimal digit count), `addition(num)` executes `O(d)` loop iterations in a unit-cost digit model and `O(d^2)` worst-case bit/word operations in CPython arbitrary-precision integer arithmetic; `get_integer()` parses in `O(d^2)` worst-case time in CPython. Empirical timings for `d = 100, 1000, 10000` (5 repetitions each, fixed seed `2601010379`, fresh inputs) are observations stored in `work/R25-T039/results.json`, not pass/fail thresholds.
- Normal test suite: added `test_sum_of_digits.py` (`python3 -m unittest test_sum_of_digits.py -v`, 4 tests passed with `input()` mocked).
- Runner command: `python3 work/R25-T039/check.py` (all fixtures, 15 measured calls each for `addition` and `get_integer`, and 4 unittest cases passed).
