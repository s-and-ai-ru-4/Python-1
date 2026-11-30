"""Regression tests for youtubedownloader.py::threading.

Protected condition (source line 9):
    `t1 = Thread(target=download)` — the Thread must be created with `target=download`
    (not None, not another function). A mutation changing this target would cause
    a started thread to silently run the wrong function.

Protected condition (source line 10):
    `t1.start()` — the thread must be started. A mutation omitting `.start()` would
    silently produce a never-started thread with no visible error.
"""
import importlib
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Install mock modules BEFORE any import of youtubedownloader
# so top-level `from pytube import YouTube` and `from tkinter import ...` succeed.
_FAKE_TK = types.ModuleType("tkinter")
_FAKE_TK.Button = MagicMock()
_FAKE_TK.Entry = MagicMock()
_FAKE_TK.Label = MagicMock()
_FAKE_TK.Tk = MagicMock()
_FAKE_TK.filedialog = MagicMock()
_FAKE_TK.messagebox = MagicMock()

_FAKE_PYTUBE = types.ModuleType("pytube")
_FAKE_PYTUBE.YouTube = MagicMock()

sys.modules.setdefault("tkinter", _FAKE_TK)
sys.modules.setdefault("pytube", _FAKE_PYTUBE)
# Remove stale cache so we get a fresh load with the stubs
sys.modules.pop("youtubedownloader", None)

import youtubedownloader as _yt_mod  # noqa: E402  (module-level after mocks)


def _fresh_mod():
    """Reload youtubedownloader with mocks still in place."""
    return importlib.reload(_yt_mod)


def test_threading_smallest_valid_input_starts_thread():
    # Precondition: youtubedownloader.py line 9 (`t1 = Thread(target=download)`),
    # line 10 (`t1.start()`). Smallest valid invocation: call threading() once.
    mod = _fresh_mod()

    with patch("youtubedownloader.Thread") as MockThread:
        mock_instance = MagicMock()
        MockThread.return_value = mock_instance

        mod.threading()

        # Assert Thread was constructed with target=download (line 9)
        MockThread.assert_called_once_with(target=mod.download)

        # Assert t1.start() was called exactly once (line 10)
        mock_instance.start.assert_called_once()


def test_threading_ordinary_input_target_is_download():
    # Precondition: youtubedownloader.py line 9 (`t1 = Thread(target=download)`).
    # The ordinary execution starts a thread targeting the `download` function, not any other.
    mod = _fresh_mod()

    with patch("youtubedownloader.Thread") as MockThread:
        mock_instance = MagicMock()
        MockThread.return_value = mock_instance

        mod.threading()

        # Verify target= keyword arg is exactly `download` (not None, not any other function)
        _, kwargs = MockThread.call_args
        assert kwargs.get("target") is mod.download, (
            f"Expected target=download, got target={kwargs.get('target')!r}"
        )


def test_threading_mutation_target_none_would_be_detected():
    # Demonstrate: if `target=download` were mutated to `target=None`,
    # the same assertion above would fail (original passes, mutant fails).
    mod = _fresh_mod()

    with patch("youtubedownloader.Thread") as MockThread:
        mock_instance = MagicMock()
        MockThread.return_value = mock_instance

        mod.threading()

        _, kwargs = MockThread.call_args
        actual_target = kwargs.get("target")

        # Original: target IS download (passes)
        assert actual_target is mod.download

        # Mutation guard: target=None would fail this
        assert actual_target is not None, (
            "Mutation guard: target=None would fail this assertion"
        )


def test_threading_start_called_once_exactly():
    # Precondition: youtubedownloader.py line 10 (`t1.start()`).
    # A mutation omitting start() or calling it twice is detected.
    mod = _fresh_mod()

    with patch("youtubedownloader.Thread") as MockThread:
        mock_instance = MagicMock()
        MockThread.return_value = mock_instance

        mod.threading()

        # Must be called exactly once (not 0, not 2)
        assert mock_instance.start.call_count == 1, (
            f"Expected start() called once, got {mock_instance.start.call_count}"
        )


def test_threading_does_not_call_download_directly():
    # Precondition: youtubedownloader.py lines 7-10. threading() must delegate to
    # Thread, not call download() inline — which would block the caller thread.
    mod = _fresh_mod()

    with patch("youtubedownloader.Thread") as MockThread, \
         patch.object(mod, "download") as mock_download:
        mock_instance = MagicMock()
        MockThread.return_value = mock_instance

        mod.threading()

        # download() must NOT be called directly by threading()
        mock_download.assert_not_called()
        # Thread must still be constructed and started
        MockThread.assert_called_once()
        mock_instance.start.assert_called_once()
