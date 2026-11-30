# Expected vs. Actual Evidence — GitHub Issue #9 (R25-T054)

**Target:** `HangMan Game.py` (Lines 26–52)
**Test Suite:** `tests/test_hangman_game.py`
**Command Executed:** `python3 work/R25-T054/check.py`
**Underlying Pytest Command:** `/Users/prateeksingh/.local/bin/uv run --with pytest pytest --tb=short -v /Users/prateeksingh/Python-1/tests/test_hangman_game.py`

> **Test-Domain Note:** `HangMan_Includes.py` is missing from the repository. `"A"`, `"BANANA"`, and all 120 seeded inputs are controlled test-domain inputs with a mocked `HangMan_Includes` module, not verified members of a production `incl.names` list.

## Baseline (Before Fix)

- **Collected:** 124 items
- **Result:** `8 failed, 116 passed in 0.11s` (exit code `1`)
- **Failed cases:**
  - `test_ordinary_banana_a_case_literal`: `result_lst` was `['__ ', 'A ', '__ ', 'A ', '__ ', '__ ']` instead of `['__ ', 'A ', '__ ', 'A ', '__ ', 'A ']`.
  - `test_end_to_end_controlled_game_loop_and_input_tracking`: `'__ A __ A __ A '` absent from stdout (got `'__ A __ A __ __ '`).
  - 6 seeded cases with 3+ occurrences (`ACAFAGEBB-A`, `DDEBBFBHE-B`, `FHFHAFB-F`, `CCFEDHAECCDG-C`, `GFEBBBBC-B`, `DBFCCCGADFFC-F`).

## Post-Fix Verification

- **Collected:** 124 items
- **Result:** `124 passed in 0.09s` (exit code `0`)

| Test Group | Literal / Seeded Input | Independent Expected Output / Invariant | Actual Observed Output | Status |
| :--- | :--- | :--- | :--- | :--- |
| `test_smallest_valid_case_literal` | `name="A"`, `inp="A"` | `result_lst == ["A "]`, `result_str == "A "`, `len(result_lst) == 1` | Matched | PASSED |
| `test_ordinary_banana_a_case_literal` | `name="BANANA"`, `inp="A"` | `result_lst == ["__ ", "A ", "__ ", "A ", "__ ", "A "]`, `result_str == "__ A __ A __ A "`, `len == 6` | Matched | PASSED |
| `test_end_to_end_controlled_game_loop_and_input_tracking` | `BANANA`, inputs `["A", "A", "Z", "B", "N", "0"]` | Reveals `"__ A __ A __ A "`, rejects duplicate `"A"` (`"Already Tried"`), records `('A',)` once, reaches `"Correct Answer: BANANA"` | Matched | PASSED |
| `test_seeded_occurrence_and_reveal_invariants` (120 cases) | Seed `20261130`, lengths 1–12 | Every occurrence of `inp` in `name` revealed; all others `"__ "`; `len(result_lst) == len(name)` | All 120 cases matched | PASSED |
| `test_mutation_check_fails_on_broken_copy` | Broken copy (`t = temp.index(inp) + 1`) on `BANANA`, `A` | Fails regression (`result_str == "__ A __ A __ __ "`, not `"__ A __ A __ A "`) | Broken copy failed regression as expected | PASSED |
