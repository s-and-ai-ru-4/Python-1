# R25-T036 evidence

- Source: `gcd.py`; reads two integers from standard input, prints the gcd, has no function API, mutates only local script variables, no external dependencies.
- Change: renamed loop state `i` to `candidate` and used `+= 1`; divisor-search algorithm and output are unchanged.
- Inputs / expected / actual: `(54,24) → 6 → 6`; `(17,13) → 1 → 1`; `(9,9) → 9 → 9`.
- Command: `python3 work/R25-T036/check.py`; focused checks: 3.
- Runtime: Python 3.14.7; no third-party packages.
