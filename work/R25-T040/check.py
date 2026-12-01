#!/usr/bin/env python3
"""Regression checks, source precondition verification, and temporary mutant proof for automail.py."""
import importlib.util
import json
import platform
import re
import subprocess
import sys
import types
from pathlib import Path
from unittest.mock import Mock, patch

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
source = REPO_ROOT / "automail.py"
source_lines = source.read_text(encoding="utf-8").splitlines()

precondition_lines = {
    "command_guard": next(
        i for i, line in enumerate(source_lines, start=1)
        if 'len(subject_words) >= 3 and subject_words[:2] == ["Simon", "says:"]' in line
    ),
    "sender_match_guard": next(
        i for i, line in enumerate(source_lines, start=1) if "if match is None:" in line
    ),
    "endtask_guard": next(
        i for i, line in enumerate(source_lines, start=1) if 'subject_words[0] == "ENDTASK"' in line
    ),
}

fake_ezgmail = types.ModuleType("ezgmail")
fake_ezgmail.recent = Mock(return_value=[])
fake_ezgmail.send = Mock()
fake_ezgmail._trash = Mock()
with patch.dict(sys.modules, {"ezgmail": fake_ezgmail}):
    spec = importlib.util.spec_from_file_location("automail", source)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)


class Message:
    def __init__(self, subject: str, sender: str = "Varshith <varshith@example.com>") -> None:
        self.subject = subject
        self.sender = sender


class Thread:
    def __init__(self, subject: str, sender: str = "Varshith <varshith@example.com>") -> None:
        self.messages = [Message(subject, sender)]


def test_empty_input() -> dict[str, object]:
    fake_ezgmail.send.reset_mock()
    fake_ezgmail._trash.reset_mock()
    batch: list[Thread] = []
    result = module.process_recent_messages(batch)
    assert result is True
    assert batch == []
    assert fake_ezgmail.send.call_count == 0
    assert fake_ezgmail._trash.call_count == 0
    return {"case": "smallest_valid_empty_batch", "expected": True, "actual": result}


def test_command_and_kill() -> dict[str, object]:
    fake_ezgmail.send.reset_mock()
    fake_ezgmail._trash.reset_mock()
    command_thread = Thread("Simon says: x")
    kill_thread = Thread("ENDTASK now")
    batch = [command_thread, kill_thread]
    result = module.process_recent_messages(batch)
    assert result is False
    assert batch == [command_thread, kill_thread]
    assert command_thread.messages[0].subject == "Simon says: x"
    assert fake_ezgmail.send.call_args_list[-1].args == (
        "varshith@example.com", "I am now doing x", "I am now doing x"
    )
    assert fake_ezgmail._trash.call_args_list[-1].args == (command_thread,)
    return {
        "case": "ordinary_command_and_kill",
        "expected": {"keep_running": False, "reply": "I am now doing x"},
        "actual": {"keep_running": result, "reply": fake_ezgmail.send.call_args_list[-1].args[1]},
    }


def test_fresh_equivalent_inputs() -> dict[str, object]:
    outputs = []
    for _ in range(2):
        fake_ezgmail.send.reset_mock()
        fake_ezgmail._trash.reset_mock()
        res = module.process_recent_messages([Thread("Simon says: status"), Thread("ordinary subject")])
        outputs.append((res, [c.args for c in fake_ezgmail.send.call_args_list], fake_ezgmail._trash.call_count))
    assert outputs[0] == outputs[1] == (
        True,
        [("varshith@example.com", "I am now doing status", "I am now doing status")],
        1,
    )
    return {"case": "fresh_equivalent_inputs", "expected_equal": True, "actual_equal": True}


def mutated_process(rec_threads):
    """Temporary one-line mutant: replaces `len(words) >= 3` with `len(words) >= 2`."""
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


def assert_empty_command_is_ignored(process) -> None:
    """Named regression assertion: malformed empty command has no side effects."""
    fake_ezgmail.send.reset_mock()
    fake_ezgmail._trash.reset_mock()
    result = process([Thread("Simon says:")])
    assert result is True
    assert fake_ezgmail.send.call_count == 0
    assert fake_ezgmail._trash.call_count == 0


checks = [
    test_empty_input(),
    test_command_and_kill(),
    test_fresh_equivalent_inputs(),
]
assert_empty_command_is_ignored(module.process_recent_messages)
mutant_caught = False
try:
    assert_empty_command_is_ignored(mutated_process)
except AssertionError:
    mutant_caught = True
assert mutant_caught, "temporary empty-command mutant escaped the named regression assertion"

cmd = [sys.executable, "-m", "unittest", "test_automail.py", "-v"]
proc = subprocess.run(cmd, cwd=str(REPO_ROOT), text=True, capture_output=True)
if proc.returncode != 0:
    raise RuntimeError(f"Native test failed (exit {proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
combined = proc.stdout + "\n" + proc.stderr
match = re.search(r"Ran (\d+) tests?", combined)
test_count = int(match.group(1)) if match else 0
assert test_count > 0, f"Expected nonzero test count, got output:\n{combined}"

evidence = {
    "task": "R25-T040",
    "target": "automail.py",
    "precondition_source_lines": precondition_lines,
    "invariant_checks": checks,
    "mutant_check": {
        "assertion": "assert_empty_command_is_ignored",
        "original_passed": True,
        "mutant_caught": mutant_caught,
    },
    "native_tests": {
        "command": " ".join(cmd),
        "test_count": test_count,
        "returncode": proc.returncode,
    },
    "tool_versions": {
        "python": sys.version,
        "platform": platform.platform(),
    },
}
(OUT_DIR / "results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
print(f"{len(checks)} invariant checks and {test_count} unittest cases passed; temporary mutant failed the same named assertion")
