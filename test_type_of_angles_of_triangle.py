import builtins
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import Type_of_angles_of_triangle as tat


def _run_angle_type_with_inputs(inputs):
    it = iter(inputs)

    def fake_input(_prompt=""):
        return next(it)

    buf = io.StringIO()
    with patch.object(builtins, "input", side_effect=fake_input), redirect_stdout(buf):
        ret = tat.angle_type()
    return ret, buf.getvalue()


def test_angle_type_smallest_valid_input_acute():
    # Precondition: Type_of_angles_of_triangle.py line 6 (`angles = []`),
    # lines 8-12 (`myDict`), lines 20, 32, 44 (all angles in (0, 180)),
    # line 54 (sum == 180), line 64 (`angle1 < 90 and angle2 < 90 and angle3 < 90`)
    ret, out = _run_angle_type_with_inputs(["60", "60", "60"])

    assert ret is None
    assert "You have entered : [60, 60, 60]" in out
    assert "Acute Angle Triangle" in out


def test_angle_type_ordinary_input_right():
    # Precondition: Type_of_angles_of_triangle.py line 54 (sum == 180),
    # line 61 (`angle1 == 90 or angle2 == 90 or angle3 == 90`)
    ret, out = _run_angle_type_with_inputs(["90", "45", "45"])

    assert ret is None
    assert "You have entered : [90, 45, 45]" in out
    assert "Right Angle Triangle" in out


def test_angle_type_ordinary_input_obtuse():
    # Precondition: Type_of_angles_of_triangle.py line 54 (sum == 180),
    # line 67 (`angle1 > 90 or angle2 > 90 or angle3 > 90`)
    ret, out = _run_angle_type_with_inputs(["120", "30", "30"])

    assert ret is None
    assert "You have entered : [120, 30, 30]" in out
    assert "Obtuse Angle triangle" in out


def test_angle_type_invalid_sum_returns_minus_one():
    # Precondition: Type_of_angles_of_triangle.py line 55
    # (`if sum_of_angles > 180 or sum_of_angles < 180:`) returns -1
    ret, out = _run_angle_type_with_inputs(["50", "50", "50"])

    assert ret == -1
    assert "It is not a triangle!Please enter valid angles." in out


def test_angle_type_reentry_prompt_when_angle_exceeds_180():
    # Precondition: Type_of_angles_of_triangle.py lines 24-26 prompt reentry on invalid angle
    ret, out = _run_angle_type_with_inputs(["200", "60", "60", "60"])

    assert ret is None
    assert "Please enter a value less than 180°" in out
    assert "Acute Angle Triangle" in out
