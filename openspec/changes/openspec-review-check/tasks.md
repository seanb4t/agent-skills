# Tasks

## 1. The command

- [ ] 1.1 Add the parameter `check` to `review_reason` and `stale_reason` of `openspec_review_gate.py`, as D1 and D2 of `design.md` say. Write `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py`, as D3 says. Add the class `CheckTests` to `tests/test_openspec_review.py`, with one test for each scenario of the requirement. Make sure that each test of `GateTests` passes with no edit to a test. Verify with `mise run test tests/test_openspec_review.py::GateTests`, and then with `mise run test tests/test_openspec_review.py::CheckTests`. Covers: A command reports whether a review record is current
- [ ] 1.2 Add `change_dir_files` to `openspec_review_lib.py`, and the parameter `check` to `content_changes` of `openspec_review_gate.py`, for the covered files of D2. Add to `CheckTests` one test for each scenario of the requirement. Apply `exempt_paths` with `check` for one run, and make sure that the test of the exempt path then fails. Verify with `mise run test tests/test_openspec_review.py::CheckTests`. Covers: The command covers each file of the change directory

## 2. The plan record

- [ ] 2.1 Make the plan merge of `review_merge.py` write `## Reviewed files`, as D4 of `design.md` says. Add the class `PlanRecordTests` to `tests/test_openspec_review.py`, with one test for each scenario of the requirement. Remove the table for one run, and make sure that the test of a rebase with no edit then fails. Verify with `mise run test tests/test_openspec_review.py::PlanRecordTests`. Covers: The plan merge records the files of the change
- [ ] 2.2 Update `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`. It must name `openspec_review_check.py`, say what each exit code means, and say that the plan merge writes `## Reviewed files`. Update the text at the top of `review_merge.py` and of `openspec_review_gate.py` for the same facts. Make sure that the lint steps pass. Verify with `mise run lint`. Covers: none

## 3. Integration

- [ ] 3.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review openspec-review-check implementation` before task group 3, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change.
