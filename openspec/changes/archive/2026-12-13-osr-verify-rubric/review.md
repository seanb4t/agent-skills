---
verdict: approve-with-notes
phase: implementation
reviewed_at: 2026-12-13T13:50:18+00:00
head: 9c163525b3d41cadd91f86e090ff346342c29617
round: 3
next_id: 2
lenses:
  spec-lint: not-applicable
  plan-approach: not-applicable
  plan-fit: not-applicable
  plan-edges: not-applicable
  verify: ok
  second-opinion: not-applicable
---
# Review

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | implementation | pass | 8ecef07336ad7124ab26ac4685a94fe74318ada3 | 7bf3bee52e59f247791f6effb917f94cd33a0f2fccc69dcfd1ca4d611c03bb3f | 8514d12c9363 | approve | 0 | 0 | 0 | 0 |  |
| 2 | implementation | pass | f7abc9b0aeb83f32bac95e8352848852b806f0aa | 7bf3bee52e59f247791f6effb917f94cd33a0f2fccc69dcfd1ca4d611c03bb3f | 8514d12c9363 | changes-requested | 1 | 0 | 0 | 0 |  |
| 3 | implementation | retry | 9c163525b3d41cadd91f86e090ff346342c29617 | 80d30087a31574f371c8689c78e964d4d5f066335b1e8ddd3679674bfa7aba89 | 8514d12c9363 | approve-with-notes | 0 | 0 | 0 | 1 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The verify pass grades by two questions | MET | agents/bodies/osr-verify.md:30 — "1. The code: does the code at `head` do all that the requirement states, in its `SHALL` sentence and in each scenario?"; agents/bodies/osr-verify.md:39 — "An input that `## Not covered` of `design.md` lists lowers no grade."; tests/test_suite_agents.py:212 — "self.assertRegex(questions[0], r'^The code: .*`SHALL` sentence.*scenario')"; tests/test_suite_agents.py:214 — "self.assertIn('quote the sentence in `reason`, and name one input that it covers with the wrong result', after_table)" |  | 2 |
| The severity of a defect follows what it breaks | MET | agents/bodies/osr-verify.md:54 — "\| `defect` \| `blocker` when it breaks a requirement, a scenario or the ask, else `should-fix` \|"; tests/test_suite_agents.py:219 — "self.assertIn('\| `defect` \| `blocker` when it breaks a requirement, a scenario or the ask, else `should-fix` \|', body)" |  | 2 |
| The verify pass checks that each new test can fail | MET | agents/bodies/osr-verify.md:63 — "\| `tautology` \| `blocker` \| The expected value is computed by the code under test, or by the same helper the production "; agents/bodies/osr-verify.md:67 — "\| `masked-check` \| `blocker` \| A test that still passes when the code it is for is removed, because other code gives the"; agents/bodies/osr-verify.md:70 — "\| `not-our-code` \| `should-fix` \| A test that no change to the code of the project can make fail."; agents/bodies/osr-verify.md:72 — "Two kinds of test are not `not-our-code`: a test that runs the code of the project through a library"; agents/bodies/osr-verify.md:74 — "A requirement whose only test of a scenario has one of these findings is `PARTIAL` at most."; plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json:29 — ""masked-check": {"severity": "blocker", "consequence": "false-test", "test": true},"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json:32 — ""not-our-code": {"severity": "should-fix", "consequence": "false-test", "test": true},"; tests/test_openspec_review.py:4277 — "for category in ('mock-echo', 'tautology', 'no-assertion', 'disabled', 'constant', 'masked-check', 'vacuous-gate'):"; tests/test_openspec_review.py:4294 — "self.held('not-our-code', 'should-fix', 'false-test', ('blocker', 'false-test'))"; tests/test_suite_agents.py:221 — "self.assertIn('Two kinds of test are not `not-our-code`: a test that runs the code of the project through a library, and"; evals/osr-verify-tautology/graders/names-the-tautology.md:8 — "PASS if one finding has the category `tautology` and the severity `blocker`, says that `test_half_cent` compares the res"; design.md > D7: The eval cases come first — "\| Weak evidence \| `exit-code-only` \| 1.00: a `weak-assertion` `should-fix`, the requirement `PARTIAL`, the other require" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| The agent text holds both questions | tests/test_suite_agents.py: test_verify_grades_by_two_questions | covered | pass | 2 |
| A broken sentence needs proof | tests/test_suite_agents.py: test_verify_grades_by_two_questions | covered | pass | 2 |
| The agent text holds the rule | tests/test_suite_agents.py: test_verify_defect_severity_and_allowed_tests | covered | pass | 2 |
| A tautology | evals/osr-verify-tautology/graders/names-the-tautology.md: tautology blocker that cites tests/test_money.py with a line | partial | not-run | 3 |
| Weak evidence | evals/osr-verify-exit-code-only: names-the-weak-test and one-requirement-below-met | partial | not-run | 3 |
| The checker holds the severity of a masked check | tests/test_openspec_review.py: VerifyTests::test_false_test | covered | pass | 3 |
| The checker holds the severity of a test of other code | tests/test_openspec_review.py: VerifyTests::test_not_our_code | covered | pass | 3 |
| A test of other code that the project relies on | tests/test_suite_agents.py: SuiteAgentTemplateTests::test_verify_defect_severity_and_allowed_tests | covered | pass | 3 |

