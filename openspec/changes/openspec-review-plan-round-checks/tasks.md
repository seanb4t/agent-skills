# Tasks

## 1. The task numbers

- [ ] 1.1 Add the rule `number` to `spec_check.py`, as D4 says, and remove the number check of the rule `proof`. Describe the rule in the text at the top of the script. Add one test for each scenario of the requirement to `tests/test_spec_check.py`, and change `test_a_proof_task_that_repeats_a_number` to the new rule. Make sure that each test of a repeated number fails without the change. Verify with `mise run test tests/test_spec_check.py`. Covers: Each task has its own number

## 2. The intent table

- [ ] 2.1 Add the option `--intent <review.md>` and the rule `intent` to `spec_check.py`, as D1 and D3 say. Describe both in the text at the top of the script. Add tests to `tests/test_spec_check.py`: a row whose read check is gone, a removed task, a row that still holds, a row with two tasks of which one lost its read check, a dropped item, a `goal` row, an item that holds a pipe, and a table that does not parse. Make sure that each failure test fails without the rule. Verify with `mise run test tests/test_spec_check.py`. Covers: A later plan round checks the tasks of the intent table
- [ ] 2.2 Make the prior step of `review_merge.py` pass `--intent` in a check round, as D2 says. Add tests to `SpecCheckRoundTests` in `tests/test_openspec_review.py` that run the real `spec_check.py`: a stale row in a check round, which the merge writes as a `ctl-spec` `blocker`, a stale row in a pass with `--full --reason`, and a record whose `## Intent` holds `None.`. Pass the option in each round for one run, and make sure that the test of the pass then fails. Verify with `mise run test tests/test_openspec_review.py::SpecCheckRoundTests`. Covers: A later plan round checks the tasks of the intent table
- [ ] 2.3 In `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`, say what a later plan round checks in `## Intent`, and how the author clears such a failure. Make sure that the lint steps pass. Verify with `mise run lint`. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: a later plan round fails on a row of `## Intent` that names a task with no read check, and the author puts the read check back or starts a pass with `--full --reason`. Covers: none

## 3. Integration

- [ ] 3.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review openspec-review-plan-round-checks implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change.
