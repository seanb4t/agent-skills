# Tasks

## 1. The eval cases

- [ ] 1.1 Add two `osr-verify` cases. One holds a test that asserts only a phrase of a README, and the agent must report it as `not-our-code`. One holds a test of a configuration file that the code reads, and the agent must not report it. Change the graders of `osr-verify-pinned-outside-behavior` to ask for a `not-our-code` finding. Change the graders of `osr-verify-test-of-fake` and `osr-verify-test-of-library` to ask for a `blocker`. Make sure that each fixture builds and that each recorded run has the same exit code when it runs. Verify with `mise run lint`. Covers: none
- [ ] 1.2 Add `tests/fixtures/evals/bin/osr_plan_fixture.py`, which builds a change with its plan artifacts and the prompt of `osr-plan-edges`. Add three cases. One holds a scenario that only a read of a README decides. One holds a planned test of a fixture. One holds a planned test of a configuration file that the code reads. Add the group `osr-plan-edges-` to `DEPENDS` of `scripts/eval_cases.py`. Make sure that each fixture builds. Verify with `mise run test tests/test_eval_cases.py`. Covers: none
- [ ] 1.3 After the operator approves the cost, run the changed and the new cases three times on the old agent texts. Record the scores in the pull request. Make sure that each case that must raise a finding fails in at least one run. Verify with `mise run eval 'osr-*'`. Covers: none

## 2. The review agents

- [ ] 2.1 Set `not-our-code` to `blocker` in `verify_categories` of the handoff schema. In `agents/bodies/osr-verify.md`, move it to `blocker` and name the three kinds. Remove the sentence about outside behavior, and name the two allowed kinds of test. Run `mise run render`. Change `test_not_our_code`, and remove the assertions of `tests/test_suite_agents.py` on the changed sentences. Make sure that the test fails with the old severity. Verify with `mise run test tests/test_openspec_review.py`. Covers: The verify pass checks that each new test can fail
- [ ] 2.2 Add the class `out-of-scope-test` to `agents/bodies/osr-plan-edges.md`, with the three kinds, the two severities and the action. Add the sentence that no other finding asks for such a test. Run `mise run render`. Make sure that the rendered files are current. Verify with `mise run test tests/test_agent_definitions.py`. Covers: The edges reviewer reports a planned test that is out of scope
- [ ] 2.3 After the operator approves the cost, run each `osr-verify` and `osr-plan-edges` case three times on the new agent texts. Record the scores in the pull request. Make sure that no case scores lower than on the old texts, and report each case below 3 of 3. Verify with `mise run eval 'osr-*'`. Covers: The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail

## 3. The lint

- [ ] 3.1 Add the nominations `test-of-test` and `doc-text-test` to `review_lint.py`. Add a red and a green fixture for each in Python and in Go, and the tests of the six scenarios. Make sure that each test fails without its check. Verify with `mise run test tests/test_review_lint.py`. Covers: Nominations are separate from gates
- [ ] 3.2 Name the two nominations in the skill text of `review-lint`, with a judge rubric for each, and in `agents/bodies/review-lint.md`, then run `mise run render`. Make sure that the rendered files are current. Verify with `mise run test tests/test_agent_definitions.py`. Covers: none

## 4. The dev-time texts

- [ ] 4.1 Add the rule below the `sb additions:` line of the `specs`, `design`, `tasks` and `apply` instructions of the schema, as D1 says. Make sure that the text above each marker still equals the upstream copy. Verify with `mise run test tests/test_suite_agents.py`. Covers: none
- [ ] 4.2 Name the three kinds in the rule `Tests test our code` of `house-rules`. Make sure that the prose follows the simple-english rules. Verify with `mise run lint`. Covers: none

## 5. Integration

- [ ] 5.1 Run each check, as CI does. Make sure that every check passes. Verify with `mise run check`. Covers: none
- [ ] 5.2 Run /sb-agent-skills:openspec-review test-scope-rules implementation. Make sure that the verdict is not `changes-requested`. Verify with `openspec validate test-scope-rules --strict`. Covers: none
