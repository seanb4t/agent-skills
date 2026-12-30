---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-30T02:50:53+00:00
head: aa3ccc041e96b002987b1d2442cbf73c8f6111a8
round: 3
next_id: 23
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
| R-19 | verify | blocker | in-change | A small fix that takes the late edit of an unnamed page back gets a full pass, not a retry. Say a pass approved, a commit edits docs/guide.md, the narrow round ends with a blocker in the page, and the fix commit restores the approved text. The only file that changed since the latest round is the unnamed page, so the round must stay a retry. But read_again() takes the pages from the diff between the head before the narrow round and this head. That diff no longer holds the page, so pages is empty, narrow_scope() is never asked, and the plan becomes a pass over each requirement. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1980 — "if nothing and pages and plan.replaced is None:" | In read_again(), decide the small retry from narrow_scope() alone when a narrow round began the run, as D6 says, and put scope.unnamed together with the pages of the diff into plan.unnamed. Keep a rerun of that retry a retry too, although its own diff is empty. Add a test whose fix commit restores the approved text of the page. |  |  | unmet-requirement |
| R-21 | verify | blocker | in-change | the requirement 'No round is needed when nothing changed' is PARTIAL: The code holds, but the scenario 'A partial verify' has no test. With the condition lenses.get(VERIFY_LENS) == 'ok' removed, each test still passes: the only partial round with no changed file, in test_no_changed_file, leaves E ungraded, so the grade condition gives the pass. Add a test that merges all five grades with status partial, commits only review.md, and expects a pass. | review > requirement — "No round is needed when nothing changed" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-22 | verify | blocker | in-change | the requirement 'A small fix after a narrow round is a retry' is PARTIAL: The three scenarios hold and have tests, but the code breaks the sentence 'the files that changed since the latest round are unnamed documents only, THEN the round SHALL stay a `retry` that grades no requirement, and not a pass'. Input: the fix commit restores the approved text of the unnamed page. The page is then absent from the diff since the head before the narrow round, so read_again() plans a pass. See ver-1. | review > requirement — "A small fix after a narrow round is a retry" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-20 | verify | should-fix | in-change | The `decide` command names the wrong kind of the next round after a small round. When a narrow round leaves each requirement MET and holds an open blocker in an unnamed page, `decide` prints that a verify pass follows. After a fix of that page alone, the prior step now plans a retry. The rule of D6 changed read_again(), and this second statement of the old rule stayed. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2302 — "'a verify pass, since no requirement is below MET'" | In decide(), when a narrow round began the current verify run and no requirement is below MET, print that a retry follows when the fix edits only unnamed documentation pages, and else a verify pass. Add that case to test_decide_names_the_kind_of_the_next_round. |  |  | wrong-behaviour |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | af435205c784d0c0f7bdf2c130dbae7fc2b3d9c4 | efa0ebec2f2ba0908b641a7bd3124740efa378f3e7bae915a5b9aab2733ffbf8 | 9c4a447e90cf | changes-requested | 18 | 0 | 0 | 0 |  |
| 2 | plan | check | bc1eee4f778db11c16926225b8f6ab939c58054d | 72b29052660e1ed26fc3d3be877ef1ab81ee838a6c95d51295fe28929fb4ff61 | 61821fd45518 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | aa3ccc041e96b002987b1d2442cbf73c8f6111a8 | 728de34b6627be466b8829f57aa0727e22d0f7dc44dcbb734a59187b94952c75 | 61821fd45518 | changes-requested | 4 | 0 | 0 | 18 |  |

## Judge

