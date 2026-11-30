# R25-T038 evidence

- Source behavior before change: module imports `random` and immediately prints `random.randint(0, 9)`; import causes output. No arguments, state mutation, external I/O, failure branch, or absent-result path.
- The issue says not to invent an exception for a total contract. The implementation now exposes `generate_number()` and guards the print, making import safe and creating a direct, testable API while preserving script output format and inclusive range.
- Source line 9, `return random.randint(0, 9)`, establishes valid outputs 0 through 9. The no-argument function has no input boundary; the check uses its lowest output 0, highest output 9, and ordinary output 4. A successful 4 call follows the boundary case.
- Command: `python3 work/R25-T038/check.py`.
- Result: `python3 work/R25-T038/check.py` passed 3 controlled checks.
- Runtime: Python 3.14.7; no third-party packages used.
