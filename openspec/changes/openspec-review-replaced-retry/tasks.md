# Tasks

## 1. The grades and the matrix rows

- [ ] 1.1 In `review_merge.py`, make `retry_matrix` and `graded_requirements` keep no row of the replaced round, as D1 says. Add one test for each scenario of the requirement to `VerifyTests` in `tests/test_openspec_review.py`. Make sure that the tests of the left-out requirement and the left-out scenario fail without the change. Verify with `mise run test tests/test_openspec_review.py::VerifyTests`. Covers: A rerun of a retry drops what the replaced retry wrote
- [ ] 1.2 In `review_merge.py`, raise the `ctl-ungraded` row of a retry as a `blocker`, as D4 says. Add tests to `VerifyTests` in `tests/test_openspec_review.py`: one for each scenario of the new requirement, and one for a `blocker` that the operator accepted, which does not count. Make sure that the tests of the two `blocker` scenarios fail without the change. Verify with `mise run test tests/test_openspec_review.py::VerifyTests`. Covers: A retry does not lose a failed requirement; An ungraded requirement adds one row

## 2. The runs

- [ ] 2.1 In `review_merge.py`, write the round of each run and read it back, as D2 says. Change the tests that compare whole run lines. Add one test for each scenario of the requirement, and one for a command that ends with a backtick and text in parentheses. Make sure that each new test fails without the change, except the test of a record with no rounds. Verify with `mise run test tests/test_openspec_review.py::VerifyTests`. Covers: A verification run names its round
- [ ] 2.2 In `review_merge.py`, drop the runs of the replaced retry and refuse as D3 says. Add one test for each scenario of the requirement, and one for a failed run of a test that no matrix row of the rerun names, which needs no refusal. Make sure that the test of the refusal fails without the refusal. Verify with `mise run test tests/test_openspec_review.py::VerifyTests`. Covers: A rerun of a retry drops the runs of the replaced retry
- [ ] 2.3 In `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`, say what a rerun of a retry needs in its runs file. In `plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md`, describe a run line. Make sure that the lint steps pass. Verify with `mise run lint`. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: a merge that replaces a retry uses no run of that retry. The runs file must hold each run again. If a failed command is not there, the merge refuses. Verify by a read of `plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md`: each run line names the round that recorded the run. Covers: none

## 3. Integration

- [ ] 3.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review openspec-review-replaced-retry implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change.
