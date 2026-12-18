---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-18T16:54:04+00:00
head: 44d7c426ee6bd8cb7ceb38d2da5b7e8e6ec164b2
round: 4
next_id: 24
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
| R-13 | verify | blocker | in-change | ver-1.1: Task 4.1 is not done: its box is open at the head. The runs file holds exit 0 for its command `mise run check`, so only the mark is missing.; ver-2.3: Task 4.1 is not done: its box is open at the head. verification-runs.txt holds `0 mise run check`, so only the mark is missing.; ver-3.8: Task 4.1 is not done: its box is open, although verification-runs.txt records `mise run check` with exit 0. | tasks.md > 4. Integration — "- [ ] 4.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none" | ver-1.1: Mark the box of task 4.1 and commit it, because its command exits 0.; ver-2.3: Tick the box of task 4.1 after `mise run check` exits 0 on the final commit.; ver-3.8: Run `mise run check` at the final head, then tick the box of task 4.1. |  | severity? should-fix 0.78 | unmet-requirement |
| R-14 | verify | blocker | in-change | ver-1.2: The changed test test_verify_retry_grades_only_what_failed asserts only that the rendered osr-verify.md holds some sentences, and runs no code of the project.; ver-3.5: The changed test_verify_retry_grades_only_what_failed only checks that the rendered osr-verify.md holds sentences. It runs no code of the project. | tests/test_suite_agents.py:276 — "self.assertIn('The `kind:` line says `pass`, `retry` or `narrow`.', section)" | ver-1.2: Remove the test, and add a read check of agents/bodies/osr-verify.md to task 3.1 of tasks.md for the kinds of a round.; ver-3.5: Replace the test with a read check of agents/bodies/osr-verify.md in tasks.md. |  |  | false-test |
| R-15 | verify | blocker | in-change | ver-1.3: The changed test test_lens_text_has_no_bound asserts only that the rendered lens files hold or lack some text, and runs no code of the project.; ver-3.6: The changed test_lens_text_has_no_bound only checks that the rendered agent files hold or lack sentences. It runs no code of the project. | tests/test_suite_agents.py:314 — "self.assertIn('If you are a plan agent and the `kind:` line says `check`, `retry` or `narrow`, stop with `Status: blocke" | ver-1.3: Remove the test, and add a read check of agents/bodies/osr-common.md to task 3.1 of tasks.md: a plan agent stops in a check, a retry or a narrow round.; ver-3.6: Replace the test with a read check of agents/bodies/osr-common.md in tasks.md. |  |  | false-test |
| R-16 | verify | blocker | in-change | ver-1.4: The changed test test_skill_starts_osr_verify_alone_in_a_retry asserts only that SKILL.md holds some text, and runs no code of the project.; ver-3.7: The changed test_skill_starts_osr_verify_alone_in_a_retry only checks that SKILL.md holds sentences. It runs no code of the project. | tests/test_suite_agents.py:321 — "'and `osr-verify` alone in an implementation retry or narrow round.', skill)" | ver-1.4: Remove the test, and add a read check of SKILL.md to task 3.2 of tasks.md: a retry or a narrow round starts osr-verify alone.; ver-3.7: Replace the test with a read check of SKILL.md in tasks.md. The NarrowTests and VerifyTests merges already prove which agent a later round needs. |  |  | false-test |
| R-17 | verify | blocker | in-change | ver-1.5: The changed test test_retry_rows_batch_body asserts only that the rendered osr-verify.md holds two sentences, and runs no code of the project.; ver-3.2: test_retry_rows_batch_body only checks that the rendered osr-verify.md holds two sentences. It runs no code of the project, and it is the only test of the scenario 'The rows a batch reads'. | tests/test_suite_agents.py:343 — "self.assertIn('In batch 1, also read each row that belongs to no requirement of any batch', batch)" | ver-1.5: Remove the test. Task 3.1 of tasks.md already has a read check for the rows of batch 1; add one for the rows that each other batch reads.; ver-3.2: Replace the test with a read check in tasks.md. Task 3.1 already has one for batch 1, so add one for the rule that a batch reads only the rows of its own requirements. Then drop the scenario about the body text from the delta spec, or state it as behaviour that a test can run. |  |  | false-test |
| R-18 | verify | blocker | in-change | ver-1.6: The changed test test_partial_rerun_skill asserts only that a section of SKILL.md holds some text, and runs no code of the project.; ver-3.3: The changed test_partial_rerun_skill only checks that SKILL.md holds a sentence about the ctl-lens row. It runs no code of the project. | tests/test_suite_agents.py:347 — "self.assertIn('A retry, a narrow round or a `--full` pass reruns it, and its `ctl-lens` row needs no disposition first.'" | ver-1.6: Remove the test, and add a read check of SKILL.md to task 3.2 of tasks.md: a rerun of a partial agent needs no disposition of its ctl-lens row.; ver-3.3: Replace the test with a read check of SKILL.md in tasks.md. test_lens_row_in_prior already proves the behaviour. |  |  | false-test |
| R-19 | verify | blocker | in-change | ver-1.7: The changed test test_gap_rows_skill asserts only that a section of SKILL.md holds some text, and runs no code of the project.; ver-3.4: The changed test_gap_rows_skill only checks that SKILL.md holds sentences about the gap rows. It runs no code of the project. | tests/test_suite_agents.py:353 — "self.assertIn('They need no disposition before a verify pass, a retry or a narrow round either.', check)" | ver-1.7: Remove the test, and add a read check of SKILL.md to task 3.2 of tasks.md: the gap rows need no disposition before a pass, a retry or a narrow round.; ver-3.4: Replace the test with a read check of SKILL.md in tasks.md. test_gap_rows_in_prior and test_gap_rows_filled already prove the behaviour. |  |  | false-test |
| R-20 | verify | blocker | in-change | Two reasons that round_plan gives itself never name the file. With one uncommitted edit of design.md the line says only `files of the change are not committed`, and with one changed delta spec it says only `the delta specs changed`. The requirement says that the line names the file when one file is the reason. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:988 — "return 'files of the change are not committed' if any(path != review for path in listed) else None" | Put the path of the uncommitted file and of the changed delta spec into the reason of the pass, through shown(), and assert the path in test_a_change_that_is_not_committed and test_the_delta_specs_changed. If a general reason is enough for these two cases, say so in the requirement instead. |  | severity? should-fix 0.73 | unmet-requirement |
| R-22 | verify | blocker | in-change | the requirement 'A round that cannot be narrow is a pass' is PARTIAL: Each case gives a pass, and each scenario has a test. But the requirement says `If one file is the reason, the line SHALL name it.` With one uncommitted edit of design.md, the line says only `files of the change are not committed` and names no file. With one changed delta spec, it says only `the delta specs changed`. | review > requirement — "A round that cannot be narrow is a pass" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-23 | verify | blocker | in-change | the requirement 'A verify batch of a retry reads only its own fixed rows' is PARTIAL: The body and the prior step do what the requirement states. The scenario 'The rows a batch reads' has one test, test_retry_rows_batch_body, which only checks that a document holds text (ver-2), so no test of project code proves it. | review > requirement — "A verify batch of a retry reads only its own fixed rows" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-21 | verify | should-fix | in-change | ver-2.2: The merge of a retry crashes with an IndexError when a plan check ran between the failed implementation round and the retry. The merge gives verify_run() the rounds of both phases, verify_run() returns [] at the kind `check`, and the merge then takes [0]. round_plan() filters the rounds by phase first, so it does plan a retry here. A plan pass in between is read as the start of the run.; ver-3.1: The merge of a retry crashes with an IndexError when a plan round stands between the verify run and the retry. The new line passes the rounds of both phases to verify_run(), which returns [] at a plan check, and then takes [0]. round_plan() filters by phase first, so it does plan that retry. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1680 — "verify_run([row for row in rounds if row['round'] < round_no])[0]" | ver-2.2: Keep only the rows with the phase args.phase in the list that line 1680 gives to verify_run(), and add a merge test with an implementation round that asks for a change, a plan check, and then a retry whose envelope is ok.; ver-3.1: Keep only the rows of args.phase in the list that line 1680 gives to verify_run(), as round_plan() does. Add a merge test with an implementation round that asks for a change, a plan check, and a retry whose envelope is ok. |  | severity? blocker 0.80 | wrong-behaviour |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 92f0cf3c92592a9122979eade500547e01cb73ad | 162148285a161f180223f183730243d7365cabcdf98ac89a766852a64c83a936 | c564b789bb6f | changes-requested | 12 | 0 | 0 | 0 |  |
| 2 | plan | check | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 54cf76d68ef9feefc8347724a3961680fe8ba16afd2325c3ca34a5bb229a5aa4 | ad9593929c6c | approve | 0 | 0 | 0 | 0 |  |
| 3 | plan | check | 74c655d637a138e06f05e26fc627096b82c8ebf6 | 329ea02b001e8c03c846656b3d34386f3a0a81643c43c32f8c835b77f2bbb596 | 1313a24ab45c | approve | 0 | 0 | 0 | 0 |  |
| 4 | implementation | pass | 44d7c426ee6bd8cb7ceb38d2da5b7e8e6ec164b2 | bc60a91d66e6a15dfe868f4acc240cfb19ae42bf796617eddf9dfb1058576eea | 1313a24ab45c | changes-requested | 11 | 0 | 0 | 12 |  |

