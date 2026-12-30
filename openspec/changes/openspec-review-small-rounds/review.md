---
verdict: approve
phase: implementation
reviewed_at: 2026-12-30T04:24:46+00:00
head: 10d9468396d9f5c5d1688741967042bd02d6db17
round: 5
next_id: 25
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
| R-23 | verify | blocker | in-change | ver-1: The code example of R-23 now gives a pass, but the new rerun rule still keeps an older ungraded retry on two inputs where the spec asks for a pass. The rule asks only that each file the fix changed is a page. It does not ask that no requirement names the page, nor that any file changed. Input 1: the fix commit edits a page that the evidence of a MET requirement names. The rerun stays a retry with `retry requirements: none`, so that requirement keeps its grade with its evidence file changed. A first run of the same retry gives a pass, because narrow_scope() returns that requirement. Input 2: the operator refuted the blocker and only review.md was committed. The list is empty, and an empty list equals documents() of it, so the rerun stays a retry. A first run gives a pass, because no reviewed file changed.; ver-2: The new rerun rule turns a correct small retry into a full pass when the prior step runs again at the same head. It compares the raw diff since the round before, while the first run uses narrow_scope(), which drops a file that only the base branch changed and a checkbox mark of tasks.md. Example: after a narrow round with a blocker in docs/guide.md, the author fixes the page and merges the default branch, which edits a file outside the change. The first run plans a small retry. If verify is partial and the controller runs the round again, that file is in the diff and is no page, so the rerun is a pass over each requirement. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1996 — "if documents(repo_root, change_root, args.head, fixed) != fixed:" | ver-1: In the rerun branch, clear the pages also when `fixed` is empty, and when the evidence or a matrix row of a requirement names a file of `fixed`. Take the touched() rule out of narrow_scope() and call it from both places. Add one test for a named page and one for a refuted finding with no changed file, each on a rerun of an older ungraded retry.; ver-2: Before the page test, drop from `fixed` each file that the change does not hold and no requirement names, each file whose patch from the merge base is the same at both heads, and tasks.md when its content with cleared marks is the same at both heads. Add a test that merges the default branch with the page fix, merges the retry, and expects a retry from the prior step at the same head. | regression |  | unmet-requirement |
| R-24 | verify | blocker | in-change | the requirement 'A retry with nothing to grade is a pass' is PARTIAL: Each scenario has a test that holds, and a rerun after a fix of code is now a pass. The code still breaks the sentence 'This SHALL hold for a rerun of a retry too.' Input: a rerun of an older retry that graded nothing, whose run a narrow round with a changed page began, and whose fix edited a page that a requirement names. The round stays a retry and not a pass. The exception does not apply, because that page is no unnamed document. The same wrong result comes when the finding was refuted and no reviewed file changed. See ver-1. | review > requirement — "A retry with nothing to grade is a pass" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |

## Repeats

None.

## Accepted

