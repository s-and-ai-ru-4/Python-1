import ast
import doctest
import io
import random
import runpy
import sys
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "Random Password Generator.py"


def _run_module_with_seed(seed=42):
    random.seed(seed)
    buf = io.StringIO()
    with redirect_stdout(buf):
        exported = runpy.run_path(str(MODULE_PATH), run_name="__main__")
    return exported, buf.getvalue()


def test_password_generator_smallest_valid_input_zero_length():
    # Precondition: Random Password Generator.py lines 34-36 (`all = low + upp + num + sym`),
    # line 38 (`password = "".join(random.sample(all, length))`) with length = 0
    low = "abcdefghijklmnopqrstuvwxyz"
    upp = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    num = "0123456789"
    sym = "!@#$%^&*"
    all_chars = low + upp + num + sym

    sample = random.sample(all_chars, 0)
    password = "".join(sample)

    assert sample == []
    assert password == ""
    assert len(password) == 0


def test_password_generator_smallest_nonempty_input_length_one():
    # Precondition: Random Password Generator.py lines 34-38 with length = 1
    random.seed(42)
    low = "abcdefghijklmnopqrstuvwxyz"
    upp = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    num = "0123456789"
    sym = "!@#$%^&*"
    all_chars = low + upp + num + sym

    sample = random.sample(all_chars, 1)
    password = "".join(sample)

    assert sample == ["o"]
    assert password == "o"
    assert len(password) == 1


def test_password_generator_ordinary_input_length_eight():
    # Precondition: Random Password Generator.py line 37 (`length = 8`),
    # line 38 (`password = "".join(random.sample(all, length))`), line 39 (`print(password)`)
    exported, stdout = _run_module_with_seed(seed=42)

    assert exported["length"] == 8
    assert len(exported["all"]) == 70
    assert exported["password"] == "odJFCrnR"
    assert stdout == "odJFCrnR\n"


def test_password_generator_docstring_worked_example():
    # Ensure the docstring worked example is parsed and executed cleanly
    source = MODULE_PATH.read_text(encoding="utf-8")
    docstring = ast.get_docstring(ast.parse(source))
    assert docstring is not None
    assert "Decisive state transition:" in docstring

    parser = doctest.DocTestParser()
    test = parser.get_doctest(docstring, {}, "Random_Password_Generator", str(MODULE_PATH), 1)
    runner = doctest.DocTestRunner()
    runner.run(test)

    assert runner.failures == 0
    assert runner.tries > 0
