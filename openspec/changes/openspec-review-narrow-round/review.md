---
verdict: approve
phase: implementation
reviewed_at: 2026-12-18T17:35:39+00:00
head: 628fb3987c1eb48c0a8a6cd2f71405e8cb215f10
round: 7
next_id: 26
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
| R-22 | verify | blocker | in-change | the requirement 'A round that cannot be narrow is a pass' is PARTIAL: Each scenario has a test, and the line now names an uncommitted file. But the requirement says `IF one changed file does not show which requirements to grade again`, the round SHALL be a pass. With the recorded cell `src/b.py:1 — "see src/util.py — "x""` of the version on main, a change of src/util.py, which only the quote mentions, gives a narrow round (ver-1). | review > requirement — "A round that cannot be narrow is a pass" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-24 | verify | blocker | in-change | The fix of R-24 holds only for a cell that the new evidence_text() wrote. The version on main writes a quote unchanged, and a narrow round reads such records after an upgrade. With the recorded cell `src/b.py:1 — "see src/util.py — "x""`, evidence_places() finds no end for the first quote and returns `src/b.py:1 — "see src/util.py`. A commit that changes src/util.py, which no requirement names, then gives a narrow round on B and not a pass that names src/util.py. The cell of R-24 in an old record also still names src/util.py. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:601 — "return re.sub(r' — "(?:(?! — ").)*"(?=$\|; )', '', cell_text)" | In narrow_scope(), make the round a pass when the text that evidence_places() returns still holds the separator ` — "`, and test it with a hand-written old cell. Or, if the operator accepts the case, list a record of an earlier plugin version whose quote holds the separator under `## Not covered` of design.md. | regression | severity? should-fix 0.63 | unmet-requirement |
| R-25 | verify | blocker | in-change | the requirement 'A round after an approval grades what changed' is PARTIAL: Each scenario holds and has a test that fails without its behavior. But the requirement says `A quoted line of the evidence SHALL not name a file.` In a review.md that the version on main wrote, the cell `src/b.py:1 — "see src/util.py — "x""` still names src/util.py after evidence_places() (ver-1). A cell that the new merge writes is correct. | review > requirement — "A round after an approval grades what changed" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |

## Repeats

None.

## Accepted

| id | severity | disposition | reason | ticket |
|---|---|---|---|---|
| R-22 | blocker | accepted | Only a review.md that the version on main wrote can hold such a quote. Some of these old cells look exactly like two real items, so no rule can find them all. The test runs and the limit of two narrow rounds bound the error. |  |
| R-24 | blocker | accepted | Only a review.md that the version on main wrote can hold such a quote. Some of these old cells look exactly like two real items, so no rule can find them all. The test runs and the limit of two narrow rounds bound the error. |  |
| R-25 | blocker | accepted | Only a review.md that the version on main wrote can hold such a quote. Some of these old cells look exactly like two real items, so no rule can find them all. The test runs and the limit of two narrow rounds bound the error. |  |

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 92f0cf3c92592a9122979eade500547e01cb73ad | 162148285a161f180223f183730243d7365cabcdf98ac89a766852a64c83a936 | c564b789bb6f | changes-requested | 12 | 0 | 0 | 0 |  |
| 2 | plan | check | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 54cf76d68ef9feefc8347724a3961680fe8ba16afd2325c3ca34a5bb229a5aa4 | ad9593929c6c | approve | 0 | 0 | 0 | 0 |  |
| 3 | plan | check | 74c655d637a138e06f05e26fc627096b82c8ebf6 | 329ea02b001e8c03c846656b3d34386f3a0a81643c43c32f8c835b77f2bbb596 | 1313a24ab45c | approve | 0 | 0 | 0 | 0 |  |
| 4 | implementation | pass | 44d7c426ee6bd8cb7ceb38d2da5b7e8e6ec164b2 | bc60a91d66e6a15dfe868f4acc240cfb19ae42bf796617eddf9dfb1058576eea | 1313a24ab45c | changes-requested | 11 | 0 | 0 | 12 |  |
| 5 | plan | check | 3cf3c10b25f7d771467ec6a2d6833adebce47bfd | aeda9f2890e6e05db1d82c8260ac05ff6f74da71d6e869203958537a0bf19fb8 | d6084b6cb5a8 | approve | 0 | 0 | 0 | 0 |  |
| 6 | implementation | pass | 05381e44888e9fab0ef9315b8df218f6c032f61a | aeda9f2890e6e05db1d82c8260ac05ff6f74da71d6e869203958537a0bf19fb8 | d6084b6cb5a8 | changes-requested | 2 | 0 | 1 | 10 |  |
| 7 | implementation | retry | 628fb3987c1eb48c0a8a6cd2f71405e8cb215f10 | aeda9f2890e6e05db1d82c8260ac05ff6f74da71d6e869203958537a0bf19fb8 | d6084b6cb5a8 | changes-requested | 0 | 0 | 3 | 0 |  |

## Judge

judge: 2 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| An ungraded requirement adds one row | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1038 — "add('ctl-ungraded', VERIFY_LENS, 'should-fix' if kind == PASS else 'blocker', 'ungraded',"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:979 — "needed[scenario] = needed.get(scenario, 0) + (block.name not in ungraded)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:702 — "stays = (lambda row: row['requirement'] not in asked) if plan.kind == NARROW else"; tests/test_openspec_review.py:6135 — "self.assertEqual((row['severity'], row['disposition']), ('blocker', ''))"; tests/test_openspec_review.py:4400 — "self.assertEqual([(row[2], row[-1]) for row in ungraded], [('should-fix', '')])"; tests/test_openspec_review.py:4613 — "if 'ungraded' in row[4] and self.HELP in row[4]], ['blocker'])" |  | 6 |
| A round after an approval grades what changed | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:652 — "return {block.name for block in blocks if not tested.isdisjoint(block.scenarios) or names_path(places.get(block.name, ''"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:665 — "asked \|= {block.name for block in blocks if grades.get(block.name, {}).get('grade') != 'MET'}"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1377 — "return dataclasses.replace(make(NARROW, scope.line()), scope=scope)"; tests/test_openspec_review.py:5902 — "self.assert_narrow(head, 'b', 'tests/test_b.py')"; tests/test_openspec_review.py:6021 — "self.assertEqual(MERGE_MODULE.evidence_places(cell), 'src/b.py:1; src/c.py:2')" | Each scenario holds and has a test that fails without its behavior. But the requirement says `A quoted line of the evidence SHALL not name a file.` In a review.md that the version on main wrote, the cell `src/b.py:1 — "see src/util.py — "x""` still names src/util.py after evidence_places() (ver-1). A cell that the new merge writes is correct. | 7 |
| A round that cannot be narrow is a pass | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:663 — "return NarrowScope(reason=f'no requirement names the changed file {shown(path)}')"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:994 — "return f'files of the change are not committed ({shown(listed[0])}{more})' if listed else None"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1376 — "return make(PASS, f'{before}, and {scope.reason}')"; tests/test_openspec_review.py:6008 — "self.assert_pass(self.late('src/util.py'), 'no requirement names the changed file src/util.py')"; tests/test_openspec_review.py:6128 — "self.assert_pass(head, f'files of the change are not committed ({self.change.relative_to(self.repo)}/design.md)')" | Each scenario has a test, and the line now names an uncommitted file. But the requirement says `IF one changed file does not show which requirements to grade again`, the round SHALL be a pass. With the recorded cell `src/b.py:1 — "see src/util.py — "x""` of the version on main, a change of src/util.py, which only the quote mentions, gives a narrow round (ver-1). | 7 |
| Two narrow rounds lead to a pass | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1371 — "if len(narrow_rounds(earlier)) >= NARROW_CAP:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1308 — "since = itertools.takewhile(lambda row: row['kind'] not in (PASS, 'full'), reversed(earlier))"; tests/test_openspec_review.py:1309 — "('pass', 'round 3 asked for no change, and 2 narrow rounds since the latest pass are the limit'))" |  | 6 |
| A narrow round keeps no old result of what it grades | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:493 — "return [row for row in rows if asked.isdisjoint(owners.get(row['scenario'], []))] + graded, [], [], outside"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:702 — "stays = (lambda row: row['requirement'] not in asked) if plan.kind == NARROW else \\"; tests/test_openspec_review.py:6133 — "self.assertEqual([row['grade'] for row in self.requirements().values()], ['not graded', 'MET', 'MET', 'MET', 'MET'])"; tests/test_openspec_review.py:6145 — "self.assertEqual((row['status'], row['covered by'], row['added']), ('missing', '', '2'))" |  | 6 |
| A narrow round rests on new test runs | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1640 — "rows_of_round, _, _, outside = retry_matrix(text, verify, change_root, plan)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:550 — "for command in verify_commands_of(task.body) if command not in ran]"; tests/test_openspec_review.py:6229 — "self.assertEqual(self.scenario('Does B')['verified'], 'not-run')"; tests/test_openspec_review.py:6235 — "self.assertEqual(self.review(), before)" |  | 6 |
| A narrow round keeps the gap of an earlier agent open | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:194 — "if lens_row_lens(entry) == VERIFY_LENS and entry['disposition'] == '' and entry['first'] < since:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1678 — "ctl += older_lens_rows(ledger, since)"; tests/test_openspec_review.py:6173 — "self.assertEqual((row['disposition'], row['first'], row['last']), ('', 1, 2))"; tests/test_openspec_review.py:6185 — "self.assertEqual(self.lens_row()['disposition'], 'resolved')" |  | 6 |
| A narrow round starts a count of retries | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1301 — "if row['kind'] != RETRY:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1344 — "if replaced and fixed and phase == 'implementation' and replaced['kind'] in (PASS, RETRY, NARROW)"; tests/test_openspec_review.py:1324 — "('retry', 2, 'retry 1 of 2: osr-verify grades what failed in round 4'))"; tests/test_openspec_review.py:1331 — "nothing changed since round 2 at {self.b}: commit the fixes first" |  | 6 |
| A rerun of a narrow round grades the same requirements | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:581 — "if row['grade'] != 'MET' or (plan.replaced and row['round'] == str(plan.number))]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:589 — "return failed_requirements(text, plan) if plan.kind in (RETRY, NARROW) else None"; tests/test_openspec_review.py:6286 — "self.assertEqual(self.graded_in(), {'a': '2', 'b': '1', 'c': '1', 'd': '1', 'e': '1'})"; tests/test_openspec_review.py:6293 — "self.assertIn('verdict: approve\\n', self.ok(self.merge_at(head, 'a')).stdout)" |  | 6 |
| A third failed verify escalates | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:750 — "if plan.kind != RETRY or plan.attempt <= RETRY_CAP or not blockers:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1365 — "if run[-1]['specs'] != specs:"; tests/test_openspec_review.py:5409 — "self.assertIn(f"the requirement '{HONEST_REQUIREMENT}' is NOT MET", escalation)"; tests/test_openspec_review.py:5417 — "self.refused(self.verify_prior(d), 'round 3 escalated after 2 retries')"; tests/test_openspec_review.py:1236 — "self.assertEqual(self.plan(rounds, self.b, specs='t').kind, 'pass')" |  | 6 |
| A lens row does not block the rerun of its lens | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1930 — "rerun = lambda entry: lens_row_lens(entry) in agents or (VERIFY_LENS in agents and is_gap_row(entry))"; tests/test_openspec_review.py:4479 — "self.assertEqual(entry['disposition'], '')"; tests/test_openspec_review.py:5925 — "self.assert_narrow(self.late('src/a.py'), 'ae', 'src/a.py')" |  | 6 |
| A rerun lens row closes after the lens returns ok | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:210 — "if lens in ran and lens not in incomplete and entry['disposition'] == '' and entry['id'] not in raised:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:194 — "if lens_row_lens(entry) == VERIFY_LENS and entry['disposition'] == '' and entry['first'] < since:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1135 — "same_lens = [e for e in ledger if e['disposition'] == '' and lens_row_lens(e) == row['lens']]"; tests/test_openspec_review.py:4485 — "('resolved', 'resolved in round 2: lens verify returned ok', 2))"; tests/test_openspec_review.py:4491 — "self.assertEqual((row['disposition'], row['last']), ('', 2))"; tests/test_openspec_review.py:4499 — "self.assertIn('lens verify reported blocked', row['claim'])"; tests/test_openspec_review.py:6173 — "self.assertEqual((row['disposition'], row['first'], row['last']), ('', 1, 2))" |  | 6 |
| The gap rows of a partial verify do not block a verify rerun | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1930 — "rerun = lambda entry: lens_row_lens(entry) in agents or (VERIFY_LENS in agents and is_gap_row(entry))"; tests/test_openspec_review.py:4541 — "self.assertEqual([entries[ident]['disposition'] for ident in gaps.values()], ['', ''])"; tests/test_openspec_review.py:4550 — "self.assertEqual(named, [real])" |  | 6 |
| A verify batch of a retry reads only its own fixed rows | MET | plugins/sb-agent-skills/agents/osr-verify.md:105 — "Read only the rows that belong to the requirements of your `verify requirements:` line."; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1898 — "lines[path] = [f'{VERIFY_BATCH}: {number}', f"{VERIFY_REQUIREMENTS}: {'; '.join(batch.requirements)}"]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1959 — "lines.append(f"{RETRY_ROWS}: {', '.join(retry_rows(ledger or [])) or 'none'}")"; tests/test_openspec_review.py:4270 — "self.assertEqual(rows[0], rows[1])"; tests/test_openspec_review.py:4273 — "[[f'verify requirements: {HONEST_REQUIREMENT}'], [f'verify requirements: {help_}']])" |  | 6 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A partial batch | tests/test_openspec_review.py: VerifyTests.test_ctl_ungraded; tests/test_openspec_review.py: VerifyTests.test_ungraded_no_absent | covered | pass | 6 |
| A requirement left ungraded by an earlier round | tests/test_openspec_review.py: VerifyTests.test_ungraded_from_earlier_round; tests/test_openspec_review.py: VerifyTests.test_gap_row_old_record | covered | pass | 6 |
| A failing requirement that a partial retry leaves out | tests/test_openspec_review.py: VerifyTests.test_partial_retry_keeps_failing_grade | covered | pass | 6 |
| A graded requirement with a missing row | tests/test_openspec_review.py: VerifyTests.test_graded_missing_row_absent | covered | pass | 6 |
| Decide on an ungraded row | tests/test_openspec_review.py: VerifyTests.test_decide_ungraded_log | covered | pass | 6 |
| A requirement that a narrow round leaves out | tests/test_openspec_review.py: NarrowTests.test_a_requirement_that_the_agent_leaves_out | covered | pass | 6 |
| A second late commit | tests/test_openspec_review.py: RoundKindTests.test_narrow_a_second_late_commit | covered | pass | 6 |
| A third late commit | tests/test_openspec_review.py: RoundKindTests.test_narrow_a_third_late_commit | covered | pass | 6 |
| A retry between two narrow rounds | tests/test_openspec_review.py: RoundKindTests.test_narrow_the_limit_counts_across_a_retry | covered | pass | 6 |
| After the new pass | tests/test_openspec_review.py: RoundKindTests.test_narrow_after_the_new_pass | covered | pass | 6 |
| A requirement that the agent leaves out | tests/test_openspec_review.py: NarrowTests.test_a_requirement_that_the_agent_leaves_out | covered | pass | 6 |
| A test that the late commit removed | tests/test_openspec_review.py: NarrowTests.test_a_test_that_the_late_commit_removed | covered | pass | 6 |
| A matrix row outside the round | tests/test_openspec_review.py: NarrowTests.test_a_matrix_row_outside_the_round | covered | pass | 6 |
| A kept requirement whose test now fails | tests/test_openspec_review.py: NarrowTests.test_a_kept_requirement_whose_test_now_fails | covered | pass | 6 |
| A kept requirement whose test did not run | tests/test_openspec_review.py: NarrowTests.test_a_kept_requirement_whose_test_did_not_run | covered | pass | 6 |
| A task command that did not run | tests/test_openspec_review.py: NarrowTests.test_a_task_command_that_did_not_run | covered | pass | 6 |
| Two commands that the secret filter hides | tests/test_openspec_review.py: NarrowTests.test_two_task_commands_that_the_secret_filter_hides, NarrowTests.test_a_task_command_that_the_secret_filter_hides | covered | pass | 6 |
| A task that names the phrase | tests/test_openspec_review.py: NarrowTests.test_a_task_that_names_the_phrase | covered | pass | 6 |
| The command of a proof task | tests/test_openspec_review.py: NarrowTests.test_the_command_of_a_proof_task | covered | pass | 6 |
| A partial pass before the narrow round | tests/test_openspec_review.py: NarrowTests.test_a_gap_of_the_pass_stays_open | covered | pass | 6 |
| A partial narrow round | tests/test_openspec_review.py: NarrowTests.test_a_gap_of_the_narrow_round_closes_in_a_rerun | covered | pass | 6 |
| A failure after two earlier retries | tests/test_openspec_review.py: RoundKindTests.test_narrow_starts_a_count_of_retries | covered | pass | 6 |
| A fix that is not committed | tests/test_openspec_review.py: RoundKindTests.test_narrow_rerun_and_a_fix_that_is_not_committed | covered | pass | 6 |
| A second merge at the same head | tests/test_openspec_review.py: NarrowTests.test_a_second_merge_at_the_same_head | covered | pass | 6 |
| A rerun after a partial envelope | tests/test_openspec_review.py: NarrowTests.test_a_rerun_after_a_partial_envelope | covered | pass | 6 |
| Escalation | tests/test_openspec_review.py: VerifyTests.test_third_failure_escalates | covered | pass | 6 |
| A fourth pass is refused | tests/test_openspec_review.py: VerifyTests.test_third_failure_escalates | covered | pass | 6 |
| The spec changed | tests/test_openspec_review.py: RoundKindTests.test_round_kind_third_failure_escalates | covered | pass | 6 |
| The row reaches the lens | tests/test_openspec_review.py: VerifyTests.test_lens_row_in_prior | covered | pass | 6 |
| The lens returns ok | tests/test_openspec_review.py: VerifyTests.test_lens_row_resolved | covered | pass | 6 |
| The lens is partial again | tests/test_openspec_review.py: VerifyTests.test_lens_row_stays_open | covered | pass | 6 |
| Partial, then blocked | tests/test_openspec_review.py: VerifyTests.test_lens_row_blocked_after_partial | covered | pass | 6 |
| A retry over the gap rows | tests/test_openspec_review.py: VerifyTests.test_gap_rows_in_prior | covered | pass | 6 |
| A gap row beside a real row | tests/test_openspec_review.py: VerifyTests.test_gap_row_beside_real_row | covered | pass | 6 |
| The rows a batch reads | tests/test_openspec_review.py: VerifyTests.test_retry_rows_batch_shared | covered | pass | 6 |
| Batch prompts keep the shared line | tests/test_openspec_review.py: VerifyTests.test_retry_rows_batch_shared | covered | pass | 6 |
| One late test case | tests/test_openspec_review.py: NarrowTests.test_one_late_test_case | covered | pass | 7 |
| A file that two requirements name | tests/test_openspec_review.py: NarrowTests.test_a_file_that_two_requirements_name | covered | pass | 7 |
| A deleted file | tests/test_openspec_review.py: NarrowTests.test_a_deleted_file | covered | pass | 7 |
| A requirement with no grade | tests/test_openspec_review.py: NarrowTests.test_a_requirement_with_no_grade | covered | pass | 7 |
| A shared scenario name | tests/test_openspec_review.py: NarrowTests.test_a_shared_scenario_name | covered | pass | 7 |
| A chain of shared names | tests/test_openspec_review.py: NarrowTests.test_a_chain_of_shared_names | covered | pass | 7 |
| The approval came from a retry | tests/test_openspec_review.py: NarrowTests.test_the_approval_came_from_a_retry | covered | pass | 7 |
| A new file mode | tests/test_openspec_review.py: NarrowTests.test_a_new_file_mode | covered | pass | 7 |
| A cited file that the change never edited | tests/test_openspec_review.py: NarrowTests.test_a_cited_file_that_the_change_never_edited | covered | pass | 7 |
| A file that no requirement names | tests/test_openspec_review.py: NarrowTests.test_a_file_that_no_requirement_names | covered | pass | 7 |
| One named file and one other file | tests/test_openspec_review.py: NarrowTests.test_one_named_file_and_one_other_file | covered | pass | 7 |
| A path that ends like another path | tests/test_openspec_review.py: NarrowTests.test_a_path_that_ends_like_another_path; tests/test_openspec_review.py: NarrowTests.test_names_path | covered | pass | 7 |
| A quote that mentions a file | tests/test_openspec_review.py: NarrowTests.test_a_quote_that_mentions_a_file | covered | pass | 7 |
| A file name with a line break | tests/test_openspec_review.py: NarrowTests.test_a_line_break_in_a_file_name | covered | pass | 7 |
| The head of the round before is gone | tests/test_openspec_review.py: NarrowTests.test_a_head_that_is_gone | covered | pass | 7 |
| The operator asks for a pass | tests/test_openspec_review.py: NarrowTests.test_the_operator_asks_for_a_pass | covered | pass | 7 |
| A new file | tests/test_openspec_review.py: NarrowTests.test_a_new_file | covered | pass | 7 |
| A text edit of the proposal | tests/test_openspec_review.py: NarrowTests.test_a_text_edit_of_the_proposal | covered | pass | 7 |
| A checkbox mark | tests/test_openspec_review.py: NarrowTests.test_a_checkbox_mark | covered | pass | 7 |
| The delta specs changed | tests/test_openspec_review.py: NarrowTests.test_the_delta_specs_changed | covered | pass | 7 |
| A wrong base | tests/test_openspec_review.py: NarrowTests.test_a_wrong_base | covered | pass | 7 |
| A record with no reviewed files | tests/test_openspec_review.py: NarrowTests.test_a_record_with_no_reviewed_files | covered | pass | 7 |
| A change that is not committed | tests/test_openspec_review.py: NarrowTests.test_a_change_that_is_not_committed | covered | pass | 7 |
| No changed file | tests/test_openspec_review.py: NarrowTests.test_no_changed_file | covered | pass | 7 |

