#!/usr/bin/env python3
"""Regression checks and a temporary semantic mutant for automail.py."""
import importlib.util
import sys
import types
from pathlib import Path
from unittest.mock import Mock

fake_ezgmail = types.ModuleType("ezgmail")
fake_ezgmail.recent = Mock(return_value=[])
fake_ezgmail.send = Mock()
fake_ezgmail._trash = Mock()
sys.modules["ezgmail"] = fake_ezgmail
source = Path(__file__).resolve().parents[2] / "automail.py"
spec = importlib.util.spec_from_file_location("automail", source)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


class Message:
    def __init__(self, subject, sender="Varshith <varshith@example.com>"):
        self.subject = subject
        self.sender = sender


class Thread:
    def __init__(self, subject, sender="Varshith <varshith@example.com>"):
        self.messages = [Message(subject, sender)]


def test_empty_input():
    assert module.process_recent_messages([]) is True
    assert fake_ezgmail.send.call_count == 0
    assert fake_ezgmail._trash.call_count == 0


def test_command_and_kill():
    command_thread = Thread("Simon says: x")
    kill_thread = Thread("ENDTASK now")
    assert module.process_recent_messages([command_thread, kill_thread]) is False
    assert fake_ezgmail.send.call_args_list[-1].args == (
        "varshith@example.com", "I am now doing x", "I am now doing x"
    )
    assert fake_ezgmail._trash.call_args_list[-1].args == (command_thread,)


def mutated_process(rec_threads):
    """Temporary plausible mutant: recognizes Simon says: plus a space token."""
    keep_running = True
    sender_pattern = module.re.compile(r"<(.*)@(.*)>")
    for thread in rec_threads:
        words = thread.messages[0].subject.split(" ")
        if len(words) >= 2 and words[:2] == ["Simon", "says:"]:
            command = words[2:]
            match = sender_pattern.search(thread.messages[0].sender)
            if match is not None:
                address = match.group(0).strip("<>")
                content = "I am now doing " + " ".join(command)
                fake_ezgmail.send(address, content, content)
                fake_ezgmail._trash(thread)
        if words and words[0] == "ENDTASK":
            keep_running = False
    return keep_running


def assert_empty_command_is_ignored(process):
    """Named regression assertion: malformed empty command has no side effects."""
    fake_ezgmail.send.reset_mock()
    fake_ezgmail._trash.reset_mock()
    result = process([Thread("Simon says:")])
    assert result is True
    assert fake_ezgmail.send.call_count == 0
    assert fake_ezgmail._trash.call_count == 0


test_empty_input()
test_command_and_kill()
assert_empty_command_is_ignored(module.process_recent_messages)
try:
    assert_empty_command_is_ignored(mutated_process)
except AssertionError:
    pass
else:
    raise AssertionError("temporary empty-command mutant escaped the named regression assertion")
assert module.process_recent_messages([Thread("ordinary subject")]) is True
print("3 invariant checks passed; temporary mutant failed the same named assertion")
