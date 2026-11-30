import builtins
import io
import runpy
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = Path(__file__).resolve().parent / "multiple_comditions.py"


class _EndOfInputs(BaseException):
    """Sentinel raised from mocked print after input exhaustion to exit while True."""


def _run_module_with_inputs(inputs, module_path=MODULE_PATH):
    """Execute multiple_comditions.py with mocked input() and captured stdout."""
    it = iter(inputs)
    exhausted = False
    buf = io.StringIO()
    real_print = builtins.print

    def fake_input(_prompt=""):
        nonlocal exhausted
        try:
            return next(it)
        except StopIteration:
            exhausted = True
            raise EOFError

    def fake_print(*args, **kwargs):
        if exhausted:
            raise _EndOfInputs()
        kwargs["file"] = buf
        return real_print(*args, **kwargs)

    with (
        patch.object(builtins, "input", side_effect=fake_input),
        patch.object(builtins, "print", side_effect=fake_print),
    ):
        try:
            runpy.run_path(str(module_path), run_name="__main__")
        except _EndOfInputs:
            pass

    return buf.getvalue()


def test_multiple_comditions_smallest_valid_input_one():
    # Precondition: multiple_comditions.py line 3 (`user = int(input(...))`),
    # line 4 (`if user == 1:`), line 5 (`print("in first if")`)
    out = _run_module_with_inputs(["1"])
    assert out == "in first if\n"


def test_multiple_comditions_ordinary_input_two():
    # Precondition: multiple_comditions.py line 6 (`elif user == 2:`),
    # line 7 (`print("in second if")`)
    out = _run_module_with_inputs(["2"])
    assert out == "in second if\n"


def test_multiple_comditions_branch_three_is_not_captured_by_two():
    # Protected condition: line 6 (`elif user == 2:`) must use exact equality `==`
    # rather than `>=`, so input "3" reaches line 8 (`elif user == 3:`) and prints "in third if".
    out = _run_module_with_inputs(["3"])
    assert out == "in third if\n"


def test_multiple_comditions_out_of_range_and_non_digit():
    # Precondition: line 10-11 (`else:` -> range message) and line 12-13 (`except:` -> digits message)
    out = _run_module_with_inputs(["4", "a"])
    assert out == "Enter numbers b/w the range of 1-3\nenter only digits\n"
