# R25-T039 evidence

- Source: `Sum of digits of a number.py`; `get_integer()` reads input and prints retries; `addition(num)` is the pure algorithm under measurement. It returns an integer, mutates its local `num` and `Sum` only, and has no external dependency. `addition(None)` prints and exits, but is not a valid measured input.
- Independently calculated fixtures: `addition(123)=6`, `addition(-784)=19`, `addition(124)=7`.
- Input-size variable: `d`, the number of decimal digits. The loop in lines 44–47 performs one iteration per digit. In a unit-cost digit model that is O(d); with Python arbitrary-precision integers, `% 10` and `// 10` operate on a shrinking multiword integer each iteration, so bit/word cost can grow quadratically in `d` (roughly O(d²)). The timings are observations, not pass/fail thresholds.
- The runner uses a fixed seed, three increasing digit lengths, five repetitions each, verifies outputs outside and after timed calls, and reports median and range. Only `addition(value)` is timed.
- Command: `python3 work/R25-T039/check.py`; detailed values are emitted to `results.json`.
- Runtime: Python 3.14.7 on macOS 27.2.1 arm64. Fixtures and all 15 measured calls passed. Medians: 100 digits 7,250 ns (range 7,084–8,041); 1,000 digits 387,709 ns (387,500–393,083); 10,000 digits 35,238,917 ns (35,205,417–35,701,416). These are one-run observations, not thresholds.
