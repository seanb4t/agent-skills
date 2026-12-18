---
verdict: changes-requested
phase: implementation
plan: skipped
reviewed_at: 2026-12-18T15:12:58+00:00
head: e11069430fd9a08eb658494a174cf670989831eb
round: 2
next_id: 3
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
| R-1 | verify | blocker | in-change | In a plan round, the refusal leaves a file with a verify batch name, such as osr-verify-1.txt, out of the found files. That file belongs to no agent of the round, so the requirement says that the message names it. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1729 — "if path.name not in expected and not BATCH_PROMPT.match(path.name))" | In require_prompts(), leave out the names that match BATCH_PROMPT only when 'verify' is in agents. Add a test of a plan round that has no osr-plan-approach.txt and holds osr-verify-1.txt, and assert that the message names osr-verify-1.txt as found. |  | severity? should-fix 0.71 | unmet-requirement |
| R-2 | verify | blocker | in-change | the requirement 'A round starts no agent without its prompt file' is PARTIAL: The requirement says that the message SHALL name "the `.txt` files of `prompts/` that belong to no agent of the round". Input: a plan round with no osr-plan-approach.txt, where prompts/ holds osr-verify-1.txt. The message names osr-plan-approach.txt as absent and does not name osr-verify-1.txt, because the BATCH_PROMPT filter applies to every phase. Every scenario holds. | review > requirement — "A round starts no agent without its prompt file" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | check | 59c037dc804e1bbbc4dfebb8a330e3b51b5aeef4 | 8950d089de05cb8593679a856bf1afebef799633cc5dab329ad54a11ca2696fb | de36d31c54cb | approve | 0 | 0 | 0 | 0 |  |
| 2 | implementation | pass | e11069430fd9a08eb658494a174cf670989831eb | 75415275273ca3c7e280b86b715537cc865e67bc60d9100af357bee6fe201162 | de36d31c54cb | changes-requested | 2 | 0 | 0 | 0 |  |

## Judge

judge: 2 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A round starts no agent without its prompt file | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1824 — "require_prompts(handoff / 'prompts', agents)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1729 — "if path.name not in expected and not BATCH_PROMPT.match(path.name))"; tests/test_openspec_review.py:7513 — "self.refused_prior(result, 'osr-plan-approach.txt is absent', 'found approach.txt')"; tests/test_openspec_review.py:4166 — "result = self.refused(self.verify_prior(head), 'osr-verify.base has no head line')" | The requirement says that the message SHALL name "the `.txt` files of `prompts/` that belong to no agent of the round". Input: a plan round with no osr-plan-approach.txt, where prompts/ holds osr-verify-1.txt. The message names osr-plan-approach.txt as absent and does not name osr-verify-1.txt, because the BATCH_PROMPT filter applies to every phase. Every scenario holds. | 2 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A prompt file has another name | tests/test_openspec_review.py: PromptFileTests.test_another_name_is_refused_until_the_session_corrects_it | covered | pass | 2 |
| A prompt file lacks a line that the gate reads | tests/test_openspec_review.py: PromptFileTests.test_a_line_that_the_gate_reads_is_absent_or_empty | covered | pass | 2 |
| The verify prompt lacks a line that the gate reads | tests/test_openspec_review.py: PromptFileTests.test_the_verify_prompt_lacks_a_line | covered | pass | 2 |
| The verify prompt has another name | tests/test_openspec_review.py: PromptFileTests.test_the_verify_prompt_has_another_name | covered | pass | 2 |
| A batched verify prompt lacks a line | tests/test_openspec_review.py: VerifyTests.test_a_batched_verify_prompt_lacks_a_line | covered | pass | 2 |
| The session corrects the name | tests/test_openspec_review.py: PromptFileTests.test_another_name_is_refused_until_the_session_corrects_it | covered | pass | 2 |
| The round starts no agent | tests/test_openspec_review.py: PromptFileTests.test_a_check_round_needs_no_prompt_file, PromptFileTests.test_a_failed_spec_check_needs_no_prompt_file | covered | pass | 2 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py` (round 2)
- exit 0: `mise run lint` (round 2)
- exit 0: `mise run check` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_another_name_is_refused_until_the_session_corrects_it` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_line_that_the_gate_reads_is_absent_or_empty` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_the_verify_prompt_lacks_a_line` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_the_verify_prompt_has_another_name` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_batched_verify_prompt_lacks_a_line` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_check_round_needs_no_prompt_file` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_failed_spec_check_needs_no_prompt_file` (round 2)

