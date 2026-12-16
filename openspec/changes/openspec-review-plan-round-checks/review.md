---
verdict: changes-requested
phase: implementation
plan: skipped
reviewed_at: 2026-12-16T15:16:15+00:00
head: 58ba3aebad7c83ab5834915f9b6745138300d0de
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
| R-1 | verify | blocker | in-change | When OpenSpec cannot run, spec_check.py prints no `number` line for a repeated task number. The rule sits in task_rules, which check() never reaches after Unreadable, although the rule needs no deltas. | plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:377 — "return 1, [out('validate', name, '-', str(error))] + lines" | Move the repeated-number loop out of task_rules into its own rule function, and call it in check() before the try block, beside intent_rule. Add a test with a repeated number and no openspec on PATH. |  | severity? should-fix 0.82 | unmet-requirement |
| R-2 | verify | blocker | in-change | the requirement 'Each task has its own number' is PARTIAL: The three scenarios hold. The sentence "IF two or more tasks of `tasks.md` have the same number, THEN `spec_check.py` SHALL exit 1 and print one line for that number" has no exception, and one input breaks it: a tasks.md with two tasks 1.2 while `openspec` is not on PATH. The script exits 1 and prints only the `validate` line. Either run the rule without OpenSpec, or state the exception in the requirement or in `## Not covered`. | review > requirement — "Each task has its own number" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | check | f5daefe2edc4a23b5e2c48368d4731ac1f3ff535 | 929f1ef9fcbc2bc6ae3ba13d888cad6910a2d6efde1df2533cc81941d7c60293 | fb2748f19a92 | approve | 0 | 0 | 0 | 0 |  |
| 2 | implementation | pass | 58ba3aebad7c83ab5834915f9b6745138300d0de | 4e56763bc3902638622f49d367fd744ec356b54cb558e2f8d9f7a2ed57938605 | fb2748f19a92 | changes-requested | 2 | 0 | 0 | 0 |  |

## Judge

