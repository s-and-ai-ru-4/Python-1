import builtins
import importlib
import io
import sys
from contextlib import redirect_stdout
from unittest.mock import patch


def _load_string_rotation():
    """Import string_rotation with top-level input/print mocked."""
    with patch.object(builtins, "input", return_value=""), redirect_stdout(io.StringIO()):
        if "string_rotation" in sys.modules:
            return importlib.reload(sys.modules["string_rotation"])
        return importlib.import_module("string_rotation")


def test_rotate_smallest_valid_input_empty_string(capsys):
    # Precondition: string_rotation.py line 9 (`if len(a) == 0:`) and line 10 (`return print([])`)
    mod = _load_string_rotation()
    capsys.readouterr()

    result = mod.rotate("")
    captured = capsys.readouterr()

    assert result is None
    assert captured.out == "[]\n"


def test_rotate_ordinary_input_tie(capsys):
    # Precondition: string_rotation.py line 8 (`a = list(n)`), line 9 (`len(a) == 0` is False),
    # line 11 (`l = []`), and line 12 (`for i in range(1, len(a) + 1):`)
    mod = _load_string_rotation()
    capsys.readouterr()

    result = mod.rotate("Tie")
    captured = capsys.readouterr()

    assert result is None
    assert captured.out == "['ieT', 'eTi', 'Tie']\n"


def test_rotate_single_character(capsys):
    # Precondition: string_rotation.py line 9 (`len(a) == 0` is False), line 11 (`l = []`)
    mod = _load_string_rotation()
    capsys.readouterr()

    result = mod.rotate("a")
    captured = capsys.readouterr()

    assert result is None
    assert captured.out == "['a']\n"


def test_rotate_two_characters(capsys):
    # Precondition: string_rotation.py line 9 (`len(a) == 0` is False), line 11 (`l = []`)
    mod = _load_string_rotation()
    capsys.readouterr()

    result = mod.rotate("ab")
    captured = capsys.readouterr()

    assert result is None
    assert captured.out == "['ba', 'ab']\n"


def test_rotate_does_not_mutate_input_list(capsys):
    # Precondition: string_rotation.py line 8 (`a = list(n)`) copies caller-owned sequence
    mod = _load_string_rotation()
    capsys.readouterr()

    original = ["x", "y", "z"]
    result = mod.rotate(original)
    captured = capsys.readouterr()

    assert result is None
    assert original == ["x", "y", "z"]
    assert captured.out == "['yzx', 'zxy', 'xyz']\n"
