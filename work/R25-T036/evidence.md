# R25-T036 evidence

- Source: `gcd.py`; reads two integers from standard input (`input()`), prints the formatted GCD, has no function API, mutates only local script variables (`a`, `b`, `candidate`, `gcd`), and has no external dependencies.
- Change: renamed loop state `i` to `candidate` and used `candidate += 1`; divisor-search algorithm (`while candidate <= a and candidate <= b`), zero handling (`gcd = -1` when either input is `0`), and output format are unchanged.
- Regression tests: added `test_gcd.py` using `unittest` with `builtins.input` mocked and `stdout` captured (`runpy.run_path` invokes only `gcd.py`).
- Inputs / expected / actual: `(54, 24) -> 6 -> 6`; `(17, 13) -> 1 -> 1`; `(9, 9) -> 9 -> 9`.
- Native check command: `python3 -m unittest test_gcd.py -v` (5 tests passed).
- Runner command: `python3 work/R25-T036/check.py` (3 fixture checks + 5 unittest cases passed; saved to `work/R25-T036/results.json`).
- Runtime: Python 3.14.7 on macOS; standard library only.
