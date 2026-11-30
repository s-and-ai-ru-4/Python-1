# Polyline drawing in codeskulptor

try:
    import simplegui
except ImportError:
    simplegui = None

# Source fixture/data anchor 1
polyline = []


def click(pos):
    """Event handler for mouse click events on the canvas.

    Contract:
    - Precondition (Line 9, Line 12): pos represents click coordinates (x, y).
    - Supported Boundary (Line 45): Canvas dimensions are width 300, height 200.
      * Smallest valid boundary: (0, 0) - top-left origin.
      * Upper valid boundary: (300, 200) - bottom-right extent.
      * Valid interior: 0 < x < 300, 0 < y < 200 (e.g. (150, 100)).
    - Result: None.
    - Mutation: Mutates global `polyline` by appending pos.
    - Data anchor: Initial state `polyline = []`. After N clicks, len(polyline) == N.
    """
    global polyline  # noqa: PLW0602
    polyline.append(pos)


def clear():
    """Clear all recorded points from the polyline."""
    global polyline
    # Source fixture/data anchor 2
    polyline = []


def draw(canvas):
    """Draw points and connecting lines on the canvas."""
    if len(polyline) == 1:
        canvas.draw_point(polyline[0], "White")
    for i in range(1, len(polyline)):
        canvas.draw_line(polyline[i - 1], polyline[i], 2, "White")


if simplegui is not None and __name__ == "__main__":
    frame = simplegui.create_frame("Echo click", 300, 200)
    frame.set_mouseclick_handler(click)
    frame.set_draw_handler(draw)
    frame.add_button("Clear", clear)
    frame.start()
