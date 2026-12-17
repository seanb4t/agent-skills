---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-17T15:11:51+00:00
head: f9becd7bb042905eccd8b2235d671dff9ae1645e
round: 4
next_id: 19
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
| R-13 | verify | blocker | in-change | A partial retry that leaves out a requirement with an earlier NOT MET or PARTIAL grade adds no ctl-ungraded row for it, although the requirement asks for one for each left-out requirement. ungraded_scope() looks only for the grade `not graded`, and graded_requirements() keeps the old grade. The ledger then shows the fixed ctl-requirement row as a regression, although osr-verify did not read the requirement again. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:843 — "ungraded = [row['requirement'] for row in requirements if row['grade'] == 'not graded']" | Make the sentence and the code agree. If the kept grade is the intended result, as D4 says, limit the sentence to a requirement that has no grade after the round. Otherwise add the ctl-ungraded row for each requirement that the retry asked for and the envelope left out, and assert it in test_partial_retry_keeps_failing_grade. |  | severity? should-fix 0.74 | unmet-requirement |
| R-14 | verify | blocker | in-change | A rerun does not resolve a `fixed` row whose `fixed_after` cell is empty, as in a ledger of an earlier version, although a first run resolves it. Example: R-1 of round 1 is `fixed` with no `fixed_after`, and round 2 resolves it and sets `last` to 2. A rerun of round 2 gives R-1 back as `fixed` but leaves `last` at 2, so `read` is false and R-1 stays `fixed`. The fix was recorded before the replaced round, so the second sentence of the requirement does not excuse it, and `## Not covered` does not list it. The verdict does not change, and the next new round resolves the row. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:365 — "read = entry['fixed_after'] < round_no if entry['fixed_after'] != '' else entry['last'] != round_no" | In `undo_round`, when a row goes back to `fixed` (from `resolved` or from a regression) and its `fixed_after` cell is empty, set the cell to `round_no - 1`, because the fix came before the replaced round. A fix recorded between the two runs does not pass there, so it stays `fixed`. Add a test: an empty `fixed_after`, a round that resolves the row, and a rerun that resolves it again. If the operator does not want to support this input, list it under `## Not covered` of `design.md` instead. |  | severity? should-fix 0.78 | unmet-requirement |
| R-17 | verify | blocker | in-change | the requirement 'An ungraded requirement adds one row' is PARTIAL: Each scenario holds and has a test, but the sentence 'IF a `partial` or `blocked` verify envelope leaves out a requirement of its batch, THEN the merge SHALL add one `ctl-ungraded` row for it' does not hold for one input: round 1 grades a requirement NOT MET, and a partial retry leaves it out. The merge keeps NOT MET and adds no ctl-ungraded row. | review > requirement — "An ungraded requirement adds one row" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-18 | verify | blocker | in-change | the requirement 'A rerun resolves what a first run resolves' is PARTIAL: The three scenarios hold and have tests. The code breaks this part of the sentence: `it SHALL resolve a fixed row or a ctl-lens row under the same conditions as a merge that replaces nothing`. Input: a `fixed` row of round 1 with an empty `fixed_after` cell, from a ledger of an earlier version. Round 2 resolves it, but a rerun of round 2 leaves it `fixed`, because the undo leaves its `last` cell at 2. `## Not covered` of design.md does not list this input. See ver-1. | review > requirement — "A rerun resolves what a first run resolves" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-15 | verify | should-fix | in-change | covered row 'A partial batch' has no verification run | review > not-run — "A partial batch" | run the covering test and record it in verification-runs.txt |  |  | unmet-requirement |
| R-16 | verify | should-fix | in-change | covered row 'A requirement left ungraded by an earlier round' has no verification run | review > not-run — "A requirement left ungraded by an earlier round" | run the covering test and record it in verification-runs.txt |  |  | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | de4ffe9cbbe57cfcb8a61a064d1e3425f9c618dc | 0d31556db4c2feacf2bfbba098e7fb38707812cb60587f9f9b0dd4c6cf8a27dd | cbc1cb36067e | approve-with-notes | 8 | 0 | 0 | 0 |  |
| 2 | plan | pass | 403cfd01cadddb1ae7be775abdf9e5368524ab10 | e0bc38b859c634dd4ec978142be0ddc8f9ce563f5f8b7a7e0dc0071e65b0a9e9 | 4cf9ae1c7e46 | approve-with-notes | 4 | 0 | 0 | 8 | the operator asked for a review after the plan fixes |
| 3 | plan | check | a5d457bedfd99b92e7a51bc43827da618cec3f89 | 255a8a683e85471815a516ca53102c342c8389b2d8b3e9d0eb15e32c54cda9ce | dcfe3fd7f65b | approve | 0 | 0 | 0 | 0 |  |
| 4 | implementation | pass | f9becd7bb042905eccd8b2235d671dff9ae1645e | 48ec7f136f63817f0fed2a4afcf23e92a45e3b461fd3257288ad9c69e13b9bec | 94130f135f96 | changes-requested | 6 | 0 | 0 | 4 |  |

