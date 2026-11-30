"""Repeatable verification tests for get_operator_fn in Voice Command Calculator.py (Issue #10 / R25-T055)."""

import ast
import operator
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "Voice Command Calculator.py"


def _load_isolated_get_operator_fn() -> Callable[[str], Callable[[int, int], int | float]]:
    """Extract and compile only get_operator_fn from Voice Command Calculator.py AST."""
    source = SCRIPT_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(SCRIPT_PATH))

    func_node = next(
        (
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "get_operator_fn"
        ),
        None,
    )
    assert func_node is not None, "Expected get_operator_fn definition in source."

    module_node = ast.Module(body=[func_node], type_ignores=[])
    ast.fix_missing_locations(module_node)
    compiled = compile(module_node, filename=str(SCRIPT_PATH), mode="exec")

    namespace: dict[str, object] = {"operator": operator}
    exec(compiled, namespace)  # noqa: S102
    return namespace["get_operator_fn"]  # type: ignore[return-value]


def test_source_line_anchors_and_isolation() -> None:
    """Verify exact source lines and confirm speech_recognition is not imported or executed."""
    lines = SCRIPT_PATH.read_text(encoding="utf-8").splitlines()

    assert lines[14].strip() == "def get_operator_fn(op):"
    assert lines[15].strip() == "return {"
    assert lines[28].strip() == "}[op]"
    assert lines[32].strip() == "op1, op2 = int(op1), int(op2)"
    assert lines[33].strip() == "return get_operator_fn(oper)(op1, op2)"

    fn = _load_isolated_get_operator_fn()
    assert fn.__name__ == "get_operator_fn"
    assert fn.__code__.co_firstlineno == 15
    assert fn.__code__.co_filename == str(SCRIPT_PATH)
    assert "speech_recognition" not in sys.modules


def test_smallest_valid_case_addition() -> None:
    """Smallest valid: operator '+', operands 1, 1 -> expected 2."""
    get_operator_fn = _load_isolated_get_operator_fn()

    op_fn = get_operator_fn("+")
    assert callable(op_fn)
    assert op_fn(1, 1) == 2


def test_ordinary_case_divided_by() -> None:
    """Ordinary: operator 'divided by', operands 8, 2 -> expected 4.0."""
    get_operator_fn = _load_isolated_get_operator_fn()

    op_fn = get_operator_fn("divided by")
    assert callable(op_fn)
    result = op_fn(8, 2)
    assert isinstance(result, float)
    assert result == 4.0


def test_repeated_calls_in_fresh_isolated_state() -> None:
    """Repeated calls with '+' in fresh isolated namespaces return 2 consistently."""
    results = [_load_isolated_get_operator_fn()("+")(1, 1) for _ in range(3)]
    assert results == [2, 2, 2]


def test_interleaved_divided_by_between_addition_calls() -> None:
    """Interleaving 'divided by' between two '+' calls preserves identical '+' results."""
    get_operator_fn = _load_isolated_get_operator_fn()

    first_add = get_operator_fn("+")(1, 1)
    middle_div = get_operator_fn("divided by")(8, 2)
    second_add = get_operator_fn("+")(1, 1)

    assert first_add == 2
    assert middle_div == 4.0
    assert second_add == 2
    assert first_add == second_add


@pytest.mark.parametrize("unknown_op", ["unknown", "/", "**", ""])
def test_unknown_operator_raises_key_error(unknown_op: str) -> None:
    """Invalid-input behavior: unknown operators raise KeyError."""
    get_operator_fn = _load_isolated_get_operator_fn()

    with pytest.raises(KeyError):
        get_operator_fn(unknown_op)
