# Tasks

## 1. The eval cases

- [x] 1.1 Make the graders of `code-narrower-than-spec`, `log-read-as-failure` and `edge-breaks-requirement` ask for a grade below `MET`, and the graders of `second-path-hides-check` ask for the category `masked-check`. Add three cases that the rubric was not written from: a `SHALL` sentence with a part that the code does not do, a `SHALL` sentence that breaks only on an input of `## Not covered`, and a test that passes because of a default value. Make sure that each fixture builds and that each recorded run has the same exit code when it runs. Verify with `mise run lint`. Covers: none
- [x] 1.2 Add four cases for `not-our-code`: a test of a test helper and a test of a library, which the agent must report, and a test that uses the code of the project through a library and a test of outside behavior that `design.md` relies on, which it must not. Make sure that each fixture builds and that each recorded run has the same exit code when it runs. Verify with `mise run lint`. Covers: none
- [x] 1.3 After the operator approves the cost, run the changed and the new cases three times on the old agent text. Make sure that at least one case of issue #36 fails in at least one run, and record the scores. Verify with `mise run eval 'osr-verify-*'`. Covers: none

## 2. The agent text

- [x] 2.1 Add `masked-check` and `not-our-code` to `verify_categories` of the handoff schema and to the table of `agents/bodies/osr-verify.md`, with the two allowed kinds of test, then run `mise run render`. Add the tests of the checker next to `test_unproven_wait`, and a test of the rendered text. Make sure that the tests fail without the categories. Verify with `mise run test tests/test_openspec_review.py`. Covers: The verify pass checks that each new test can fail
- [x] 2.2 Write the section `## The grade` with the two questions, the grade table and the proof for a broken sentence, and the severity rule of `defect`, in `agents/bodies/osr-verify.md`, then run `mise run render`. Add a test of the rendered text. Make sure that the test fails without the section. Verify with `mise run test tests/test_suite_agents.py`. Covers: The verify pass grades by two questions; The severity of a defect follows what it breaks

## 3. Integration

- [x] 3.1 Make sure that all checks of the repository pass. Verify with `mise run check`. Covers: none
- [x] 3.2 After the operator approves the cost, run each `osr-verify` case three times on the new agent text. Make sure that no case scores lower than on the old text, and report each case below 1.0 with its cause. Verify with `mise run eval 'osr-verify-*' --max-cost 30`. Covers: none
- [x] 3.3 Add four cases where the code breaks a `SHALL` sentence in a way that no earlier case has, and where each scenario passes. Commit them before their first run. After the operator approves the cost, run each one three times on the old and on the new agent text, and record all scores. Verify with `mise run eval 'osr-verify-*'`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review osr-verify-rubric implementation`. The verdict must not be `changes-requested`.
- Archive after the pull request merges. The pull request closes issue #36.
