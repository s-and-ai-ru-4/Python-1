"""Reference-comparison regression tests for change_background in Pomodoro (tkinter).py."""

import ast
from pathlib import Path
from unittest.mock import MagicMock

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "Pomodoro (tkinter).py"

EXPECTED_BG_COLORS = {
    "Pink": "#e2979c",
    "Green": "#9bdeac",
    "Blue": "#1f75fe",
    "Yellow": "#ffcc00",
    "Purple": "#b19cd9",
}
EXPECTED_FALLBACK_HEX = "#e2979c"
WIDGET_NAMES = ("window", "canvas", "label", "tick_label", "work_label", "break_label")


def _load_isolated_change_background(selected_color: object) -> tuple[object, dict[str, MagicMock], dict[str, str]]:
    """Extract PINK, bg_colors, and change_background from AST without importing tkinter GUI."""
    source = SCRIPT_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(SCRIPT_PATH))

    selected_nodes: list[ast.stmt] = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in {"PINK", "bg_colors"}:
                selected_nodes.append(node)
        elif isinstance(node, ast.FunctionDef) and node.name == "change_background":
            selected_nodes.append(node)

    assert len(selected_nodes) == 3, "Expected PINK, bg_colors, and change_background in source."

    module_node = ast.Module(body=selected_nodes, type_ignores=[])
    ast.fix_missing_locations(module_node)
    compiled = compile(module_node, filename=str(SCRIPT_PATH), mode="exec")

    bg_color_var = MagicMock()
    bg_color_var.get.return_value = selected_color

    widgets = {name: MagicMock(name=name) for name in WIDGET_NAMES}
    namespace: dict[str, object] = {"bg_color_var": bg_color_var, **widgets}
    exec(compiled, namespace)  # noqa: S102

    return namespace["change_background"], widgets, namespace["bg_colors"]  # type: ignore[return-value]


def test_source_lines_establishing_preconditions() -> None:
    """Verify exact source lines for PINK (L4), bg_colors (L11-17), and change_background (L30-39)."""
    lines = SCRIPT_PATH.read_text(encoding="utf-8").splitlines()

    assert lines[3].strip() == 'PINK = "#e2979c"'
    assert lines[10].strip() == "bg_colors = {"
    assert lines[11].strip() == '"Pink": "#e2979c",'
    assert lines[12].strip() == '"Green": "#9bdeac",'
    assert lines[13].strip() == '"Blue": "#1f75fe",'
    assert lines[14].strip() == '"Yellow": "#ffcc00",'
    assert lines[15].strip() == '"Purple": "#b19cd9",'
    assert lines[16].strip() == "}"

    assert lines[29].strip() == "def change_background(*args):"
    assert (
        lines[30].strip()
        == '"""Apply bg_colors[bg_color_var.get()] (ignoring *args; e.g. \'Green\' -> \'#9bdeac\') to all six widgets."""'
    )
    assert lines[31].strip() == "selected = bg_color_var.get()"
    assert lines[32].strip() == "new_color = bg_colors.get(selected, PINK)"
    assert lines[33].strip() == "window.config(bg=new_color)"
    assert lines[34].strip() == "canvas.config(bg=new_color)"
    assert lines[35].strip() == "label.config(bg=new_color)"
    assert lines[36].strip() == "tick_label.config(bg=new_color)"
    assert lines[37].strip() == "work_label.config(bg=new_color)"
    assert lines[38].strip() == "break_label.config(bg=new_color)"


def test_smallest_valid_input() -> None:
    """Smallest valid input: no *args, bg_color_var.get() == 'Pink' -> '#e2979c' on all 6 widgets."""
    fn, widgets, bg_colors = _load_isolated_change_background("Pink")

    result = fn()  # type: ignore[operator]

    assert result is None
    for name in WIDGET_NAMES:
        widgets[name].config.assert_called_once_with(bg="#e2979c")
    assert bg_colors == EXPECTED_BG_COLORS


def test_ordinary_callback_input() -> None:
    """Ordinary OptionMenu callback input: change_background('Green') with bg_color_var == 'Green'."""
    fn, widgets, bg_colors = _load_isolated_change_background("Green")

    result = fn("Green")  # type: ignore[operator]

    assert result is None
    for name in WIDGET_NAMES:
        widgets[name].config.assert_called_once_with(bg="#9bdeac")
    assert bg_colors == EXPECTED_BG_COLORS


def test_callback_arguments_are_ignored() -> None:
    """Prove change_background reads bg_color_var.get() ('Green'), not positional args ('Blue')."""
    fn, widgets, bg_colors = _load_isolated_change_background("Green")

    result = fn("Blue")  # type: ignore[operator]

    assert result is None
    for name in WIDGET_NAMES:
        widgets[name].config.assert_called_once_with(bg="#9bdeac")
    assert bg_colors == EXPECTED_BG_COLORS


@pytest.mark.parametrize(
    ("color_name", "expected_hex"),
    [
        pytest.param("Pink", "#e2979c", id="pink"),
        pytest.param("Green", "#9bdeac", id="green"),
        pytest.param("Blue", "#1f75fe", id="blue"),
        pytest.param("Yellow", "#ffcc00", id="yellow"),
        pytest.param("Purple", "#b19cd9", id="purple"),
    ],
)
def test_complete_five_color_valid_domain(color_name: str, expected_hex: str) -> None:
    """Test the complete 5-color valid domain of bg_colors."""
    fn, widgets, bg_colors = _load_isolated_change_background(color_name)

    result = fn(color_name)  # type: ignore[operator]

    assert result is None
    for name in WIDGET_NAMES:
        widgets[name].config.assert_called_once_with(bg=expected_hex)
    assert bg_colors == EXPECTED_BG_COLORS


@pytest.mark.parametrize(
    "unknown_color",
    [
        pytest.param("", id="empty_string"),
        pytest.param("Red", id="unsupported_color_name"),
        pytest.param("pink", id="lowercase_case_mismatch"),
        pytest.param("#e2979c", id="hex_code_instead_of_name"),
        pytest.param("Unknown", id="arbitrary_unknown_string"),
        pytest.param(None, id="none_value"),
    ],
)
def test_unknown_color_fallback_to_pink(unknown_color: object) -> None:
    """Documented fallback: unknown keys in bg_colors.get(selected, PINK) resolve to '#e2979c'."""
    fn, widgets, bg_colors = _load_isolated_change_background(unknown_color)

    result = fn(unknown_color)  # type: ignore[operator]

    assert result is None
    for name in WIDGET_NAMES:
        widgets[name].config.assert_called_once_with(bg=EXPECTED_FALLBACK_HEX)
    assert bg_colors == EXPECTED_BG_COLORS
