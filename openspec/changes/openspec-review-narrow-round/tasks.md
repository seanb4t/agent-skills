# Tasks

## 1. The kind of the round

- [ ] 1.1 In `openspec_review_lib.py`, add the kind `narrow` to the known kinds, end a verify run at a narrow round, and let `round_plan` give a narrow round after an approval, with the limit of two, as D1 and D3 say. Extend the two rerun rules of `round_plan` to the new kind. Add one test for each scenario of the two requirements to `RoundKindTests` in `tests/test_openspec_review.py`. Make sure that each new test fails without the change. Verify with `mise run test tests/test_openspec_review.py::RoundKindTests`. Covers: Two narrow rounds lead to a pass; A narrow round starts a count of retries
- [ ] 1.2 In `review_merge.py`, find the changed files and the requirements of the round, and give the reason of a pass, as D2, D3 and D4 say. Print the line through the present round line. Add a class `NarrowTests` to `tests/test_openspec_review.py` that works on a real git repository, with one test for each scenario of the two requirements. Make sure that each test of a narrow round fails without the change, and that each test of a pass fails when its rule is taken out. Test the mixed case of a named and an unnamed file with a `not graded` requirement too, put the chain of shared names in the order C, B, A, and test the path match with `a/b.py:12`, with `a/b.py: Class.test` as a second item, and with the repository root in a subdirectory of the git repository. Verify with `mise run test tests/test_openspec_review.py::NarrowTests`. Covers: A round after an approval grades what changed; A round that cannot be narrow is a pass

## 2. The merge

- [ ] 2.1 In `review_merge.py`, drop the old grades and the old matrix rows of the requirements of the round, raise a left-out requirement as a `blocker`, and take the list of a rerun from the `round` cell, as D4 and D5 say. Add one test for each scenario to `NarrowTests`. Make sure that the test of a left-out requirement fails when the merge keeps the old grade. Verify with `mise run test tests/test_openspec_review.py::NarrowTests`. Covers: A narrow round keeps no old result of what it grades; A rerun of a narrow round grades the same requirements; An ungraded requirement adds one row
- [ ] 2.2 In `review_merge.py`, carry no run into a narrow round, and refuse for a `Verify with` command with no run, as D6 says. Add one test for each scenario to `NarrowTests`. Make sure that the test of a kept row with no run fails when the merge carries the old runs. Test a `Verify with` command that the secret filter hides. Verify with `mise run test tests/test_openspec_review.py::NarrowTests`. Covers: A narrow round rests on new test runs

## 3. The agent and the skill

- [ ] 3.1 In `review_merge.py`, write the prompt lines of a narrow round, as D7 says. Add `changed files` to `PROMPT_KEYS`. In `agents/bodies/osr-verify.md` and `agents/bodies/osr-common.md`, add the rule for a narrow round, then run `mise run render`. Add tests of the prompt lines, with one batch, with two, and after a second run of the prior step as a rerun, to `NarrowTests`. Make sure that both test commands pass. Verify with `mise run test tests/test_openspec_review.py::NarrowTests` and `mise run test tests/test_suite_agents.py`. Verify by a read of `agents/bodies/osr-verify.md`: in a narrow round, the agent grades only the named requirements, as a pass grades them, and trusts no earlier grade. Covers: A round after an approval grades what changed
- [ ] 3.2 In `plugins/sb-agent-skills/skills/openspec-review/SKILL.md` and in `plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md`, describe the narrow round. Make sure that the lint steps pass. Verify with `mise run lint`. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: the reader learns when a round after an approval is narrow, and when it is a pass. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: in a narrow round, the controller runs each `Verify with` command and each test of the coverage matrix again. Verify by a read of `plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md`: the reader learns what the kind `narrow` means. Covers: none

## 4. Integration

- [ ] 4.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review openspec-review-narrow-round implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change.
