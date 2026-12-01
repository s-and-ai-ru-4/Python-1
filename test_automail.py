"""Focused regression tests for automail.py with mocked ezgmail I/O."""

import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import Mock, patch

SOURCE_PATH = Path(__file__).resolve().parent / "automail.py"


class _FakeMessage:
    def __init__(self, subject: str, sender: str = "Varshith <varshith@example.com>") -> None:
        self.subject = subject
        self.sender = sender


class _FakeThread:
    def __init__(self, subject: str, sender: str = "Varshith <varshith@example.com>") -> None:
        self.messages = [_FakeMessage(subject, sender)]


def _load_automail_with_mock():
    fake_ezgmail = types.ModuleType("ezgmail")
    fake_ezgmail.recent = Mock(return_value=[])
    fake_ezgmail.send = Mock()
    fake_ezgmail._trash = Mock()
    with patch.dict(sys.modules, {"ezgmail": fake_ezgmail}):
        spec = importlib.util.spec_from_file_location("automail_under_test", SOURCE_PATH)
        module = importlib.util.module_from_spec(spec)
        assert spec is not None and spec.loader is not None
        spec.loader.exec_module(module)
    return module, fake_ezgmail


class TestAutomail(unittest.TestCase):
    """Protect Simon-says command parsing, ordering, and non-mutation invariants."""

    def test_smallest_valid_input_empty_batch(self) -> None:
        module, fake_ezgmail = _load_automail_with_mock()
        batch: list[_FakeThread] = []
        self.assertIs(module.process_recent_messages(batch), True)
        self.assertEqual(batch, [])
        self.assertEqual(fake_ezgmail.send.call_count, 0)
        self.assertEqual(fake_ezgmail._trash.call_count, 0)

    def test_ordinary_command_and_endtask_preserves_inputs(self) -> None:
        module, fake_ezgmail = _load_automail_with_mock()
        cmd_thread = _FakeThread("Simon says: x")
        end_thread = _FakeThread("ENDTASK now")
        batch = [cmd_thread, end_thread]

        keep_running = module.process_recent_messages(batch)

        self.assertIs(keep_running, False)
        self.assertEqual(len(batch), 2)
        self.assertEqual(cmd_thread.messages[0].subject, "Simon says: x")
        fake_ezgmail.send.assert_called_once_with(
            "varshith@example.com", "I am now doing x", "I am now doing x"
        )
        fake_ezgmail._trash.assert_called_once_with(cmd_thread)

    def test_protected_empty_command_is_ignored(self) -> None:
        # Protects the `len(subject_words) >= 3` guard in automail.py:
        # "Simon says:" with no command word must neither send nor trash.
        module, fake_ezgmail = _load_automail_with_mock()
        self.assertIs(module.process_recent_messages([_FakeThread("Simon says:")]), True)
        self.assertEqual(fake_ezgmail.send.call_count, 0)
        self.assertEqual(fake_ezgmail._trash.call_count, 0)

    def test_fresh_equivalent_inputs_produce_identical_effects(self) -> None:
        module_a, ez_a = _load_automail_with_mock()
        module_b, ez_b = _load_automail_with_mock()
        res_a = module_a.process_recent_messages(
            [_FakeThread("Simon says: ping"), _FakeThread("ordinary")]
        )
        res_b = module_b.process_recent_messages(
            [_FakeThread("Simon says: ping"), _FakeThread("ordinary")]
        )
        self.assertIs(res_a, res_b)
        self.assertEqual(
            [c.args for c in ez_a.send.call_args_list],
            [c.args for c in ez_b.send.call_args_list],
        )
        self.assertEqual(ez_a._trash.call_count, ez_b._trash.call_count)


if __name__ == "__main__":
    unittest.main()
