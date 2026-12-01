# R25-T040 evidence

- Source before change: importing `automail.py` immediately polls Gmail forever, sends replies, trashes threads, and sleeps, using index iteration and assuming every subject has at least two words.
- Refactor: extracted `process_recent_messages(rec_threads)` and kept the polling loop inside `main()` under `if __name__ == "__main__":`, with a comment documenting the protected `len(subject_words) >= 3` guard.
- Source preconditions: `len(subject_words) >= 3 and subject_words[:2] == ["Simon", "says:"]` (line 21), `if match is None:` (line 24), `subject_words[0] == "ENDTASK"` (line 30).
- Invariants checked: smallest valid input `[]` returns `True` with 0 sends/trashes and unmutated list; ordinary `"Simon says: x"` + `"ENDTASK now"` returns `False`, sends `"I am now doing x"`, and trashes only the command thread; fresh equivalent inputs produce identical results and call sequences.
- Temporary mutant proof: mutating `len(words) >= 3` to `len(words) >= 2` in `check.py`'s in-memory mutant causes `assert_empty_command_is_ignored` (`[Thread("Simon says:")]`) to fail because it sends an empty reply and trashes the thread, whereas production `process_recent_messages` passes. No mutant exists in `automail.py`.
- Normal test suite: added `test_automail.py` (`python3 -m unittest test_automail.py -v`, 4 tests passed with `ezgmail` mocked).
- Runner command: `python3 work/R25-T040/check.py` (3 invariant checks + 4 unittest cases passed; saved to `work/R25-T040/results.json`).
