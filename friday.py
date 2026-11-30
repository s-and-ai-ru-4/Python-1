"""Interactive voice-prompt loop (`friday.py`) that launches Notepad on matching commands.

Decisive state transition:
    On each iteration of ``while var > 0``, ``x = input()`` is checked for both a
    target (``"notepad"``/``"Notepad"``) and an action verb
    (``"open"``/``"run"``/``"Open"``/``"Run"``). Only when both conditions hold does
    execution enter the launch branch (speaking ``"Here it is , sir"`` and calling
    ``os.system("notepad")``) before printing ``"anything more"``.

Worked example (with external I/O mocked):
    >>> import builtins, os, runpy, sys, types
    >>> from unittest.mock import patch
    >>> spoken, commands = [], []
    >>> fake_pyttsx3 = types.ModuleType("pyttsx3")
    >>> fake_pyttsx3.speak = lambda msg: spoken.append(msg)
    >>> inputs = iter(["open notepad"])
    >>> def fake_input():
    ...     try:
    ...         return next(inputs)
    ...     except StopIteration:
    ...         raise EOFError
    >>> with (
    ...     patch.dict(sys.modules, {"pyttsx3": fake_pyttsx3}),
    ...     patch.object(builtins, "input", side_effect=fake_input),
    ...     patch.object(os, "system", side_effect=lambda c: commands.append(c) or 0),
    ... ):
    ...     try:
    ...         runpy.run_module("friday", run_name="__main__")
    ...     except EOFError:
    ...         pass
    How can I help you Sir : anything more
    How can I help you Sir : 
    >>> spoken
    ['How can I help you Sir', 'Here it is , sir', 'How can I help you Sir']
    >>> commands
    ['notepad']
"""

import pyttsx3
import os

var = 1

while var > 0:
    pyttsx3.speak("How can I help you Sir")
    print("How can I help you Sir : ", end="")
    x = input()
    if (("notepad" in x) or ("Notepad" in x)) and (
        ("open" in x) or ("run" in x) or ("Open" in x) or ("Run" in x)
    ):
        pyttsx3.speak("Here it is , sir")
        os.system("notepad")
    print("anything more")
