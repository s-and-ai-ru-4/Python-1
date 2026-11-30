import builtins
import importlib
import io
import sys
from contextlib import redirect_stdout
from unittest.mock import patch


def _run_totaldigits(raw_input):
    """Import/reload totaldigits.py with mocked input() and captured stdout."""
    buf = io.StringIO()
    with patch.object(builtins, "input", return_value=raw_input), redirect_stdout(buf):
        if "totaldigits" in sys.modules:
            mod = importlib.reload(sys.modules["totaldigits"])
        else:
            mod = importlib.import_module("totaldigits")
    return mod.N, mod.count, buf.getvalue()


def test_totaldigits_smallest_valid_input_zero():
    # Precondition: totaldigits.py line 3 (`N = int(input("Enter The number"))`),
    # line 4 (`count = len(str(N))`), line 6 (`print(count)`)
    n_val, count, stdout = _run_totaldigits("0")

    assert n_val == 0
    assert count == 1
    assert stdout == "1\n"


def test_totaldigits_ordinary_input_with_leading_zeros():
    # Precondition: totaldigits.py line 3 (`int(...)` strips leading zeros),
    # line 4 (`count = len(str(N))`), line 6 (`print(count)`)
    n_val, count, stdout = _run_totaldigits("0012345")

    assert n_val == 12345
    assert count == 5
    assert stdout == "5\n"


def test_totaldigits_large_integer_representative():
    # Precondition: totaldigits.py lines 3-6 for a 100-digit integer
    raw = "9" + "0" * 99
    n_val, count, stdout = _run_totaldigits(raw)

    assert n_val == 10**99 * 9
    assert count == 100
    assert stdout == "100\n"
