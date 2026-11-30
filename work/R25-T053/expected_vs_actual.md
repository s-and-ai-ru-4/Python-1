# Expected vs. Actual Evidence — GitHub Issue #8 (R25-T053)

**Target:** `Pomodoro (tkinter).py` (`change_background(*args)`, Lines 4, 11–17, 30–39)
**Test Suite:** `tests/test_pomodoro_change_background.py`
**Command Executed:** `python3 work/R25-T053/check.py`
**Underlying Pytest Command:** `/Users/prateeksingh/.local/bin/uv run --with pytest pytest --tb=short -v /Users/prateeksingh/Python-1/tests/test_pomodoro_change_background.py`

## Summary

- **Collected:** 15 test items
- **Result:** 15 passed in 0.05s (exit code `0`)

## Expected vs. Actual Matrix

| Test Case | Source Line(s) | Literal Input | Independent Expected Output / Behavior | Actual Observed Output / Behavior | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `test_source_lines_establishing_preconditions` | L4, L11–17, L30–39 | `Pomodoro (tkinter).py` | Exact lines for `PINK`, `bg_colors`, `change_background(*args)`, docstring (L31), and 6 `.config(bg=new_color)` calls (L34–39). | All 18 line assertions matched. | PASSED |
| `test_smallest_valid_input` | L30–39 | `bg_color_var="Pink"`, `args=()` | All 6 widgets configured with `"#e2979c"`, return `None`, `bg_colors` unchanged. | All 6 widgets received `bg="#e2979c"`, returned `None`, `bg_colors` unchanged. | PASSED |
| `test_ordinary_callback_input` | L30–39 | `bg_color_var="Green"`, `args=("Green",)` | All 6 widgets configured with `"#9bdeac"`, return `None`, `bg_colors` unchanged. | All 6 widgets received `bg="#9bdeac"`, returned `None`, `bg_colors` unchanged. | PASSED |
| `test_callback_arguments_are_ignored` | L30–33 | `bg_color_var="Green"`, `args=("Blue",)` | Reads `bg_color_var.get()` (`"Green"`), not `args` (`"Blue"`); all 6 widgets configured with `"#9bdeac"`, return `None`. | All 6 widgets received `bg="#9bdeac"`, returned `None`, `bg_colors` unchanged. | PASSED |
| `test_complete_five_color_valid_domain[pink]` | L12, L30–39 | `bg_color_var="Pink"`, `args=("Pink",)` | All 6 widgets `bg="#e2979c"`, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_complete_five_color_valid_domain[green]` | L13, L30–39 | `bg_color_var="Green"`, `args=("Green",)` | All 6 widgets `bg="#9bdeac"`, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_complete_five_color_valid_domain[blue]` | L14, L30–39 | `bg_color_var="Blue"`, `args=("Blue",)` | All 6 widgets `bg="#1f75fe"`, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_complete_five_color_valid_domain[yellow]` | L15, L30–39 | `bg_color_var="Yellow"`, `args=("Yellow",)` | All 6 widgets `bg="#ffcc00"`, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_complete_five_color_valid_domain[purple]` | L16, L30–39 | `bg_color_var="Purple"`, `args=("Purple",)` | All 6 widgets `bg="#b19cd9"`, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_unknown_color_fallback_to_pink[empty_string]` | L4, L33 | `bg_color_var=""`, `args=("",)` | Fallback to `PINK` (`"#e2979c"`) on all 6 widgets, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_unknown_color_fallback_to_pink[unsupported_color_name]` | L4, L33 | `bg_color_var="Red"`, `args=("Red",)` | Fallback to `PINK` (`"#e2979c"`) on all 6 widgets, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_unknown_color_fallback_to_pink[lowercase_case_mismatch]` | L4, L33 | `bg_color_var="pink"`, `args=("pink",)` | Fallback to `PINK` (`"#e2979c"`) on all 6 widgets, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_unknown_color_fallback_to_pink[hex_code_instead_of_name]` | L4, L33 | `bg_color_var="#e2979c"`, `args=("#e2979c",)` | Fallback to `PINK` (`"#e2979c"`) on all 6 widgets, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_unknown_color_fallback_to_pink[arbitrary_unknown_string]` | L4, L33 | `bg_color_var="Unknown"`, `args=("Unknown",)` | Fallback to `PINK` (`"#e2979c"`) on all 6 widgets, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
| `test_unknown_color_fallback_to_pink[none_value]` | L4, L33 | `bg_color_var=None`, `args=(None,)` | Fallback to `PINK` (`"#e2979c"`) on all 6 widgets, return `None`, `bg_colors` unchanged. | Matched. | PASSED |