judge: 2 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A later plan round checks the tasks of the intent table | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1726 — "recorded = change_root / 'review.md' if plan.kind == CHECK and text is not None else None"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:332 — "if source == 'what-changes' and squash(item) not in proposal:"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:335 — "if found and found[1] not in held:"; tests/test_openspec_review.py:6831 — "row, = [row for row in self.spec_rows().values() if row['claim'] == f'spec_check.py: {line}']"; tests/test_openspec_review.py:6840 — "self.assertEqual(self.real_round(*FULL), [])"; tests/test_openspec_review.py:6848 — "self.assertEqual(self.real_round(), [])"; tests/test_spec_check.py:416 — "self.assertEqual(self.intent(self.row(), self.row(STALE), self.row('none', source='goal')), [])"; tests/test_spec_check.py:422 — "self.assertIn(self.ITEM, line)"; tests/test_spec_check.py:431 — "self.assertTrue(line.startswith('intent tasks.md 2.3 '), line)"; tests/test_spec_check.py:435 — "self.assertTrue(line.startswith('intent tasks.md 1.2 '), line)"; tests/test_spec_check.py:441 — "self.assertEqual(self.intent(self.row()), [])"; tests/test_spec_check.py:450 — "line, = self.intent(self.row(item='A reader knows what the gate prints', source='goal'))" |  | 2 |
| Each task has its own number | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:278 — "lines.append(out('number', 'tasks.md', number, f'{count} tasks have the same number; give each task its own'))"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:377 — "return 1, [out('validate', name, '-', str(error))] + lines"; tests/test_spec_check.py:377 — "self.assertTrue(line.startswith('number tasks.md 1.2 '), line)"; tests/test_spec_check.py:383 — "self.assertTrue(line.startswith('number tasks.md 3.1 '), line)"; tests/test_spec_check.py:387 — "self.assertEqual(self.lines(), [])" | The three scenarios hold. The sentence "IF two or more tasks of `tasks.md` have the same number, THEN `spec_check.py` SHALL exit 1 and print one line for that number" has no exception, and one input breaks it: a tasks.md with two tasks 1.2 while `openspec` is not on PATH. The script exits 1 and prints only the `validate` line. Either run the rule without OpenSpec, or state the exception in the requirement or in `## Not covered`. | 2 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A removed read check | tests/test_openspec_review.py: SpecCheckRoundTests.test_a_check_round_reads_the_intent_table | covered | pass | 2 |
| A removed task | tests/test_spec_check.py: IntentTests.test_a_removed_task | covered | pass | 2 |
| A read check that is still there | tests/test_spec_check.py: IntentTests.test_a_read_check_that_is_still_there | covered | pass | 2 |
| One of two tasks lost its read check | tests/test_spec_check.py: IntentTests.test_one_of_two_tasks_lost_its_read_check | covered | pass | 2 |
| An item that the proposal dropped | tests/test_spec_check.py: IntentTests.test_an_item_that_the_proposal_dropped | covered | pass | 2 |
| A part of the goal | tests/test_spec_check.py: IntentTests.test_a_part_of_the_goal | covered | pass | 2 |
| A new plan pass | tests/test_openspec_review.py: SpecCheckRoundTests.test_a_new_pass_does_not_read_the_intent_table | covered | pass | 2 |
| A record with no intent table | tests/test_openspec_review.py: SpecCheckRoundTests.test_a_check_round_with_no_intent_table | covered | pass | 2 |
| Two tasks with one number | tests/test_spec_check.py: TaskNumberTests.test_two_tasks_with_one_number | covered | pass | 2 |
| A proof task that repeats a number | tests/test_spec_check.py: TaskNumberTests.test_a_proof_task_that_repeats_a_number | covered | pass | 2 |
| Numbers that start alike | tests/test_spec_check.py: TaskNumberTests.test_numbers_that_start_alike | covered | pass | 2 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_spec_check.py`
- exit 0: `mise run test tests/test_openspec_review.py::SpecCheckRoundTests`
- exit 0: `mise run lint`
- exit 0: `mise run check`
- exit 0: `mise run test tests/test_openspec_review.py::SpecCheckRoundTests::test_a_check_round_reads_the_intent_table`
- exit 0: `mise run test tests/test_openspec_review.py::SpecCheckRoundTests::test_a_check_round_with_no_intent_table`
- exit 0: `mise run test tests/test_openspec_review.py::SpecCheckRoundTests::test_a_new_pass_does_not_read_the_intent_table`
- exit 0: `mise run test tests/test_spec_check.py::IntentTests::test_a_part_of_the_goal`
- exit 0: `mise run test tests/test_spec_check.py::IntentTests::test_a_read_check_that_is_still_there`
- exit 0: `mise run test tests/test_spec_check.py::IntentTests::test_a_removed_task`
- exit 0: `mise run test tests/test_spec_check.py::IntentTests::test_an_item_that_the_proposal_dropped`
- exit 0: `mise run test tests/test_spec_check.py::IntentTests::test_one_of_two_tasks_lost_its_read_check`
- exit 0: `mise run test tests/test_spec_check.py::TaskNumberTests::test_a_proof_task_that_repeats_a_number`
- exit 0: `mise run test tests/test_spec_check.py::TaskNumberTests::test_numbers_that_start_alike`
- exit 0: `mise run test tests/test_spec_check.py::TaskNumberTests::test_two_tasks_with_one_number`

## Dropped

None.

## Lens notes

- verify: The read check of task 2.3 holds: SKILL.md lines 151 to 156 say that a check round fails on such a row, and name both ways out. The text gives the new pass to the operator, and the read check gives it to the author.
- verify: unlisted-edge: handoff_check.py accepts a row that names a task with no read check when an unaddressed blocker quotes the item. If the author then fixes that blocker with a requirement and not a read check, each check round prints an intent line until a new pass. This agrees with the requirement, and the message names the way out.
- verify: The three scenarios of the requirement hold and have tests that fail without the rule. The grade is below MET only for the case of ver-1, where the script still exits 1 and the author sees the `number` line after OpenSpec runs again.
- verify: unlisted-edge: a checkbox item that tasks_of() does not read as a task, such as `* [ ] 1.2 text` or `- [ ] 1.2. text` outside a post-merge group, is not counted, so its repeated number gives no line.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 2 | 2 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py",377] | fixed | 66fabd12be0272d4edb1dce765521e46cf8c02d1 | 2 |  | severity? should-fix 0.82 | When OpenSpec cannot run, spec_check.py prints no `number` line for a repeated task number. The rule sits in task_rules, which check() never reaches after Unreadable, although the rule needs no deltas. |
| R-2 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Each task has its own number"] | fixed | 66fabd12be0272d4edb1dce765521e46cf8c02d1 | 2 |  |  | the requirement 'Each task has its own number' is PARTIAL: The three scenarios hold. The sentence "IF two or more tasks of `tasks.md` have the same number, THEN `spec_check.py` SHALL exit 1 and print one line for that number" has no exception, and one input breaks it: a tasks.md with two tasks 1.2 while `openspec` is not on PATH. The script exits 1 and prints only the `validate` line. Either run the rule without OpenSpec, or state the exception in the requirement or in `## Not covered`. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-plan-round-checks/.openspec.yaml | e00d676fddb9e628f9baf85fc0159b2e58871509 |  |
| openspec/changes/openspec-review-plan-round-checks/clarify.md | 41c44b56750f10054d53425b72a3021e136e1834 |  |
| openspec/changes/openspec-review-plan-round-checks/design.md | bab644a0666429dbbb12e2d9e441db8fc6c09a34 |  |
| openspec/changes/openspec-review-plan-round-checks/proposal.md | 45eed3331ade89fe6316fd47fd55e4bf0e4ce6ff |  |
| openspec/changes/openspec-review-plan-round-checks/specs/openspec-review/spec.md | 0f2eb8edf751a206062e44e7694ef291d5f0c3cb |  |
| openspec/changes/openspec-review-plan-round-checks/specs/spec-contract/spec.md | 871a07c1e41d4e5c38453ef36196e763ccde89cc |  |
| openspec/changes/openspec-review-plan-round-checks/tasks.md | sha256:ec81620bde4cc75f78ff1cc4d6de4839be9dfb465e4bf940091f3a4ff7a0ef15 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 2e9f0a9386fe1969d04552786c91d0a5dc40a118 | sha256:a87b5b1ae894da9697d866ec787a9396e62bd3014dd9eac029223943ca126061 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | df9d96d17c475dff35340914995366c5326fb4ed | sha256:0e20fbdd8129fbb324312d0c02e66eb133e5c03bc66c7ee7233f56d661320bec |
| plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py | b377bacd9b2069b1d21cf776b3471e8a395fba0b | sha256:5fb6d59741ff6ca3278c30084d1a8689ae31b2d19051acb34e15ddff75ac27fa |
| tests/test_openspec_review.py | 959216dfd88f315385d453cee8ead87b23038856 | sha256:b92254e2d21c06c62e049ac3cfa4ccdfe2a0b2a744dd5e07a92011f26931f239 |
| tests/test_spec_check.py | fd9cc3b4183ea05896a0ddad455f0d2d08973935 | sha256:8454bd50d60c13cea422ecfabf22e91c589eb6f2fe96e3b002346f20f375ffa3 |

## Plan review (2026-12-16)

Verdict approve at head f5daefe2edc4a23b5e2c48368d4731ac1f3ff535.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