## Dropped

None.

## Lens notes

- verify: All seven scenarios hold and have a test that asserts the THEN step. The grade is below MET only for the input of ver-1, which needs a file with a batch name in the handoff of a plan round.
- verify: The test of the scenario 'A batched verify prompt lacks a line' is in VerifyTests, not in PromptFileTests, which task 1.1 and I1 name. It uses the batch helpers of VerifyTests, and it does prove the scenario.
- verify: The read check of task 1.2 holds: SKILL.md lines 129 to 134 state the refusal, the correction, the second run of the prior step and that no agent starts before it exits 0.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 2 | 2 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1729] | fixed | cd168da77fedc1abb046c2530d597c0913b5fce5 | 2 |  | severity? should-fix 0.71 | In a plan round, the refusal leaves a file with a verify batch name, such as osr-verify-1.txt, out of the found files. That file belongs to no agent of the round, so the requirement says that the message names it. |
| R-2 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A round starts no agent without its prompt file"] | fixed | cd168da77fedc1abb046c2530d597c0913b5fce5 | 2 |  |  | the requirement 'A round starts no agent without its prompt file' is PARTIAL: The requirement says that the message SHALL name "the `.txt` files of `prompts/` that belong to no agent of the round". Input: a plan round with no osr-plan-approach.txt, where prompts/ holds osr-verify-1.txt. The message names osr-plan-approach.txt as absent and does not name osr-verify-1.txt, because the BATCH_PROMPT filter applies to every phase. Every scenario holds. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-prompt-names/.openspec.yaml | 42cdd4d1b9463481a164735896abea1a3d828edd |  |
| openspec/changes/openspec-review-prompt-names/clarify.md | f8c734b556066b95af83e47bc1e01472dc20d159 |  |
| openspec/changes/openspec-review-prompt-names/design.md | ccb90f01855d5ac856554937be8d8694a77ab38e |  |
| openspec/changes/openspec-review-prompt-names/explore.md | 44276897824d897cafb3ccef69318770a792ee50 |  |
| openspec/changes/openspec-review-prompt-names/proposal.md | eea555860eafd03c51d7a4d500dfefdbbd57e278 |  |
| openspec/changes/openspec-review-prompt-names/specs/openspec-review-rounds/spec.md | aa3f18ad148dc24e6e5785b7615562e8b9a303e2 |  |
| openspec/changes/openspec-review-prompt-names/tasks.md | sha256:8defbf7db6ebee466c42baca281b90796dea7e9820732adf03bb3f208f38a705 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | f874f3622a3606abebd109d89c4421a2fd14c1ac | sha256:261133d25f760ea951354d50f9601ac2977d64050eb382663f697a63763b8b8f |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 63c30de0da376c0fc7cf9b5221fcabd672f992f7 | sha256:a0b142035f7666dead0cf7bd8a18e9d6a023b3c9247977a04387cfdf27b1fa40 |
| tests/test_openspec_review.py | 4ce6719a8467efd78d04fe3bdd4482d445b9e21e | sha256:aba1f59351c81d08aed855b6a2a6e315eca9c0613ec866773f44036797fef5b2 |

## Plan review (2026-12-18)

Verdict approve at head 59c037dc804e1bbbc4dfebb8a330e3b51b5aeef4.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
