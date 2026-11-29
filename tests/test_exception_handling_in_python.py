"""Regression tests for the IndexError contract in Exception_Handling_in_Python.py."""

import ast
import contextlib
import io
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "Exception_Handling_in_Python.py"

EXPECTED_HANDLER_STDOUT = (
    "Index of the sequence is out of range. Indexing in python starts from 0.\n"
)


def _locate_index_error_nodes() -> tuple[ast.Assign, ast.Try]:
    """Dynamically locate the `l = [1, 2, 3, 4]` assignment and `try/except IndexError` node."""
    source = SCRIPT_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(SCRIPT_PATH))

    fixture_assign: ast.Assign | None = None
    index_error_try: ast.Try | None = None

    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "l"
        ):
            fixture_assign = node
        elif isinstance(node, ast.Try) and any(
            isinstance(handler.type, ast.Name) and handler.type.id == "IndexError"
            for handler in node.handlers
        ):
            index_error_try = node

    assert fixture_assign is not None, "Expected `l = ...` assignment not found in source."
    assert index_error_try is not None, "Expected `try/except IndexError` block not found."
    return fixture_assign, index_error_try


def _run_source_index_error_block(sequence: list[int]) -> tuple[str, list[int]]:
    """Execute the source's `try/except IndexError` block in an isolated namespace."""
    _, try_node = _locate_index_error_nodes()
    module_node = ast.Module(body=[try_node], type_ignores=[])
    ast.fix_missing_locations(module_node)
    compiled = compile(module_node, filename=str(SCRIPT_PATH), mode="exec")

    namespace: dict[str, object] = {"l": sequence}
    stdout_buffer = io.StringIO()
    with contextlib.redirect_stdout(stdout_buffer):
        exec(compiled, namespace)  # noqa: S102
    return stdout_buffer.getvalue(), namespace["l"]  # type: ignore[return-value]


def test_source_lines_and_fixture_location() -> None:
    """Verify the exact source lines establishing the IndexError fixture and handler."""
    fixture_assign, try_node = _locate_index_error_nodes()
    lines = SCRIPT_PATH.read_text(encoding="utf-8").splitlines()

    assert fixture_assign.lineno == 70
    assert lines[fixture_assign.lineno - 1].strip() == "l = [1, 2, 3, 4]"

    assert try_node.lineno == 72
    assert lines[try_node.lineno - 1].strip() == "try:"
    assert lines[try_node.body[0].lineno - 1].strip() == "print(l[4])"
    assert lines[try_node.handlers[0].lineno - 1].strip() == "except IndexError:"
    assert (
        lines[try_node.handlers[0].body[0].lineno - 1].strip()
        == 'print("Index of the sequence is out of range. Indexing in python starts from 0.")'
    )


@pytest.mark.parametrize(
    ("input_list", "index", "expected_value"),
    [
        pytest.param([1], 0, 1, id="smallest_valid_input_index_0"),
        pytest.param([1, 2, 3, 4], 0, 1, id="ordinary_fixture_index_0"),
        pytest.param([1, 2, 3, 4], 1, 2, id="ordinary_fixture_index_1"),
        pytest.param([1, 2, 3, 4], 2, 3, id="ordinary_fixture_index_2"),
        pytest.param([1, 2, 3, 4], 3, 4, id="ordinary_fixture_index_3"),
        pytest.param([2, 2, 2, 2], 0, 2, id="repeated_value_boundary_index_0"),
        pytest.param([2, 2, 2, 2], 3, 2, id="repeated_value_boundary_index_3"),
    ],
)
def test_input_expected_valid_indexing_behavior(
    input_list: list[int], index: int, expected_value: int
) -> None:
    """Establish each test input's expected valid-indexing behavior (not the fixed l[4] op)."""
    sequence = list(input_list)
    actual_value = sequence[index]

    assert actual_value == expected_value
    assert sequence == input_list


@pytest.mark.parametrize(
    ("input_list", "out_of_bounds_index"),
    [
        pytest.param([1], 4, id="smallest_valid_input_index_4"),
        pytest.param([1, 2, 3, 4], 4, id="ordinary_fixture_index_4"),
        pytest.param([2, 2, 2, 2], 4, id="repeated_value_boundary_index_4"),
    ],
)
def test_boundary_access_raises_index_error(
    input_list: list[int], out_of_bounds_index: int
) -> None:
    """Explicitly verify that the underlying out-of-bounds access raises IndexError."""
    sequence = list(input_list)

    with pytest.raises(IndexError):
        _ = sequence[out_of_bounds_index]

    assert sequence == input_list


@pytest.mark.parametrize(
    "input_list",
    [
        pytest.param([1], id="smallest_valid_input"),
        pytest.param([1, 2, 3, 4], id="ordinary_fixture"),
        pytest.param([2, 2, 2, 2], id="repeated_value_boundary"),
    ],
)
def test_source_index_error_handler_output_and_immutability(
    input_list: list[int],
) -> None:
    """Verify exact exception-handler stdout and unchanged list contents for l[4]."""
    sequence = list(input_list)

    actual_output, resulting_list = _run_source_index_error_block(sequence)

    assert actual_output == EXPECTED_HANDLER_STDOUT
    assert resulting_list == input_list
    assert sequence == input_list


def test_source_index_error_block_valid_in_bounds_input() -> None:
    """Verify the source try/except IndexError block prints '5\\n' for [1, 2, 3, 4, 5] without mutating it."""
    input_list = [1, 2, 3, 4, 5]
    sequence = list(input_list)

    actual_output, resulting_list = _run_source_index_error_block(sequence)

    assert actual_output == "5\n"
    assert resulting_list == [1, 2, 3, 4, 5]
    assert sequence == [1, 2, 3, 4, 5]
