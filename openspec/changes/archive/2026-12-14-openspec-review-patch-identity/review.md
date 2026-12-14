---
verdict: approve
phase: implementation
reviewed_at: 2026-12-14T14:05:32+00:00
head: 611155c53cc8b523b2f42ae05bbbc311a4f7e483
round: 4
next_id: 14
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
| 1 | plan | pass | e9cfea1abdd03bb29057d949a9ae678ae714e5ff | 5e33162e58fcfcb29b8e117b478725cfc01ffdc9fe157906d632460df14ac65e | 70f56fe1cbb4 | changes-requested | 11 | 0 | 0 | 0 |  |
| 2 | plan | check | 758d41d183176348fe38837910add89a1acc9d4d | cc7f88a410346b8b31b410375aa57d342d0b592d404738e43fc8fc0803d24eb1 | af9e308e24d1 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | e5fd200783842b3fe129c6a3978e0ecbaeabe970 | 24444d043b4e2eeb14472c4fddad36c8992f11fe87d4b4f43e8c7c3199b01b9a | 1b881ccd772a | changes-requested | 2 | 0 | 0 | 11 |  |
| 4 | implementation | retry | 611155c53cc8b523b2f42ae05bbbc311a4f7e483 | b4c7daffa6c899f5d020e1604ace363f99f18fc1aba80c55d8f71bb9a3518c6a | 1b881ccd772a | approve | 0 | 0 | 0 | 2 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The gate compares reviewed content, not paths | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:364 — "patches = {row.get('path', ''): row['patch'] for row in rows if row.get('patch')}"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:437 — "if not any(path in patches and not by_content_only(path, folder) for path, _, _ in changed):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:407 — "if before != now:"; tests/test_openspec_review.py:5408 — "def test_a_record_with_no_patch_column(self):"; tests/test_openspec_review.py:5300 — "self.assertIn('tool.txt', reason)"; tests/test_openspec_review.py:5116 — "self.assertIn('openspec/changes/alpha/specs/one/spec.md', self.decision('openspec archive alpha --yes'))" |  | 3 |
| The merge records the patch of each reviewed file | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:935 — "'patch': '' if by_content_only(path, folder) else patch_id(repo_root, base, head, path)}"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:881 — "result = subprocess.run(['git', '-C', str(git_top(repo_root)), *DIFF_ARGS, '--no-textconv', '--diff-algorithm=myers',"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:894 — "elif line.startswith(b'Binary files '):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1413 — "reviewed = reviewed_files(repo_root, change_root, args.head, base_of(args, repo_root))"; tests/test_openspec_review.py:4590 — "self.assertEqual(patches['logo.bin'], '')"; tests/test_openspec_review.py:4621 — "self.assertEqual(self.patches(*FULL)['b/x.txt'], first)"; tests/test_openspec_review.py:4636 — "self.assertEqual(self.patches(*FULL)['tool/version.py'], first)"; tests/test_openspec_review.py:4606 — "self.assertNotIn(patches[name], ('', self.EMPTY_PATCH), name)" |  | 3 |
| A patch keeps a file current before the change lands | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:455 — "return patch_id(root, base, current_sha, path) == patch"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:452 — "if not patch or by_content_only(path, folder):"; tests/test_openspec_review.py:5374 — "self.assertIsNone(self.decision('openspec archive alpha'))"; tests/test_openspec_review.py:5382 — "self.assertIsNone(LIB.resolve_commit(self.repo, head))"; tests/test_openspec_review.py:5424 — "self.assert_stale('openspec/review.json')"; tests/test_openspec_review.py:5397 — "self.assert_stale()" |  | 3 |
| A patch keeps a file current after the change lands | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:415 — "found = git(git_top(root), 'log', '--first-parent', '--no-show-signature', '--format=%H', f'-Shead: {head}', branch,"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:446 — "if git(root, 'merge-base', '--is-ancestor', landing, current_sha).returncode:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:456 — "return path not in own and (content_id(root, landing, path) == before"; tests/test_openspec_review.py:5438 — "self.assertIsNone(self.decision('openspec archive alpha'))"; tests/test_openspec_review.py:5452 — "self.assertIsNone(self.decision('openspec archive alpha'))"; tests/test_openspec_review.py:5474 — "self.git('checkout', '-q', '--detach', 'main~1')"; tests/test_openspec_review.py:5468 — "self.assert_stale()" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A squash merge with the same content | tests/test_openspec_review.py: test_a_squash_merge_with_the_same_content | covered | pass | 3 |
| A delta spec edit that is not committed | tests/test_openspec_review.py: test_a_spec_edit_that_is_not_committed_is_denied | covered | pass | 3 |
| A reviewed head that is no commit | tests/test_openspec_review.py: test_head_not_a_commit_with_a_record | covered | pass | 3 |
| A removed file stays removed | tests/test_openspec_review.py: test_a_removed_file_stays_removed | covered | pass | 3 |
| A removed file is back | tests/test_openspec_review.py: test_a_removed_file_is_back | covered | pass | 3 |
| A recorded file changed | tests/test_openspec_review.py: test_a_recorded_file_changed | covered | pass | 3 |
| Task marks only | tests/test_openspec_review.py: test_task_marks_after_a_squash_merge, test_task_marks_only_on_a_branch | covered | pass | 3 |
| The default branch merged into the change | tests/test_openspec_review.py: test_default_branch_merged | covered | pass | 3 |
| A new file of the change | tests/test_openspec_review.py: test_new_file_of_the_change | covered | pass | 3 |
| The review committed after its round | tests/test_openspec_review.py: test_review_committed_after_round | covered | pass | 3 |
| A change file after a merge to the default branch | tests/test_openspec_review.py: test_change_file_after_merge | covered | pass | 3 |
| A record from the old merge | tests/test_openspec_review.py: test_record_from_old_merge | covered | pass | 3 |
| A record with no patch hash | tests/test_openspec_review.py: test_a_record_with_no_patch_column | covered | pass | 3 |
| No record and no ancestor | tests/test_openspec_review.py: test_no_record_no_ancestor_and_no_commit | covered | pass | 3 |
| The record of an edited file | tests/test_openspec_review.py: test_only_a_text_file_outside_the_change_gets_a_patch_hash | covered | pass | 3 |
| A file that the change does not edit | tests/test_openspec_review.py: test_only_a_text_file_outside_the_change_gets_a_patch_hash | covered | pass | 3 |
| A base edit in the same file | tests/test_openspec_review.py: test_a_base_edit_above_the_change_keeps_the_patch_hash | covered | pass | 3 |
| A diff setting of the user | tests/test_openspec_review.py: test_a_diff_setting_does_not_change_the_patch_hash | covered | pass | 3 |
| A binary file and a file of the change | tests/test_openspec_review.py: test_only_a_text_file_outside_the_change_gets_a_patch_hash | covered | pass | 3 |
| A base edit in a file of the change | tests/test_openspec_review.py: test_a_base_edit_in_a_file_of_the_change | covered | pass | 3 |
| A rebased change | tests/test_openspec_review.py: test_a_rebased_change_whose_reviewed_head_is_gone | covered | pass | 3 |
| A new edit after the review | tests/test_openspec_review.py: test_a_new_edit_after_a_base_edit | covered | pass | 3 |
| An exempt list that the base edits too | tests/test_openspec_review.py: test_an_edited_exempt_list_that_the_base_edits_too | covered | pass | 3 |
| A reverted edit | tests/test_openspec_review.py: test_a_removal_of_lines_that_is_put_back (test_a_mode_change_that_is_put_back is masked, ver-1) | covered | pass | 3 |
| A squash merge after the base moved | tests/test_openspec_review.py: test_a_squash_merge_after_the_base_moved | covered | pass | 3 |
| A merge commit after the base moved | tests/test_openspec_review.py: test_a_merge_commit_after_the_base_moved | covered | pass | 3 |
| A later commit on the default branch | tests/test_openspec_review.py: test_a_later_commit_on_the_default_branch | covered | pass | 3 |
| Code that changed after the review | tests/test_openspec_review.py: test_code_that_changed_after_the_review | covered | pass | 3 |
| An edit on the archive branch | tests/test_openspec_review.py: test_an_edit_on_the_archive_branch | covered | pass | 3 |
| A checkout older than the landing commit | tests/test_openspec_review.py: test_a_checkout_older_than_the_landing_commit | covered | pass | 3 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py`
- exit 0: `rg -q 'landing commit' plugins/sb-agent-skills/skills/openspec-review/SKILL.md`
- exit 0: `mise run check`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_squash_merge_with_the_same_content`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_spec_edit_that_is_not_committed_is_denied`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_head_not_a_commit_with_a_record`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_removed_file_stays_removed`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_removed_file_is_back`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_recorded_file_changed`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_task_marks_after_a_squash_merge`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_task_marks_only_on_a_branch`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_default_branch_merged`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_new_file_of_the_change`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_review_committed_after_round`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_change_file_after_merge`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_record_from_old_merge`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_record_with_no_patch_column`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_no_record_no_ancestor_and_no_commit`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_only_a_text_file_outside_the_change_gets_a_patch_hash`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_base_edit_above_the_change_keeps_the_patch_hash`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_diff_setting_does_not_change_the_patch_hash`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_base_edit_in_a_file_of_the_change`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_rebased_change_whose_reviewed_head_is_gone`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_new_edit_after_a_base_edit`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_edited_exempt_list_that_the_base_edits_too`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_removal_of_lines_that_is_put_back`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_squash_merge_after_the_base_moved`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_merge_commit_after_the_base_moved`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_later_commit_on_the_default_branch`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_code_that_changed_after_the_review`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_edit_on_the_archive_branch`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_checkout_older_than_the_landing_commit`

## Dropped

None.

## Lens notes

- verify: R-12 is gone: test_a_mode_change_that_is_put_back (tests/test_openspec_review.py:5399) now puts back only the mode (chmod 0o644) after a reviewed head that edits line 2 and sets 0o755, then takes in a main edit of line 9 and asserts a deny that names tool.txt. Without the put-back, the current patch (mode lines plus line 2) equals the recorded one and the gate allows, so the test fails. Without MODE_LINES in patch_id() (openspec_review_lib.py:896), both patches are line 2 alone and the gate allows, so the test fails. The base edit makes the content differ, so only the patch rule decides.
- verify: R-13 is gone: SKILL.md:385-388 now puts the consequence sentence directly after the patch sentence, and the sentence about openspec/review.json follows it as its own statement that the file compares by content only.
- verify: The retry names no requirements, so this envelope grades none and writes no matrix rows. All six tasks of apply.json are done, and the verification runs show 0 failures.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"`SKILL.md` of the skill says how the gate compares."] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  | severity? should-fix 0.77 | The What Changes item about SKILL.md has no requirement in the delta spec. Only task 3.1 carries it, with Covers: none, so no scenario states what the skill text must say about the patch comparison. |
| R-2 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A record with no patch hash"],"**WHEN** `## Reviewed files` holds no patch hash, and the base branch changed another line of a recorded file"] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | The new scenario of a record with no patch hash (invariant I2) has no planned test: task 2.1 names a base edit, a rebase, a new edit and a reverted edit, and no existing gate test edits the base in a recorded file. |
| R-3 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The merge records the patch of each reviewed file"],"A diff setting of the user or of the repository SHALL not change the hash."] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | D2 says its flags pin the diff, but they leave out the indent heuristic. git diff reads `diff.indentHeuristic` from the user or repository config, and that setting moves slider hunks and so changes which added lines are hashed. The requirement says no diff setting changes the hash. |
| R-4 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D2: the script pins the diff"],"The script runs `git diff` with `-U0`, `--no-renames`, `--no-ext-diff`, `--no-textconv`, `--no-color` and `--diff-algorithm=myers`"] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | ped-1: The pinned flags of D2 leave the indent heuristic to git config. A probe with diff.indentHeuristic=false turned the added lines "  a", "", "  b" of one diff into "  b", "  a", "", so the hash changes.; ped-2: D2 pins no path prefix, and the reused diff parser strips a leading b/ from the header path: a probe of changed_text() with diff.noprefix=true keyed the file b/x.txt as x.txt.; pfi-1: D2 states a second pinned `git diff` option list beside the one in changed_text(), shares none of it, and omits the `--literal-pathspecs` that the lib puts on each diff of a path list. |
| R-5 | 1 | 3 | should-fix | in-change | false-test | ["path","plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py",138] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | The hash must cover removed lines, the missing-newline line and mode lines, but changed_text() of Reuse keeps only the new side: a probe gave a deletion-only file a count of 0 and no text. No planned test uses a deletion-only or mode-only edit, so a hash of added lines passes the reverted-edit test. |
| R-6 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A diff setting of the user"],"**THEN** the merge records the same patch hash as with no setting"] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | Task 1.1 plans only tests for the patch column, which prove that a row holds a hash, not that a diff setting leaves the hash unchanged. |
| R-7 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A base edit in the same file"],"**THEN** the patch hash of the file is the same as before"] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | Task 1.1 names no test that compares the hash before and after the change takes in a base edit, so the independence of the hash from line numbers goes unproven. |
| R-8 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A binary file and a file of the change"],"**THEN** neither row holds a patch hash"] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | The rule that a binary file and a file under the change root get no patch hash has no planned test: task 1.1 only says to record a hash for each file outside the change root. |
| R-9 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: the change directory keeps the content rule"],"A plan record and `openspec_review_check.py` compare only these files, so they stay as they are."] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | A `patch` column changes the shared table writer, which the plan merge of the prerequisite change also calls with rows that have no patch. The design names neither that writer nor the second caller. |
| R-10 | 1 | 3 | suggestion | in-change |  | ["artifact",["specs/openspec-review/spec.md","Requirement: A patch keeps a file current after the change lands"],"The current commit adds no patch to the file against its merge base."] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | The after-landing rule never requires the current commit to descend from the landing commit. A checkout older than the landing commit adds no patch, so the rule accepts it although it lacks the change. |
| R-11 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D3: the record itself names the landing commit"],"The gate takes the newest of those commits whose `review.md` holds the line."] | resolved | resolved in round 3 from fixed 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | D3 confirms the landing commit by looking for a text line, while the gate already reads the head of a record with read_frontmatter(). Neither D3 nor Reuse names that reader. |
| R-12 | 3 | 4 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",5399] | resolved | resolved in round 4 from fixed 611155c53cc8b523b2f42ae05bbbc311a4f7e483 | 3 |  | severity? should-fix 0.73 | test_a_mode_change_that_is_put_back does not test a mode change that is put back. The put-back alone is allowed, as its own comment says. The deny comes from the later edit of line 2. Without the put-back step, the current patch (mode lines plus line 2) still differs from the recorded mode-only hash. Without mode lines in patch_id(), the record has no patch and the content rule denies. Either way the test passes. Task 2.1 asks for a test that puts back a mode change only and asserts a deny. |
| R-13 | 3 | 4 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/SKILL.md",387] | resolved | resolved in round 4 from fixed 611155c53cc8b523b2f42ae05bbbc311a4f7e483 | 3 |  |  | The new paragraph of SKILL.md puts the sentence about openspec/review.json between the patch sentence and its consequence. So "that file" now refers to openspec/review.json, and the text says that a base edit to other lines of review.json does not make the review stale. The scenario An exempt list that the base edits too says the gate denies. |

