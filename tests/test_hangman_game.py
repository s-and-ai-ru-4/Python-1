"""Invariant and property-based regression tests for HangMan Game.py (Issue #9 / R25-T054).

Note: HangMan_Includes.py is missing from the repository. All names used here
('A', 'BANANA', and the 120 seeded strings) are controlled test-domain inputs
with a mocked HangMan_Includes module, not verified members of a production
incl.names list.
"""

import ast
import contextlib
import io
import random
import string
import sys
import types
from pathlib import Path
from unittest.mock import patch

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "HangMan Game.py"


def _make_mock_includes() -> types.ModuleType:
    """Create a controlled mock HangMan_Includes module."""
    mock_incl = types.ModuleType("HangMan_Includes")
    mock_incl.names = ["BANANA"]  # type: ignore[attr-defined]
    mock_incl.draw = [f"DRAW_{i}" for i in range(7)]  # type: ignore[attr-defined]
    mock_incl.won = "YOU WON"  # type: ignore[attr-defined]
    mock_incl.lose = "YOU LOSE"  # type: ignore[attr-defined]
    return mock_incl


def _run_source_occurrence_and_reveal(
    script_path: Path, name: str, inp: str
) -> tuple[list[int], list[str], str]:
    """Execute the actual HangMan Game.py occurrence-search & reveal statements (lines 34-52)."""
    source = script_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(script_path))

    outer_while = next(node for node in tree.body if isinstance(node, ast.While))
    inner_while = next(node for node in outer_while.body if isinstance(node, ast.While))

    # Statements establishing t=0, indx=[], and `if inp in name: ...`
    target_stmts: list[ast.stmt] = []
    for stmt in inner_while.body:
        if isinstance(stmt, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id in {"t", "indx"} for t in stmt.targets
        ):
            target_stmts.append(stmt)
        elif (
            isinstance(stmt, ast.If)
            and isinstance(stmt.test, ast.Compare)
            and isinstance(stmt.test.left, ast.Name)
            and stmt.test.left.id == "inp"
            and len(stmt.test.comparators) == 1
            and isinstance(stmt.test.comparators[0], ast.Name)
            and stmt.test.comparators[0].id == "name"
        ):
            target_stmts.append(ast.If(test=stmt.test, body=stmt.body, orelse=[]))

    assert len(target_stmts) == 3, "Expected t=0, indx=[], and `if inp in name:` in source."

    module_node = ast.Module(body=target_stmts, type_ignores=[])
    ast.fix_missing_locations(module_node)
    compiled = compile(module_node, filename=str(script_path), mode="exec")

    result_lst = ["__ " for _ in range(len(name))]
    namespace: dict[str, object] = {
        "name": name,
        "inp": inp,
        "result_lst": result_lst,
        "result_str": "".join(result_lst),
        "inp_lst": [inp],
        "incl": _make_mock_includes(),
        "chances": 6,
    }
    stdout_buffer = io.StringIO()
    with contextlib.redirect_stdout(stdout_buffer):
        exec(compiled, namespace)  # noqa: S102

    return (
        namespace["indx"],  # type: ignore[return-value]
        namespace["result_lst"],  # type: ignore[return-value]
        namespace["result_str"],  # type: ignore[return-value]
    )


def _run_full_game_script(
    script_path: Path, chosen_name: str, scripted_inputs: list[str]
) -> tuple[str, dict[str, object]]:
    """Execute the full HangMan Game.py script with mocked I/O, random, exit, and HangMan_Includes."""
    source = script_path.read_text(encoding="utf-8")
    compiled = compile(source, filename=str(script_path), mode="exec")
    input_iter = iter(scripted_inputs)

    def fake_input(prompt: str = "") -> str:
        try:
            return next(input_iter)
        except StopIteration as exc:
            raise SystemExit("inputs exhausted") from exc

    def fake_exit(msg: object = None) -> None:
        if msg is not None:
            print(msg)
        raise SystemExit(0)

    mock_incl = _make_mock_includes()
    mock_incl.names = [chosen_name]  # type: ignore[attr-defined]

    namespace: dict[str, object] = {"__name__": "__main__"}
    stdout_buffer = io.StringIO()
    with (
        patch.dict(sys.modules, {"HangMan_Includes": mock_incl}),
        patch("random.choice", return_value=chosen_name),
        patch("builtins.input", side_effect=fake_input),
        patch("builtins.exit", side_effect=fake_exit),
        contextlib.redirect_stdout(stdout_buffer),
    ):
        with pytest.raises(SystemExit):
            exec(compiled, namespace)  # noqa: S102

    return stdout_buffer.getvalue(), namespace


