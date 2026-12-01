# R25-T038 evidence

- Source behavior before change: module imports `random` and immediately prints `random.randint(0, 9)`; importing triggers stdout side effects and offers no callable API, failure branch, or absent-result path.
- Refactor: exposed `generate_number() -> int` (with a total-contract docstring) and guarded the CLI print under `if __name__ == "__main__":`, preserving script output format and `[0, 9]` inclusive bounds.
- Source line establishing the precondition: `return random.randint(0, 9)` (line 13 of `Generate a random number between 0 to 9.py`), defining a total zero-argument contract over `[0, 9]` with no failure or absent-result branch; `0` is the lowest valid boundary outcome, `9` is the upper boundary, and `4` is an ordinary valid call following the boundary check.
- Normal test suite: added `test_generate_random_number.py` (`python3 -m unittest test_generate_random_number.py -v`, 3 tests passed with `random.randint` mocked).
- Runner command: `python3 work/R25-T038/check.py` (3 controlled generator checks and 3 unittest cases passed; saved to `work/R25-T038/results.json`).
- Runtime: Python 3.14.7 on macOS; standard library only.