## Reviewed files

| path | content |
|---|---|
| openspec/changes/openspec-review-patch-identity/.openspec.yaml | b64cd968f1686a05dd38607d0807be153d8fc3c9 |
| openspec/changes/openspec-review-patch-identity/clarify.md | 05495194c9d78a5d0740ab03b7386c4246a431d3 |
| openspec/changes/openspec-review-patch-identity/design.md | f03aa9d34131ca1df3ee5a590676e5e06034f11e |
| openspec/changes/openspec-review-patch-identity/proposal.md | 01837f60b3521cbeb2ba50a79e06abb40d644014 |
| openspec/changes/openspec-review-patch-identity/specs/openspec-review/spec.md | b687055697134bf0741729434f932c0de3dcb7e7 |
| openspec/changes/openspec-review-patch-identity/tasks.md | sha256:b932fd48acd5dd74b8ea8f019c1dedcde8dcbcaf75d31daf0609f07f3e9e0e1a |
| openspec/review.json | absent |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md | 3a19377551dcb5350d5637e450c1c0d6e44fabf1 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 088f65d161d686b7f0181876f25c5b6a75529d5a |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | 72978d7ecd3077f6d7596a41d6c0119509217539 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 9b450d49de265f5d62cc4192781b7543af1c90ea |
| tests/test_openspec_review.py | cc39db5977cb1cf05677311047562e6f5f16731b |

## Plan review (2026-12-14)

Verdict approve at head 758d41d183176348fe38837910add89a1acc9d4d.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
