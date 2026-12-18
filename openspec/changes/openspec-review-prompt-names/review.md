---
verdict: approve
phase: implementation
plan: skipped
reviewed_at: 2026-12-18T15:24:19+00:00
head: 2aa71e32cb30c0e7cb6784a200684c01e4600b58
round: 3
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

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | check | 59c037dc804e1bbbc4dfebb8a330e3b51b5aeef4 | 8950d089de05cb8593679a856bf1afebef799633cc5dab329ad54a11ca2696fb | de36d31c54cb | approve | 0 | 0 | 0 | 0 |  |
| 2 | implementation | pass | e11069430fd9a08eb658494a174cf670989831eb | 75415275273ca3c7e280b86b715537cc865e67bc60d9100af357bee6fe201162 | de36d31c54cb | changes-requested | 2 | 0 | 0 | 0 |  |
| 3 | implementation | retry | 2aa71e32cb30c0e7cb6784a200684c01e4600b58 | 75415275273ca3c7e280b86b715537cc865e67bc60d9100af357bee6fe201162 | de36d31c54cb | approve | 0 | 0 | 0 | 2 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A round starts no agent without its prompt file | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1722 — "problems.append(f'{path.name} is absent')"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1725 — "absent = [key for key in GATE_KEYS if not values.get(key)]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1729 — "if 'verify' in agents:  # the batch files of an earlier run belong to osr-verify"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1825 — "if agents and not failures:"; tests/test_openspec_review.py:7513 — "self.refused_prior(result, 'osr-plan-approach.txt is absent', 'found approach.txt')"; tests/test_openspec_review.py:7521 — "self.refused_prior(self.prior(), 'osr-plan-approach.txt is absent', 'found osr-verify-1.txt')"; tests/test_openspec_review.py:7529 — "self.refused_prior(self.prior(), f'osr-plan-fit.txt has no {key} line')"; tests/test_openspec_review.py:4166 — "result = self.refused(self.verify_prior(head), 'osr-verify.base has no head line')" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A prompt file has another name | tests/test_openspec_review.py: PromptFileTests.test_another_name_is_refused_until_the_session_corrects_it | covered | pass | 3 |
| A prompt file lacks a line that the gate reads | tests/test_openspec_review.py: PromptFileTests.test_a_line_that_the_gate_reads_is_absent_or_empty | covered | pass | 3 |
| The verify prompt lacks a line that the gate reads | tests/test_openspec_review.py: PromptFileTests.test_the_verify_prompt_lacks_a_line | covered | pass | 3 |
| The verify prompt has another name | tests/test_openspec_review.py: PromptFileTests.test_the_verify_prompt_has_another_name | covered | pass | 3 |
| A batched verify prompt lacks a line | tests/test_openspec_review.py: VerifyTests.test_a_batched_verify_prompt_lacks_a_line | covered | pass | 3 |
| The session corrects the name | tests/test_openspec_review.py: PromptFileTests.test_another_name_is_refused_until_the_session_corrects_it | covered | pass | 3 |
| The round starts no agent | tests/test_openspec_review.py: PromptFileTests.test_a_check_round_needs_no_prompt_file; tests/test_openspec_review.py: PromptFileTests.test_a_failed_spec_check_needs_no_prompt_file | covered | pass | 3 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py` (round 3)
- exit 0: `mise run lint` (round 3)
- exit 0: `mise run check` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_another_name_is_refused_until_the_session_corrects_it` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_line_that_the_gate_reads_is_absent_or_empty` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_the_verify_prompt_lacks_a_line` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_the_verify_prompt_has_another_name` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_batched_verify_prompt_lacks_a_line` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_check_round_needs_no_prompt_file` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_failed_spec_check_needs_no_prompt_file` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_verify_batch_file_belongs_to_no_agent_of_a_plan_round` (round 3)

## Dropped

None.

## Lens notes

- verify: R-1 and R-2 are gone: require_prompts() adds the verify batch files to the expected names only when the round starts osr-verify, and test_a_verify_batch_file_belongs_to_no_agent_of_a_plan_round asserts that a plan round names osr-verify-1.txt.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 2 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1729] | resolved | resolved in round 3 from fixed cd168da77fedc1abb046c2530d597c0913b5fce5 | 2 |  | severity? should-fix 0.71 | In a plan round, the refusal leaves a file with a verify batch name, such as osr-verify-1.txt, out of the found files. That file belongs to no agent of the round, so the requirement says that the message names it. |
| R-2 | 2 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A round starts no agent without its prompt file"] | resolved | resolved in round 3 from fixed cd168da77fedc1abb046c2530d597c0913b5fce5 | 2 |  |  | the requirement 'A round starts no agent without its prompt file' is PARTIAL: The requirement says that the message SHALL name "the `.txt` files of `prompts/` that belong to no agent of the round". Input: a plan round with no osr-plan-approach.txt, where prompts/ holds osr-verify-1.txt. The message names osr-plan-approach.txt as absent and does not name osr-verify-1.txt, because the BATCH_PROMPT filter applies to every phase. Every scenario holds. |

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
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | cc6803802a9963f959a0ba56e2c6a56d9ff61d67 | sha256:3c8c373770905c637d1c8467cb4f0e9135adf2839599d720bd577e79621cdd8a |
| tests/test_openspec_review.py | 4ebcd21e8fe0e2972a3c2ca214108b3e2f9c600b | sha256:3414b4beb0d731535571cd5378f275ece485c6a92c9465092aef1cbd3a603046 |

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
