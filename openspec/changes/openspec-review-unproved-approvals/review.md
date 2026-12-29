---
verdict: approve
phase: implementation
reviewed_at: 2026-12-29T16:57:02+00:00
head: 78ea5b4a0e0d86536666d3e72d377988fdc0b56d
round: 3
next_id: 11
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
| 1 | plan | pass | 77b5ee595d7eb0009d38687dcbc58602430234fc | 31a925f4e6dbe8d0b35bb784fb75367061cf9ad21cb7525c3e861d4218f955d0 | 69bf91b05b0b | changes-requested | 10 | 0 | 0 | 0 |  |
| 2 | plan | check | 489d399e14585375451b1968b87aa7dbc16a5639 | 4cb186e26ee2b6c696d7a1c039b9823c3b9d751384b2a58caa67eb2d79ee95fa | ac8678fa965d | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | 78ea5b4a0e0d86536666d3e72d377988fdc0b56d | 758730b9cf81fd91c9f3489dd8301e843985ddbbb63f361c06ce08700f55aaa5 | 52e40b2ef6f1 | approve | 0 | 0 | 0 | 10 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A failed run blocks in a row of any status | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1032 — "if row.get('verified') == 'fail':"; tests/test_openspec_review.py:4405 — "self.assertIn('verdict: changes-requested', result.stdout)"; tests/test_openspec_review.py:4407 — "self.assertIn("missing row 'Version flag'", self.ledger()[ident]['claim'])"; tests/test_openspec_review.py:4432 — "self.assertEqual(self.rows_of('verification-failed'), [])" |  | 3 |
| The archive gate refuses an ungraded requirement | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:646 — "ungraded = [row['requirement'] for row in requirements if row['grade'] not in GRADES]"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py:51 — "reason = gate.review_reason(root, change, check=True)"; tests/test_openspec_review.py:7293 — "self.assertIn('The tool prints help', reason)"; tests/test_openspec_review.py:7303 — "self.assertIsNone(self.decision('openspec archive alpha'))"; tests/test_openspec_review.py:7272 — "self.assertIsNone(self.decision('openspec archive alpha --yes'))"; tests/test_openspec_review.py:8512 — "self.fails('The tool prints help', 'no grade')" |  | 3 |
| A duplicate points at a live row | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2163 — "if not target_holds(next(row for row in ledger if row['id'] == args.evidence), raised):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1093 — "return target is not None and (target['disposition'] in TRIAGE_CLOSED - {'duplicate'} or target['id'] in raised)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1082 — "if by_id[target]['disposition'] == 'duplicate':"; tests/test_openspec_review.py:4455 — "self.refused(self.triage(failed, 'duplicate', '--evidence', target), target)"; tests/test_openspec_review.py:4468 — "self.refused(self.triage('R-1', 'duplicate', '--evidence', 'R-2'), 'R-2')"; tests/test_openspec_review.py:4479 — "self.refused(self.triage('R-1', 'duplicate', '--evidence', 'R-2'), 'R-2')"; tests/test_openspec_review.py:4425 — "self.ok(self.triage('R-1', 'duplicate', '--evidence', 'R-2'))" |  | 3 |
| Closed rows are not re-reported | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1194 — "orphaned = disposition == 'duplicate' and not target_holds(by_id.get(entry['basis']), targets)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1207 — "if disposition in TRIAGE_CLOSED and not orphaned and severity == entry['severity'] \\"; tests/test_openspec_review.py:4453 — "self.assertEqual(self.ledger()[failed]['basis'], f'reopened from duplicate: {target}')"; tests/test_openspec_review.py:4463 — "self.assertIn(failed, [row['id'] for row in self.table('Repeats')])"; tests/test_openspec_review.py:4487 — "self.assertIn('R-2', self.ledger())" |  | 3 |
| A narrow round starts a count of retries | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1540 — "if row['kind'] != RETRY:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1585 — "raise RoundRefused(f'nothing changed since round {number} at {replaced["head"]}: commit the fixes first')"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1850 — "if plan.kind == RETRY and not failed_requirements(text, plan):"; tests/test_openspec_review.py:1626 — "('retry', 2, 'retry 1 of 2: osr-verify grades what failed in round 4'))"; tests/test_openspec_review.py:1633 — "with self.assertRaisesRegex(LIB.RoundRefused, f'nothing changed since round 2 at {self.b}: commit the fixes first'):" |  | 3 |
| A verify retry reads only what failed | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:577 — "if row['grade'] != 'MET' or (plan.replaced and row['round'] == str(plan.number))]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2036 — "batch_lines[path].append(f"{RETRY_REQUIREMENTS}: {'; '.join(names) or 'none'}")"; tests/test_openspec_review.py:5403 — "self.assertEqual(self.prompt_lines('retry requirements'), [[f'retry requirements: {HONEST_REQUIREMENT}']])"; tests/test_openspec_review.py:5426 — "{HONEST_REQUIREMENT: ('MET', '2'), name: ('MET', '1')})"; tests/test_openspec_review.py:5992 — "self.refused(self.verify_prior(self.a), f'nothing changed since round 1 at {self.a}: commit the fixes first')" |  | 3 |
| A rerun replaces the round cleanly | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1195 — "if disposition == '' or (ident in kept and not orphaned"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1187 — "named = {entry['basis'] for entry in ledger if entry['disposition'] == 'duplicate'}  # before a duplicate reopens"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1117 — "if reopened and reopened.group(1) == 'duplicate' and duplicate_problem(ledger, row['id'], reopened.group(3) or ''):"; tests/test_openspec_review.py:4485 — "self.assertIn('verdict: changes-requested', result.stdout)"; tests/test_openspec_review.py:4486 — "self.assertTrue(self.open_in_findings('R-1'))"; tests/test_openspec_review.py:4069 — "self.assertEqual((entry['disposition'], entry['basis']), ('deferred', basis))"; tests/test_openspec_review.py:4251 — "self.assertEqual(ledger['R-5']['disposition'], '')" |  | 3 |
| A cut quote of a failed run keeps a hash | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1012 — "return whole[:QUOTE_CHARS - len(mark)].rstrip() + mark"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1035 — "cut_quote(f"{row['scenario']}: {row.get('covered_by', '')}"))"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1043 — "cut_quote(command))"; tests/test_openspec_review.py:4503 — "self.assertEqual(len(self.rows_of('unmatched-failure')), 2)"; tests/test_openspec_review.py:4525 — "self.assertRegex(quotes[1], r'^(cd )+c?d? … [0-9a-f]{12}$')"; tests/test_openspec_review.py:4531 — "self.assertEqual(len(quotes), 2)" |  | 3 |
| A retry with nothing to grade is a pass | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1851 — "plan = dataclasses.replace(plan, kind=PASS, attempt=1,"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1693 — "refuse_missing_runs(change_root, read_runs(Path(args.runs)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1701 — "runs = joined_runs(failed, runs)"; tests/test_openspec_review.py:4551 — "self.assertIn('nothing to grade', line)"; tests/test_openspec_review.py:4570 — "self.assertIn('round 2: pass', self.round_line(head))"; tests/test_openspec_review.py:5501 — "self.refused(self.round_at(b, grades=[grade()], runs=self.RUNS), command)"; tests/test_openspec_review.py:5522 — "self.assertIn('- exit 1: `check 1.1` (round 1)', self.run_lines())"; tests/test_openspec_review.py:5534 — "self.assertIn('- exit 1: `check 1.1` (round 2)', self.run_lines())"; tests/test_openspec_review.py:5543 — "self.assertEqual(unknown['verified'], 'not-run')"; tests/test_openspec_review.py:6823 — "self.assertEqual([row['kind'] for row in self.table('Rounds')], ['pass', 'pass', 'check', 'pass'])" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A missing row whose test fails | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_missing_row_whose_test_fails_blocks | covered | pass | 3 |
| A missing row whose test passes | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_missing_row_whose_test_passes_adds_no_row | covered | pass | 3 |
| A pass that stopped early | tests/test_openspec_review.py: GateTests.test_a_requirement_with_no_grade_is_denied | covered | pass | 3 |
| The operator accepted the row | tests/test_openspec_review.py: GateTests.test_a_requirement_with_no_grade_is_denied | covered | pass | 3 |
| Every requirement has a grade | tests/test_openspec_review.py: GateTests.test_graded_requirements_are_allowed | covered | pass | 3 |
| A record with no table | tests/test_openspec_review.py: GateTests.test_allowed_archive | covered | pass | 3 |
| The record command | tests/test_openspec_review.py: CheckTests.test_a_requirement_with_no_grade_fails | covered | pass | 3 |
| Self duplicate | tests/test_openspec_review.py: RoundsTests.test_self_duplicate | covered | pass | 3 |
| Chain of duplicates | tests/test_openspec_review.py: RoundsTests.test_chain_of_duplicates | covered | pass | 3 |
| Unknown target | tests/test_openspec_review.py: RoundsTests.test_unknown_target | covered | pass | 3 |
| A target becomes a duplicate | tests/test_openspec_review.py: RoundsTests.test_a_target_becomes_a_duplicate | covered | pass | 3 |
| A resolved target | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_duplicate_of_a_resolved_row_counts_again, RoundsTests.test_self_duplicate | covered | pass | 3 |
| An open target of an earlier round | tests/test_openspec_review.py: UnprovedApprovalTests.test_triage_refuses_a_duplicate_of_an_open_row_of_an_earlier_round | covered | pass | 3 |
| A target that the operator closed | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_duplicate_of_a_row_that_the_operator_closed_stays_closed | covered | pass | 3 |
| A rerun no longer raises the target | tests/test_openspec_review.py: UnprovedApprovalTests.test_triage_refuses_a_target_that_a_rerun_no_longer_raises | covered | pass | 3 |
| Refuted row raised again | tests/test_openspec_review.py: RoundsTests.test_refuted_row_raised_again | covered | pass | 3 |
| A closed note comes back as a blocker | tests/test_openspec_review.py: RoundsTests.test_a_closed_note_comes_back_as_a_blocker | covered | pass | 3 |
| A duplicate whose target is raised | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_duplicate_of_a_raised_row_is_a_repeat | covered | pass | 3 |
| A duplicate whose target was resolved | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_duplicate_of_a_resolved_row_counts_again | covered | pass | 3 |
| A rerun after a duplicate triage | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_rerun_that_drops_the_target_opens_the_duplicate | covered | pass | 3 |
| A failure after two earlier retries | tests/test_openspec_review.py: RoundKindTests.test_narrow_starts_a_count_of_retries | covered | pass | 3 |
| A fix that is not committed | tests/test_openspec_review.py: RoundKindTests.test_narrow_rerun_and_a_fix_that_is_not_committed | covered | pass | 3 |
| A retry of two requirements | tests/test_openspec_review.py: VerifyTests.test_retry_reads_failed, VerifyTests.test_retry_keeps_what_it_does_not_grade | covered | pass | 3 |
| No commit since the last pass | tests/test_openspec_review.py: VerifyTests.test_retry_needs_a_new_commit | covered | pass | 3 |
| A rerun undoes a reopen | tests/test_openspec_review.py: RoundsTests.test_a_rerun_undoes_a_reopen | covered | pass | 3 |
| A rerun of a round that reopened, regressed and repeated | tests/test_openspec_review.py: RoundsTests.test_a_rerun_of_a_round_that_reopened_regressed_and_repeated | covered | pass | 3 |
| A rerun keeps a reopen of an earlier round | tests/test_openspec_review.py: RoundsTests.test_a_rerun_keeps_a_reopen_of_an_earlier_round | covered | pass | 3 |
| A rerun keeps the duplicate rules | tests/test_openspec_review.py: RoundsTests.test_a_rerun_leaves_a_duplicate_open_when_its_target_changed | covered | pass | 3 |
| A row closed between two runs comes back higher | tests/test_openspec_review.py: RoundsTests.test_a_rerun_reopens_a_row_closed_between_the_runs_at_a_higher_severity | covered | pass | 3 |
| A rerun no longer raises the target of a duplicate | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_rerun_that_drops_the_target_opens_the_duplicate | covered | pass | 3 |
| Two long commands | tests/test_openspec_review.py: UnprovedApprovalTests.test_two_commands_with_one_long_prefix_have_a_row_each | covered | pass | 3 |
| The same long command again | tests/test_openspec_review.py: UnprovedApprovalTests.test_the_same_long_command_is_a_repeat | covered | pass | 3 |
| The limit of the cut | tests/test_openspec_review.py: UnprovedApprovalTests.test_the_limit_of_the_cut | covered | pass | 3 |
| Two long verification rows | tests/test_openspec_review.py: UnprovedApprovalTests.test_two_long_verification_rows_have_a_row_each | covered | pass | 3 |
| A row of an older version | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_row_of_the_old_form_does_not_match | covered | pass | 3 |
| The only blocker was refuted | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_refuted_blocker_leads_to_a_pass | covered | pass | 3 |
| A plan check before the retry | tests/test_openspec_review.py: NarrowTests.test_a_plan_check_before_a_retry | covered | pass | 3 |
| A rerun of a retry that graded nothing | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_rerun_of_a_retry_that_graded_nothing_is_a_pass | covered | pass | 3 |
| A failed command that the pass does not run | tests/test_openspec_review.py: VerifyTests.test_the_pass_that_replaces_a_retry_needs_each_verify_command | covered | pass | 3 |
| A failed test that the new matrix no longer names | tests/test_openspec_review.py: VerifyTests.test_the_pass_that_replaces_a_retry_keeps_a_failed_matrix_run | covered | pass | 3 |
| A requirement below MET | tests/test_openspec_review.py: VerifyTests.test_retry_reads_failed | covered | pass | 3 |
| A file of the change is not committed | tests/test_openspec_review.py: UnprovedApprovalTests.test_a_retry_with_nothing_to_grade_still_needs_a_commit | covered | pass | 3 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py` (round 3)
- exit 0: `mise run check` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_missing_row_whose_test_fails_blocks` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_missing_row_whose_test_passes_adds_no_row` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_requirement_with_no_grade_is_denied` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_graded_requirements_are_allowed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_allowed_archive` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_requirement_with_no_grade_fails` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_self_duplicate` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_chain_of_duplicates` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_unknown_target` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_a_target_becomes_a_duplicate` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_duplicate_of_a_resolved_row_counts_again` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_triage_refuses_a_duplicate_of_an_open_row_of_an_earlier_round` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_duplicate_of_a_row_that_the_operator_closed_stays_closed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_triage_refuses_a_target_that_a_rerun_no_longer_raises` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_refuted_row_raised_again` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_a_closed_note_comes_back_as_a_blocker` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_duplicate_of_a_raised_row_is_a_repeat` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_rerun_that_drops_the_target_opens_the_duplicate` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_starts_a_count_of_retries` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_rerun_and_a_fix_that_is_not_committed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_retry_reads_failed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_retry_keeps_what_it_does_not_grade` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_retry_needs_a_new_commit` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_a_rerun_undoes_a_reopen` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_a_rerun_of_a_round_that_reopened_regressed_and_repeated` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_a_rerun_keeps_a_reopen_of_an_earlier_round` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_a_rerun_leaves_a_duplicate_open_when_its_target_changed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_a_rerun_reopens_a_row_closed_between_the_runs_at_a_higher_severity` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_two_commands_with_one_long_prefix_have_a_row_each` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_the_same_long_command_is_a_repeat` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_the_limit_of_the_cut` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_two_long_verification_rows_have_a_row_each` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_row_of_the_old_form_does_not_match` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_refuted_blocker_leads_to_a_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_plan_check_before_a_retry` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_rerun_of_a_retry_that_graded_nothing_is_a_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_the_pass_that_replaces_a_retry_needs_each_verify_command` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_the_pass_that_replaces_a_retry_keeps_a_failed_matrix_run` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_retry_with_nothing_to_grade_still_needs_a_commit` (round 3)

## Dropped

None.

## Lens notes

- verify: The gate returns one reason at a time, as before: a record that also has the verdict changes-requested is refused for that verdict first, and the ungraded requirement is named once that fault is gone. The record is refused in each case.
- verify: The gate test of a stopped pass uses a record of the retired lenses with no `verify: partial` entry. No branch of record_reason() on the partial status stands before the grade check, so the test still proves the rule.
- verify: The test of 'A target that the operator closed' runs accepted and refuted. No test records a duplicate of a deferred target, which target_holds() reads from the same set.
- verify: The test of 'A resolved target' does not compare review.md before and after. RoundsTests.test_self_duplicate makes that check for a refusal through the same raise in triage().
- verify: unlisted-edge: a hand-edited `## Coverage matrix` that does not parse. The pass that replaces a retry calls carried_matrix() with no handler, so the merge ends in a traceback, where a retry prints REFUSED. No review.md is written in either case.
- verify: unlisted-edge: a failed command of more than 200 characters whose text with squashed whitespace has 200 or fewer. cut_quote() keeps the whole squashed text with no hash, so the key still names one command.
- verify: The new tests start each command as a subprocess and wait for its exit, so none relies on a signal of another component.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | deviates-design | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: An open target of an earlier round"],"`R-2` has no disposition, the latest round did not raise it, and the author marks `R-1` as a `duplicate` of `R-2`"] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D2 lets triage read `last` as proof that the latest round raised the target, but a rerun leaves `last` at the round number on a row that it no longer raises. Example: a round raises R-1 and R-2, and a rerun of it raises R-1 only. R-2 stays in the ledger when it came from an earlier round, or when a duplicate named it, which is the state of the scenario 'A rerun after a duplicate triage'. R-2 is then open with `last` equal to the latest round and is not in `## Findings`. Triage accepts R-1 as a duplicate of R-2, and the recomputed verdict drops the blocker R-1 with nothing in its place. |
| R-2 | 1 | 3 | should-fix | deviates-design | wrong-behaviour | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A duplicate points at a live row"],"or while the latest round raised it and it is open or `fixed`"] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  | severity? blocker 0.88 | The `last` cell cannot enforce 'the latest round raised it'. When a merge resolves a fixed row it sets `last` to that round, and a rerun of the round restores the row to `fixed` but leaves `last`. A probe of resolve_fixed_rows() and undo_round() gave this: round 2 resolves R-2, a partial rerun of round 2 does not raise R-2, and R-2 is `fixed` with `last` 2. By the rule of D2, triage then accepts the failed-run row R-1 as a duplicate of R-2. R-2 is not in `## Findings`, so the recomputed verdict loses the blocker. |
| R-3 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A cut quote of a failed run keeps a hash"],"A quote of 200 characters or fewer SHALL stay as it is."] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | No scenario and no task tests the limit of the cut: a quote of exactly 200 characters, which must stay as it is, and one of 201, which must end in the hash and stay within 200. The scenarios use only long `ctl-unmatched` commands, so an off-by-one that rewrites a 200-character key passes, and so does a merge that leaves `ctl-verify` on the old cut. |
| R-4 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A retry with nothing to grade is a pass"],"A rerun of an earlier retry that graded nothing SHALL be a pass too."] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | The rerun sentence of the requirement has no scenario and no planned test, and D4 does not hold it for the record that the plan-check fault leaves behind. A retry of an older version after a plan check writes each requirement as `not graded` with its own round number. On a rerun, failed_requirements() returns all of those rows, so it is not empty and the round stays a retry, although the earlier retry graded nothing. |
| R-5 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","Reuse"],"The table reader of the gate: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`"] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D5 gives the gate its own read of `## Requirements` and names no reuse of requirement_table(). The gate imports table readers from the lib, where no reader of this table exists, so the change would add a second one. |
| R-6 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D2: The sighting of a duplicate asks whether its target holds"],"The sighting is a repeat only when the target is among the rows that the round matched, or the operator accepted, deferred or refuted it."] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D2 states the 'target holds' rule twice, once for the merge (matched rows) and once for triage (ledger `last` cell), with no shared predicate. It also does not name duplicate_problem(), the existing place for duplicate refusals. |
| R-7 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D2: The sighting of a duplicate asks whether its target holds"],"The sighting is a repeat only when the target is among the rows that the round matched"] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | A duplicate can point at a target of a lower severity. A failed run (`ctl-verify`, `blocker`) that is a `duplicate` of an open `should-fix` stays closed while each round raises that `should-fix`, so the verdict is `approve-with-notes` with a failing test. Neither a scenario nor `## Not covered` names this input. |
| R-8 | 1 | 3 | suggestion | in-change |  | ["path","agents/bodies/osr-common.md",16] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  | severity? should-fix 0.72 | D2 acts on a sighting, and osr-verify is told not to raise a `duplicate` row again without new evidence. After the target of a duplicate agent finding is resolved, the agent can leave the finding out, so the merge sees no sighting and the row stays closed. Only the controller rows are sure to be sighted. |
| R-9 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D5: The gate reads the Requirements table"],"A record with no table passes, as a record of the retired lenses has none."] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D5 lets each implementation record with no `## Requirements` table pass, not only a record of the retired lenses. A record whose lens map holds `verify` and whose table is missing or empty proves no grade, and the gate allows it. |
| R-10 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D4: A retry with nothing to grade turns into a pass after the plan"],"When `failed_requirements()` is empty, `plan_of()` replaces the kind."] | resolved | resolved in round 3 from fixed 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D4 replaces the round kind in plan_of() after round_plan(). The closest pattern is the `narrow` callback, by which round_plan() itself turns a narrow round into a pass with its reason; D4 names neither it nor why not. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-unproved-approvals/.openspec.yaml | 0423e6f674060024ac5674f45e55bd3fb33a6715 |  |
| openspec/changes/openspec-review-unproved-approvals/clarify.md | b1c59045f82dee360edce8174952a5262dc0ee63 |  |
| openspec/changes/openspec-review-unproved-approvals/design.md | 0eb66ba950c46c581c2a43e6ad7cdd6267220c45 |  |
| openspec/changes/openspec-review-unproved-approvals/explore.md | edd77a5793a3627d1b1142881c18959e1c678481 |  |
| openspec/changes/openspec-review-unproved-approvals/proposal.md | 1ad1cd32f987eee935e3f7696824d52eb0feb36d |  |
| openspec/changes/openspec-review-unproved-approvals/specs/openspec-review-rounds/spec.md | 3ba413ca2c69558192d8627994b08654a693231f |  |
| openspec/changes/openspec-review-unproved-approvals/specs/openspec-review/spec.md | 3b939054b31295b0bb7a4f5aa60e0085d5f355f3 |  |
| openspec/changes/openspec-review-unproved-approvals/tasks.md | sha256:82fe4c3577d403126064a9d106246f66d6a8a05e639d411b6dde3a1bb869562c |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 9209906da4a290a998af796f5ec3b78945fe2df1 | sha256:295b96df3121264c774820a6026c56a7c5cfc3d1a2637154e0f5df88dd92b5b7 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | ad33e441f12d708b26d9e5b6c673b1b0529b0237 | sha256:b4265da72b52ae1a5c2c6fe9463ac3c9d9e5fdeeb156b248b309428e8e1deefc |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | e52cc6ed9143db60197a1d5b0fb27f5307429586 | sha256:f0c9948782d1b9e9d19e8d64bb313bd9df38b8554450250b9f7750cb5d4fa9e0 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 368c2f3d3f153c7e82b3dc0718890b3d67dee2d7 | sha256:1d439dab9cbaf9d0146fa5d2ce658b80a0f3bf9479b195930f419b101d06dfcf |
| tests/test_openspec_review.py | 18af8c7c5c0d6ba533171786fc145aab23e3b7f5 | sha256:a2ce6bde323df04a20e340154948cc56bf54e5fac7d15f20671961abeea74f92 |

## Plan review (2026-12-29)

Verdict approve at head 489d399e14585375451b1968b87aa7dbc16a5639.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