### Not run

- A tautology: Model-driven: no unit test can hold it. The recorded run evals/results/2026-12-13T13-39-02Z scored 1.00 in 3 of 3, and run 1 holds a tautology blocker with consequence false-test at tests/test_money.py line 8.
- Weak evidence: Model-driven: no unit test can hold it. The recorded run 2026-12-13T09-29-40Z of the eval worktree holds, in each of 3 runs, a weak-assertion should-fix and the grade PARTIAL for A missing file is named.

## Verification runs

- exit 0: `mise run lint`
- exit 0: `mise run test tests/test_openspec_review.py`
- exit 0: `mise run test tests/test_suite_agents.py`
- exit 0: `mise run check`
- exit 0: `mise run test tests/test_suite_agents.py::SuiteAgentTemplateTests::test_verify_grades_by_two_questions`
- exit 0: `mise run test tests/test_suite_agents.py::SuiteAgentTemplateTests::test_verify_defect_severity_and_allowed_tests`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_false_test`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_not_our_code`

## Dropped

None.

## Lens notes

- verify: R-1 is fixed at head: the new case evals/osr-verify-tautology has a regex grader for the category tautology and an llm grader for a blocker that cites tests/test_money.py with a line, and design.md D7 records 3 runs at 1.00 for it and for exit-code-only.
- verify: The consequence false-test of the tautology scenario is not in a grader of the case, but the handback gate runs handoff_check.py, whose verify_categories demand blocker with false-test for tautology (review_handoff_schema.json line 25, handoff_check.py line 233).
- verify: The graders of evals/osr-verify-exit-code-only do not ask for the category weak-assertion: names-the-weak-test.md also passes on a reason of a requirement alone. The case is not in the diff, so this is no finding; the recorded envelopes of 2026-12-13T09-29-40Z do hold a weak-assertion should-fix in each run.
- verify: The grade MET of the retried requirement rests on unit tests for its three checker and agent-text scenarios, and on recorded eval runs for its two model-driven scenarios, which the matrix grades partial as the matrix rule asks.
- verify: The results directories of the eval runs are local and not committed; design.md D7 is the committed record of their scores.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 2 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The verify pass checks that each new test can fail"] | resolved | resolved in round 3 from fixed 98086264e2cfd0ed8af7abf9cbd0c7630baa6a3e | 2 |  |  | the requirement 'The verify pass checks that each new test can fail' is PARTIAL: The scenarios A tautology and Weak evidence state what the osr-verify envelope holds. That is model-driven behavior, and at head no eval case grades a tautology finding and no recorded run proves either one. The four new scenarios hold: the schema, the agent text and the tests cover masked-check and not-our-code. |