| id | severity | disposition | reason | ticket |
|---|---|---|---|---|
| R-23 | blocker | accepted | Both leftovers need a second run of the same small retry, and by a read of the code neither lets an unread line reach an approval. With a review.md of an older plugin version, a rerun stays a retry after an edit of a page that a requirement names, or after a refuted finding, though the spec asks for a pass. With the current version, a base merge or a task checkbox mark turns a rerun of a small retry into a full pass, which only costs more. | https://github.com/seanb4t/agent-skills/issues/175 |
| R-24 | blocker | accepted | Both leftovers need a second run of the same small retry, and by a read of the code neither lets an unread line reach an approval. With a review.md of an older plugin version, a rerun stays a retry after an edit of a page that a requirement names, or after a refuted finding, though the spec asks for a pass. With the current version, a base merge or a task checkbox mark turns a rerun of a small retry into a full pass, which only costs more. | https://github.com/seanb4t/agent-skills/issues/175 |

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | af435205c784d0c0f7bdf2c130dbae7fc2b3d9c4 | efa0ebec2f2ba0908b641a7bd3124740efa378f3e7bae915a5b9aab2733ffbf8 | 9c4a447e90cf | changes-requested | 18 | 0 | 0 | 0 |  |
| 2 | plan | check | bc1eee4f778db11c16926225b8f6ab939c58054d | 72b29052660e1ed26fc3d3be877ef1ab81ee838a6c95d51295fe28929fb4ff61 | 61821fd45518 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | aa3ccc041e96b002987b1d2442cbf73c8f6111a8 | 728de34b6627be466b8829f57aa0727e22d0f7dc44dcbb734a59187b94952c75 | 61821fd45518 | changes-requested | 4 | 0 | 0 | 18 |  |
| 4 | implementation | pass | 3c20a76aadd69fc3bce471616e626d1ca4ba7358 | c69e7840b93e657278c8704c953e625473534db4193af917ab8d07b19983e5af | 40898b63971f | changes-requested | 2 | 0 | 0 | 4 |  |
| 5 | implementation | retry | 10d9468396d9f5c5d1688741967042bd02d6db17 | c69e7840b93e657278c8704c953e625473534db4193af917ab8d07b19983e5af | 40898b63971f | changes-requested | 0 | 0 | 2 | 0 |  |

## Judge

