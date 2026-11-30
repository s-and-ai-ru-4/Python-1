import builtins
import importlib
import io
import os
import sys
import types
from contextlib import redirect_stdout
from unittest.mock import patch


def _run_friday_with_inputs(inputs):
    """Execute friday.py with mocked pyttsx3, os.system, and builtins.input."""
    spoken = []
    commands = []

    fake_pyttsx3 = types.ModuleType("pyttsx3")
    fake_pyttsx3.speak = lambda text: spoken.append(text)

    it = iter(inputs)

    def fake_input():
        try:
            return next(it)
        except StopIteration:
            raise EOFError

    buf = io.StringIO()
    with (
        patch.dict(sys.modules, {"pyttsx3": fake_pyttsx3}),
        patch.object(builtins, "input", side_effect=fake_input),
        patch.object(os, "system", side_effect=lambda cmd: commands.append(cmd) or 0),
        redirect_stdout(buf),
    ):
        try:
            if "friday" in sys.modules:
                importlib.reload(sys.modules["friday"])
            else:
                importlib.import_module("friday")
        except EOFError:
            pass

    return buf.getvalue(), spoken, commands


def test_friday_smallest_valid_input_empty_string():
    # Precondition: friday.py line 4 (`var = 1`), line 6 (`while var > 0:`),
    # line 9 (`x = input()`), line 10 (`"notepad" in x or "Notepad" in x` is False for "")
    stdout, spoken, commands = _run_friday_with_inputs([""])

    assert stdout == "How can I help you Sir : anything more\nHow can I help you Sir : "
    assert spoken == ["How can I help you Sir", "How can I help you Sir"]
    assert commands == []


def test_friday_ordinary_input_open_notepad():
    # Precondition: friday.py line 6 (`while var > 0:`), line 9 (`x = input()`),
    # lines 10-12 (`"notepad" in x` and `"open" in x` are both True -> lines 13-14 execute)
    stdout, spoken, commands = _run_friday_with_inputs(["open notepad"])

    assert stdout == "How can I help you Sir : anything more\nHow can I help you Sir : "
    assert spoken == [
        "How can I help you Sir",
        "Here it is , sir",
        "How can I help you Sir",
    ]
    assert commands == ["notepad"]


def test_friday_ordinary_input_unmatched_command():
    # Precondition: friday.py lines 10-12 (`"notepad"` present without `"open"`/`"run"`)
    stdout, spoken, commands = _run_friday_with_inputs(["close notepad"])

    assert stdout == "How can I help you Sir : anything more\nHow can I help you Sir : "
    assert spoken == ["How can I help you Sir", "How can I help you Sir"]
    assert commands == []


def test_friday_docstring_worked_example():
    import ast
    import doctest
    from pathlib import Path

    source = (Path(__file__).resolve().parent / "friday.py").read_text(encoding="utf-8")
    docstring = ast.get_docstring(ast.parse(source))
    assert docstring is not None

    parser = doctest.DocTestParser()
    test = parser.get_doctest(docstring, {}, "friday.__doc__", "friday.py", 1)
    runner = doctest.DocTestRunner(optionflags=doctest.NORMALIZE_WHITESPACE)
    result = runner.run(test)

    assert result.attempted > 0
    assert result.failed == 0
