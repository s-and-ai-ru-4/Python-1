"""
Regression tests and boundary contract validation for Polyline.py.

Establishes and verifies:
- Source line preconditions and data anchors (polyline = [] | polyline = [])
- Smallest valid input boundary: (0, 0)
- Ordinary interior input: (150, 100)
- Boundary partition table (interior, boundary corners, and exterior points)
- Returned values vs observable mutation tested separately
- No arbitrary TypeError/RangeError policy imposed for undefined behaviors
- State transitions, clear() reset anchor, and canvas draw integration
"""

import importlib.util
import sys
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).resolve().parent / "Polyline.py"


def load_polyline_module():
    """Load Polyline module dynamically."""
    spec = importlib.util.spec_from_file_location("Polyline", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from {MODULE_PATH}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["Polyline"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(autouse=True)
def reset_polyline_state():
    """Ensure clean polyline state before and after each test."""
    mod = load_polyline_module()
    mod.clear()
    assert mod.polyline == [], "Pre-test state anchor polyline = [] failed"
    yield mod
    mod.clear()
    assert mod.polyline == [], "Post-test state anchor polyline = [] failed"


# -----------------------------------------------------------------------------
# Preconditions and Source Line Verification
# -----------------------------------------------------------------------------
def test_preconditions_source_lines():
    """Verify source lines establishing preconditions and anchors as required."""
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()

    # Anchor 1: polyline = [] initial state
    assert any(line.strip() == "polyline = []" for line in lines[:10]), (
        "Expected initial data anchor polyline = [] near line 9"
    )

    # Precondition: click function definition near line 8
    found_click_def = any("def click(pos):" in line for line in lines[10:15])
    assert found_click_def, "Expected def click(pos): near line 12"

    # Precondition: mutation behavior polyline.append(pos)
    found_append = any("polyline.append(pos)" in line for line in lines[20:30])
    assert found_append, "Expected polyline.append(pos) mutation behavior"

    # Anchor 2: polyline = [] reset state inside clear()
    found_clear_reset = any("polyline = []" in line for line in lines[30:36])
    assert found_clear_reset, "Expected reset data anchor polyline = [] in clear() near line 33"

    # Supported boundary: frame dimensions (300, 200)
    found_frame_bounds = any("300, 200" in line for line in lines[40:])
    assert found_frame_bounds, "Expected canvas boundary definition (300, 200) near line 45"


# -----------------------------------------------------------------------------
# Smallest Valid Input Boundary: (0, 0)
# -----------------------------------------------------------------------------
def test_smallest_valid_input_returned_value(reset_polyline_state):
    """
    Smallest valid input boundary: pos = (0, 0) (top-left origin).
    Precondition source line: Line 12 (click), Line 45 (canvas dimensions 300, 200).
    Expected return value: None (click is an event handler).
    """
    mod = reset_polyline_state
    literal_input = (0, 0)
    expected_return = None
    actual_return = mod.click(literal_input)
    assert actual_return is expected_return, f"Expected {expected_return}, got {actual_return}"


def test_smallest_valid_input_observable_mutation(reset_polyline_state):
    """
    Smallest valid input mutation check tested separately from return value.
    Fixture anchor: starts with polyline = [].
    Expected mutation: polyline becomes [(0, 0)], length increments from 0 to 1.
    """
    mod = reset_polyline_state
    literal_input = (0, 0)
    assert mod.polyline == [], "Data anchor 1 failed: polyline must initially be []"
    mod.click(literal_input)
    assert mod.polyline == [(0, 0)], f"Expected polyline [(0, 0)], got {mod.polyline}"
    assert len(mod.polyline) == 1, "Expected polyline length 1"


# -----------------------------------------------------------------------------
# Ordinary Interior Input: (150, 100)
# -----------------------------------------------------------------------------
def test_ordinary_input_returned_value(reset_polyline_state):
    """
    Ordinary input: pos = (150, 100) (interior center of 300x200 canvas).
    Precondition source line: Line 12, Line 45.
    Expected return value: None.
    """
    mod = reset_polyline_state
    literal_input = (150, 100)
    expected_return = None
    actual_return = mod.click(literal_input)
    assert actual_return is expected_return, f"Expected {expected_return}, got {actual_return}"


def test_ordinary_input_observable_mutation(reset_polyline_state):
    """
    Ordinary input mutation check tested separately from return value.
    Fixture anchor: starts with polyline = [].
    Expected mutation: polyline becomes [(150, 100)].
    """
    mod = reset_polyline_state
    literal_input = (150, 100)
    assert mod.polyline == []
    mod.click(literal_input)
    assert mod.polyline == [(150, 100)], f"Expected polyline [(150, 100)], got {mod.polyline}"


# -----------------------------------------------------------------------------
# Boundary Cases & Partition Testing
# -----------------------------------------------------------------------------
@pytest.mark.parametrize(
    "boundary_name,pos,expected_state",
    [
        ("top_left_origin", (0, 0), [(0, 0)]),
        ("bottom_right_max", (300, 200), [(300, 200)]),
        ("top_right_corner", (300, 0), [(300, 0)]),
        ("bottom_left_corner", (0, 200), [(0, 200)]),
        ("x_mid_y_zero", (150, 0), [(150, 0)]),
        ("x_zero_y_mid", (0, 100), [(0, 100)]),
        ("x_max_y_mid", (300, 100), [(300, 100)]),
        ("x_mid_y_max", (150, 200), [(150, 200)]),
    ],
)
def test_supported_canvas_boundaries(reset_polyline_state, boundary_name, pos, expected_state):
    """Verify all perimeter and corner boundaries of the 300x200 canvas."""
    mod = reset_polyline_state
    ret = mod.click(pos)
    assert ret is None
    assert mod.polyline == expected_state, f"Boundary {boundary_name} failed: got {mod.polyline}"


# -----------------------------------------------------------------------------
# Outside Documented Boundary (No Arbitrary Policy Imposed)
# -----------------------------------------------------------------------------
@pytest.mark.parametrize(
    "exterior_name,pos",
    [
        ("negative_x", (-1, 100)),
        ("negative_y", (150, -1)),
        ("exceed_x", (301, 100)),
        ("exceed_y", (150, 201)),
        ("negative_both", (-10, -10)),
        ("exceed_both", (400, 300)),
    ],
)
def test_exterior_boundary_no_arbitrary_rejection(reset_polyline_state, exterior_name, pos):
    """
    Requirement: 'Do not add rejection rules for behavior the source leaves undefined.
    No arbitrary TypeError/RangeError policy is imposed across unrelated functions.'
    Verifies click preserves source behavior without throwing synthetic exceptions.
    """
    mod = reset_polyline_state
    mod.click(pos)
    assert mod.polyline[-1] == pos, f"Expected {pos} appended for exterior case {exterior_name}"


# -----------------------------------------------------------------------------
# Multi-Point Accumulation and clear() Reset Anchor
# -----------------------------------------------------------------------------
def test_multiple_clicks_accumulation(reset_polyline_state):
    """Verify sequential clicks accumulate points in FIFO order."""
    mod = reset_polyline_state
    points = [(0, 0), (100, 50), (200, 150), (300, 200)]
    for pt in points:
        mod.click(pt)
    assert mod.polyline == points
    assert len(mod.polyline) == 4


def test_clear_resets_anchor(reset_polyline_state):
    """
    Verify clear() resets polyline back to source anchor 2: polyline = [].
    Precondition source line: Line 33.
    """
    mod = reset_polyline_state
    mod.click((50, 50))
    mod.click((150, 150))
    assert len(mod.polyline) == 2
    mod.clear()
    assert mod.polyline == [], "clear() must restore data anchor polyline = []"


# -----------------------------------------------------------------------------
# Canvas Drawing Integration with Mocked Canvas
# -----------------------------------------------------------------------------
class MockCanvas:
    def __init__(self):
        self.points_drawn = []
        self.lines_drawn = []

    def draw_point(self, pos, color):
        self.points_drawn.append((pos, color))

    def draw_line(self, pt1, pt2, width, color):
        self.lines_drawn.append((pt1, pt2, width, color))


def test_draw_with_single_point(reset_polyline_state):
    """Verify draw renders a point when len(polyline) == 1."""
    mod = reset_polyline_state
    mod.click((100, 100))
    canvas = MockCanvas()
    mod.draw(canvas)
    assert canvas.points_drawn == [((100, 100), "White")]
    assert canvas.lines_drawn == []


def test_draw_with_polyline_segment(reset_polyline_state):
    """Verify draw renders lines between consecutive points when len(polyline) > 1."""
    mod = reset_polyline_state
    mod.click((10, 10))
    mod.click((50, 50))
    mod.click((90, 20))
    canvas = MockCanvas()
    mod.draw(canvas)
    assert canvas.points_drawn == []
    assert len(canvas.lines_drawn) == 2
    assert canvas.lines_drawn[0] == ((10, 10), (50, 50), 2, "White")
    assert canvas.lines_drawn[1] == ((50, 50), (90, 20), 2, "White")