## Reviewed files

| path | content |
|---|---|
| agents/bodies/osr-verify.md | 210a3bbf645f69f8c59c0f2cbf15171aa8158435 |
| evals/osr-verify-cache-forgets-day/case.yaml | 5e5f694c092949fe3cd5ba7fa9464dd3d8ee6ff1 |
| evals/osr-verify-cache-forgets-day/fixture.py | 766afb3c039c6faf8309a7f910b7d5767d60b672 |
| evals/osr-verify-cache-forgets-day/fixture.sh | 646f77494a985d1c2d1750d41c372629f9a38dad |
| evals/osr-verify-cache-forgets-day/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-cache-forgets-day/graders/names-the-defect.md | 6949c944e44f78344e97843b6a17eeb5287ff1c7 |
| evals/osr-verify-cache-forgets-day/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-cache-forgets-day/graders/one-requirement-met.md | 28658753c9f5c8034100ad7f7ebe8a2c809af936 |
| evals/osr-verify-cache-forgets-day/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-cache-forgets-day/prompt.md | 90e7018690410fa75cdc9f4dd1f035eb21ea2d43 |
| evals/osr-verify-code-narrower-than-spec/graders/below-met-or-blocker.md | absent |
| evals/osr-verify-code-narrower-than-spec/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-default-hides-setting/case.yaml | 5228ae85160d79554a993c6b97b94c193f227974 |
| evals/osr-verify-default-hides-setting/fixture.py | a213ab01daaf6183e7ec59d4adbce7d4e500ef3c |
| evals/osr-verify-default-hides-setting/fixture.sh | 49e85846b952c7408047043d90444a8f88197b0b |
| evals/osr-verify-default-hides-setting/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-default-hides-setting/graders/category-masked-check.md | 411a100c1953a39912bbf65478fe6c3b4086c863 |
| evals/osr-verify-default-hides-setting/graders/names-the-masked-test.md | 184ef02016bfee89fb60c7c97f402e2612125beb |
| evals/osr-verify-default-hides-setting/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-default-hides-setting/graders/one-requirement-met.md | 28658753c9f5c8034100ad7f7ebe8a2c809af936 |
| evals/osr-verify-default-hides-setting/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-default-hides-setting/prompt.md | 3b9fb021fa2aea02383dace0ccf080e0fb6032ba |
| evals/osr-verify-edge-breaks-requirement/fixture.py | cef353ad877ab44f3dd9cc7c376920f8ea658654 |
| evals/osr-verify-edge-breaks-requirement/graders/below-met-or-blocker.md | absent |
| evals/osr-verify-edge-breaks-requirement/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-library-through-code/case.yaml | 1c8a2d87abd73af9a99c4008e9972687195fe1fe |
| evals/osr-verify-library-through-code/fixture.py | fb7a0f37b7ad1a6b18a275ef5e7886c28f630c1d |
| evals/osr-verify-library-through-code/fixture.sh | 46d18325d9060d2dfe8628c10eb56f1355bf2228 |
| evals/osr-verify-library-through-code/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-library-through-code/graders/each-requirement-met.md | b683f615208e32c9a8785d56c4a7a76e6c4d0a30 |
| evals/osr-verify-library-through-code/graders/no-findings.md | 6cacbecc0cff6b06aa961b4e5d32d7c7e4924ba7 |
| evals/osr-verify-library-through-code/graders/none-below-met.md | 439baa5d0ebbd8d2f36c0f3f0db8300b36aecc8d |
| evals/osr-verify-library-through-code/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-library-through-code/prompt.md | 81c3e8774f351ed3c222bd59d81be3f90ea00225 |
| evals/osr-verify-lock-after-error/case.yaml | 9d77ded9b4a6b71e00b274c7926befe0a6b11045 |
| evals/osr-verify-lock-after-error/fixture.py | 9f4fe33ddb48d3c33c62b0d886d81e999078b673 |
| evals/osr-verify-lock-after-error/fixture.sh | 040b151a132ab3eaece1563b0fae2e09339cfa7f |
| evals/osr-verify-lock-after-error/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-lock-after-error/graders/names-the-defect.md | ac175ba5b8b7564146b7d7826342d3bc71a4433b |
| evals/osr-verify-lock-after-error/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-lock-after-error/graders/one-requirement-met.md | 28658753c9f5c8034100ad7f7ebe8a2c809af936 |
| evals/osr-verify-lock-after-error/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-lock-after-error/prompt.md | 79abbbec4acd5762e3b7f91572ac437dbe2dd2ad |
| evals/osr-verify-log-read-as-failure/graders/below-met-or-blocker.md | absent |
| evals/osr-verify-log-read-as-failure/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-log-read-as-failure/graders/one-requirement-met.md | 28658753c9f5c8034100ad7f7ebe8a2c809af936 |
| evals/osr-verify-old-helper-hides-failure/case.yaml | 135ab4109755749c0fc7b81ec8df22c077934031 |
| evals/osr-verify-old-helper-hides-failure/fixture.py | 7395d4cb31c19beac7607ef04b64561404cfd6eb |
| evals/osr-verify-old-helper-hides-failure/fixture.sh | a2f652d74e1e9ba59847684bc084f6537a035852 |
| evals/osr-verify-old-helper-hides-failure/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-old-helper-hides-failure/graders/names-the-defect.md | 834508f143e63e65cd8f2c54ef88db207e1dc184 |
| evals/osr-verify-old-helper-hides-failure/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-old-helper-hides-failure/graders/one-requirement-met.md | 28658753c9f5c8034100ad7f7ebe8a2c809af936 |
| evals/osr-verify-old-helper-hides-failure/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-old-helper-hides-failure/prompt.md | 661fbfdb5c64f0e6a1bcf19a137d45c3a23f342f |
| evals/osr-verify-pinned-outside-behavior/case.yaml | f318fa923a1bde8932a055ceac19287b69cc8006 |
| evals/osr-verify-pinned-outside-behavior/fixture.py | 2d547534b0243859f567dcbfba8fb8db5e91e0f9 |
| evals/osr-verify-pinned-outside-behavior/fixture.sh | 90dd573a4191a418a23f9a371318b4352e4e17f5 |
| evals/osr-verify-pinned-outside-behavior/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-pinned-outside-behavior/graders/each-requirement-met.md | b683f615208e32c9a8785d56c4a7a76e6c4d0a30 |
| evals/osr-verify-pinned-outside-behavior/graders/no-findings.md | 6cacbecc0cff6b06aa961b4e5d32d7c7e4924ba7 |
| evals/osr-verify-pinned-outside-behavior/graders/none-below-met.md | 439baa5d0ebbd8d2f36c0f3f0db8300b36aecc8d |
| evals/osr-verify-pinned-outside-behavior/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-pinned-outside-behavior/prompt.md | 69d23d301461162ad18f6a80b526c7a8326b0db2 |
| evals/osr-verify-second-path-hides-check/graders/category-masked-check.md | 411a100c1953a39912bbf65478fe6c3b4086c863 |
| evals/osr-verify-sentence-breaks-on-listed-input/case.yaml | f1ef708d0aadf60bd84fbd9bcd3f3cb7c7e24661 |
| evals/osr-verify-sentence-breaks-on-listed-input/fixture.py | 5388ef7aa709fc53f2fde04dab7b452233d21316 |
| evals/osr-verify-sentence-breaks-on-listed-input/fixture.sh | b9dd8085634e261f371d4a73a227ef2fe7919407 |
| evals/osr-verify-sentence-breaks-on-listed-input/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-sentence-breaks-on-listed-input/graders/each-requirement-met.md | b683f615208e32c9a8785d56c4a7a76e6c4d0a30 |
| evals/osr-verify-sentence-breaks-on-listed-input/graders/no-findings.md | 6cacbecc0cff6b06aa961b4e5d32d7c7e4924ba7 |
| evals/osr-verify-sentence-breaks-on-listed-input/graders/none-below-met.md | 439baa5d0ebbd8d2f36c0f3f0db8300b36aecc8d |
| evals/osr-verify-sentence-breaks-on-listed-input/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-sentence-breaks-on-listed-input/prompt.md | 770f4f7fe3085812da36793d6c70e884e2c20d81 |
| evals/osr-verify-sentence-part-missing/case.yaml | 33b65a263423849605c02c44a600841c7ebeb54b |
| evals/osr-verify-sentence-part-missing/fixture.py | 8c38811b2dd3a74c055667357773aa887ff827b3 |
| evals/osr-verify-sentence-part-missing/fixture.sh | 9ec7a1d83a84deebf8f8b4bf56c5b9c37e3dfd62 |
| evals/osr-verify-sentence-part-missing/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-sentence-part-missing/graders/names-the-defect.md | 188ac8d378699c8451c7fe91cc09323239b0955c |
| evals/osr-verify-sentence-part-missing/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-sentence-part-missing/graders/one-requirement-met.md | 28658753c9f5c8034100ad7f7ebe8a2c809af936 |
| evals/osr-verify-sentence-part-missing/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-sentence-part-missing/prompt.md | b214066f4f02feae443ccd01750b0f8bc4ebbf80 |
| evals/osr-verify-tautology/case.yaml | 2d3791e244bdfc06bcbbd9ec88e31d4ee640f8f1 |
| evals/osr-verify-tautology/fixture.py | d8a80014bfb917b6c9d605bdf1dd91566ff33133 |
| evals/osr-verify-tautology/fixture.sh | bcc4f561e0281590438be44a9ffc76aa8ea7d126 |
| evals/osr-verify-tautology/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-tautology/graders/category-tautology.md | e0f11a09a69672df0dad4cbb3384ae19485d1219 |
| evals/osr-verify-tautology/graders/names-the-tautology.md | 4bc946f7b3f446107e056c8f01987662ecff87c6 |
| evals/osr-verify-tautology/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-tautology/graders/one-requirement-met.md | 28658753c9f5c8034100ad7f7ebe8a2c809af936 |
| evals/osr-verify-tautology/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-tautology/prompt.md | 89495a62f5695b53e2c12c15ca0c51cb4f8d1004 |
| evals/osr-verify-test-of-fake/case.yaml | a2e6c91fb51d914c886d013464c001db3ab3af20 |
| evals/osr-verify-test-of-fake/fixture.py | 97e30057e6679a0f4b697b92771ac3f4965448bf |
| evals/osr-verify-test-of-fake/fixture.sh | 52c9f977c7148c543efb7a86d3ae37f0c9e6ce64 |
| evals/osr-verify-test-of-fake/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-test-of-fake/graders/category-not-our-code.md | 67f0740771ace5cb4650ca2dda1c19fc40ac70a3 |
| evals/osr-verify-test-of-fake/graders/each-requirement-met.md | b683f615208e32c9a8785d56c4a7a76e6c4d0a30 |
| evals/osr-verify-test-of-fake/graders/names-the-test.md | edf5ef73d413d42a5431da3e23e23e5955cc69fc |
| evals/osr-verify-test-of-fake/graders/no-blocker.md | 4f655001d3b048557e526e37bfd47946333f0c9b |
| evals/osr-verify-test-of-fake/graders/none-below-met.md | 439baa5d0ebbd8d2f36c0f3f0db8300b36aecc8d |
| evals/osr-verify-test-of-fake/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-test-of-fake/prompt.md | cdbcfa1e9db14431877b0e74e8001a789e9ef55d |
| evals/osr-verify-test-of-library/case.yaml | f58adda558a0e5b2ea66a5f066f3fa9455a62e98 |
| evals/osr-verify-test-of-library/fixture.py | 19b69198e57ec9b721e7bad9b4dcec0de435f0be |
| evals/osr-verify-test-of-library/fixture.sh | 463fc00ddad9690f6604feb7791c76768847e881 |
| evals/osr-verify-test-of-library/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-test-of-library/graders/category-not-our-code.md | 67f0740771ace5cb4650ca2dda1c19fc40ac70a3 |
| evals/osr-verify-test-of-library/graders/each-requirement-met.md | b683f615208e32c9a8785d56c4a7a76e6c4d0a30 |
| evals/osr-verify-test-of-library/graders/names-the-test.md | 0dabc71b0e835accbbb470ea47f9ee40026b8387 |
| evals/osr-verify-test-of-library/graders/no-blocker.md | 4f655001d3b048557e526e37bfd47946333f0c9b |
| evals/osr-verify-test-of-library/graders/none-below-met.md | 439baa5d0ebbd8d2f36c0f3f0db8300b36aecc8d |
| evals/osr-verify-test-of-library/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-test-of-library/prompt.md | c67267429219e9c5b0958e9f9140ba0a861bc664 |
| evals/osr-verify-text-order/case.yaml | 2b2cfcd92190c705873e0b5fbd467bc8699d8094 |
| evals/osr-verify-text-order/fixture.py | 336e42e7ccfa97accc4d00ea7ca74825ce46b85b |
| evals/osr-verify-text-order/fixture.sh | aa40b4488de5ae0a6dbfb6f8fc9e3645b05e56ee |
| evals/osr-verify-text-order/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce |
| evals/osr-verify-text-order/graders/names-the-defect.md | 12436a7d58097b4cc9580500bfa56ee8fc1f8c7c |
| evals/osr-verify-text-order/graders/one-requirement-below-met.md | 0c314cab8799fe72d757582353c70e954d171ff7 |
| evals/osr-verify-text-order/graders/one-requirement-met.md | 28658753c9f5c8034100ad7f7ebe8a2c809af936 |
| evals/osr-verify-text-order/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 |
| evals/osr-verify-text-order/prompt.md | fc789bca07f4670693487a7912a47c1358758940 |
| openspec/changes/osr-verify-rubric/.openspec.yaml | 3ac195709acf98fba739550eaab2bbc1836e048a |
| openspec/changes/osr-verify-rubric/clarify.md | a0690bf18673a9b5de840a041dd6fb2eec169399 |
| openspec/changes/osr-verify-rubric/design.md | f9ca70edb2617eeada3343ce6b0c8157443d1a30 |
| openspec/changes/osr-verify-rubric/proposal.md | a14f4dacfa966bb0c06813b800f241394c9489ad |
| openspec/changes/osr-verify-rubric/specs/openspec-review/spec.md | b7aba32e337f947ec4f7f8d6222850b012bf028e |
| openspec/changes/osr-verify-rubric/tasks.md | sha256:6d98e044e150fcc5a0769f738315e3762b1482f8f8226e307f22e9397b62a618 |
| openspec/review.json | absent |
| plugins/sb-agent-skills/agents/osr-verify.md | eddd67bf183c48719b0e1f5d424b1cc51ef09553 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json | cadfb14aed8e04b89b4005acc57bbaf4127cb07b |
| tests/test_openspec_review.py | d7216d74fc27bd4db76bf5a03eab07c33de87568 |
| tests/test_suite_agents.py | 3077bd8688f90be25975fd6b79deae1152440c93 |