## Judge

judge: 4 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| An ungraded requirement adds one row | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:906 — "add('ctl-ungraded', VERIFY_LENS, 'blocker' if kind == RETRY else 'should-fix', 'ungraded'"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:843 — "ungraded = [row['requirement'] for row in requirements if row['grade'] == 'not graded']"; tests/test_openspec_review.py:4111 — "self.assertEqual([(row[2], row[-1]) for row in ungraded], [('should-fix', '')])"; tests/test_openspec_review.py:4324 — "if 'ungraded' in row[4] and self.HELP in row[4]], ['blocker'])"; tests/test_openspec_review.py:4331 — "self.assertEqual(self.requirements()[self.HELP]['grade'], 'NOT MET')" | Each scenario holds and has a test, but the sentence 'IF a `partial` or `blocked` verify envelope leaves out a requirement of its batch, THEN the merge SHALL add one `ctl-ungraded` row for it' does not hold for one input: round 1 grades a requirement NOT MET, and a partial retry leaves it out. The merge keeps NOT MET and adds no ctl-ungraded row. | 4 |
| A rerun of a retry drops what the replaced retry wrote | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:476 — "leaves = of_replaced_retry(row['added'], plan) or name in complete"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:572 — "if not of_replaced_retry(row['round'], plan)} if plan.kind == RETRY else {}"; tests/test_openspec_review.py:4700 — "self.assertEqual(self.requirements()[self.HELP]['grade'], 'not graded')"; tests/test_openspec_review.py:4712 — "self.assertNotIn('Unknown flag', self.scenarios())"; tests/test_openspec_review.py:4722 — "self.assertEqual((row['grade'], row['round']), ('MET', '1'))" |  | 4 |
| A retry replaces only the matrix rows of what it grades | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:464 — "if asked.isdisjoint(owners.get(row['scenario'], [])):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1601 — "for row in outside:"; tests/test_openspec_review.py:4826 — "self.assertEqual((row['covered by'], row['verified']), ('help', 'fail'))" |  | 4 |
| Requirements that share a scenario name keep their matrix rows | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:469 — "if stated.issuperset(owners[name]) and len(found) >= len(owners[name])}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:478 — "tests[name].remove(row['covered_by'])  # one new row stands for one old row"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:910 — "if given.count(scenario) < need:"; tests/test_openspec_review.py:4851 — "self.assertEqual(sorted(self.unknown_rows()), [('1.2', 'fail', '1'), ('9.9', 'pass', '2')])"; tests/test_openspec_review.py:4858 — "self.assertEqual(sorted(self.unknown_rows()), [('3.3', 'not-run', '2'), ('9.9', 'pass', '2')])"; tests/test_openspec_review.py:4881 — "self.assertEqual(sorted(added for _, _, added in self.unknown_rows()), ['1', '2'])" |  | 4 |
| A verification run names its round | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1496 — "run_rounds = {command: str(round_no) for _, command in runs}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1512 — "run_rounds.setdefault(command, recorded)"; tests/test_openspec_review.py:4728 — "self.assertEqual(self.run_lines(), ['- exit 0: `uname -a` (round 1)', '- exit 0: `check 1.1 1.2` (round 2)'])"; tests/test_openspec_review.py:4737 — "self.assertIn(line, self.run_lines())" |  | 4 |
| A rerun of a retry drops the runs of the replaced retry | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1508 — "if of_replaced_retry(recorded, plan):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1521 — "runs = joined_runs(carried_old, runs)"; tests/test_openspec_review.py:4758 — "self.assertEqual(self.scenarios()['Unknown flag']['verified'], 'not-run')"; tests/test_openspec_review.py:4913 — "self.assertIn(line, self.run_lines())"; tests/test_openspec_review.py:4920 — "[f'- exit 0: `{self.FLAG_COMMAND}` (round 2)'])" |  | 4 |
| A rerun of a retry refuses to lose a live failure | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:511 — "lost = [command for code, command in leaving if command not in again"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1515 — "leaving = replaced_runs + [run for run in old if run not in carried_old]"; tests/test_openspec_review.py:4684 — "self.refused(self.round_at(head, **given), '--runs holds no new run of it', command)"; tests/test_openspec_review.py:4685 — "self.assertEqual(self.review(), before)"; tests/test_openspec_review.py:4786 — "self.assertFalse([line for line in self.run_lines() if '9.9' in line])"; tests/test_openspec_review.py:4928 — "[f'- exit 1: `{self.FLAG_COMMAND}` (round 2)'])" |  | 4 |
| A resolved row that comes back opens again | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1052 — "severity = row['severity'] if anew else higher(entry['severity'], row['severity'])"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1058 — "row['mark'] = 'new-evidence'"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1003 — "ledger = [e for e in ledger if e['disposition'] != 'resolved']"; tests/test_openspec_review.py:4989 — "self.assertEqual((row[2], row[7]), (severity, 'new-evidence'))"; tests/test_openspec_review.py:5018 — "self.reopened(ungraded, 'blocker')"; tests/test_openspec_review.py:5046 — "self.reopened(ident, 'blocker')" |  | 4 |
| A rerun resolves what a first run resolves | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:365 — "read = entry['fixed_after'] < round_no if entry['fixed_after'] != '' else entry['last'] != round_no"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:189 — "if lens in ran and lens not in incomplete and entry['disposition'] == '' and entry['id'] not in raised:"; tests/test_openspec_review.py:5084 — "self.assertEqual(self.ledger()[lens]['basis'], 'resolved in round 2: lens verify returned ok')"; tests/test_openspec_review.py:3494 — "self.assertEqual((self.ledger()['R-1']['disposition'], self.ledger()['R-1']['basis']), ('fixed', sha))" | The three scenarios hold and have tests. The code breaks this part of the sentence: `it SHALL resolve a fixed row or a ctl-lens row under the same conditions as a merge that replaces nothing`. Input: a `fixed` row of round 1 with an empty `fixed_after` cell, from a ledger of an earlier version. Round 2 resolves it, but a rerun of round 2 leaves it `fixed`, because the undo leaves its `last` cell at 2. `## Not covered` of design.md does not list this input. See ver-1. | 4 |
| An ungraded requirement alone does not escalate | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:617 — "blockers = [row for row in rows if row['severity'] == 'blocker' and row['src'] != 'ctl-ungraded']"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1450 — "if part != ESCALATED and not part.startswith(GAP_NOTE))"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1322 — "if len(run) > RETRY_CAP and ESCALATED not in run[-1]['decision'].split('; '):"; tests/test_openspec_review.py:5145 — "self.assertNotIn('## Escalation', self.review().splitlines())"; tests/test_openspec_review.py:5160 — "self.assertNotIn(self.HELP, escalation)"; tests/test_openspec_review.py:1028 — "round 3 is the last of 2 retries and left requirements ungraded: run"; tests/test_openspec_review.py:5200 — "self.assertEqual(self.last_round()['decision'], '')" |  | 4 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A partial batch | tests/test_openspec_review.py::VerifyTests::test_ctl_ungraded, tests/test_openspec_review.py::VerifyTests::test_ungraded_no_absent | covered | not-run | 4 |
| A requirement left ungraded by an earlier round | tests/test_openspec_review.py::VerifyTests::test_ungraded_from_earlier_round, tests/test_openspec_review.py::VerifyTests::test_gap_row_old_record | covered | not-run | 4 |
| A failing requirement that a partial retry leaves out | tests/test_openspec_review.py::VerifyTests::test_partial_retry_keeps_failing_grade | covered | pass | 4 |
| A graded requirement with a missing row | tests/test_openspec_review.py::VerifyTests::test_graded_missing_row_absent | covered | pass | 4 |
| Decide on an ungraded row | tests/test_openspec_review.py::VerifyTests::test_decide_ungraded_log | covered | pass | 4 |
| A requirement that the rerun leaves out | tests/test_openspec_review.py: VerifyTests.test_rerun_drops_grade | covered | pass | 4 |
| A scenario that the rerun leaves out | tests/test_openspec_review.py: VerifyTests.test_rerun_drops_matrix_row | covered | pass | 4 |
| What an earlier round wrote | tests/test_openspec_review.py: VerifyTests.test_rerun_keeps_earlier_round | covered | pass | 4 |
| A row of another requirement | tests/test_openspec_review.py: VerifyTests.test_retry_ignores_row_of_another_requirement | covered | pass | 4 |
| A retry of one of the two requirements | tests/test_openspec_review.py: VerifyTests.test_shared_name_keeps_the_other_row | covered | pass | 4 |
| Two rows of one requirement | tests/test_openspec_review.py: VerifyTests.test_shared_name_with_two_rows_of_one_requirement | covered | pass | 4 |
| One row for two requirements | tests/test_openspec_review.py: VerifyTests.test_shared_name_with_one_row_is_absent | covered | pass | 4 |
| One test for two requirements | tests/test_openspec_review.py: VerifyTests.test_shared_name_and_test_replaces_one_row | covered | pass | 4 |
| A retry of both requirements | tests/test_openspec_review.py: VerifyTests.test_shared_name_replaces_both_rows | covered | pass | 4 |
| A carried run and a new run | tests/test_openspec_review.py: VerifyTests.test_run_names_its_round | covered | pass | 4 |
| A record with no rounds | tests/test_openspec_review.py: VerifyTests.test_run_without_round_kept | covered | pass | 4 |
| A passed run that the rerun leaves out | tests/test_openspec_review.py: VerifyTests.test_rerun_drops_passed_run | covered | pass | 4 |
| The runs of an earlier round | tests/test_openspec_review.py: VerifyTests.test_rerun_keeps_earlier_runs | covered | pass | 4 |
| A failed run that the rerun repeats | tests/test_openspec_review.py: VerifyTests.test_rerun_repeats_failed_run | covered | pass | 4 |
| A failed run that the rerun leaves out | tests/test_openspec_review.py: VerifyTests.test_rerun_refuses_lost_task_failure | covered | pass | 4 |
| A failed run whose matrix row the rerun leaves out | tests/test_openspec_review.py: VerifyTests.test_rerun_refuses_lost_row_and_run | covered | pass | 4 |
| A failed run of a matrix row of an earlier round | tests/test_openspec_review.py: VerifyTests.test_rerun_refuses_lost_run_of_kept_row | covered | pass | 4 |
| A failed run of an earlier round whose matrix row the rerun leaves out | tests/test_openspec_review.py: VerifyTests.test_rerun_refuses_lost_earlier_failure | covered | pass | 4 |
| Two reruns in a row | tests/test_openspec_review.py: VerifyTests.test_two_reruns_refuse_lost_failure | covered | pass | 4 |
| A failed run beside a shared scenario name | tests/test_openspec_review.py: VerifyTests.test_shared_name_refuses_lost_failure | covered | pass | 4 |
| A row that names no test | tests/test_openspec_review.py: VerifyTests.test_rerun_refuses_row_without_test | covered | pass | 4 |
| A command that fails again | tests/test_openspec_review.py: VerifyTests.test_rerun_fails_again | covered | pass | 4 |
| A passed run of a task command | tests/test_openspec_review.py: VerifyTests.test_rerun_refuses_lost_task_run | covered | pass | 4 |
| A new test that did not run | tests/test_openspec_review.py: VerifyTests.test_rerun_with_another_test | covered | pass | 4 |
| A failed run of a test that the rerun replaced | tests/test_openspec_review.py: VerifyTests.test_rerun_with_another_test | covered | pass | 4 |
| A gap that an earlier round resolved | tests/test_openspec_review.py: VerifyTests.test_resolved_absent_row_reopens | covered | pass | 4 |
| An ungraded requirement that an earlier round resolved | tests/test_openspec_review.py: VerifyTests.test_resolved_ungraded_row_reopens | covered | pass | 4 |
| A requirement that fails again | tests/test_openspec_review.py: VerifyTests.test_resolved_requirement_reopens | covered | pass | 4 |
| A finding that comes back lower | tests/test_openspec_review.py: VerifyTests.test_resolved_agent_finding_reopens | covered | pass | 4 |
| A lens that the rerun completes | tests/test_openspec_review.py: VerifyTests.test_rerun_resolves_lens_row | covered | pass | 4 |
| A finding that names an open lens row | tests/test_openspec_review.py: VerifyTests.test_finding_on_a_lens_row_gets_a_new_row | covered | pass | 4 |
| A fix between the two runs | tests/test_openspec_review.py: RoundsTests.test_a_rerun_keeps_a_fix_recorded_between_the_runs | covered | pass | 4 |
| The last retry leaves out a requirement | tests/test_openspec_review.py: VerifyTests.test_ungraded_alone_does_not_escalate | covered | pass | 4 |
| A failed requirement beside an ungraded one | tests/test_openspec_review.py: VerifyTests.test_escalation_names_no_ungraded_requirement | covered | pass | 4 |
| A new commit after a last retry with no escalation | tests/test_openspec_review.py: RoundKindTests.test_round_kind_third_failure_escalates; tests/test_openspec_review.py: VerifyTests.test_ungraded_alone_does_not_escalate | covered | pass | 4 |
| A complete rerun of an escalated round | tests/test_openspec_review.py: VerifyTests.test_rerun_drops_escalation_note | covered | pass | 4 |

