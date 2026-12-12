# Tasks

## 1. The verify agent

- [x] 1.1 Add the category `unproven-wait` to `verify_categories` and the second half of the `false-test` definition to the handoff schema and to `agents/bodies/osr-common.md`, then run `mise run render`. Add the test `test_unproven_wait` next to `test_false_test`. Make sure that the test fails without the category. Verify with `mise run test tests/test_openspec_review.py`. Covers: The verify pass checks what each wait in a test proves
- [x] 1.2 Add the section about waits to `agents/bodies/osr-verify.md`, then run `mise run render`. Add a test of the rendered text. Make sure that the test fails without the section. Verify with `mise run test tests/test_suite_agents.py`. Covers: The verify pass checks what each wait in a test proves

## 2. The impact agent

- [x] 2.1 Add the section about waits and shared races to `agents/bodies/review-impact.md`, then run `mise run render`. Add a test of the rendered text for both harnesses. Make sure that the test fails without the section. Verify with `mise run test tests/test_suite_agents.py`. Covers: The impact review checks what each wait in a test proves; A race is searched in every test

## 3. Integration

- [x] 3.1 Make sure that all checks of the repository pass. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review review-test-waits implementation`. The verdict must not be `changes-requested`.
- Archive after the pull request merges.