def _generate_seeded_test_domain_cases() -> list[tuple[str, str]]:
    """Generate 120 bounded test-domain (name, inp) cases using fixed seed 20261130."""
    rng = random.Random(20261130)
    cases: list[tuple[str, str]] = []
    alphabet = string.ascii_uppercase[:8]
    for _ in range(120):
        length = rng.randint(1, 12)
        word = "".join(rng.choice(alphabet) for _ in range(length))
        guess_len = rng.randint(1, min(3, length))
        start = rng.randint(0, length - guess_len)
        guess = word[start : start + guess_len]
        cases.append((word, guess))
    return cases


SEEDED_CASES = _generate_seeded_test_domain_cases()


def test_smallest_valid_case_literal() -> None:
    """Smallest valid test-domain case: name='A', inp='A' reveals index 0."""
    _, result_lst, result_str = _run_source_occurrence_and_reveal(SCRIPT_PATH, "A", "A")

    assert result_lst == ["A "]
    assert result_str == "A "
    assert len(result_lst) == 1


def test_ordinary_banana_a_case_literal() -> None:
    """Ordinary test-domain case: name='BANANA', inp='A' reveals indices 1, 3, 5."""
    _, result_lst, result_str = _run_source_occurrence_and_reveal(
        SCRIPT_PATH, "BANANA", "A"
    )

    assert result_lst == ["__ ", "A ", "__ ", "A ", "__ ", "A "]
    assert result_str == "__ A __ A __ A "
    assert len(result_lst) == 6


def test_end_to_end_controlled_game_loop_and_input_tracking() -> None:
    """Run full HangMan Game.py with mocked I/O: verifies repeated-guess rejection and win."""
    stdout, namespace = _run_full_game_script(
        SCRIPT_PATH,
        chosen_name="BANANA",
        scripted_inputs=["A", "A", "Z", "B", "N", "0"],
    )

    assert namespace["inp_lst"] == ["A", "Z", "B", "N"]
    assert "__ A __ A __ A " in stdout
    assert "Already Tried" in stdout
    assert "Try Again!!!" in stdout
    assert "Tried Inputs: ('A',)" in stdout
    assert "Correct Answer: BANANA" in stdout
    assert "YOU WON" in stdout


@pytest.mark.parametrize(("name", "inp"), SEEDED_CASES)
def test_seeded_occurrence_and_reveal_invariants(name: str, inp: str) -> None:
    """120 seeded test-domain cases exercising actual HangMan Game.py reveal logic."""
    indx, result_lst, _ = _run_source_occurrence_and_reveal(SCRIPT_PATH, name, inp)

    expected_starts = [
        i for i in range(len(name) - len(inp) + 1) if name[i : i + len(inp)] == inp
    ]
    expected_revealed_positions = {
        pos for start in expected_starts for pos in range(start, start + len(inp))
    }

    assert len(result_lst) == len(name)
    for pos in range(len(name)):
        if pos in expected_revealed_positions:
            assert result_lst[pos] == name[pos] + " "
        else:
            assert result_lst[pos] == "__ "
    assert all(0 <= idx <= len(name) for idx in indx)


def test_mutation_check_fails_on_broken_copy(tmp_path: Path) -> None:
    """Mutation check: a deliberately broken copy with `t = temp.index(inp) + 1` fails."""
    broken_script = tmp_path / "HangMan_Broken.py"
    original_source = SCRIPT_PATH.read_text(encoding="utf-8")

    # Build a broken copy that restores the original non-accumulating `t = temp.index(inp) + 1` bug.
    broken_source = (
        original_source.replace(
            "                    step = temp.index(inp) + 1\n"
            "                    indx.append(t + step - 1)\n"
            "                    t += step\n"
            "                    temp = temp[step:]",
            "                    indx.append(t + temp.index(inp))\n"
            "                    t = temp.index(inp) + 1\n"
            "                    temp = temp[t:]",
        )
    )
    broken_script.write_text(broken_source, encoding="utf-8")

    _, result_lst, _ = _run_source_occurrence_and_reveal(
        broken_script, "BANANA", "A"
    )

    with pytest.raises(AssertionError):
        assert result_lst == ["__ ", "A ", "__ ", "A ", "__ ", "A "]
