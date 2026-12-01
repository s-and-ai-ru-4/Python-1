# R25-T037 evidence

- Source: `simple_calculator.py`; `add`, `subtract`, `multiply`, `divide` take two numeric arguments, return a numeric result, do not mutate inputs, and perform no external I/O. Interactive `calculator()` is guarded under `if __name__ == "__main__":`.
- Worked example: `add(2, 3)` binds `x = 2`, `y = 3`, evaluates the decisive addition `x + y` (`2 + 3`), and returns `5`. Derived neighboring supported input `add(2, 4)` independently evaluates `2 + 4` and returns `6`.
- Anchors: `add(2, 3) -> 5`, `subtract(10, 4) -> 6`, `multiply(3, 4) -> 12`, neighboring `add(2, 4) -> 6`.
- Normal test suite: added `test_simple_calculator.py` (`python3 -m unittest test_simple_calculator.py -v`, 3 tests passed).
- Runner command: `python3 work/R25-T037/check.py` (7 doctests, 4 explicit assertions, and 3 unittest cases passed; saved to `work/R25-T037/results.json`).
- Runtime: Python 3.14.7 on macOS; standard library only.
