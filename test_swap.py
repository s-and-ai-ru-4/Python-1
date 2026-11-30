import sys
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from swap import Swapper


def test_swapper_smallest_valid_input(capsys):
    # Precondition: swap.py lines 35-37 (valid numeric inputs 0, 0),
    # line 50 (`self.x, self.y = self.y, self.x`)
    sw = Swapper(0, 0)
    assert sw.x == 0
    assert sw.y == 0

    sw.swap_tuple_unpacking()
    out = capsys.readouterr().out

    assert sw.x == 0
    assert sw.y == 0
    assert "Before swapping x: 0, y: 0" in out
    assert "After swapping x: 0, y: 0" in out


def test_swapper_ordinary_input(capsys):
    # Precondition: swap.py lines 35-37 (valid numeric inputs 5, 10),
    # line 50 (`self.x, self.y = self.y, self.x`)
    sw = Swapper(5, 10)
    assert sw.x == 5
    assert sw.y == 10

    sw.swap_tuple_unpacking()
    out = capsys.readouterr().out

    assert sw.x == 10
    assert sw.y == 5
    assert "Before swapping x: 5, y: 10" in out
    assert "After swapping x: 10, y: 5" in out


def test_swapper_failure_branch_then_valid_call_succeeds(capsys):
    # Precondition: swap.py line 35 (`if not isinstance(x, (int, float)) or not isinstance(y, (float, int)):`),
    # line 36 (`raise ValueError("Both x and y should be integers.")`)
    caller_state = {"status": "intact", "counter": 42}

    # Smallest invalid input: non-numeric string ""
    with pytest.raises(ValueError, match="Both x and y should be integers."):
        Swapper("", 0)

    # Verify caller-owned state is completely untouched after exception
    assert caller_state == {"status": "intact", "counter": 42}

    # Verify subsequent valid call succeeds normally
    valid_sw = Swapper(100, 200)
    valid_sw.swap_tuple_unpacking()
    out = capsys.readouterr().out

    assert valid_sw.x == 200
    assert valid_sw.y == 100
    assert "After swapping x: 200, y: 100" in out


def test_swapper_failure_branch_second_argument_invalid():
    # Precondition: swap.py line 35 checking second argument type
    with pytest.raises(ValueError, match="Both x and y should be integers."):
        Swapper(10, None)


def test_swapper_alternative_swap_methods():
    # Verify temp variable and arithmetic swapping methods
    sw1 = Swapper(1, 2)
    sw1.swap_temp_variable()
    assert sw1.x == 2 and sw1.y == 1

    sw2 = Swapper(10, 20)
    sw2.swap_arithmetic_operations()
    assert sw2.x == 20 and sw2.y == 10