judge: 4 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The prior step and the gate keep a file current by one rule | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1347 — "return [row for row in changed if not current(row[0], row[1])]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:660 — "changed = [path for path, _, _ in patch_changes(repo_root, change_root / 'review.md', str(front.get('head')),"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:376 — "changed = patch_changes(root, review, recorded, patches, current_sha, changed)"; tests/test_openspec_review.py:7054 — "self.assert_no_round(self.merge_main())"; tests/test_openspec_review.py:7092 — "self.assert_no_round(head, base=before_landing)"; tests/test_openspec_review.py:7066 — "self.assert_narrow(self.commit(), 'b', 'shared.py')"; tests/test_openspec_review.py:7100 — "self.assertEqual(scope.reason, 'git cannot compare the recorded patches: boom')" |  | 3 |
| A narrow round reads an unnamed document | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:677 — "elif documents(repo_root, change_root, args.head, [path]):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2207 — "lines.append(f"{UNNAMED_FILES}: {', '.join(plan.unnamed)}")"; agents/bodies/osr-verify.md:127 — "Read the whole of each file at `head`, not only its hunks"; tests/test_openspec_review.py:7115 — "self.assertEqual(self.unnamed(), [[f"unnamed files: {', '.join(pages)}"]])"; tests/test_openspec_review.py:7122 — "self.assertEqual(self.graded_in(), dict.fromkeys(self.LETTERS, '1'))"; tests/test_openspec_review.py:7147 — "self.assert_pass(self.commit(), f'no requirement names the changed file {self.PAGE}')" |  | 3 |
| An unread document is a blocker | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1185 — "add('ctl-lens', lens, 'blocker' if unread and lens == VERIFY_LENS else 'should-fix', 'lens-status'"; tests/test_openspec_review.py:7186 — "self.assertEqual(self.lens_row()['severity'], 'blocker')"; tests/test_openspec_review.py:7188 — "self.assertFalse([row for row in self.ledger().values() if 'lens verify' in row['claim']])" |  | 3 |
| A rerun and a retry after a narrow round read its documents again | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1976 — "found = documents(repo_root, change_root, args.head, diff_names(repo_root, commit, args.head))"; tests/test_openspec_review.py:7168 — "self.assertEqual(self.unnamed(), [[f'unnamed files: {self.PAGE}']])"; tests/test_openspec_review.py:7197 — "self.assertEqual(self.unnamed(), [[f'unnamed files: {self.PAGE}']])"; tests/test_openspec_review.py:7199 — "self.assertIn('verdict: changes-requested\\n', result.stdout)" |  | 3 |
| No round is needed when nothing changed | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:667 — "all(row['grade'] in GRADES for row in grades.values()) and lenses.get(VERIFY_LENS) == 'ok'"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1696 — "raise RoundRefused(f'no round is needed: {before}, and no reviewed file changed since."; tests/test_openspec_review.py:7259 — "self.assert_no_round(self.commit())"; tests/test_openspec_review.py:7003 — "self.ok(self.merge_at(self.a, 'abcd', status='partial', gaps=['E is not read']))" | The code holds, but the scenario 'A partial verify' has no test. With the condition lenses.get(VERIFY_LENS) == 'ok' removed, each test still passes: the only partial round with no changed file, in test_no_changed_file, leaves E ungraded, so the grade condition gives the pass. Add a test that merges all five grades with status partial, commits only review.md, and expects a pass. | 3 |
| A small fix after a narrow round is a retry | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1980 — "if nothing and pages and plan.replaced is None:"; tests/test_openspec_review.py:7220 — "self.assertEqual(self.plan(head), 'round 3: retry (retry 1 of 2: osr-verify reads the changed documents)')"; tests/test_openspec_review.py:7237 — "'escalated after 2 retries'" | The three scenarios hold and have tests, but the code breaks the sentence 'the files that changed since the latest round are unnamed documents only, THEN the round SHALL stay a `retry` that grades no requirement, and not a pass'. Input: the fix commit restores the approved text of the unnamed page. The page is then absent from the diff since the head before the narrow round, so read_again() plans a pass. See ver-1. | 3 |
| A round after an approval grades what changed | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:681 — "asked \|= {block.name for block in blocks if grades.get(block.name, {}).get('grade') != 'MET'}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:670 — "changed += [path for path in moved if path not in recorded and touched(path)]"; tests/test_openspec_review.py:6771 — "self.assert_narrow(head, 'b', 'tests/test_b.py')"; tests/test_openspec_review.py:6908 — "self.assert_narrow(self.late('src/a.py'), 'ab', 'src/a.py', 'lib.py')"; tests/test_openspec_review.py:7050 — "self.assert_narrow(self.late('src/a.py'), 'a', 'src/a.py')"; tests/test_openspec_review.py:7060 — "self.assert_narrow(self.commit(), 'b', 'shared.py')" |  | 3 |
| A round that cannot be narrow is a pass | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:680 — "return NarrowScope(reason=f'no requirement names the changed file {shown(path)}')"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:636 — "return NarrowScope(reason=f'{shown(new[0])} is new')"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1701 — "return make(PASS, f'{before}, and {scope.reason}')"; tests/test_openspec_review.py:6943 — "self.assert_pass(self.late('src/a.py', 'src/util.py'), 'no requirement names the changed file src/util.py')"; tests/test_openspec_review.py:7151 — "self.assert_pass(self.page(), f'{self.PAGE} is new')"; tests/test_openspec_review.py:7005 — "self.assert_pass(self.commit(), 'no reviewed file changed')" |  | 3 |
| A rerun of a narrow round grades the same requirements | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:575 — "if row['grade'] != 'MET' or (plan.replaced and row['round'] == str(plan.number))]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1974 — "reason='the head of the round before the narrow round is no commit of this repository')"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1976 — "found = documents(repo_root, change_root, args.head, diff_names(repo_root, commit, args.head))"; tests/test_openspec_review.py:7464 — "self.assertEqual(self.graded_in(), {'a': '2', 'b': '1', 'c': '1', 'd': '1', 'e': '1'})"; tests/test_openspec_review.py:7168 — "self.assertEqual(self.unnamed(), [[f'unnamed files: {self.PAGE}']])"; tests/test_openspec_review.py:7178 — "self.assertTrue(line.startswith('round 2: pass (') and 'is no commit' in line, line)" |  | 3 |
| Two narrow rounds lead to a pass | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1695 — "if scope.current:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1699 — "narrow rounds since the latest pass are the limit')"; tests/test_openspec_review.py:1612 — "('pass', 'round 3 asked for no change, and 2 narrow rounds since the latest pass are the limit'))"; tests/test_openspec_review.py:1617 — "self.assertEqual(self.after(rounds).kind, 'pass')"; tests/test_openspec_review.py:7265 — "self.assert_no_round(self.commit())" |  | 3 |
| A retry with nothing to grade is a pass | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1986 — "if nothing and not pages:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1821 — "if not args.full and after_failed_round(rounds, round_no, change_root):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1833 — "runs = joined_runs(failed, runs)"; tests/test_openspec_review.py:4812 — "self.assertIn('nothing to grade', line)"; tests/test_openspec_review.py:4831 — "self.assertIn('round 2: pass', self.round_line(head))"; tests/test_openspec_review.py:5783 — "self.assertIn('- exit 1: `check 1.1` (round 1)', self.run_lines())"; tests/test_openspec_review.py:7253 — "self.assertIn(': pass (', self.plan(self.commit()))" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A base edit and no edit of the branch | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_base_edit_alone_needs_no_round"},{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_base_edit_in_a_file_of_the_change"}] | covered | pass | 3 |
| After the change landed | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_base_edit_after_the_change_landed"}] | covered | pass | 3 |
| Git cannot compare the patches | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_comparison_of_patches_that_fails"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_file_that_no_requirement_names"}] | covered | pass | 3 |
| A file with no recorded patch | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_base_edit_of_a_file_with_no_patch"}] | covered | pass | 3 |
| The branch takes back its edit of a file that the base edited | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_branch_that_takes_back_a_line"}] | covered | pass | 3 |
| One late documentation fix | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_one_late_documentation_fix"}] | covered | pass | 3 |
| A documentation fix and a test fix | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_documentation_fix_and_a_test_fix"}] | covered | pass | 3 |
| The suffix in capitals | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_suffix_in_capitals"}] | covered | pass | 3 |
| A deleted page | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_deleted_page"}] | covered | pass | 3 |
| A document of the change directory | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_text_edit_of_the_proposal"}] | covered | pass | 3 |
| A third late documentation fix | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_third_late_documentation_fix"}] | covered | pass | 3 |
| A partial small round | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_partial_small_round_blocks"}] | covered | pass | 3 |
| A rerun that reads it | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_partial_small_round_blocks"}] | covered | pass | 3 |
| A retry after a partial narrow round | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_retry_after_a_partial_narrow_round_reads_the_page"}] | covered | pass | 3 |
| A retry that is partial again | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_retry_after_a_partial_narrow_round_reads_the_page"}] | covered | pass | 3 |
| Only the record was committed | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_only_the_record_was_committed"}] | covered | pass | 3 |
| A partial verify |  | missing | not-run | 3 |
| A failed run | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_failed_run_needs_a_round"}] | covered | pass | 3 |
| A rerun at the same head | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_of_a_round_that_reads_a_page"}] | covered | pass | 3 |
| After two narrow rounds | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_no_round_after_two_narrow_rounds"}] | covered | pass | 3 |
| The operator asks for a pass anyway | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_pass_when_the_operator_asks_and_nothing_changed"}] | covered | pass | 3 |
| A finding in an unnamed page | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_small_fix_is_a_retry"}] | covered | pass | 3 |
| The fix edits code | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_fix_that_edits_code"}] | covered | pass | 3 |
| The finding was refuted | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_refuted_finding_of_a_small_round"}] | covered | pass | 3 |
| One late test case | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_one_late_test_case"}] | covered | pass | 3 |
| A file that two requirements name | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_file_that_two_requirements_name"}] | covered | pass | 3 |
| A deleted file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_deleted_file"}] | covered | pass | 3 |
| A requirement with no grade | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_requirement_with_no_grade"}] | covered | pass | 3 |
| A shared scenario name | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_shared_scenario_name"}] | covered | pass | 3 |
| A chain of shared names | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_chain_of_shared_names"}] | covered | pass | 3 |
| The approval came from a retry | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_the_approval_came_from_a_retry"}] | covered | pass | 3 |
| A new file mode | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_new_file_mode"}] | covered | pass | 3 |
| A cited file that the change never edited | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_cited_file_that_the_change_never_edited"}] | covered | pass | 3 |
| The base edited a reviewed file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_base_edit_adds_nothing_to_a_narrow_round"}] | covered | pass | 3 |
| The branch edited a file that the base edited too | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_branch_edit_on_top_of_a_base_edit"}] | covered | pass | 3 |
| A file that no requirement names | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_file_that_no_requirement_names"}] | covered | pass | 3 |
| One named file and one other file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_one_named_file_and_one_other_file"}] | covered | pass | 3 |
| A path that ends like another path | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_path_that_ends_like_another_path"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_names_path"}] | covered | pass | 3 |
| A quote that mentions a file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_quote_that_mentions_a_file"}] | covered | pass | 3 |
| A file name with a line break | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_line_break_in_a_file_name"}] | covered | pass | 3 |
| The head of the round before is gone | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_head_that_is_gone"}] | covered | pass | 3 |
| The operator asks for a pass | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_the_operator_asks_for_a_pass"}] | covered | pass | 3 |
| A new file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_new_file"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_new_page"}] | covered | pass | 3 |
| A text edit of the proposal | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_text_edit_of_the_proposal"}] | covered | pass | 3 |
| A checkbox mark | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_checkbox_mark"}] | covered | pass | 3 |
| The delta specs changed | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_the_delta_specs_changed"}] | covered | pass | 3 |
| A wrong base | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_wrong_base"}] | covered | pass | 3 |
| A record with no reviewed files | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_record_with_no_reviewed_files"}] | covered | pass | 3 |
| A change that is not committed | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_change_that_is_not_committed"}] | covered | pass | 3 |
| No changed file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_no_changed_file"}] | covered | pass | 3 |
| A second merge at the same head | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_second_merge_at_the_same_head"}] | covered | pass | 3 |
| A rerun after a partial envelope | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_after_a_partial_envelope"}] | covered | pass | 3 |
| The head before the narrow round is gone | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_with_the_head_before_gone"}] | covered | pass | 3 |
| A rerun of a round that reads a document | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_of_a_round_that_reads_a_page"}] | covered | pass | 3 |
| A second late commit | [{"file":"tests/test_openspec_review.py","test":"RoundKindTests::test_narrow_a_second_late_commit"}] | covered | pass | 3 |
| A third late commit | [{"file":"tests/test_openspec_review.py","test":"RoundKindTests::test_narrow_a_third_late_commit"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_third_late_documentation_fix"}] | covered | pass | 3 |
| A retry between two narrow rounds | [{"file":"tests/test_openspec_review.py","test":"RoundKindTests::test_narrow_the_limit_counts_across_a_retry"}] | covered | pass | 3 |
| After the new pass | [{"file":"tests/test_openspec_review.py","test":"RoundKindTests::test_narrow_after_the_new_pass"}] | covered | pass | 3 |
| The only blocker was refuted | [{"file":"tests/test_openspec_review.py","test":"UnprovedApprovalTests::test_a_refuted_blocker_leads_to_a_pass"}] | covered | pass | 3 |
| A plan check before the retry | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_plan_check_before_a_retry"}] | covered | pass | 3 |
| A rerun of a retry that graded nothing | [{"file":"tests/test_openspec_review.py","test":"UnprovedApprovalTests::test_a_rerun_of_a_retry_that_graded_nothing_is_a_pass"}] | covered | pass | 3 |
| A failed command that the pass does not run | [{"file":"tests/test_openspec_review.py","test":"VerifyTests::test_the_pass_that_replaces_a_retry_needs_each_verify_command"}] | covered | pass | 3 |
| A failed test that the new matrix no longer names | [{"file":"tests/test_openspec_review.py","test":"VerifyTests::test_the_pass_that_replaces_a_retry_keeps_a_failed_matrix_run"}] | covered | pass | 3 |
| A requirement below MET | [{"file":"tests/test_openspec_review.py","test":"VerifyTests::test_retry_reads_failed"}] | covered | pass | 3 |
| A file of the change is not committed | [{"file":"tests/test_openspec_review.py","test":"UnprovedApprovalTests::test_a_retry_with_nothing_to_grade_still_needs_a_commit"}] | covered | pass | 3 |

### Not run

- A partial verify: No test gives a round with each requirement graded, verify partial and no changed file. test_no_changed_file leaves E ungraded, so the grade condition alone gives its pass.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py` (round 3)
- exit 0: `mise run check` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_base_edit_alone_needs_no_round` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_base_edit_in_a_file_of_the_change` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_base_edit_after_the_change_landed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_comparison_of_patches_that_fails` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_file_that_no_requirement_names` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_base_edit_of_a_file_with_no_patch` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_branch_that_takes_back_a_line` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_late_documentation_fix` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_documentation_fix_and_a_test_fix` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_suffix_in_capitals` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_deleted_page` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_text_edit_of_the_proposal` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_third_late_documentation_fix` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_partial_small_round_blocks` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_retry_after_a_partial_narrow_round_reads_the_page` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_only_the_record_was_committed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_failed_run_needs_a_round` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_of_a_round_that_reads_a_page` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_no_round_after_two_narrow_rounds` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_pass_when_the_operator_asks_and_nothing_changed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_small_fix_is_a_retry` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_fix_that_edits_code` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_refuted_finding_of_a_small_round` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_late_test_case` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_file_that_two_requirements_name` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_deleted_file` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_requirement_with_no_grade` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_shared_scenario_name` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_chain_of_shared_names` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_approval_came_from_a_retry` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_file_mode` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_cited_file_that_the_change_never_edited` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_base_edit_adds_nothing_to_a_narrow_round` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_branch_edit_on_top_of_a_base_edit` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_named_file_and_one_other_file` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_path_that_ends_like_another_path` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_names_path` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_quote_that_mentions_a_file` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_line_break_in_a_file_name` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_head_that_is_gone` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_operator_asks_for_a_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_file` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_page` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_checkbox_mark` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_delta_specs_changed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_wrong_base` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_record_with_no_reviewed_files` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_change_that_is_not_committed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_no_changed_file` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_second_merge_at_the_same_head` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_after_a_partial_envelope` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_with_the_head_before_gone` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_a_second_late_commit` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_a_third_late_commit` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_the_limit_counts_across_a_retry` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_after_the_new_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_refuted_blocker_leads_to_a_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_plan_check_before_a_retry` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_rerun_of_a_retry_that_graded_nothing_is_a_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_the_pass_that_replaces_a_retry_needs_each_verify_command` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_the_pass_that_replaces_a_retry_keeps_a_failed_matrix_run` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_retry_reads_failed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_retry_with_nothing_to_grade_still_needs_a_commit` (round 3)

## Dropped

None.

## Lens notes

- verify: The prompt template in step 3 of SKILL.md says that each prompt holds exactly the lines it lists, and it does not list `unnamed files:`. The list of prior-step lines in step 2 does.
- verify: D2 and task 2.1 name a constant DOCUMENT_SUFFIXES. The code has the function is_document() with the same set and the same case rule, so the behavior agrees.
- verify: The read checks of tasks 3.1 and 3.2 hold at head.
- verify: unlisted-edge: a page that a requirement names and that a late commit deletes is not in the `unnamed files:` line of a rerun or a retry, because the head does not hold it.
- verify: For the batch that grades 'No round is needed when nothing changed': I found no test of its scenario 'A partial verify', with each requirement graded, verify partial and only review.md committed. test_no_changed_file leaves E ungraded, so it still passes when the lens condition of review_merge.py:667 is removed. R-10 of prior.json names the same guard.
- verify: The scenario 'One named file and one other file' names a .yaml file, and its test edits a .py file. is_document() of the lib holds a fixed set of suffixes, so both take one branch, and I graded the row covered.
- verify: A retry with a requirement below MET, in a run that a narrow round began, becomes a pass when the head before that narrow round is no commit. D3 of design.md states this. The requirement 'A rerun and a retry after a narrow round read its documents again' does not say it.
- verify: The new and changed tests start each command and wait for its exit, so they rely on no wait for another component.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"It adds no requirement to the narrow round, and `osr-verify` reads its changed lines."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | A document that a partial narrow round did not read is approved unread by the retry that follows. Say round n is narrow with a requirement R and an unnamed page, and verify is partial with R ungraded or below MET. The author commits, and round n+1 is a retry. The design writes `unnamed files:` only for a narrow round and its rerun, so the retry prompt does not name the page. The merge then closes the ctl-lens blocker of round n when the retry returns ok, because older_lens_rows() keeps only a row that is older than the narrow round. The verdict can be approve. The `## Not covered` item on this retry speaks of other fixed files, and does not say that an unread page is approved. |
| R-2 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: No round is needed when nothing changed"],"THEN the prior step SHALL exit 2 without `--full`, say that no round is needed, and name `--full --reason`."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? blocker 0.62 | The requirement also covers a prior step at the same head as the approved round, where no file changed after it. There the design gives no refusal: round_plan() returns the rerun before it reaches the approval branch, where D5 raises RoundRefused. A refusal there would break the rule that a merge at the phase, head and digest of the latest round replaces it. So the sentence is false for that input, or its literal build removes the rerun of an approved round. |
| R-3 | 1 | 3 | should-fix | in-change | next-change | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: After two narrow rounds"],"two narrow rounds followed the latest pass, the second approved, and no reviewed file changed"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | The delta leaves the main requirement `Two narrow rounds lead to a pass` unchanged, and it contradicts the new scenario `After two narrow rounds`. After two narrow rounds and an approval with no changed file, the main spec says that the next round SHALL be a pass, and the delta says that the prior step refuses. After the archive the spec holds both. |
| R-4 | 1 | 3 | should-fix | deviates-design | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A fix of a narrow round gets a narrow round"],"WHEN a narrow round asked for a change and left no requirement below `MET`, the next round SHALL follow the rules of a round after an approval"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | scope? in-change 0.82 | D6 gives a narrow round in a case where the delta spec asks for a pass. Say a narrow round leaves R below MET, its retry grades R MET and raises a new blocker, and a commit follows. The run began with a narrow round, so D6 gives a narrow round. The spec allows one only when the narrow round itself left no requirement below MET, so this round SHALL be a pass. |
| R-5 | 1 | 3 | should-fix | deviates-design | wrong-behaviour | ["artifact",["design.md","D6: A retry with nothing to grade can be narrow"],"A retry with nothing to grade after a pass stays a pass, because that pass carries the failed runs."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | scope? in-change 0.60 | D6 loses a known failed test after a narrow round. When the test of a kept MET requirement fails in round n, there is a ctl-verify blocker and no requirement below MET. Today the next round is a pass that carries the live failed run. With D6 it is a narrow round, whose merge carries no earlier run. If `--runs` holds no run of that test, the kept row is only not-run, which gives approve-with-notes. If the round grades that requirement and its new row names another test, the verdict can be approve. D6 keeps the pass after a pass for this very reason, and says nothing of the same loss after a narrow round. |
| R-6 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Goals / Non-Goals"],"no changed line of the branch is approved unread"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? blocker 0.86 | A retry closes the D4 blocker with the document still unread. A narrow round grades one requirement and has an unnamed page, and verify is partial, so that requirement is not graded. After any commit the next round is a retry, whose prompt has no `unnamed files:` line. When it reports ok, resolve_lens_rows() closes the ctl-lens row, because older_lens_rows() raises only rows older than the narrow round, and the verdict can be approve. `## Not covered` names such a retry, but not that it closes this blocker. |
| R-7 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A retry with nothing to grade is no retry"],"That pass SHALL carry the live failed runs of the earlier rounds"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? blocker 0.76 | The narrow round of D6 drops a live failed run. A narrow round keeps each requirement MET but records a failed run of the test of a kept matrix row, and its row is triaged fixed. Today the next round is a pass that carries the failed run. Under D6 it can be narrow, which carries no run of an earlier round, so with no new run of that test the row is only not-run and the verdict can be approve-with-notes, which the gate accepts. |
| R-8 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A fix of a narrow round gets a narrow round"],"narrow while the changed files allow it and fewer than two narrow rounds followed the latest pass, else a pass"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | No scenario or task tests the cap on the path of D6, which has its own cap check. The scenarios of the requirement use one narrow round only, and the scenarios of the cap all follow an approval. A check that is off by one, or missing, passes every planned test and gives a third narrow round. |
| R-9 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: The prior step and the gate keep a file current by one rule"],"Both SHALL use the same function, before the change lands on the default branch and after it."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | The rule does not hold in narrow_scope() after the change lands. Once the head holds the landed change, the file list against the default branch lacks its files, so narrow_scope() returns the pass reason `misses the reviewed file` before any call of patch_changes(). The gate can accept the same commit. Only an older --base reaches the shared function, so the planned test of the landed change can pass with that input and miss the default one. |
| R-10 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: No round is needed when nothing changed"],"each requirement has a grade, and `verify` reported `ok`"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | No scenario or task tests the guard of D5 on the verify lens. The scenario `No changed file` tests only a requirement with no grade. With each requirement graded, verify partial and no changed file, the round must be a pass, and an implementation that leaves out the lens condition refuses it and passes every planned test. |
| R-11 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A rerun of a narrow round grades the same requirements"],"WHEN a merge replaces a narrow round, the round SHALL stay of the kind `narrow`."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? blocker 0.68 | ped-6: D3 gives a pass for a rerun of a narrow round when the head of the round before is no commit, but the modified requirement says without exception that such a rerun stays narrow. No scenario and no task names this input, so the plan contradicts its spec on it.; pap-6: D3 makes the rerun of a narrow round a pass when the head of the round before the replaced one is no commit. The requirement that the map gives to D3 says that such a rerun stays narrow, with no exception. |
| R-12 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D1: `patch_changes()` moves to the library"],"An `UnsafeRepository` error gives a pass."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | No task tests the failure path of the new patch_changes() call. D1 names UnsafeRepository only, but patch_changes() also calls change_files() and patch_id() outside its own try, and both raise ValueError. The CLI catches Refusal alone, so a missed exception ends the prior step in a traceback, not in the pass that the design states. |
| R-13 | 1 | 3 | should-fix | deviates-design | drift | ["artifact",["design.md","D6: A retry with nothing to grade can be narrow"],"A scope with no reason and not `current` gives a narrow round."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | scope? in-change 0.73 | D6 writes a second copy in plan_of() of the after-approval branch of round_plan(): the cap test, the narrow() call, the reason test and the NARROW plan with its scope. |
| R-14 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D3: The unnamed files are a prompt line"],"It takes each document outside the change directory that differs between the head of the round before the replaced one and the head."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | D3 derives the unnamed documents of a rerun by a second rule beside narrow_scope() of D2, with no shared function for the diff, change-directory and suffix filters. |
| R-15 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D2: Only documentation pages may be unnamed"],"`DOCUMENT_SUFFIXES` of the library holds `.md`, `.mdx`, `.rst` and `.adoc`, compared without case."] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | DOCUMENT_SUFFIXES restates the documentation suffix set DOC_EXT of suite_review.py less .txt; review_lint.py PROSE_FILE holds the list too, and D2 names neither. |
| R-16 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D3: The unnamed files are a prompt line"],"so no line since the approval is left out"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? should-fix 0.60 | A late commit that only takes text out of an unnamed page, or deletes a page that the base holds, is not described. diff-hunks.txt is a diff against the base, so added lines that are gone again leave no hunk, and a deleted page is `0 0`. The batch gets the file name and no line that shows the late edit, although D3 says that no line is left out. |
| R-17 | 1 | 3 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: No round is needed when nothing changed"],"no file of the change changed after it"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? should-fix 0.69 | The prior step run again at the head of an approved round is not described. The new requirement asks for exit 2, because no file changed, while the rerun rule of round_plan() returns first and plans a rerun, as the scenario `A second merge at the same head` expects. |
| R-18 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D5: No round when nothing changed"],"`NarrowScope.current` is true when no file changed"] | resolved | resolved in round 3 from fixed 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | A base merge that edits no reviewed file but breaks a test is not described. `--runs` then holds a failed run, and the prior step still says that no round is needed. Until now this head got a pass, whose merge made the failed run a blocker. |
| R-19 | 3 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1980] | fixed | 9269e20e20295d09b79005f6e841c3e53f90580e | 3 |  |  | A small fix that takes the late edit of an unnamed page back gets a full pass, not a retry. Say a pass approved, a commit edits docs/guide.md, the narrow round ends with a blocker in the page, and the fix commit restores the approved text. The only file that changed since the latest round is the unnamed page, so the round must stay a retry. But read_again() takes the pages from the diff between the head before the narrow round and this head. That diff no longer holds the page, so pages is empty, narrow_scope() is never asked, and the plan becomes a pass over each requirement. |
| R-20 | 3 | 3 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",2302] | fixed | 9269e20e20295d09b79005f6e841c3e53f90580e | 3 |  |  | The `decide` command names the wrong kind of the next round after a small round. When a narrow round leaves each requirement MET and holds an open blocker in an unnamed page, `decide` prints that a verify pass follows. After a fix of that page alone, the prior step now plans a retry. The rule of D6 changed read_again(), and this second statement of the old rule stayed. |
| R-21 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"No round is needed when nothing changed"] | fixed | 9269e20e20295d09b79005f6e841c3e53f90580e | 3 |  |  | the requirement 'No round is needed when nothing changed' is PARTIAL: The code holds, but the scenario 'A partial verify' has no test. With the condition lenses.get(VERIFY_LENS) == 'ok' removed, each test still passes: the only partial round with no changed file, in test_no_changed_file, leaves E ungraded, so the grade condition gives the pass. Add a test that merges all five grades with status partial, commits only review.md, and expects a pass. |
| R-22 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A small fix after a narrow round is a retry"] | fixed | 9269e20e20295d09b79005f6e841c3e53f90580e | 3 |  |  | the requirement 'A small fix after a narrow round is a retry' is PARTIAL: The three scenarios hold and have tests, but the code breaks the sentence 'the files that changed since the latest round are unnamed documents only, THEN the round SHALL stay a `retry` that grades no requirement, and not a pass'. Input: the fix commit restores the approved text of the unnamed page. The page is then absent from the diff since the head before the narrow round, so read_again() plans a pass. See ver-1. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/osr-verify.md | 95c19ec93559bab855721b541bf5ea8a3d21170e | sha256:1a45969dc313f0e42a0d4a232e4e19404eef22d4897bd115fab817c0bfe13a45 |
| openspec/changes/openspec-review-small-rounds/.openspec.yaml | 85fcd507bca3965178dc5dda1371da0e87ca51da |  |
| openspec/changes/openspec-review-small-rounds/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/openspec-review-small-rounds/design.md | 82373d40b28f16e04956c8cbdcb0f331060f2a4f |  |
| openspec/changes/openspec-review-small-rounds/explore.md | 4cce6500096ef50adc7fe00d13476bb65ca6ac39 |  |
| openspec/changes/openspec-review-small-rounds/proposal.md | 4cc4b40dfb923219e5375907152a43eeaa26050a |  |
| openspec/changes/openspec-review-small-rounds/specs/openspec-review-rounds/spec.md | a6b01a1fdccc9453ecdc3b4b0be4ec7ea9715d82 |  |
| openspec/changes/openspec-review-small-rounds/tasks.md | sha256:1d7bf2238f701ee6d302bdca2e907cb67d666fc34b495cc035f17f4287582c36 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-verify.md | 97d96761dca38a6aa6baf7355959be9c45a39770 | sha256:1a45969dc313f0e42a0d4a232e4e19404eef22d4897bd115fab817c0bfe13a45 |
| plugins/sb-agent-skills/codex-agents/osr-verify.toml | 08c72d5ffd9ab60b290c7eb42d245d3af7f09457 | sha256:0e74ef94caca1baf5dabdc0b37196cf5facc2b4cdf308c795f1bda8b9702dadf |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 8eabb33e2024ae38ca048031bd8ace26c5c83f37 | sha256:4c18d9006ad245ef4205a2d4c56870eb9d762a652fea8d8cd383987ee79eb915 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | 35d6e5e5b4a623c85e6c646a3786c24b34338466 | sha256:7ac64fb2f44d8fe020fe8174bd5898de6a28dcc889f36d9954a802e9cd90f274 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 423560bab8fbbe33a9a0f300b00da7d9d9c7184e | sha256:72cdcf382a69096cf09ea8adbf7d837c9144c5e80185b8fbb6696814409605bc |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | dd3c17b5301ddbbfc1bc667e38ba8c978ea03dd5 | sha256:c3dbdf297b70289a902f06e1676a403a36a20d66c287e17f2c8a8f9cd068caf2 |
| tests/test_openspec_review.py | 162bf3ebe32c9e1fe1e565c60199e7d8c394cebf | sha256:24fdcc930fcd81befac8afa6b03f090a6ddb40d2698685f58157b1c77a4ce965 |

## Plan review (2026-12-30)

Verdict approve at head bc1eee4f778db11c16926225b8f6ab939c58054d.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