### Not run

None.

## Verification runs

- exit 0: `mise run check` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests` (round 7)
- exit 0: `mise run test tests/test_suite_agents.py` (round 7)
- exit 0: `mise run lint` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_chain_of_shared_names` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_change_that_is_not_committed` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_checkbox_mark` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_cited_file_that_the_change_never_edited` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_deleted_file` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_file_that_no_requirement_names` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_file_that_two_requirements_name` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_gap_of_the_narrow_round_closes_in_a_rerun` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_gap_of_the_pass_stays_open` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_head_that_is_gone` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_kept_requirement_whose_test_did_not_run` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_kept_requirement_whose_test_now_fails` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_line_break_in_a_file_name` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_matrix_row_outside_the_round` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_file` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_file_mode` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_path_that_ends_like_another_path` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_quote_that_mentions_a_file` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_record_with_no_reviewed_files` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_requirement_that_the_agent_leaves_out` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_requirement_with_no_grade` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_after_a_partial_envelope` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_second_merge_at_the_same_head` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_shared_scenario_name` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_task_command_that_did_not_run` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_task_command_that_the_secret_filter_hides` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_task_that_names_the_phrase` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_test_that_the_late_commit_removed` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_text_edit_of_the_proposal` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_wrong_base` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_names_path` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_no_changed_file` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_late_test_case` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_named_file_and_one_other_file` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_approval_came_from_a_retry` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_command_of_a_proof_task` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_delta_specs_changed` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_operator_asks_for_a_pass` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_two_task_commands_that_the_secret_filter_hides` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_a_second_late_commit` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_a_third_late_commit` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_after_the_new_pass` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_rerun_and_a_fix_that_is_not_committed` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_starts_a_count_of_retries` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_the_limit_counts_across_a_retry` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_round_kind_third_failure_escalates` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ctl_ungraded` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_decide_ungraded_log` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_gap_row_beside_real_row` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_gap_row_old_record` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_gap_rows_in_prior` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_graded_missing_row_absent` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_lens_row_blocked_after_partial` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_lens_row_in_prior` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_lens_row_resolved` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_lens_row_stays_open` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_partial_retry_keeps_failing_grade` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_retry_rows_batch_shared` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_third_failure_escalates` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ungraded_from_earlier_round` (round 7)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_ungraded_no_absent` (round 7)