### Not run

- A partial batch: test_openspec_review is not defined in the named file
- A requirement left ungraded by an earlier round: test_openspec_review is not defined in the named file

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests`
- exit 0: `mise run test tests/test_openspec_review.py`
- exit 0: `mise run test tests/test_suite_agents.py`
- exit 0: `mise run lint`
- exit 0: `mise run check`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ctl_ungraded`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ungraded_no_absent`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ungraded_from_earlier_round`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_gap_row_old_record`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_partial_retry_keeps_failing_grade`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_graded_missing_row_absent`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_decide_ungraded_log`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_drops_grade`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_drops_matrix_row`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_keeps_earlier_round`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_retry_ignores_row_of_another_requirement`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_shared_name_keeps_the_other_row`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_shared_name_with_two_rows_of_one_requirement`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_shared_name_with_one_row_is_absent`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_shared_name_and_test_replaces_one_row`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_shared_name_replaces_both_rows`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_run_names_its_round`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_run_without_round_kept`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_drops_passed_run`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_keeps_earlier_runs`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_repeats_failed_run`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_refuses_lost_task_failure`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_refuses_lost_row_and_run`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_refuses_lost_run_of_kept_row`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_refuses_lost_earlier_failure`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_two_reruns_refuse_lost_failure`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_shared_name_refuses_lost_failure`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_refuses_row_without_test`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_fails_again`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_refuses_lost_task_run`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_with_another_test`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_resolved_absent_row_reopens`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_resolved_ungraded_row_reopens`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_resolved_requirement_reopens`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_resolved_agent_finding_reopens`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_resolves_lens_row`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_finding_on_a_lens_row_gets_a_new_row`
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_a_rerun_keeps_a_fix_recorded_between_the_runs`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ungraded_alone_does_not_escalate`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_escalation_names_no_ungraded_requirement`
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_round_kind_third_failure_escalates`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_rerun_drops_escalation_note`

## Dropped

None.

## Lens notes

- verify: The sentence that ver-1 quotes is in the main spec too, and the code had this result before the change. The verdict is changes-requested in both readings, because the old grade keeps its ctl-requirement blocker. Only the row is missing.
- verify: Each read check of tasks 2.3, 3.5 and 4.5 holds at head.
- verify: unlisted-edge: a rerun that leaves out a passed run of a `Verify with` command that the merge wrote as the marker for secrets. The record holds the marker and not the command, so the merge does not refuse. `## Not covered` lists the marker only for a failed run.
- verify: The sentence `After a last retry with no escalation` is read as a last retry that left requirements ungraded, as its scenario says. After a last retry with the verdict `approve`, a later head still starts a pass.
- verify: The read checks of `tasks.md` belong to batch 1, so this batch did not judge them.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 2 | should-fix | deviates-design | wrong-behaviour | ["artifact",["clarify.md","Q3: With Q2, a rerun can leave out a command that failed in the replaced retry, and the failure then disappears. What does the merge do?"],"It refuses and names the command."] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | scope? in-change 0.70; severity? blocker 0.75 | D3 tests a dropped failed run against the matrix of the rerun, from which D1 has already dropped the rows of a left-out requirement. So if the replaced retry graded a requirement MET with a failed run of its test, and the rerun leaves out both the requirement and the run, the merge does not refuse. The ctl-verify blocker of the replaced round leaves the ledger too, and the requirement gets only a should-fix ctl-ungraded row. Q3 of clarify.md and the proposal ask for a refusal here, and D3 gives no reason for the exception. |
| R-2 | 1 | 2 | should-fix | deviates-design | wrong-behaviour | ["artifact",["design.md","D3: The merge refuses if a dropped failure has no new run"],"or it names the test of a matrix row of the rerun"] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | scope? in-change 0.90 | A failed test run of the replaced retry disappears without a refusal when the rerun also leaves out its matrix row: D1 drops the row first, so D3 finds no row that makes the run live. |
| R-3 | 1 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A second rerun leaves it out again"],"the row is still a `blocker`, and the verdict is `changes-requested`"] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.78 | D4 loses the failure on a second rerun when the requirement first failed in the replaced retry and its `ctl-ungraded` row was deferred in round 1: the first rerun drops the `ctl-requirement` row, and the undo then closes the `ctl-ungraded` row again. |
| R-4 | 1 | 2 | should-fix | in-change | false-test | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"An open `ctl-ungraded` `blocker` counts too"] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.60 | The planned test of the second rerun can pass without the rule that an open `ctl-ungraded` `blocker` counts: after the history of the first scenario, the `fixed` `ctl-requirement` row of round 1 is still in the ledger and gives the `blocker` alone. |
| R-5 | 1 | 2 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A rerun of a retry drops the runs of the replaced retry"],"SHALL apply only to the runs of earlier rounds"] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | No scenario or task tests that a rerun keeps a run of an earlier round. An implementation that drops each run with a round number in a rerun passes every planned test, because the only run that must survive a rerun names no round. |
| R-6 | 1 | 2 | should-fix | in-change | false-test | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"The rule holds for each retry, and not only for a rerun."] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.86 | D4 holds for each retry, but each scenario and planned test of the severity uses a rerun. An implementation that raises the `blocker` only when the merge replaces a round passes them all, and a later retry then loses the failure. |
| R-7 | 1 | 2 | suggestion | in-change |  | ["artifact",["design.md","Risks / Trade-offs"],"`ctl-ungraded` rows need no disposition first."] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | No scenario says what `decide` gives for a `ctl-ungraded` row that is a `blocker`. Today it recommends `fix`, and a row recorded `fixed` after the round makes the next merge at that head exit 2, although the design wants a plain rerun there. |
| R-8 | 1 | 2 | suggestion | in-change |  | ["artifact",["design.md","D3: The merge refuses if a dropped failure has no new run"],"It compares commands as `joined_runs` does."] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | Two commands that look like secrets have the same text in the record, so a rerun with a run of one of them satisfies the refusal for a failed run of the other. |
| R-9 | 2 | 4 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"`merge` collects these rows before `undo_replaced_round` runs."] | resolved | resolved in round 4 from fixed 13c2b8a508ba869cde1ff35cba36fad8ae13b512 | 2 |  | severity? blocker 0.67 | D4 collects an open `ctl-ungraded` `blocker` only before the undo. If the replaced retry resolved that row, it is `resolved` at that time and open only after the undo, so the merge does not count it, sets it to `should-fix`, and gives `approve-with-notes`. |
| R-10 | 2 | 4 | should-fix | in-change | false-test | ["artifact",["design.md","D3: The merge refuses if a dropped failure has no new run"],"The matrix for this question holds the rows of the rerun, and each row that D1 dropped and whose scenario the rerun gives no row."] | resolved | resolved in round 4 from fixed 13c2b8a508ba869cde1ff35cba36fad8ae13b512 | 2 |  | severity? blocker 0.75 | No scenario or task tests a failed run whose test belongs to a matrix row of an earlier round that D1 keeps. D3 names only `the rows of the rerun` and the dropped rows. Code that checks the rows of the new envelopes and the dropped rows passes each planned test, but hides this failure as `not-run` with `approve-with-notes`. |
| R-11 | 2 | 4 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A rerun of a retry drops the runs of the replaced retry"],"WHEN a merge replaces a verify retry, it SHALL drop each run that the replaced retry recorded."] | resolved | resolved in round 4 from fixed 13c2b8a508ba869cde1ff35cba36fad8ae13b512 | 2 |  | severity? should-fix 0.75 | pap-1: A `--full` pass at the head of a retry also replaces that retry, but its kind is `pass`. The requirement then asks for the refusal, while the plan speaks only of reruns: no scenario, no decision and no item of `Not covered` says whether a dropped live failed run is refused there.; ped-3: A merge with `--full` at the head of a retry replaces that retry with a pass. The requirement asks each merge that replaces a retry to refuse for a lost live failure, but the design speaks only of a rerun, and `## Not covered` does not list the pass. |
| R-12 | 2 | 4 | suggestion | in-change |  | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"A row that the operator closed does not count."] | resolved | resolved in round 4 from fixed 13c2b8a508ba869cde1ff35cba36fad8ae13b512 | 2 |  | severity? blocker 0.78 | Q4 and the modified requirement make the `ctl-ungraded` row a `blocker` for each requirement that failed before. D4 leaves out a failure that the operator closed and gives no reason, so the two specs of the change say different things about an accepted failure. |
| R-13 | 4 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",843] | fixed | dff860de75f28fd8bced5e82cd0ab51be611e24f | 4 |  | severity? should-fix 0.74 | A partial retry that leaves out a requirement with an earlier NOT MET or PARTIAL grade adds no ctl-ungraded row for it, although the requirement asks for one for each left-out requirement. ungraded_scope() looks only for the grade `not graded`, and graded_requirements() keeps the old grade. The ledger then shows the fixed ctl-requirement row as a regression, although osr-verify did not read the requirement again. |
| R-14 | 4 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",365] | fixed | dff860de75f28fd8bced5e82cd0ab51be611e24f | 4 |  | severity? should-fix 0.78 | A rerun does not resolve a `fixed` row whose `fixed_after` cell is empty, as in a ledger of an earlier version, although a first run resolves it. Example: R-1 of round 1 is `fixed` with no `fixed_after`, and round 2 resolves it and sets `last` to 2. A rerun of round 2 gives R-1 back as `fixed` but leaves `last` at 2, so `read` is false and R-1 stays `fixed`. The fix was recorded before the replaced round, so the second sentence of the requirement does not excuse it, and `## Not covered` does not list it. The verdict does not change, and the next new round resolves the row. |
| R-15 | 4 | 4 | should-fix | in-change | unmet-requirement | ["artifact",["review","not-run"],"A partial batch"] | refuted | both tests of the row ran alone and passed; the merge reads the file stem of the second test id as a test name |  |  |  | covered row 'A partial batch' has no verification run |
| R-16 | 4 | 4 | should-fix | in-change | unmet-requirement | ["artifact",["review","not-run"],"A requirement left ungraded by an earlier round"] | refuted | both tests of the row ran alone and passed; the merge reads the file stem of the second test id as a test name |  |  |  | covered row 'A requirement left ungraded by an earlier round' has no verification run |
| R-17 | 4 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"An ungraded requirement adds one row"] | fixed | dff860de75f28fd8bced5e82cd0ab51be611e24f | 4 |  |  | the requirement 'An ungraded requirement adds one row' is PARTIAL: Each scenario holds and has a test, but the sentence 'IF a `partial` or `blocked` verify envelope leaves out a requirement of its batch, THEN the merge SHALL add one `ctl-ungraded` row for it' does not hold for one input: round 1 grades a requirement NOT MET, and a partial retry leaves it out. The merge keeps NOT MET and adds no ctl-ungraded row. |
| R-18 | 4 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A rerun resolves what a first run resolves"] | fixed | dff860de75f28fd8bced5e82cd0ab51be611e24f | 4 |  |  | the requirement 'A rerun resolves what a first run resolves' is PARTIAL: The three scenarios hold and have tests. The code breaks this part of the sentence: `it SHALL resolve a fixed row or a ctl-lens row under the same conditions as a merge that replaces nothing`. Input: a `fixed` row of round 1 with an empty `fixed_after` cell, from a ledger of an earlier version. Round 2 resolves it, but a rerun of round 2 leaves it `fixed`, because the undo leaves its `last` cell at 2. `## Not covered` of design.md does not list this input. See ver-1. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/osr-common.md | 11d061bd0f02bcceac338af6cf209e7ae8eb54e9 | sha256:6307833999f3c79c68750a46ef00c0d6e989b10e78946b775f1d93b3c5a0e3a3 |
| openspec/changes/openspec-review-replaced-retry/.openspec.yaml | 25773877b88adbc721463fec16ca9c76cd1d24d7 |  |
| openspec/changes/openspec-review-replaced-retry/clarify.md | 19ac533d8ee5daa745810d4525ae464d0578af32 |  |
| openspec/changes/openspec-review-replaced-retry/design.md | 908e6b257cf1da13f84e5e1db7c6ad2b3b6b0562 |  |
| openspec/changes/openspec-review-replaced-retry/proposal.md | 8de5c016ca013c7799e0bf5b499682ee4366e041 |  |
| openspec/changes/openspec-review-replaced-retry/specs/openspec-review-rounds/spec.md | cf339f5b11cf36a18a3a86bddca569db60a4831f |  |
| openspec/changes/openspec-review-replaced-retry/specs/openspec-review/spec.md | 03094e764eeb9edb2577602f6281e400eefdb2ab |  |
| openspec/changes/openspec-review-replaced-retry/tasks.md | sha256:863df272512d5fda57a9e7916d60ea2c348c3c7d3946a4a7a8e15e87454e9ab2 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | a59ee116076eb5f61fcf7d10d500809c9d92163e | sha256:6307833999f3c79c68750a46ef00c0d6e989b10e78946b775f1d93b3c5a0e3a3 |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | 790ba34e534ad11454ee869759caba3039fee0d5 | sha256:6307833999f3c79c68750a46ef00c0d6e989b10e78946b775f1d93b3c5a0e3a3 |
| plugins/sb-agent-skills/agents/osr-plan-fit.md | 0e15a6bb572d04949ea09b986b1b7bbbd80a2f71 | sha256:6307833999f3c79c68750a46ef00c0d6e989b10e78946b775f1d93b3c5a0e3a3 |
| plugins/sb-agent-skills/agents/osr-verify.md | bf4d2beec854e5c3a392dfbf8fd7f5421d921391 | sha256:6307833999f3c79c68750a46ef00c0d6e989b10e78946b775f1d93b3c5a0e3a3 |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md | 3d9eb7f564ed1fef73bb4681e4d37376b1152e5d | sha256:8b4032f7c1d4860e970d722f24435c2bc8017fba1b06bf9b161fb038190d0488 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | effe8027de297099fdfa870829572136c93824a8 | sha256:17f763bb446b3918cc452434de471c99d3a02b7a80ff48b35acfb0ffc7e85baf |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 6e6ae61a82d78dffd054746c33d860940a03abcc | sha256:2cbfaacfa7a694eb8e8a880cbe3cde5e839bef7a7a350bfda0bbbebf8253b8a1 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | f086f0cb7beee1f3ecf298dcd4f35f17fbb0e2eb | sha256:9adfaaf5eb1579dd7e9aaec690718ef94ef44d1b13765d6498676ca6216e13fd |
| tests/test_openspec_review.py | f7068ebc7b8e785d0084b17b23a99db3a0cf787d | sha256:fd8a1ffcc318fbafa32043cc9d7aea162df45f87964f17ec2733ee3a30b4b86f |
| tests/test_suite_agents.py | e33833668b169881d34392189923dfcf4cc0f676 | sha256:366e5034515b0d4ee6c04b206759e89407c8e4268f000f29ba12e88e5714b127 |

## Plan review (2026-12-17)

Verdict approve at head a5d457bedfd99b92e7a51bc43827da618cec3f89.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