## Judge

judge: 18 questions, 0.001 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| An ungraded requirement adds one row | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1043 — "add('ctl-ungraded', VERIFY_LENS, 'should-fix' if kind == PASS else 'blocker', 'ungraded'"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:984 — "needed[scenario] = needed.get(scenario, 0) + (block.name not in ungraded)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:707 — "stays = (lambda row: row['requirement'] not in asked) if plan.kind == NARROW else"; tests/test_openspec_review.py:6130 — "self.assertEqual((row['severity'], row['disposition']), ('blocker', ''))"; tests/test_openspec_review.py:6131 — "self.assertFalse([row for row in self.rows() if 'delta scenario' in row[4]])"; tests/test_openspec_review.py:4397 — "self.assertEqual([(row[2], row[-1]) for row in ungraded], [('should-fix', '')])"; tests/test_openspec_review.py:4610 — "self.assertEqual([row[2] for row in self.rows() if 'ungraded' in row[4] and self.HELP in row[4]], ['blocker'])"; tests/test_openspec_review.py:4618 — "self.assertFalse([row for row in self.rows() if 'ungraded' in row[4]])" |  | 4 |
| A round after an approval grades what changed | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1371 — "return dataclasses.replace(make(NARROW, scope.line()), scope=scope)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:656 — "if not tested.isdisjoint(block.scenarios) or names_path(places.get(block.name, ''), cited)}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:669 — "asked \|= {block.name for block in blocks if grades.get(block.name, {}).get('grade') != 'MET'}"; tests/test_openspec_review.py:5903 — "self.assertEqual(self.graded_in(), {'a': '1', 'b': '2', 'c': '1', 'd': '1', 'e': '1'})"; tests/test_openspec_review.py:5932 — "self.assert_narrow(self.late('src/a.py'), 'cba', 'src/a.py')"; tests/test_openspec_review.py:6026 — "self.assert_narrow(self.late('src/a.py'), 'ab', 'src/a.py', 'lib.py')" |  | 4 |
| A round that cannot be narrow is a pass | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:988 — "return 'files of the change are not committed' if any(path != review for path in listed) else None"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1370 — "return make(PASS, f'{before}, and {scope.reason}')"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:667 — "return NarrowScope(reason=f'no requirement names the changed file {shown(path)}')"; tests/test_openspec_review.py:6116 — "self.assert_pass(head, 'files of the change are not committed')"; tests/test_openspec_review.py:6061 — "'no requirement names the changed file src/util.py')" | Each case gives a pass, and each scenario has a test. But the requirement says `If one file is the reason, the line SHALL name it.` With one uncommitted edit of design.md, the line says only `files of the change are not committed` and names no file. With one changed delta spec, it says only `the delta specs changed`. | 4 |
| Two narrow rounds lead to a pass | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1365 — "if len(narrow_rounds(earlier)) >= NARROW_CAP:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1302 — "since = itertools.takewhile(lambda row: row['kind'] not in (PASS, 'full'), reversed(earlier))"; tests/test_openspec_review.py:1304 — "self.assertEqual(self.after(self.approved('pass', 'narrow')).kind, 'narrow')"; tests/test_openspec_review.py:1309 — "('pass', 'round 3 asked for no change, and 2 narrow rounds since the latest pass are the limit'))"; tests/test_openspec_review.py:1314 — "self.assertEqual(self.after(rounds).kind, 'pass')" |  | 4 |
| A narrow round keeps no old result of what it grades | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:493 — "return [row for row in rows if asked.isdisjoint(owners.get(row['scenario'], []))] + graded, [], [], outside"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:707 — "stays = (lambda row: row['requirement'] not in asked) if plan.kind == NARROW else \\"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1748 — "ignored: the matrix row of '{row['scenario']}', because no requirement of this"; tests/test_openspec_review.py:6128 — "['not graded', 'MET', 'MET', 'MET', 'MET'])"; tests/test_openspec_review.py:6140 — "self.assertEqual((row['status'], row['covered by'], row['added']), ('missing', '', '2'))"; tests/test_openspec_review.py:6148 — "self.assertEqual((row['covered by'], row['added']), ('tests/test_a.py: ATests.test_a', '1'))" |  | 4 |
| A narrow round rests on new test runs | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1644 — "refuse_missing_runs(change_root, read_runs(Path(args.runs)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:549 — "missing = [f'{filtered(command)} (task {task.number})' for task in tasks if not task.proof"; tests/test_openspec_review.py:6195 — "self.assertEqual((row['verified'], row['added']), ('fail', '1'))"; tests/test_openspec_review.py:6203 — "self.assertEqual(self.scenario('Does B')['verified'], 'not-run')"; tests/test_openspec_review.py:6209 — "self.assertEqual(self.review(), before)"; tests/test_openspec_review.py:6236 — "self.refused(self.merge_at(head, 'a', runs=runs), 'each Verify with command must run again')" |  | 4 |
| A narrow round keeps the gap of an earlier agent open | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:194 — "if lens_row_lens(entry) == VERIFY_LENS and entry['disposition'] == '' and entry['first'] < since:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1681 — "ctl += older_lens_rows(ledger, first_round['round']) if first_round['kind'] == NARROW else []"; tests/test_openspec_review.py:6168 — "self.assertEqual((row['disposition'], row['first'], row['last']), ('', 1, 2))"; tests/test_openspec_review.py:6178 — "self.assertEqual((self.table('Rounds')[-1]['kind'], self.lens_row()['disposition']), ('retry', ''))"; tests/test_openspec_review.py:6180 — "self.assertEqual(self.lens_row()['disposition'], 'resolved')"; tests/test_openspec_review.py:6186 — "self.assertIn('verdict: approve\\n', self.ok(self.merge_at(head, 'a')).stdout)" |  | 4 |
| A narrow round starts a count of retries | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1295 — "if row['kind'] != RETRY:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1338 — "if replaced and fixed and phase == 'implementation' and replaced['kind'] in (PASS, RETRY, NARROW) \\"; tests/test_openspec_review.py:1324 — "('retry', 2, 'retry 1 of 2: osr-verify grades what failed in round 4'))"; tests/test_openspec_review.py:1331 — "f'nothing changed since round 2 at {self.b}: commit the fixes first'" |  | 4 |
| A rerun of a narrow round grades the same requirements | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1342 — "rerun = make(replaced['kind'], f'a rerun of round {number}'"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:581 — "if row['grade'] != 'MET' or (plan.replaced and row['round'] == str(plan.number))]"; tests/test_openspec_review.py:6257 — "self.assertEqual(self.named(), 'a')"; tests/test_openspec_review.py:6267 — "self.assertIn('verdict: approve\\n', self.ok(self.merge_at(head, 'a')).stdout)" |  | 4 |
| A third failed verify escalates | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1375 — "if len(run) > RETRY_CAP:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:755 — "if plan.kind != RETRY or plan.attempt <= RETRY_CAP or not blockers:"; tests/test_openspec_review.py:5406 — "self.assertIn(f"the requirement '{HONEST_REQUIREMENT}' is NOT MET", escalation)"; tests/test_openspec_review.py:5414 — "self.refused(self.verify_prior(d), 'round 3 escalated after 2 retries')"; tests/test_openspec_review.py:1236 — "self.assertEqual(self.plan(rounds, self.b, specs='t').kind, 'pass')" |  | 4 |
| A lens row does not block the rerun of its lens | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1933 — "rerun = lambda entry: lens_row_lens(entry) in agents or (VERIFY_LENS in agents and is_gap_row(entry))"; tests/test_openspec_review.py:4476 — "self.assertEqual(entry['disposition'], '')"; tests/test_openspec_review.py:5922 — "self.assert_narrow(self.late('src/a.py'), 'ae', 'src/a.py')" |  | 4 |
| A rerun lens row closes after the lens returns ok | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:210 — "if lens in ran and lens not in incomplete and entry['disposition'] == '' and entry['id'] not in raised:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1140 — "same_lens = [e for e in ledger if e['disposition'] == '' and lens_row_lens(e) == row['lens']]"; tests/test_openspec_review.py:4482 — "('resolved', 'resolved in round 2: lens verify returned ok', 2)"; tests/test_openspec_review.py:4488 — "self.assertEqual((row['disposition'], row['last']), ('', 2))"; tests/test_openspec_review.py:4496 — "self.assertIn('lens verify reported blocked', row['claim'])"; tests/test_openspec_review.py:6168 — "self.assertEqual((row['disposition'], row['first'], row['last']), ('', 1, 2))" |  | 4 |
| The gap rows of a partial verify do not block a verify rerun | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1933 — "rerun = lambda entry: lens_row_lens(entry) in agents or (VERIFY_LENS in agents and is_gap_row(entry))"; tests/test_openspec_review.py:4538 — "self.assertEqual([entries[ident]['disposition'] for ident in gaps.values()], ['', ''])"; tests/test_openspec_review.py:4547 — "self.assertEqual(named, [real])" |  | 4 |
| A verify batch of a retry reads only its own fixed rows | PARTIAL | agents/bodies/osr-verify.md:95 — "In batch 1, also read each row that belongs to no requirement of any batch"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1962 — "lines.append(f"{RETRY_ROWS}: {', '.join(retry_rows(ledger or [])) or 'none'}")"; tests/test_openspec_review.py:4269 — "self.assertEqual(rows[0], rows[1])" | The body and the prior step do what the requirement states. The scenario 'The rows a batch reads' has one test, test_retry_rows_batch_body, which only checks that a document holds text (ver-2), so no test of project code proves it. | 4 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A partial batch | tests/test_openspec_review.py: VerifyTests.test_ctl_ungraded; tests/test_openspec_review.py: VerifyTests.test_ungraded_no_absent | covered | pass | 4 |
| A requirement left ungraded by an earlier round | tests/test_openspec_review.py: VerifyTests.test_ungraded_from_earlier_round; tests/test_openspec_review.py: VerifyTests.test_gap_row_old_record | covered | pass | 4 |
| A failing requirement that a partial retry leaves out | tests/test_openspec_review.py: VerifyTests.test_partial_retry_keeps_failing_grade | covered | pass | 4 |
| A graded requirement with a missing row | tests/test_openspec_review.py: VerifyTests.test_graded_missing_row_absent | covered | pass | 4 |
| Decide on an ungraded row | tests/test_openspec_review.py: VerifyTests.test_decide_ungraded_log | covered | pass | 4 |
| A requirement that a narrow round leaves out | tests/test_openspec_review.py: NarrowTests.test_a_requirement_that_the_agent_leaves_out | covered | pass | 4 |
| One late test case | tests/test_openspec_review.py: NarrowTests.test_one_late_test_case | covered | pass | 4 |
| A file that two requirements name | tests/test_openspec_review.py: NarrowTests.test_a_file_that_two_requirements_name | covered | pass | 4 |
| A deleted file | tests/test_openspec_review.py: NarrowTests.test_a_deleted_file | covered | pass | 4 |
| A requirement with no grade | tests/test_openspec_review.py: NarrowTests.test_a_requirement_with_no_grade | covered | pass | 4 |
| A shared scenario name | tests/test_openspec_review.py: NarrowTests.test_a_shared_scenario_name | covered | pass | 4 |
| A chain of shared names | tests/test_openspec_review.py: NarrowTests.test_a_chain_of_shared_names | covered | pass | 4 |
| The approval came from a retry | tests/test_openspec_review.py: NarrowTests.test_the_approval_came_from_a_retry | covered | pass | 4 |
| A new file mode | tests/test_openspec_review.py: NarrowTests.test_a_new_file_mode | covered | pass | 4 |
| A cited file that the change never edited | tests/test_openspec_review.py: NarrowTests.test_a_cited_file_that_the_change_never_edited | covered | pass | 4 |
| A file that no requirement names | tests/test_openspec_review.py: NarrowTests.test_a_file_that_no_requirement_names | covered | pass | 4 |
| One named file and one other file | tests/test_openspec_review.py: NarrowTests.test_one_named_file_and_one_other_file | covered | pass | 4 |
| A path that ends like another path | tests/test_openspec_review.py: NarrowTests.test_a_path_that_ends_like_another_path, NarrowTests.test_names_path | covered | pass | 4 |
| A quote that mentions a file | tests/test_openspec_review.py: NarrowTests.test_a_quote_that_mentions_a_file | covered | pass | 4 |
| A file name with a line break | tests/test_openspec_review.py: NarrowTests.test_a_line_break_in_a_file_name | covered | pass | 4 |
| The head of the round before is gone | tests/test_openspec_review.py: NarrowTests.test_a_head_that_is_gone | covered | pass | 4 |
| The operator asks for a pass | tests/test_openspec_review.py: NarrowTests.test_the_operator_asks_for_a_pass | covered | pass | 4 |
| A new file | tests/test_openspec_review.py: NarrowTests.test_a_new_file | covered | pass | 4 |
| A text edit of the proposal | tests/test_openspec_review.py: NarrowTests.test_a_text_edit_of_the_proposal | covered | pass | 4 |
| A checkbox mark | tests/test_openspec_review.py: NarrowTests.test_a_checkbox_mark | covered | pass | 4 |
| The delta specs changed | tests/test_openspec_review.py: NarrowTests.test_the_delta_specs_changed | covered | pass | 4 |
| A wrong base | tests/test_openspec_review.py: NarrowTests.test_a_wrong_base | covered | pass | 4 |
| A record with no reviewed files | tests/test_openspec_review.py: NarrowTests.test_a_record_with_no_reviewed_files | covered | pass | 4 |
| A change that is not committed | tests/test_openspec_review.py: NarrowTests.test_a_change_that_is_not_committed | covered | pass | 4 |
| No changed file | tests/test_openspec_review.py: NarrowTests.test_no_changed_file | covered | pass | 4 |
| A second late commit | tests/test_openspec_review.py: RoundKindTests.test_narrow_a_second_late_commit | covered | pass | 4 |
| A third late commit | tests/test_openspec_review.py: RoundKindTests.test_narrow_a_third_late_commit | covered | pass | 4 |
| A retry between two narrow rounds | tests/test_openspec_review.py: RoundKindTests.test_narrow_the_limit_counts_across_a_retry | covered | pass | 4 |
| After the new pass | tests/test_openspec_review.py: RoundKindTests.test_narrow_after_the_new_pass | covered | pass | 4 |
| A requirement that the agent leaves out | tests/test_openspec_review.py: NarrowTests.test_a_requirement_that_the_agent_leaves_out | covered | pass | 4 |
| A test that the late commit removed | tests/test_openspec_review.py: NarrowTests.test_a_test_that_the_late_commit_removed | covered | pass | 4 |
| A matrix row outside the round | tests/test_openspec_review.py: NarrowTests.test_a_matrix_row_outside_the_round | covered | pass | 4 |
| A kept requirement whose test now fails | tests/test_openspec_review.py: NarrowTests.test_a_kept_requirement_whose_test_now_fails | covered | pass | 4 |
| A kept requirement whose test did not run | tests/test_openspec_review.py: NarrowTests.test_a_kept_requirement_whose_test_did_not_run | covered | pass | 4 |
| A task command that did not run | tests/test_openspec_review.py: NarrowTests.test_a_task_command_that_did_not_run | covered | pass | 4 |
| Two commands that the secret filter hides | tests/test_openspec_review.py: NarrowTests.test_two_task_commands_that_the_secret_filter_hides, NarrowTests.test_a_task_command_that_the_secret_filter_hides | covered | pass | 4 |
| A task that names the phrase | tests/test_openspec_review.py: NarrowTests.test_a_task_that_names_the_phrase | covered | pass | 4 |
| The command of a proof task | tests/test_openspec_review.py: NarrowTests.test_the_command_of_a_proof_task | covered | pass | 4 |
| A partial pass before the narrow round | tests/test_openspec_review.py: NarrowTests.test_a_gap_of_the_pass_stays_open | covered | pass | 4 |
| A partial narrow round | tests/test_openspec_review.py: NarrowTests.test_a_gap_of_the_narrow_round_closes_in_a_rerun | covered | pass | 4 |
| A failure after two earlier retries | tests/test_openspec_review.py: RoundKindTests.test_narrow_starts_a_count_of_retries | covered | pass | 4 |
| A fix that is not committed | tests/test_openspec_review.py: RoundKindTests.test_narrow_rerun_and_a_fix_that_is_not_committed | covered | pass | 4 |
| A second merge at the same head | tests/test_openspec_review.py: NarrowTests.test_a_second_merge_at_the_same_head | covered | pass | 4 |
| A rerun after a partial envelope | tests/test_openspec_review.py: NarrowTests.test_a_rerun_after_a_partial_envelope | covered | pass | 4 |
| Escalation | tests/test_openspec_review.py: VerifyTests.test_third_failure_escalates | covered | pass | 4 |
| A fourth pass is refused | tests/test_openspec_review.py: VerifyTests.test_third_failure_escalates | covered | pass | 4 |
| The spec changed | tests/test_openspec_review.py: RoundKindTests.test_round_kind_third_failure_escalates | covered | pass | 4 |
| The row reaches the lens | tests/test_openspec_review.py: VerifyTests.test_lens_row_in_prior | covered | pass | 4 |
| The lens returns ok | tests/test_openspec_review.py: VerifyTests.test_lens_row_resolved | covered | pass | 4 |
| The lens is partial again | tests/test_openspec_review.py: VerifyTests.test_lens_row_stays_open | covered | pass | 4 |
| Partial, then blocked | tests/test_openspec_review.py: VerifyTests.test_lens_row_blocked_after_partial | covered | pass | 4 |
| A retry over the gap rows | tests/test_openspec_review.py: VerifyTests.test_gap_rows_in_prior | covered | pass | 4 |
| A gap row beside a real row | tests/test_openspec_review.py: VerifyTests.test_gap_row_beside_real_row | covered | pass | 4 |
| The rows a batch reads | tests/test_suite_agents.py: SuiteAgentTemplateTests.test_retry_rows_batch_body | partial | pass | 4 |
| Batch prompts keep the shared line | tests/test_openspec_review.py: VerifyTests.test_retry_rows_batch_shared | covered | pass | 4 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests` (round 4)
- exit 0: `mise run test tests/test_suite_agents.py` (round 4)
- exit 0: `mise run lint` (round 4)
- exit 0: `mise run check` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_chain_of_shared_names` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_change_that_is_not_committed` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_checkbox_mark` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_cited_file_that_the_change_never_edited` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_deleted_file` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_file_that_no_requirement_names` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_file_that_two_requirements_name` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_gap_of_the_narrow_round_closes_in_a_rerun` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_gap_of_the_pass_stays_open` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_head_that_is_gone` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_kept_requirement_whose_test_did_not_run` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_kept_requirement_whose_test_now_fails` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_line_break_in_a_file_name` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_matrix_row_outside_the_round` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_file` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_file_mode` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_path_that_ends_like_another_path` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_quote_that_mentions_a_file` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_record_with_no_reviewed_files` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_requirement_that_the_agent_leaves_out` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_requirement_with_no_grade` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_after_a_partial_envelope` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_second_merge_at_the_same_head` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_shared_scenario_name` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_task_command_that_did_not_run` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_task_command_that_the_secret_filter_hides` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_task_that_names_the_phrase` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_test_that_the_late_commit_removed` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_text_edit_of_the_proposal` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_wrong_base` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_names_path` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_no_changed_file` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_late_test_case` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_named_file_and_one_other_file` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_approval_came_from_a_retry` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_command_of_a_proof_task` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_delta_specs_changed` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_operator_asks_for_a_pass` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_two_task_commands_that_the_secret_filter_hides` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_a_second_late_commit` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_a_third_late_commit` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_after_the_new_pass` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_rerun_and_a_fix_that_is_not_committed` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_starts_a_count_of_retries` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_the_limit_counts_across_a_retry` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_round_kind_third_failure_escalates` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ctl_ungraded` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_decide_ungraded_log` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_gap_row_beside_real_row` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_gap_row_old_record` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_gap_rows_in_prior` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_graded_missing_row_absent` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_lens_row_blocked_after_partial` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_lens_row_in_prior` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_lens_row_resolved` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_lens_row_stays_open` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_partial_retry_keeps_failing_grade` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_retry_rows_batch_shared` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_third_failure_escalates` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ungraded_from_earlier_round` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ungraded_no_absent` (round 4)
- exit 0: `mise run test tests/test_suite_agents.py::SuiteAgentTemplateTests::test_retry_rows_batch_body` (round 4)

