# Expected vs. Actual Evidence — GitHub Issue #6 (R25-T051)

**Target:** `Exception_Handling_in_Python.py` (Lines 68–76)  
**Test Suite:** `tests/test_exception_handling_in_python.py`  
**Command Executed:** `python3 work/R25-T051/check.py`  
**Underlying Pytest Command:** `/Users/prateeksingh/.local/bin/uv run --with pytest pytest --tb=short -v /Users/prateeksingh/Python-1/tests/test_exception_handling_in_python.py`

## Summary

- **Collected:** 15 test items
- **Result:** 15 passed in 0.02s (exit code `0`)

## Expected vs. Actual Matrix

| Test Case | Literal Input | Independent Expected Output / Behavior | Actual Observed Output / Behavior | Status |
| :--- | :--- | :--- | :--- | :--- |
| `test_source_lines_and_fixture_location` | `Exception_Handling_in_Python.py` | L70: `l = [1, 2, 3, 4]`; L72: `try:`; L73: `print(l[4])`; L75: `except IndexError:`; L76: `print("Index of the sequence is out of range. Indexing in python starts from 0.")` | Exact lines and statements matched via AST and line lookup. | PASSED |
| `test_input_expected_valid_indexing_behavior[smallest_valid_input_index_0]` | `[1]`, index `0` | Returns `1`; list remains `[1]` | Returned `1`; list remained `[1]` | PASSED |
| `test_input_expected_valid_indexing_behavior[ordinary_fixture_index_0..3]` | `[1, 2, 3, 4]`, indices `0..3` | Returns `1, 2, 3, 4`; list remains `[1, 2, 3, 4]` | Returned `1, 2, 3, 4`; list remained `[1, 2, 3, 4]` | PASSED |
| `test_input_expected_valid_indexing_behavior[repeated_value_boundary_index_0,3]` | `[2, 2, 2, 2]`, indices `0, 3` | Returns `2, 2`; list remains `[2, 2, 2, 2]` | Returned `2, 2`; list remained `[2, 2, 2, 2]` | PASSED |
| `test_boundary_access_raises_index_error[smallest_valid_input_index_4]` | `[1]`, index `4` | Raises `IndexError`; list remains `[1]` | Raised `IndexError`; list remained `[1]` | PASSED |
| `test_boundary_access_raises_index_error[ordinary_fixture_index_4]` | `[1, 2, 3, 4]`, index `4` | Raises `IndexError`; list remains `[1, 2, 3, 4]` | Raised `IndexError`; list remained `[1, 2, 3, 4]` | PASSED |
| `test_boundary_access_raises_index_error[repeated_value_boundary_index_4]` | `[2, 2, 2, 2]`, index `4` | Raises `IndexError`; list remains `[2, 2, 2, 2]` | Raised `IndexError`; list remained `[2, 2, 2, 2]` | PASSED |
| `test_source_index_error_handler_output_and_immutability[smallest_valid_input]` | `[1]` via source `try/except` | `stdout == "Index of the sequence is out of range. Indexing in python starts from 0.\n"`; list remains `[1]` | Exact stdout matched; list remained `[1]` | PASSED |
| `test_source_index_error_handler_output_and_immutability[ordinary_fixture]` | `[1, 2, 3, 4]` via source `try/except` | `stdout == "Index of the sequence is out of range. Indexing in python starts from 0.\n"`; list remains `[1, 2, 3, 4]` | Exact stdout matched; list remained `[1, 2, 3, 4]` | PASSED |
| `test_source_index_error_handler_output_and_immutability[repeated_value_boundary]` | `[2, 2, 2, 2]` via source `try/except` | `stdout == "Index of the sequence is out of range. Indexing in python starts from 0.\n"`; list remains `[2, 2, 2, 2]` | Exact stdout matched; list remained `[2, 2, 2, 2]` | PASSED |
| `test_source_index_error_block_valid_in_bounds_input` | `[1, 2, 3, 4, 5]` via source `try/except` | `stdout == "5\n"`; list remains `[1, 2, 3, 4, 5]` | Exact stdout `"5\n"` matched; list remained `[1, 2, 3, 4, 5]` | PASSED |
