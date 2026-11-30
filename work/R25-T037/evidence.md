# R25-T037 evidence

- Source: `simple_calculator.py`; public functions receive two numeric arguments, return a numeric result, do not mutate inputs, and have no external I/O. The `calculator()` interactive interface is protected by the main guard.
- Worked example: `add(2, 3)` binds `x=2`, `y=3`, evaluates `2+3`, returns `5`. The neighboring case `add(2,4)` is also executable as a doctest and returns `6`.
- Anchors: add(2,3)=5, subtract(10,4)=6, multiply(3,4)=12.
- Command: `python3 work/R25-T037/check.py`.
- Result: `python3 work/R25-T037/check.py` passed 5 doctests and 4 explicit assertions.
- Runtime: Python 3.14.7; no third-party packages used.
