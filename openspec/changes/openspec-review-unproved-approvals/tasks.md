# Tasks

## 1. Failed runs (#82)

- [ ] 1.1 Raise `ctl-verify` for each row whose `verified` cell is `fail`, with a test that fails first. Verify with `mise run test tests/test_openspec_review.py`. Covers: A failed run blocks in a row of any status
- [ ] 1.2 Reopen a sighted `duplicate` whose target holds nothing, and refuse such a duplicate in `triage`, with tests that fail first, a rerun that drops the target among them. Verify with `mise run test tests/test_openspec_review.py`. Covers: A duplicate points at a live row; Closed rows are not re-reported; A rerun replaces the round cleanly
- [ ] 1.3 End a cut quote of a failed run with a hash, with tests that fail first, at 200 and 201 characters, for a `ctl-verify` quote and over a row of the old form. Verify with `mise run test tests/test_openspec_review.py`. Covers: A cut quote of a failed run keeps a hash

## 2. Rounds (#102)

- [ ] 2.1 Turn a retry with nothing to grade into a pass, with tests that fail first for the refuted blocker, the plan check and the rerun. Change `test_a_plan_check_before_a_retry` and the `new pass:` line of `decide` with it. Verify with `mise run test tests/test_openspec_review.py`. Covers: A retry with nothing to grade is a pass; A narrow round starts a count of retries; A verify retry reads only what failed

## 3. Gate (#112)

- [ ] 3.1 Refuse a `not graded` row in the gate and the record command, with tests that fail first, after `requirement_table()` moves to the library. Verify with `mise run test tests/test_openspec_review.py`. Covers: The archive gate refuses an ungraded requirement

## 4. Skill text and checks

- [ ] 4.1 Say the three new rules in the skill text. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: a retry with nothing to grade is a pass, triage refuses a duplicate of a row that holds nothing, and the gate refuses an ungraded requirement. Covers: none
- [ ] 4.2 Run the full check. Verify with `mise run check`. Covers: none