## Dropped

None.

## Lens notes

- verify: Each read check of tasks 3.1 and 3.2 holds at the head.
- verify: The findings ver-2 to ver-7 are on older tests whose expected text this change edited. None of them is the test of a scenario of this batch, so they lower no grade here.
- verify: The test of the scenario 'A partial batch' uses one ungraded requirement, not six. The merge adds the row in a loop over the ungraded requirements, so the count does not change the result.
- verify: unlisted-edge: names_path() takes a space as the start of a path. So a changed file `b.py` counts as named by a cell that holds only `my b.py`, and the round can be narrow where a pass is due.
- verify: ver-2 lowers no grade of this batch. A plan round cannot start while a ctl-lens row of verify has no disposition, so the crash meets no open row that the requirement about the earlier gap covers.
- verify: The changed assertions of tests/test_suite_agents.py (lines 276, 314, 321, 343, 347 and 353) check the text of an agent body or of SKILL.md. They belong to no requirement of batch 2, so this batch does not grade them.
- verify: ver-1 comes from a read of the code, not from a run. It lowers no grade: round_plan() still gives the retry and its count, and a plan merge already drops ## Requirements, so such a retry names no requirement. The crash itself is new in this change.
- verify: unlisted-edge: a plan round between an implementation round that asked for a change and its retry leaves review.md with no ## Requirements, so the retry prompt says `retry requirements: none`. The change did not introduce this.
- verify: No test runs the second retry after a narrow round up to the escalation. The code uses one path for a pass and a narrow round, and the scenarios do not ask for it.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 4 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"`--full --reason` still starts a pass over the whole change."] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | No requirement, scenario or read check carries the item that --full --reason still starts a pass after an approval, and the new requirement states narrow for that case with no exception. |
| R-2 | 1 | 4 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D3: The rules run in one order, and each one gives a reason"],"No requirement names a changed file."] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | No scenario has two changed files of which a requirement names only one. Rule 8 of D3 can be read as "no changed file is named", and that reading gives a narrow round here, against I3. |
| R-3 | 1 | 4 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A third late commit"],"round 1 is a pass, rounds 2 and 3 are narrow, each one approved"] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | No scenario proves that a second narrow round is allowed. The three scenarios of the limit start with two narrow rounds or with none since the pass, so a limit of one passes each test. |
| R-4 | 1 | 4 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: What a narrow round grades"],"The last rule repeats until it adds nothing."] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | D4 repeats the shared-name rule until it adds nothing, but the one scenario needs a single step. A single-step build passes it, and then a requirement outside the round shares a scenario name with one inside it. |
| R-5 | 1 | 4 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: What a narrow round grades"],"So `a/b.py` does not match in `x/a/b.py`."] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | D4 sets a whole-path match, and no scenario or task tests a near miss. D4 says that a chance match only adds a requirement, but it also defeats rule 8: an unnamed `a/b.py` beside a named `x/a/b.py` gives a narrow round and not a pass. |
| R-6 | 1 | 4 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",1312] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | round_plan lists the kinds that refuse a rerun at the same head after a row was triaged fixed. Neither the design nor a task adds narrow there, so a failed narrow round with a fix that is not committed runs again as a rerun, where a pass or a retry says to commit first. |
| R-7 | 1 | 4 | should-fix | in-change | false-test | ["artifact",["tasks.md","3. The agent and the skill"],"Add tests of the prompt lines, with one batch and with two, to `NarrowTests`."] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | Task 3.1 adds the tests of the prompt lines to NarrowTests, but its Verify command runs tests/test_suite_agents.py only, so the task passes with those tests red. It also asks for no test that `changed files:` is absent in a rerun. |
| R-8 | 1 | 4 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",920] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | With openspec/ in a subdirectory of the git repository, `## Reviewed files` holds paths from the git top, while evidence holds paths from the repository root of the review. The whole-path match then never holds, so each round after an approval is a pass. |
| R-9 | 1 | 4 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: The approval came from a retry"],"the retry in round 2 approved, and one commit then changes a file that one requirement names"] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  | scope? deviates-design 0.66 | After a retry approved, the recorded content is that of the retry. A file that the fix commit changed and that a kept MET requirement names then counts as unchanged, so the narrow round keeps a grade from before that change. Today the next pass reads it again. |
| R-10 | 1 | 4 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",741] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  | severity? blocker 0.60 | The merge reads each run through a secret filter. A `Verify with` command that looks like a secret becomes a marker, so the new refusal of D6 finds no run of it although --runs holds one, and the narrow round can never merge. |
| R-11 | 1 | 4 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A wrong base"],"misses a file of `## Reviewed files` that is outside the change directory"] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | The scenario "A wrong base" gives a pass for any recorded file outside the change directory that the base list misses. `openspec/review.json` is in each table and mostly not in that list, so the scenario as written makes each round a pass. Only D2 leaves the file out. |
| R-12 | 1 | 4 | suggestion | in-change |  | ["artifact",["design.md","Reuse"],"The list of requirements, the batches and the prompt lines follow the retry in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`."] | resolved | resolved in round 4 from fixed 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  | severity? should-fix 0.65 | Reuse omits the retry merge functions that the narrow round varies on purpose. Name them and the parameter, or a parallel copy of the retry branches can grow. |
| R-13 | 4 | 4 | blocker | in-change | unmet-requirement | ["artifact",["tasks.md","4. Integration"],"- [ ] 4.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none"] | fixed | 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  | severity? should-fix 0.78 | ver-1.1: Task 4.1 is not done: its box is open at the head. The runs file holds exit 0 for its command `mise run check`, so only the mark is missing.; ver-2.3: Task 4.1 is not done: its box is open at the head. verification-runs.txt holds `0 mise run check`, so only the mark is missing.; ver-3.8: Task 4.1 is not done: its box is open, although verification-runs.txt records `mise run check` with exit 0. |
| R-14 | 4 | 4 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",276] | fixed | 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.2: The changed test test_verify_retry_grades_only_what_failed asserts only that the rendered osr-verify.md holds some sentences, and runs no code of the project.; ver-3.5: The changed test_verify_retry_grades_only_what_failed only checks that the rendered osr-verify.md holds sentences. It runs no code of the project. |
| R-15 | 4 | 4 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",314] | fixed | 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.3: The changed test test_lens_text_has_no_bound asserts only that the rendered lens files hold or lack some text, and runs no code of the project.; ver-3.6: The changed test_lens_text_has_no_bound only checks that the rendered agent files hold or lack sentences. It runs no code of the project. |
| R-16 | 4 | 4 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",321] | fixed | 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.4: The changed test test_skill_starts_osr_verify_alone_in_a_retry asserts only that SKILL.md holds some text, and runs no code of the project.; ver-3.7: The changed test_skill_starts_osr_verify_alone_in_a_retry only checks that SKILL.md holds sentences. It runs no code of the project. |
| R-17 | 4 | 4 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",343] | fixed | 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.5: The changed test test_retry_rows_batch_body asserts only that the rendered osr-verify.md holds two sentences, and runs no code of the project.; ver-3.2: test_retry_rows_batch_body only checks that the rendered osr-verify.md holds two sentences. It runs no code of the project, and it is the only test of the scenario 'The rows a batch reads'. |
| R-18 | 4 | 4 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",347] | fixed | 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.6: The changed test test_partial_rerun_skill asserts only that a section of SKILL.md holds some text, and runs no code of the project.; ver-3.3: The changed test_partial_rerun_skill only checks that SKILL.md holds a sentence about the ctl-lens row. It runs no code of the project. |
| R-19 | 4 | 4 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",353] | fixed | 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.7: The changed test test_gap_rows_skill asserts only that a section of SKILL.md holds some text, and runs no code of the project.; ver-3.4: The changed test_gap_rows_skill only checks that SKILL.md holds sentences about the gap rows. It runs no code of the project. |
| R-20 | 4 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",988] | fixed | 448365fe160680f219c055cd6df1a912e69a0d62 | 4 |  | severity? should-fix 0.73 | Two reasons that round_plan gives itself never name the file. With one uncommitted edit of design.md the line says only `files of the change are not committed`, and with one changed delta spec it says only `the delta specs changed`. The requirement says that the line names the file when one file is the reason. |
| R-21 | 4 | 4 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1680] | fixed | 448365fe160680f219c055cd6df1a912e69a0d62 | 4 |  | severity? blocker 0.80 | ver-2.2: The merge of a retry crashes with an IndexError when a plan check ran between the failed implementation round and the retry. The merge gives verify_run() the rounds of both phases, verify_run() returns [] at the kind `check`, and the merge then takes [0]. round_plan() filters the rounds by phase first, so it does plan a retry here. A plan pass in between is read as the start of the run.; ver-3.1: The merge of a retry crashes with an IndexError when a plan round stands between the verify run and the retry. The new line passes the rounds of both phases to verify_run(), which returns [] at a plan check, and then takes [0]. round_plan() filters by phase first, so it does plan that retry. |
| R-22 | 4 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A round that cannot be narrow is a pass"] | fixed | 448365fe160680f219c055cd6df1a912e69a0d62 | 4 |  |  | the requirement 'A round that cannot be narrow is a pass' is PARTIAL: Each case gives a pass, and each scenario has a test. But the requirement says `If one file is the reason, the line SHALL name it.` With one uncommitted edit of design.md, the line says only `files of the change are not committed` and names no file. With one changed delta spec, it says only `the delta specs changed`. |
| R-23 | 4 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A verify batch of a retry reads only its own fixed rows"] | fixed | 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | the requirement 'A verify batch of a retry reads only its own fixed rows' is PARTIAL: The body and the prior step do what the requirement states. The scenario 'The rows a batch reads' has one test, test_retry_rows_batch_body, which only checks that a document holds text (ver-2), so no test of project code proves it. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/agents.yaml | 240b40d95699de598647250cb31108308ddd3d26 | sha256:7dfa83915328181797805d535d998d9a9799d685e1e25cbd00266d562b890aa0 |
| agents/bodies/osr-common.md | 53baa54512d2601f26a4674a943b1f343489cf5d | sha256:4ec704fd00383da74db8de6676fea4dada72c1936eec5852d29b8ef4983bf429 |
| agents/bodies/osr-verify.md | d8dbb879535ceeb52c9689686f15f3eb01be3a87 | sha256:63e2631ad02df6fd7f4452ee4fbe169c2c0e946d77bc6ffe4e9b58faaab3a317 |
| openspec/changes/openspec-review-narrow-round/.openspec.yaml | 5d4fdefeb5fd1197008e471735dc135e87224866 |  |
| openspec/changes/openspec-review-narrow-round/clarify.md | 3168a78f1016a7f5f31cbf0165048c32cf707197 |  |
| openspec/changes/openspec-review-narrow-round/design.md | 9f77f5606a7cb4f5090673136afe225f6f414975 |  |
| openspec/changes/openspec-review-narrow-round/explore.md | afa310ecd0c1f502b6adac2a140ca2e913806046 |  |
| openspec/changes/openspec-review-narrow-round/proposal.md | 712ae2c0ca2eb16ef2643b2d5681624eb396b58d |  |
| openspec/changes/openspec-review-narrow-round/specs/openspec-review-rounds/spec.md | 0492aeed107777fd025692d65bf231270e3d2610 |  |
| openspec/changes/openspec-review-narrow-round/specs/openspec-review/spec.md | 10428f61a7dd5f3bead25f91fcdd16558c904c68 |  |
| openspec/changes/openspec-review-narrow-round/tasks.md | sha256:56c3343a61213d4df1f943949e95c74022947a5bf546e4b2eb88d7495e1ab422 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | 34848798c569224e298f116b8fc9bc2ca01e16fc | sha256:4ec704fd00383da74db8de6676fea4dada72c1936eec5852d29b8ef4983bf429 |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | 28199c94101556adad8347dd429042a6344fa3c6 | sha256:4ec704fd00383da74db8de6676fea4dada72c1936eec5852d29b8ef4983bf429 |
| plugins/sb-agent-skills/agents/osr-plan-fit.md | 334c70d0681d75ec77214ce120ea0b007f25e14c | sha256:4ec704fd00383da74db8de6676fea4dada72c1936eec5852d29b8ef4983bf429 |
| plugins/sb-agent-skills/agents/osr-verify.md | 2022acccb3af2259b236f3f562921b2ab84f0e8a | sha256:2169a59d047b8fe69fd07247b1e99f6cc547b005e24d04d3f01ca3b9fd6cf13f |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml | 287545fc87a634fc4a868f6fe4205fb1a039d2aa | sha256:07726f8bb48bc068f0a14d66ff19612c6a759c8d6c3975be6c0490cd3a89cec0 |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md | bfdd93e986ba40cc2ac4af2a803d92b73f4ad04e | sha256:286eb188d3f1604d665933014c68481ca6f1916ef346d5c58ff8996c47e078d2 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 856ebc58ce31c0ee46ff6961f75f06afd41357bf | sha256:2ea022d9a6c50dfcb30e8c20e0eca8489b51c4a9f61e4080478271a33cb20256 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 97512237bcf642e53b631d39d919b90871f182d8 | sha256:8796ff018c8108396f4c4e9c1325b01102617245bb810509dc20281f06bf7766 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json | 29e895e4b424f6850aab1e7268510f3578532759 | sha256:59a57e18c3e0f872180b965d765b75bb28f9132a716595d31e76e0e5dd4af768 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 193a0f58b5f048c48adaf29f79988aaf0697dd83 | sha256:f57bc3d1b56facd9b32b5829a63d08fcc9f3bd7dd9e74284b61761bdb499eca5 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py | 2ea423e300793aaaf0f7557942a4e7b79f4c30b4 | sha256:8e65991a8223d7616fe8a068939429da22a27c3790623f53a0b2e64eae0261f1 |
| tests/test_openspec_review.py | 9623d8a740613d6628de21fdd4cc6427051d00c1 | sha256:32cdcf3de47604b127e36cfcee59e7456874c5e56c1058ea60e77086bdb8b5ee |
| tests/test_spec_check.py | b84cf7d4b65eb566ce9377f280ec1dd5f6b22014 | sha256:afa0000ba2122e5e165fdeea0b6f45813a49fad67a0849f763732e3503e27550 |
| tests/test_suite_agents.py | a3fd805f4ad74bcb7003722350877bc3922a5da5 | sha256:7bba186e50730e64c9264ada8b5ee1c78da4f1cf364cb92dcb889ecd62995703 |

## Plan review (2026-12-18)

Verdict approve at head 74c655d637a138e06f05e26fc627096b82c8ebf6.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