judge: 2 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The prior step and the gate keep a file current by one rule | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:660 — "changed = [path for path, _, _ in patch_changes(repo_root, change_root / 'review.md', str(front.get('head')),"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:376 — "changed = patch_changes(root, review, recorded, patches, current_sha, changed)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1347 — "return [row for row in changed if not current(row[0], row[1])]"; tests/test_openspec_review.py:7054 — "self.assert_no_round(self.merge_main())"; tests/test_openspec_review.py:7066 — "self.assert_narrow(self.commit(), 'b', 'shared.py')"; tests/test_openspec_review.py:7081 — "'no requirement names the changed file openspec/review.json')"; tests/test_openspec_review.py:7092 — "self.assert_no_round(head, base=before_landing)"; tests/test_openspec_review.py:7100 — "self.assertEqual(scope.reason, 'git cannot compare the recorded patches: boom')"; tests/test_openspec_review.py:8182 — "self.assertIsNone(self.decision('openspec archive alpha'))" |  | 4 |
| A narrow round reads an unnamed document | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:677 — "elif documents(repo_root, change_root, args.head, [path]):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2212 — "lines.append(f"{UNNAMED_FILES}: {', '.join(plan.unnamed)}")"; agents/bodies/osr-verify.md:127 — "Read the whole of each file at `head`, not only its hunks"; tests/test_openspec_review.py:7115 — "self.assertEqual(self.unnamed(), [[f"unnamed files: {', '.join(pages)}"]])"; tests/test_openspec_review.py:7122 — "self.assertEqual(self.graded_in(), dict.fromkeys(self.LETTERS, '1'))"; tests/test_openspec_review.py:7147 — "self.assert_pass(self.commit(), f'no requirement names the changed file {self.PAGE}')"; tests/test_openspec_review.py:7161 — "self.assertTrue(line.startswith('round 4: pass (') and '2 narrow rounds' in line, line)" |  | 4 |
| An unread document is a blocker | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1185 — "add('ctl-lens', lens, 'blocker' if unread and lens == VERIFY_LENS else 'should-fix', 'lens-status'"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1842 — "incomplete, args.phase, ungraded, needed, plan.kind, bool(plan.unnamed))"; tests/test_openspec_review.py:7185 — "self.assertIn('verdict: changes-requested\\n', result.stdout)"; tests/test_openspec_review.py:7186 — "self.assertEqual(self.lens_row()['severity'], 'blocker')"; tests/test_openspec_review.py:7188 — "self.assertFalse([row for row in self.ledger().values() if 'lens verify' in row['claim']])" |  | 4 |
| A rerun and a retry after a narrow round read its documents again | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1980 — "changed = {path for head in [*heads, args.head] for path in diff_names(repo_root, commit, head)}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1994 — "return dataclasses.replace(plan, unnamed=pages) if pages else plan"; tests/test_openspec_review.py:7168 — "self.assertEqual(self.unnamed(), [[f'unnamed files: {self.PAGE}']])"; tests/test_openspec_review.py:7197 — "self.assertEqual(self.unnamed(), [[f'unnamed files: {self.PAGE}']])"; tests/test_openspec_review.py:7199 — "self.assertIn('verdict: changes-requested\\n', result.stdout)"; tests/test_openspec_review.py:7238 — "self.assertEqual(self.unnamed(), [[f'unnamed files: {self.PAGE}']])" |  | 4 |
| No round is needed when nothing changed | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:667 — "all(row['grade'] in GRADES for row in grades.values()) and lenses.get(VERIFY_LENS) == 'ok'"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1696 — "raise RoundRefused(f'no round is needed: {before}, and no reviewed file changed since. The archive gate reads '"; tests/test_openspec_review.py:7039 — "runs=(self.ALL,)), 'no round is needed', '--full --reason')"; tests/test_openspec_review.py:7243 — "self.assert_pass(head, 'no reviewed file changed')"; tests/test_openspec_review.py:7282 — "self.assert_no_round(self.commit())"; tests/test_openspec_review.py:7286 — "self.assert_pass(self.commit(), 'a second look', '--full', '--reason', 'a second look')"; tests/test_openspec_review.py:7298 — "self.assertIn('round 2: pass (', output)" |  | 4 |
| A small fix after a narrow round is a retry | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1987 — "if scope.reason or scope.requirements or not scope.unnamed:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1980 — "changed = {path for head in [*heads, args.head] for path in diff_names(repo_root, commit, head)}"; tests/test_openspec_review.py:7220 — "'round 3: retry (retry 1 of 2: osr-verify reads the changed documents)')"; tests/test_openspec_review.py:7234 — "'round 3: retry (retry 1 of 2: osr-verify reads the changed documents)')"; tests/test_openspec_review.py:7254 — "'escalated after 2 retries')"; tests/test_openspec_review.py:7264 — "self.assertIn(': pass (', line)"; tests/test_openspec_review.py:7270 — "self.assertIn(': pass (', self.plan(self.commit()))" |  | 4 |
| A round after an approval grades what changed | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:652 — "if not tested.isdisjoint(block.scenarios) or names_path(places.get(block.name, ''), cited)}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:681 — "asked \|= {block.name for block in blocks if grades.get(block.name, {}).get('grade') != 'MET'}"; tests/test_openspec_review.py:6771 — "self.assert_narrow(head, 'b', 'tests/test_b.py')"; tests/test_openspec_review.py:6775 — "self.assertEqual(self.graded_in(), {'a': '1', 'b': '2', 'c': '1', 'd': '1', 'e': '1'})"; tests/test_openspec_review.py:6908 — "self.assert_narrow(self.late('src/a.py'), 'ab', 'src/a.py', 'lib.py')"; tests/test_openspec_review.py:7050 — "self.assert_narrow(self.late('src/a.py'), 'a', 'src/a.py')"; tests/test_openspec_review.py:7060 — "self.assert_narrow(self.commit(), 'b', 'shared.py')" |  | 4 |
| A round that cannot be narrow is a pass | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:680 — "return NarrowScope(reason=f'no requirement names the changed file {shown(path)}')"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1701 — "return make(PASS, f'{before}, and {scope.reason}')"; tests/test_openspec_review.py:6943 — "self.assert_pass(self.late('src/a.py', 'src/util.py'), 'no requirement names the changed file src/util.py')"; tests/test_openspec_review.py:7151 — "self.assert_pass(self.page(), f'{self.PAGE} is new')" |  | 4 |
| A rerun of a narrow round grades the same requirements | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:575 — "if row['grade'] != 'MET' or (plan.replaced and row['round'] == str(plan.number))]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1975 — "reason='the head of the round before the narrow round is no commit of this repository')"; tests/test_openspec_review.py:7477 — "'round 2: narrow (a rerun of round 2)')"; tests/test_openspec_review.py:7178 — "self.assertTrue(line.startswith('round 2: pass (') and 'is no commit' in line, line)" |  | 4 |
| Two narrow rounds lead to a pass | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1698 — "if len(narrow_rounds(earlier)) >= NARROW_CAP:"; tests/test_openspec_review.py:1612 — "('pass', 'round 3 asked for no change, and 2 narrow rounds since the latest pass are the limit'))"; tests/test_openspec_review.py:7282 — "self.assert_no_round(self.commit())" |  | 4 |
| A retry with nothing to grade is a pass | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2000 — "if nothing and not pages:"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1996 — "if documents(repo_root, change_root, args.head, fixed) != fixed:"; tests/test_openspec_review.py:7251 — "self.assertIn(': pass (', self.plan(fixed))"; tests/test_openspec_review.py:4831 — "self.assertIn('round 2: pass', self.round_line(head))" | Each scenario has a test that holds, and a rerun after a fix of code is now a pass. The code still breaks the sentence 'This SHALL hold for a rerun of a retry too.' Input: a rerun of an older retry that graded nothing, whose run a narrow round with a changed page began, and whose fix edited a page that a requirement names. The round stays a retry and not a pass. The exception does not apply, because that page is no unnamed document. The same wrong result comes when the finding was refuted and no reviewed file changed. See ver-1. | 5 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A base edit and no edit of the branch | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_base_edit_alone_needs_no_round"},{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_base_edit_in_a_file_of_the_change"}] | covered | pass | 4 |
| After the change landed | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_base_edit_after_the_change_landed"}] | covered | pass | 4 |
| Git cannot compare the patches | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_comparison_of_patches_that_fails"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_wrong_base"}] | covered | pass | 4 |
| A file with no recorded patch | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_base_edit_of_a_file_with_no_patch"}] | covered | pass | 4 |
| The branch takes back its edit of a file that the base edited | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_branch_that_takes_back_a_line"}] | covered | pass | 4 |
| One late documentation fix | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_one_late_documentation_fix"}] | covered | pass | 4 |
| A documentation fix and a test fix | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_documentation_fix_and_a_test_fix"}] | covered | pass | 4 |
| The suffix in capitals | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_suffix_in_capitals"}] | covered | pass | 4 |
| A deleted page | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_deleted_page"}] | covered | pass | 4 |
| A document of the change directory | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_text_edit_of_the_proposal"}] | covered | pass | 4 |
| A third late documentation fix | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_third_late_documentation_fix"}] | covered | pass | 4 |
| A partial small round | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_partial_small_round_blocks"}] | covered | pass | 4 |
| A rerun that reads it | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_partial_small_round_blocks"}] | covered | pass | 4 |
| A retry after a partial narrow round | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_retry_after_a_partial_narrow_round_reads_the_page"}] | covered | pass | 4 |
| A retry that is partial again | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_retry_after_a_partial_narrow_round_reads_the_page"}] | covered | pass | 4 |
| Only the record was committed | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_only_the_record_was_committed"}] | covered | pass | 4 |
| A partial verify | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_partial_verify_needs_a_round"}] | covered | pass | 4 |
| A failed run | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_failed_run_needs_a_round"}] | covered | pass | 4 |
| A rerun at the same head | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_of_a_round_that_reads_a_page"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_second_merge_at_the_same_head"}] | covered | pass | 4 |
| After two narrow rounds | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_no_round_after_two_narrow_rounds"}] | covered | pass | 4 |
| The operator asks for a pass anyway | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_pass_when_the_operator_asks_and_nothing_changed"}] | covered | pass | 4 |
| A finding in an unnamed page | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_small_fix_is_a_retry"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_fix_that_restores_the_approved_text_is_a_small_retry"}] | covered | pass | 4 |
| The fix edits code | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_fix_that_edits_code"}] | covered | pass | 4 |
| The finding was refuted | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_refuted_finding_of_a_small_round"}] | covered | pass | 4 |
| One late test case | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_one_late_test_case"}] | covered | pass | 4 |
| A file that two requirements name | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_file_that_two_requirements_name"}] | covered | pass | 4 |
| A deleted file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_deleted_file"}] | covered | pass | 4 |
| A requirement with no grade | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_requirement_with_no_grade"}] | covered | pass | 4 |
| A shared scenario name | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_shared_scenario_name"}] | covered | pass | 4 |
| A chain of shared names | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_chain_of_shared_names"}] | covered | pass | 4 |
| The approval came from a retry | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_the_approval_came_from_a_retry"}] | covered | pass | 4 |
| A new file mode | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_new_file_mode"}] | covered | pass | 4 |
| A cited file that the change never edited | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_cited_file_that_the_change_never_edited"}] | covered | pass | 4 |
| The base edited a reviewed file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_base_edit_adds_nothing_to_a_narrow_round"}] | covered | pass | 4 |
| The branch edited a file that the base edited too | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_branch_edit_on_top_of_a_base_edit"}] | covered | pass | 4 |
| A file that no requirement names | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_file_that_no_requirement_names"}] | covered | pass | 4 |
| One named file and one other file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_one_named_file_and_one_other_file"}] | covered | pass | 4 |
| A path that ends like another path | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_path_that_ends_like_another_path"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_names_path"}] | covered | pass | 4 |
| A quote that mentions a file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_quote_that_mentions_a_file"}] | covered | pass | 4 |
| A file name with a line break | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_line_break_in_a_file_name"}] | covered | pass | 4 |
| The head of the round before is gone | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_head_that_is_gone"}] | covered | pass | 4 |
| The operator asks for a pass | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_the_operator_asks_for_a_pass"}] | covered | pass | 4 |
| A new file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_new_file"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_new_page"}] | covered | pass | 4 |
| A text edit of the proposal | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_text_edit_of_the_proposal"}] | covered | pass | 4 |
| A checkbox mark | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_checkbox_mark"}] | covered | pass | 4 |
| The delta specs changed | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_the_delta_specs_changed"}] | covered | pass | 4 |
| A wrong base | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_wrong_base"}] | covered | pass | 4 |
| A record with no reviewed files | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_record_with_no_reviewed_files"}] | covered | pass | 4 |
| A change that is not committed | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_change_that_is_not_committed"}] | covered | pass | 4 |
| No changed file | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_no_changed_file"}] | covered | pass | 4 |
| A second merge at the same head | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_second_merge_at_the_same_head"}] | covered | pass | 4 |
| A rerun after a partial envelope | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_after_a_partial_envelope"}] | covered | pass | 4 |
| The head before the narrow round is gone | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_with_the_head_before_gone"}] | covered | pass | 4 |
| A rerun of a round that reads a document | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_of_a_round_that_reads_a_page"}] | covered | pass | 4 |
| A second late commit | [{"file":"tests/test_openspec_review.py","test":"RoundKindTests::test_narrow_a_second_late_commit"}] | covered | pass | 4 |
| A third late commit | [{"file":"tests/test_openspec_review.py","test":"RoundKindTests::test_narrow_a_third_late_commit"}] | covered | pass | 4 |
| A retry between two narrow rounds | [{"file":"tests/test_openspec_review.py","test":"RoundKindTests::test_narrow_the_limit_counts_across_a_retry"}] | covered | pass | 4 |
| After the new pass | [{"file":"tests/test_openspec_review.py","test":"RoundKindTests::test_narrow_after_the_new_pass"}] | covered | pass | 4 |
| The only blocker was refuted | [{"file":"tests/test_openspec_review.py","test":"UnprovedApprovalTests::test_a_refuted_blocker_leads_to_a_pass"}] | covered | pass | 5 |
| A plan check before the retry | [{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_plan_check_before_a_retry"}] | covered | pass | 5 |
| A rerun of a retry that graded nothing | [{"file":"tests/test_openspec_review.py","test":"UnprovedApprovalTests::test_a_rerun_of_a_retry_that_graded_nothing_is_a_pass"},{"file":"tests/test_openspec_review.py","test":"NarrowTests::test_a_rerun_of_an_older_ungraded_retry_reads_fixed_code"}] | covered | pass | 5 |
| A failed command that the pass does not run | [{"file":"tests/test_openspec_review.py","test":"VerifyTests::test_the_pass_that_replaces_a_retry_needs_each_verify_command"}] | covered | pass | 5 |
| A failed test that the new matrix no longer names | [{"file":"tests/test_openspec_review.py","test":"VerifyTests::test_the_pass_that_replaces_a_retry_keeps_a_failed_matrix_run"}] | covered | pass | 5 |
| A requirement below MET | [{"file":"tests/test_openspec_review.py","test":"VerifyTests::test_retry_reads_failed"}] | covered | pass | 5 |
| A file of the change is not committed | [{"file":"tests/test_openspec_review.py","test":"UnprovedApprovalTests::test_a_retry_with_nothing_to_grade_still_needs_a_commit"}] | covered | pass | 5 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py` (round 5)
- exit 0: `mise run check` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_base_edit_in_a_file_of_the_change` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_base_edit_adds_nothing_to_a_narrow_round` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_base_edit_after_the_change_landed` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_base_edit_alone_needs_no_round` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_base_edit_of_a_file_with_no_patch` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_branch_edit_on_top_of_a_base_edit` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_branch_that_takes_back_a_line` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_chain_of_shared_names` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_change_that_is_not_committed` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_checkbox_mark` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_cited_file_that_the_change_never_edited` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_comparison_of_patches_that_fails` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_deleted_file` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_deleted_page` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_documentation_fix_and_a_test_fix` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_failed_run_needs_a_round` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_file_that_no_requirement_names` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_file_that_two_requirements_name` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_fix_that_edits_code` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_fix_that_restores_the_approved_text_is_a_small_retry` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_head_that_is_gone` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_line_break_in_a_file_name` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_file` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_file_mode` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_new_page` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_partial_small_round_blocks` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_partial_verify_needs_a_round` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_pass_when_the_operator_asks_and_nothing_changed` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_path_that_ends_like_another_path` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_plan_check_before_a_retry` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_quote_that_mentions_a_file` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_record_with_no_reviewed_files` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_refuted_finding_of_a_small_round` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_requirement_with_no_grade` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_after_a_partial_envelope` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_of_a_round_that_reads_a_page` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_of_an_older_ungraded_retry_reads_fixed_code` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_rerun_with_the_head_before_gone` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_retry_after_a_partial_narrow_round_reads_the_page` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_second_merge_at_the_same_head` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_shared_scenario_name` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_small_fix_is_a_retry` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_suffix_in_capitals` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_text_edit_of_the_proposal` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_third_late_documentation_fix` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_wrong_base` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_names_path` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_no_changed_file` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_no_round_after_two_narrow_rounds` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_late_documentation_fix` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_late_test_case` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_one_named_file_and_one_other_file` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_only_the_record_was_committed` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_approval_came_from_a_retry` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_delta_specs_changed` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_the_operator_asks_for_a_pass` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_a_second_late_commit` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_a_third_late_commit` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_after_the_new_pass` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::RoundKindTests::test_narrow_the_limit_counts_across_a_retry` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_refuted_blocker_leads_to_a_pass` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_rerun_of_a_retry_that_graded_nothing_is_a_pass` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::UnprovedApprovalTests::test_a_retry_with_nothing_to_grade_still_needs_a_commit` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_retry_reads_failed` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_the_pass_that_replaces_a_retry_keeps_a_failed_matrix_run` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_the_pass_that_replaces_a_retry_needs_each_verify_command` (round 5)

## Dropped

None.

## Lens notes

- verify: The code example of R-23, a fix of src/util.py or src/a.py, is fixed: test_a_rerun_of_an_older_ungraded_retry_reads_fixed_code fails without the new rerun branch. ver-1 raises R-23 again only for the inputs that the branch still misses.
- verify: Both inputs of ver-1 need a review.md in which a retry graded nothing, as an older plugin version wrote it. The present version writes no such retry for them. ver-2 needs no older version.
- verify: The findings come from a read of the code. No test was run for them.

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
| R-19 | 3 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1980] | resolved | resolved in round 4 from fixed 9269e20e20295d09b79005f6e841c3e53f90580e | 3 |  |  | A small fix that takes the late edit of an unnamed page back gets a full pass, not a retry. Say a pass approved, a commit edits docs/guide.md, the narrow round ends with a blocker in the page, and the fix commit restores the approved text. The only file that changed since the latest round is the unnamed page, so the round must stay a retry. But read_again() takes the pages from the diff between the head before the narrow round and this head. That diff no longer holds the page, so pages is empty, narrow_scope() is never asked, and the plan becomes a pass over each requirement. |
| R-20 | 3 | 4 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",2302] | resolved | resolved in round 4 from fixed 9269e20e20295d09b79005f6e841c3e53f90580e | 3 |  |  | The `decide` command names the wrong kind of the next round after a small round. When a narrow round leaves each requirement MET and holds an open blocker in an unnamed page, `decide` prints that a verify pass follows. After a fix of that page alone, the prior step now plans a retry. The rule of D6 changed read_again(), and this second statement of the old rule stayed. |
| R-21 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"No round is needed when nothing changed"] | resolved | resolved in round 4 from fixed 9269e20e20295d09b79005f6e841c3e53f90580e | 3 |  |  | the requirement 'No round is needed when nothing changed' is PARTIAL: The code holds, but the scenario 'A partial verify' has no test. With the condition lenses.get(VERIFY_LENS) == 'ok' removed, each test still passes: the only partial round with no changed file, in test_no_changed_file, leaves E ungraded, so the grade condition gives the pass. Add a test that merges all five grades with status partial, commits only review.md, and expects a pass. |
| R-22 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A small fix after a narrow round is a retry"] | resolved | resolved in round 4 from fixed 9269e20e20295d09b79005f6e841c3e53f90580e | 3 |  |  | the requirement 'A small fix after a narrow round is a retry' is PARTIAL: The three scenarios hold and have tests, but the code breaks the sentence 'the files that changed since the latest round are unnamed documents only, THEN the round SHALL stay a `retry` that grades no requirement, and not a pass'. Input: the fix commit restores the approved text of the unnamed page. The page is then absent from the diff since the head before the narrow round, so read_again() plans a pass. See ver-1. |
| R-23 | 4 | 5 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1985] | accepted | ticket: https://github.com/seanb4t/agent-skills/issues/175; reason: Both leftovers need a second run of the same small retry, and by a read of the code neither lets an unread line reach an approval. With a review.md of an older plugin version, a rerun stays a retry after an edit of a page that a requirement names, or after a refuted finding, though the spec asks for a pass. With the current version, a base merge or a task checkbox mark turns a rerun of a small retry into a full pass, which only costs more. | 4 | operator override |  | A rerun of an older retry that graded nothing stays a retry when a narrow round began its run and a documentation page changed in that run, whatever else the fix changed. read_again() tests that only unnamed documents changed solely when plan.replaced is None. In a rerun, any page in the diff since the head before the narrow round keeps the retry. Example: a pass approved, a narrow round read docs/guide.md with each requirement MET and one blocker, the fix commit edited src/util.py, and a plugin older than the rule merged a retry that graded nothing. The prior step at that head now plans a retry with `retry requirements: none` and names only the page, so src/util.py stays unread. Before this change the rule gave a pass for each such rerun. |
| R-24 | 4 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A retry with nothing to grade is a pass"] | accepted | ticket: https://github.com/seanb4t/agent-skills/issues/175; reason: Both leftovers need a second run of the same small retry, and by a read of the code neither lets an unread line reach an approval. With a review.md of an older plugin version, a rerun stays a retry after an edit of a page that a requirement names, or after a refuted finding, though the spec asks for a pass. With the current version, a base merge or a task checkbox mark turns a rerun of a small retry into a full pass, which only costs more. | 4 | operator override |  | the requirement 'A retry with nothing to grade is a pass' is PARTIAL: The scenarios have tests that hold, but the code breaks the sentence 'This SHALL hold for a rerun of a retry too.' Input: a rerun of an older retry that graded nothing, whose run a narrow round with a changed documentation page began, and whose fix commit edited code. The round stays a retry that names only the page, and not a pass. The exception does not apply, because more than unnamed documents changed. See ver-1. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/osr-verify.md | 95c19ec93559bab855721b541bf5ea8a3d21170e | sha256:1a45969dc313f0e42a0d4a232e4e19404eef22d4897bd115fab817c0bfe13a45 |
| openspec/changes/openspec-review-small-rounds/.openspec.yaml | 85fcd507bca3965178dc5dda1371da0e87ca51da |  |
| openspec/changes/openspec-review-small-rounds/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/openspec-review-small-rounds/design.md | 3ed2af3b4f9432daf3836e04ecd046cb775c10cb |  |
| openspec/changes/openspec-review-small-rounds/explore.md | 4cce6500096ef50adc7fe00d13476bb65ca6ac39 |  |
| openspec/changes/openspec-review-small-rounds/proposal.md | 4cc4b40dfb923219e5375907152a43eeaa26050a |  |
| openspec/changes/openspec-review-small-rounds/specs/openspec-review-rounds/spec.md | 09739b7db35693098e8eaee47abbda9e2594e07b |  |
| openspec/changes/openspec-review-small-rounds/tasks.md | sha256:1d7bf2238f701ee6d302bdca2e907cb67d666fc34b495cc035f17f4287582c36 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-verify.md | 97d96761dca38a6aa6baf7355959be9c45a39770 | sha256:1a45969dc313f0e42a0d4a232e4e19404eef22d4897bd115fab817c0bfe13a45 |
| plugins/sb-agent-skills/codex-agents/osr-verify.toml | 08c72d5ffd9ab60b290c7eb42d245d3af7f09457 | sha256:0e74ef94caca1baf5dabdc0b37196cf5facc2b4cdf308c795f1bda8b9702dadf |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 8eabb33e2024ae38ca048031bd8ace26c5c83f37 | sha256:4c18d9006ad245ef4205a2d4c56870eb9d762a652fea8d8cd383987ee79eb915 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | 35d6e5e5b4a623c85e6c646a3786c24b34338466 | sha256:7ac64fb2f44d8fe020fe8174bd5898de6a28dcc889f36d9954a802e9cd90f274 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 423560bab8fbbe33a9a0f300b00da7d9d9c7184e | sha256:72cdcf382a69096cf09ea8adbf7d837c9144c5e80185b8fbb6696814409605bc |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 0c38e1df5607f06536638963ef1cc164d411f26d | sha256:d2205aa651df7a9c044ac314c1f273a06cba7b3f077a11419bdd360d5054020a |
| tests/test_openspec_review.py | e6c54c60b22bacb998499895db119edb94e3cea8 | sha256:8b853a17b61f0c89187695b0ccb52109cce0bddda8dca2aaca1b89dc29164142 |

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
