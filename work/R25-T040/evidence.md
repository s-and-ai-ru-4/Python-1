# R25-T040 evidence

- Source before change: importing `automail.py` immediately polls Gmail forever, sends replies, trashes threads, and sleeps. It iterates by numeric index and assumes every subject has at least two words. Function input/output contract and mutation are implicit; network/account effects are provided by `ezgmail`.
- The refactor separates one poll batch into `process_recent_messages()` and keeps polling in a guarded `main()`. The test replaces `ezgmail` with mocks, so no Gmail access occurs.
- Invariants checked: empty input leaves send/trash counts zero and returns `True`; a Simon command sends the exact reply and trashes only its thread; ENDTASK returns `False`; ordinary subjects remain safe.
- Temporary mutant: remove the semantic requirement that a Simon command contain at least one command word (accept `"Simon says:"`). The empty-command case differs and the regression assertions identify the undesired send/trash. The mutant exists only in this runner, not production code.
- Command: `python3 work/R25-T040/check.py`; result: 2 invariant groups passed and the temporary mutant was detected.
- Runtime: Python 3.14.7; `ezgmail` replaced with a local mock and no network or account actions performed.