## Dropped

None.

## Lens notes

- verify: For a cell that the new evidence_text() writes, the fix of R-24 holds: the quote can no longer hold the separator, and test_a_quote_that_holds_an_evidence_cell asserts two such quotes against literal text.
- verify: The case of ver-1 is rare. A search of the archived review.md files of this repository found no Requirements row whose quote holds the separator.
- verify: The defect that R-22 first named is gone: uncommitted() names the file, and test_a_change_that_is_not_committed asserts it. The requirement stays PARTIAL for ver-1 alone.
- verify: unlisted-edge: names_path() lets a space stand before a path, so a cell that cites `my a.py:1` also names a changed file `a.py`. The `covered by` cell is free text, where a space before a path is normal.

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
| R-13 | 4 | 6 | blocker | in-change | unmet-requirement | ["artifact",["tasks.md","4. Integration"],"- [ ] 4.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none"] | resolved | resolved in round 6 from fixed 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  | severity? should-fix 0.78 | ver-1.1: Task 4.1 is not done: its box is open at the head. The runs file holds exit 0 for its command `mise run check`, so only the mark is missing.; ver-2.3: Task 4.1 is not done: its box is open at the head. verification-runs.txt holds `0 mise run check`, so only the mark is missing.; ver-3.8: Task 4.1 is not done: its box is open, although verification-runs.txt records `mise run check` with exit 0. |
| R-14 | 4 | 6 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",276] | resolved | resolved in round 6 from fixed 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.2: The changed test test_verify_retry_grades_only_what_failed asserts only that the rendered osr-verify.md holds some sentences, and runs no code of the project.; ver-3.5: The changed test_verify_retry_grades_only_what_failed only checks that the rendered osr-verify.md holds sentences. It runs no code of the project. |
| R-15 | 4 | 6 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",314] | resolved | resolved in round 6 from fixed 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.3: The changed test test_lens_text_has_no_bound asserts only that the rendered lens files hold or lack some text, and runs no code of the project.; ver-3.6: The changed test_lens_text_has_no_bound only checks that the rendered agent files hold or lack sentences. It runs no code of the project. |
| R-16 | 4 | 6 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",321] | resolved | resolved in round 6 from fixed 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.4: The changed test test_skill_starts_osr_verify_alone_in_a_retry asserts only that SKILL.md holds some text, and runs no code of the project.; ver-3.7: The changed test_skill_starts_osr_verify_alone_in_a_retry only checks that SKILL.md holds sentences. It runs no code of the project. |
| R-17 | 4 | 6 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",343] | resolved | resolved in round 6 from fixed 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.5: The changed test test_retry_rows_batch_body asserts only that the rendered osr-verify.md holds two sentences, and runs no code of the project.; ver-3.2: test_retry_rows_batch_body only checks that the rendered osr-verify.md holds two sentences. It runs no code of the project, and it is the only test of the scenario 'The rows a batch reads'. |
| R-18 | 4 | 6 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",347] | resolved | resolved in round 6 from fixed 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.6: The changed test test_partial_rerun_skill asserts only that a section of SKILL.md holds some text, and runs no code of the project.; ver-3.3: The changed test_partial_rerun_skill only checks that SKILL.md holds a sentence about the ctl-lens row. It runs no code of the project. |
| R-19 | 4 | 6 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",353] | resolved | resolved in round 6 from fixed 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | ver-1.7: The changed test test_gap_rows_skill asserts only that a section of SKILL.md holds some text, and runs no code of the project.; ver-3.4: The changed test_gap_rows_skill only checks that SKILL.md holds sentences about the gap rows. It runs no code of the project. |
| R-20 | 4 | 6 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",988] | resolved | resolved in round 6 from fixed 448365fe160680f219c055cd6df1a912e69a0d62 | 4 |  | severity? should-fix 0.73 | Two reasons that round_plan gives itself never name the file. With one uncommitted edit of design.md the line says only `files of the change are not committed`, and with one changed delta spec it says only `the delta specs changed`. The requirement says that the line names the file when one file is the reason. |
| R-21 | 4 | 6 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1680] | resolved | resolved in round 6 from fixed 448365fe160680f219c055cd6df1a912e69a0d62 | 4 |  | severity? blocker 0.80 | ver-2.2: The merge of a retry crashes with an IndexError when a plan check ran between the failed implementation round and the retry. The merge gives verify_run() the rounds of both phases, verify_run() returns [] at the kind `check`, and the merge then takes [0]. round_plan() filters the rounds by phase first, so it does plan a retry here. A plan pass in between is read as the start of the run.; ver-3.1: The merge of a retry crashes with an IndexError when a plan round stands between the verify run and the retry. The new line passes the rounds of both phases to verify_run(), which returns [] at a plan check, and then takes [0]. round_plan() filters by phase first, so it does plan that retry. |
| R-22 | 4 | 7 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A round that cannot be narrow is a pass"] | accepted | ticket: none; reason: Only a review.md that the version on main wrote can hold such a quote. Some of these old cells look exactly like two real items, so no rule can find them all. The test runs and the limit of two narrow rounds bound the error. | 6 | operator override |  | the requirement 'A round that cannot be narrow is a pass' is PARTIAL: Each case gives a pass, and each scenario has a test. But the requirement says `If one file is the reason, the line SHALL name it.` With one uncommitted edit of design.md, the line says only `files of the change are not committed` and names no file. With one changed delta spec, it says only `the delta specs changed`. |
| R-23 | 4 | 6 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A verify batch of a retry reads only its own fixed rows"] | resolved | resolved in round 6 from fixed 44ec19725e3897a4e5450c4af61b72ddf48dd998 | 4 |  |  | the requirement 'A verify batch of a retry reads only its own fixed rows' is PARTIAL: The body and the prior step do what the requirement states. The scenario 'The rows a batch reads' has one test, test_retry_rows_batch_body, which only checks that a document holds text (ver-2), so no test of project code proves it. |
| R-24 | 6 | 7 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",600] | accepted | ticket: none; reason: Only a review.md that the version on main wrote can hold such a quote. Some of these old cells look exactly like two real items, so no rule can find them all. The test runs and the limit of two narrow rounds bound the error. | 6 | operator override | severity? should-fix 0.63 | A quoted line can still name a file when the quote itself holds the separator of an evidence cell. With the item src/b.py:1 and the quote `cell = 'a.py:1 — "x"; src/util.py:2 — "y"'`, evidence_places() ends the quote at the inner `"x"` and returns `src/b.py:1; src/util.py:2`. A later commit that changes src/util.py, which no requirement names, then gives a narrow round on B and not a pass that names src/util.py. |
| R-25 | 6 | 7 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A round after an approval grades what changed"] | accepted | ticket: none; reason: Only a review.md that the version on main wrote can hold such a quote. Some of these old cells look exactly like two real items, so no rule can find them all. The test runs and the limit of two narrow rounds bound the error. | 6 | operator override |  | the requirement 'A round after an approval grades what changed' is PARTIAL: Each scenario holds and has a test that fails without its behavior. But the requirement says `A quoted line of the evidence SHALL not name a file.` If the evidence of B quotes the line `cell = 'a.py:1 — "x"; src/util.py:2 — "y"'`, evidence_places() leaves `src/util.py:2` in the cell, so the quote names src/util.py (ver-1). The input is rare: the quoted line must itself hold a rendered evidence cell. |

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
| openspec/changes/openspec-review-narrow-round/specs/openspec-review-rounds/spec.md | 1de1798e4c98a15dff518eb2ad6db68aff6df0c9 |  |
| openspec/changes/openspec-review-narrow-round/specs/openspec-review/spec.md | 10428f61a7dd5f3bead25f91fcdd16558c904c68 |  |
| openspec/changes/openspec-review-narrow-round/tasks.md | sha256:264aeb814c2f2efcd4fe64158f09d9ca472ae44ba1a28a1f08d9b116f4497688 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | 34848798c569224e298f116b8fc9bc2ca01e16fc | sha256:4ec704fd00383da74db8de6676fea4dada72c1936eec5852d29b8ef4983bf429 |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | 28199c94101556adad8347dd429042a6344fa3c6 | sha256:4ec704fd00383da74db8de6676fea4dada72c1936eec5852d29b8ef4983bf429 |
| plugins/sb-agent-skills/agents/osr-plan-fit.md | 334c70d0681d75ec77214ce120ea0b007f25e14c | sha256:4ec704fd00383da74db8de6676fea4dada72c1936eec5852d29b8ef4983bf429 |
| plugins/sb-agent-skills/agents/osr-verify.md | 2022acccb3af2259b236f3f562921b2ab84f0e8a | sha256:2169a59d047b8fe69fd07247b1e99f6cc547b005e24d04d3f01ca3b9fd6cf13f |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml | 287545fc87a634fc4a868f6fe4205fb1a039d2aa | sha256:07726f8bb48bc068f0a14d66ff19612c6a759c8d6c3975be6c0490cd3a89cec0 |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md | bfdd93e986ba40cc2ac4af2a803d92b73f4ad04e | sha256:286eb188d3f1604d665933014c68481ca6f1916ef346d5c58ff8996c47e078d2 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 856ebc58ce31c0ee46ff6961f75f06afd41357bf | sha256:2ea022d9a6c50dfcb30e8c20e0eca8489b51c4a9f61e4080478271a33cb20256 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 25f87f596d2c21b2af193a5422f27431444d7ce6 | sha256:8db8fe9309532a0e34c3f58bcd85599c5426239c5313ea40f48cbfc3bb6d6b80 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json | 29e895e4b424f6850aab1e7268510f3578532759 | sha256:59a57e18c3e0f872180b965d765b75bb28f9132a716595d31e76e0e5dd4af768 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 3e36a854d2782dfc9a32d3d11c398f27d37d8fb7 | sha256:366551c7df0f7160f6f4a66c908580517ca29d21fa914f64d06511df59da0112 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py | 2ea423e300793aaaf0f7557942a4e7b79f4c30b4 | sha256:8e65991a8223d7616fe8a068939429da22a27c3790623f53a0b2e64eae0261f1 |
| tests/test_openspec_review.py | 9eeffb854a7e3a7165170e9965278f3c007c0cc2 | sha256:b695fa6913b8300aa72fb889ec6cd756be452e71607406255d0f3ef60c5af094 |
| tests/test_spec_check.py | b84cf7d4b65eb566ce9377f280ec1dd5f6b22014 | sha256:afa0000ba2122e5e165fdeea0b6f45813a49fad67a0849f763732e3503e27550 |
| tests/test_suite_agents.py | 6f3d52562f369ac9bc7a805dfe91ba17ab886440 | sha256:6463eb413785486a3d483abd43c7051b2013a870454869035351b494a7b26da6 |

## Plan review (2026-12-18)

Verdict approve at head 3cf3c10b25f7d771467ec6a2d6833adebce47bfd.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
