import importlib.util
import sys
import types
from pathlib import Path
from unittest.mock import patch

import pytest

MODULE_PATH = Path(__file__).resolve().parent / "Secret message generator GUI by tkinter.py"


class _FakeStringVar:
    def __init__(self, value=""):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value


class _FakeWidget:
    def __init__(self, *args, **kwargs):
        pass

    def place(self, *args, **kwargs):
        pass

    def geometry(self, *args, **kwargs):
        pass

    def title(self, *args, **kwargs):
        pass

    def mainloop(self):
        pass


def _load_secret_message_module():
    """Load Secret message generator GUI by tkinter.py with tkinter mocked."""
    fake_tk = types.ModuleType("tkinter")
    fake_tk.Tk = _FakeWidget
    fake_tk.StringVar = _FakeStringVar
    fake_tk.Label = _FakeWidget
    fake_tk.Entry = _FakeWidget
    fake_tk.Button = _FakeWidget

    spec = importlib.util.spec_from_file_location("secret_message_gui", MODULE_PATH)
    mod = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"tkinter": fake_tk}):
        spec.loader.exec_module(mod)
    return mod


def test_show1_smallest_valid_input_empty_string():
    # Precondition: Secret message generator GUI by tkinter.py line 60 (`data1 = name1.get()`),
    # line 117 (`for x in data1:` runs 0 iterations for ""), line 119-121
    mod = _load_secret_message_module()
    mod.name1.set("")

    result = mod.show1()

    assert result is None
    assert mod.name1.get() == ""
    assert mod.result1.get() == "SECRET MESSAGE IS:-\n"


def test_show1_ordinary_input_abc():
    # Precondition: Secret message generator GUI by tkinter.py line 60 (`data1 = name1.get()`),
    # lines 61-115 (`codes` maps 'a'->'z', 'b'->'a', 'c'->'b'), lines 117-121
    mod = _load_secret_message_module()
    mod.name1.set("abc")

    result = mod.show1()

    assert result is None
    assert mod.name1.get() == ""
    assert mod.result1.get() == "SECRET MESSAGE IS:-\nzab"


def test_show1_failure_branch_unsupported_char_then_valid_call_succeeds():
    # Precondition: Secret message generator GUI by tkinter.py line 123 (`lol1 = lol1 + codes[x]`)
    # raises KeyError for any character not in `codes` (e.g. "1"); lines 124-125 do not run.
    mod = _load_secret_message_module()
    mod.result1.set("PRIOR")
    mod.name1.set("1")

    with pytest.raises(KeyError, match="1"):
        mod.show1()

    # Caller-owned state remains intact after failure
    assert mod.name1.get() == "1"
    assert mod.result1.get() == "PRIOR"

    # Subsequent ordinary valid call still succeeds
    mod.name1.set("Tie")
    result = mod.show1()
    assert result is None
    assert mod.name1.get() == ""
    assert mod.result1.get() == "SECRET MESSAGE IS:-\nShd"
