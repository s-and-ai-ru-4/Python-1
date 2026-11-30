# R25-T040 evidence

- Source before change: importing `automail.py` immediately polls Gmail forever, sends replies, trashes threads, and sleeps. It iterates by numeric index and assumes every subject has at least two words. Function input/output contract and mutation are implicit; network/account effects are provided by `ezgmail`.
- The refactor separates one poll batch into `process_recent_messages()` and keeps polling in a guarded `main()`. The test replaces `ezgmail` with mocks, so no Gmail access occurs.
- Invariants checked: empty batch leaves send/trash counts zero and returns `True`; smallest valid command `"Simon says: x"` sends the exact `"I am now doing x"` reply and trashes only its thread; ENDTASK returns `False`; ordinary subjects remain safe.
- Temporary mutant: remove the semantic requirement that a Simon command contain at least one command word (accept `"Simon says:"`). The same named `assert_empty_command_is_ignored` assertion passes on production code and fails on the mutant because it sends and trashes. The mutant exists only in this runner, not production code.
- Command: `python3 work/R25-T040/check.py`; result: 3 invariant groups passed and the same named assertion rejected the mutant.
- Runtime: Python 3.14.7; `ezgmail` replaced with a local mock and no network or account actions performed.
