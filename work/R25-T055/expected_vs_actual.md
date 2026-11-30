# Expected vs. Actual Evidence — GitHub Issue #10 (R25-T055)

**Target:** `Voice Command Calculator.py` (`get_operator_fn(op)`, Lines 15–29, 33–34)
**Test Suite:** `tests/test_voice_command_calculator.py`
**Command Executed:** `python3 work/R25-T055/check.py`
**Underlying Pytest Command:** `/Users/prateeksingh/.local/bin/uv run --with pytest pytest --tb=short -v /Users/prateeksingh/Python-1/tests/test_voice_command_calculator.py`

## Recorded Behavior (Before Any Implementation Changes)

- **Public input:** Operator string `op` (L15).
- **Return value:** Callable from Python's `operator` module (L16–29).
- **Mutation behavior:** Pure function; no shared-state mutation.
- **External dependencies of `get_operator_fn`:** None; uses only standard-library `operator` (L1, L17–28).
- **Module-level external dependencies excluded from tests:** `speech_recognition`, `Microphone(device_index=1)`, `Recognizer.recognize_google(audio)` (L2, L4–12, L37).
- **Source anchors:** `get_operator_fn(op)` at L15; mapping at L16–29; `op1, op2 = int(op1), int(op2)` at L33; `return get_operator_fn(oper)(op1, op2)` at L34.
- **Implementation change required:** None (`Voice Command Calculator.py` preserved unchanged).

## Summary

- **Collected:** 9 test items
- **Result:** 9 passed in 0.02s (exit code `0`)

## Expected vs. Actual Matrix

| Test Case | Literal Input | Independent Expected Output | Actual Observed Output | Status |
| :--- | :--- | :--- | :--- | :--- |
| `test_source_line_anchors_and_isolation` | `Voice Command Calculator.py` | L15 `def get_operator_fn(op):`, L16–29 dict, L33–34 `eval_binary_expr`; `co_firstlineno == 15`; `"speech_recognition" not in sys.modules` | Matched; no microphone or network executed | PASSED |
| `test_smallest_valid_case_addition` | `op="+"`, `(1, 1)` | `callable(op_fn)` is `True`; `op_fn(1, 1) == 2` | `callable` `True`; returned `2` | PASSED |
| `test_ordinary_case_divided_by` | `op="divided by"`, `(8, 2)` | `callable(op_fn)` is `True`; `op_fn(8, 2) == 4.0` (`float`) | `callable` `True`; returned `4.0` | PASSED |
| `test_repeated_calls_in_fresh_isolated_state` | `op="+"`, `(1, 1)` × 3 fresh loads | `[2, 2, 2]` | `[2, 2, 2]` | PASSED |
| `test_interleaved_divided_by_between_addition_calls` | `"+"(1,1)`, `"divided by"(8,2)`, `"+"(1,1)` | `2`, `4.0`, `2`; earlier and later `"+"` identical | `2`, `4.0`, `2`; identical | PASSED |
| `test_unknown_operator_raises_key_error[unknown]` | `op="unknown"` | Raises `KeyError` | Raised `KeyError` | PASSED |
| `test_unknown_operator_raises_key_error[/]` | `op="/"` | Raises `KeyError` | Raised `KeyError` | PASSED |
| `test_unknown_operator_raises_key_error[**]` | `op="**"` | Raises `KeyError` | Raised `KeyError` | PASSED |
| `test_unknown_operator_raises_key_error[]` | `op=""` | Raises `KeyError` | Raised `KeyError` | PASSED |
