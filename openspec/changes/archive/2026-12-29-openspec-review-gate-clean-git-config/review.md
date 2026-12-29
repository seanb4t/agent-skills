---
verdict: approve
phase: implementation
reviewed_at: 2026-12-29T15:57:11+00:00
head: 85d71ff6e950f3bfe62408f93c67a24c8127f768
round: 3
next_id: 20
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
| 1 | implementation | pass | 55169f899fc54edafc024a6236f311ef04aca13e | 24ff46c8d421a63358b4883692acea12431a0086c83f5ae9df2208bdeb9f7c40 | a631191fb853 | changes-requested | 5 | 0 | 0 | 0 |  |
| 2 | implementation | pass | 1ab0a561ece70959d4b8556c60e3c915f9b6580e | 190f8ed571d27d52dd684ff612651c31b1a296565995bf3feae6548f41a4de53 | e2cbd2d8020b | changes-requested | 4 | 0 | 1 | 4 |  |
| 3 | implementation | retry | 85d71ff6e950f3bfe62408f93c67a24c8127f768 | 190f8ed571d27d52dd684ff612651c31b1a296565995bf3feae6548f41a4de53 | e2cbd2d8020b | approve | 0 | 0 | 0 | 5 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The archive gate runs no program that the repository configures | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:581 — "with isolated_git():"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:585 — "return f'the gate cannot read the repository of {root} safely: {error}.'"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1014 — "return ['git', *ISOLATED_OPTIONS, '-C', str(root), *args], isolated_env(root)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:993 — "if key in values and not pattern.fullmatch(values[key]):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1352 — "if overridden_merge_base(repo_root, rev, default_branch) not in (None, base):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:427 — "if links:"; tests/test_openspec_review_gate_git.py:95 — "self.assertFalse(self.marker.exists(), 'a program that the repository configures ran')"; tests/test_openspec_review_gate_git.py:608 — "self.assert_denied('hold a link or a special file', link)"; tests/test_openspec_review_gate_git.py:501 — "self.assert_denied('submodule', str(self.work / 'openspec'))"; tests/test_openspec_review_gate_git.py:511 — "self.assert_denied('nested repository', str(self.work / 'openspec/changes/alpha'))"; tests/test_openspec_review_gate_git.py:673 — "self.assertIn('openspec/changes/alpha/specs/cap/\\u00e9.md', reason)"; tests/test_openspec_review_gate_git.py:754 — "self.assert_denied('change the merge base')" |  | 3 |
| The gate finds the files of the change from the default branch | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1110 — "for ref in DEFAULT_BRANCHES:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1362 — "raise ValueError(f'there is no merge base with {default_branch} ({error}). {advice}') from None"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1365 — "change = diff_names(repo_root, base, rev)"; tests/test_openspec_review.py:7785 — "self.assertIsNone(self.decision('openspec archive alpha'))"; tests/test_openspec_review.py:6663 — "self.assertEqual(LIB.default_branch(self.repo), 'origin/main')"; tests/test_openspec_review_gate_git.py:622 — "self.assert_denied('merge base')" |  | 2 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| No default branch | tests/test_openspec_review.py: test_no_default_branch | covered | pass | 2 |
| The origin fallback | tests/test_openspec_review.py: DefaultBranchTests.test_origin_fallback | covered | pass | 2 |
| A shallow clone after a later commit | tests/test_openspec_review_gate_git.py: CutHistoryAndNames.test_shallow_entry_at_head | covered | pass | 2 |
| A setting names a program | tests/test_openspec_review_gate_git.py: PlantedPrograms (test_fsmonitor, test_clean_filter, test_include_path, test_config_worktree, test_index_hook, test_fsmonitor_of_a_nested_repository) | covered | pass | 3 |
| An ordinary repository | tests/test_openspec_review_gate_git.py: KeptDecisions.test_ordinary, test_linked_worktree, test_submodule_checkout, test_submodule_elsewhere, Reftable.test_decisions, Sha256.test_decisions | covered | pass | 3 |
| The gate cannot read the repository | tests/test_openspec_review_gate_git.py: KeptDecisions.test_unknown_extension_is_denied, test_value_that_the_gate_does_not_know_is_denied, test_core_worktree_elsewhere_is_denied, test_missing_objects_deny | covered | pass | 3 |
| An edit that git status does not show | tests/test_openspec_review_gate_git.py: EditsThatGitStatusMisses.test_assume_unchanged, test_skip_worktree_with_no_sparse_checkout, test_untracked_spec_that_gitignore_hides, test_edit_that_keeps_size_and_time | covered | pass | 3 |
| A replace ref or a graft that changes the merge base | tests/test_openspec_review_gate_git.py: JoinedHistory.test_graft, test_replace_ref, test_replace_ref_that_moves_the_merge_base_back | covered | pass | 3 |
| Git calls that take too long | tests/test_openspec_review_gate_git.py: TimeLimit.test_many_slow_git_calls, test_a_git_call_that_hangs_with_a_child | covered | pass | 3 |
| A shallow clone with no merge base | tests/test_openspec_review_gate_git.py: CutHistoryAndNames.test_depth_one_checkout_says_how_to_fix_it | covered | pass | 3 |
| Two names of one Unicode form | tests/test_openspec_review_gate_git.py: CutHistoryAndNames.test_two_files_on_disk_of_one_unicode_form, test_two_committed_names_of_one_unicode_form | covered | pass | 3 |
| A link in the delta specs | tests/test_openspec_review_gate_git.py: EditsThatGitStatusMisses.test_linked_directory_in_the_delta_specs | covered | pass | 3 |
| A submodule in the delta specs | tests/test_openspec_review_gate_git.py: PlantedPrograms.test_fsmonitor_of_a_nested_repository, KeptDecisions.test_openspec_as_a_submodule_is_denied, test_change_directory_as_a_submodule_is_denied, test_change_directory_as_an_untracked_repository_is_denied | covered | pass | 3 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review_gate_git.py` (round 3)
- exit 0: `mise run check` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::PlantedPrograms::test_fsmonitor` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::PlantedPrograms::test_include_path` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::PlantedPrograms::test_config_worktree` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::PlantedPrograms::test_index_hook` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::PlantedPrograms::test_fsmonitor_of_a_nested_repository` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_ordinary` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_linked_worktree` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_submodule_checkout` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_submodule_elsewhere` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::Reftable::test_decisions` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::Sha256::test_decisions` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_unknown_extension_is_denied` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_value_that_the_gate_does_not_know_is_denied` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_core_worktree_elsewhere_is_denied` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_missing_objects_deny` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::EditsThatGitStatusMisses::test_assume_unchanged` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::EditsThatGitStatusMisses::test_skip_worktree_with_no_sparse_checkout` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::EditsThatGitStatusMisses::test_untracked_spec_that_gitignore_hides` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::EditsThatGitStatusMisses::test_edit_that_keeps_size_and_time` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::JoinedHistory::test_graft` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::JoinedHistory::test_replace_ref` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::JoinedHistory::test_replace_ref_that_moves_the_merge_base_back` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::TimeLimit::test_many_slow_git_calls` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::TimeLimit::test_a_git_call_that_hangs_with_a_child` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::CutHistoryAndNames::test_depth_one_checkout_says_how_to_fix_it` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::CutHistoryAndNames::test_two_files_on_disk_of_one_unicode_form` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::CutHistoryAndNames::test_two_committed_names_of_one_unicode_form` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::EditsThatGitStatusMisses::test_link_in_the_delta_specs` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_openspec_as_a_submodule_is_denied` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_change_directory_as_an_untracked_repository_is_denied` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_no_default_branch` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::DefaultBranchTests::test_origin_fallback` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::CutHistoryAndNames::test_shallow_entry_at_head` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::EditsThatGitStatusMisses::test_linked_directory_in_the_delta_specs` (round 3)
- exit 0: `mise run test tests/test_openspec_review_gate_git.py::KeptDecisions::test_change_directory_as_a_submodule_is_denied` (round 3)

## Dropped

None.

## Lens notes

- verify: R-5: the scenarios of the merge base and of the shallow clone now ask for a recorded head that is not the current commit, so the early return of stale_reason() at line 369 agrees with them. Both Unicode tests now assert the path that the reason names.
- verify: R-6: test_linked_directory_in_the_delta_specs closes the gap. The committed link has no .md ending, so neither the content comparison nor git status sees it, and the gate would allow the archive with the link check removed.
- verify: test_link_in_the_delta_specs (tests/test_openspec_review_gate_git.py:597) is unchanged and still passes with the link check removed, because the content comparison denies the .md link and names linked.md. It is no longer the only test of the scenario. To assert 'hold a link or a special file' there would tie it to the link check too.
- verify: R-7, R-8 and R-9: the three tests now assert the absolute path of the submodule or repository, which only the list of names in the reason supplies.
- verify: On a file system that keeps both Unicode forms, test_two_files_on_disk_of_one_unicode_form also commits both names, so the check of the committed names gives the same reason there. On macOS the test reaches the check of the files on disk alone.
- verify: The scenario 'The gate cannot read the repository' is read as a committed file whose content the gate has to read. For other files the gate compares blob ids, so a missing blob of such a file does not deny.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 2 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py",369] | resolved | resolved in round 2 from fixed 1ab0a561ece70959d4b8556c60e3c915f9b6580e | 1 |  |  | When the record's head is the current commit, as after a review whose review.md is not committed yet, stale_reason() returns before covered_files(). The merge base is then never compared, so a replace ref or graft that changes it is allowed, and so is a shallow clone with no merge base. |
| R-2 | 1 | 2 | should-fix | in-change | false-test | ["path","tests/test_openspec_review_gate_git.py",661] | resolved | resolved in round 2 from fixed 1ab0a561ece70959d4b8556c60e3c915f9b6580e | 1 |  |  | The test of two files on disk of one Unicode form asserts only the word Unicode. The scenario says that the reason names the two names, and the test passes when the reason names none. |
| R-3 | 1 | 2 | should-fix | in-change | false-test | ["path","tests/test_openspec_review_gate_git.py",679] | resolved | resolved in round 2 from fixed 1ab0a561ece70959d4b8556c60e3c915f9b6580e | 1 |  |  | The test of two committed names of one Unicode form asserts only the word Unicode, so it passes when the reason does not name them. |
| R-4 | 1 | 2 | should-fix | in-change | false-test | ["path","tests/test_openspec_review_gate_git.py",360] | resolved | resolved in round 2 from fixed 1ab0a561ece70959d4b8556c60e3c915f9b6580e | 1 |  |  | The test of a committed file that git cannot read asserts only the words 'cannot read'. The scenario says that the reason says what it cannot read, and the test passes when the reason names no file. |
| R-5 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The archive gate runs no program that the repository configures"] | resolved | resolved in round 3 from fixed 85d71ff6e950f3bfe62408f93c67a24c8127f768 | 2 |  |  | the requirement 'The archive gate runs no program that the repository configures' is PARTIAL: The isolation itself holds: every git call of the gate goes through git_call() or config_values(), and the planted programs do not run. Two parts keep the grade down. (1) Code: 'WHEN the merge base with the default branch differs with the replace refs and grafts of the repository THEN the gate denies'. Input: such a replace ref, with a record whose head is the current commit and a review.md that is not committed. stale_reason() returns None at line 369 before the merge base is read, and the gate allows. The scenario of the shallow clone with no merge base fails on the same input. (2) Tests: both tests of 'Two names of one Unicode form' assert only the word Unicode, so no test fails when the reason does not name them. |
| R-6 | 2 | 3 | blocker | in-change | false-test | ["path","tests/test_openspec_review_gate_git.py",597] | resolved | resolved in round 3 from fixed 85d71ff6e950f3bfe62408f93c67a24c8127f768 | 2 |  | severity? should-fix 0.70 | The only test of a link in the delta specs passes with the link check removed. The committed link ends in .md, so the content comparison in spec_edit_reason() also denies it as not committed, and that reason names linked.md, which holds both asserted words. A linked directory, or a link with another ending, is denied by the link check alone, and no test covers one. |
| R-7 | 2 | 3 | should-fix | in-change | false-test | ["path","tests/test_openspec_review_gate_git.py",501] | resolved | resolved in round 3 from fixed 85d71ff6e950f3bfe62408f93c67a24c8127f768 | 2 |  |  | The test of openspec/ as a submodule asserts only the word submodule, which is fixed text of the message. The scenario says that the reason names the submodule, and the test passes when the reason names none. |
| R-8 | 2 | 3 | should-fix | in-change | false-test | ["path","tests/test_openspec_review_gate_git.py",506] | resolved | resolved in round 3 from fixed 85d71ff6e950f3bfe62408f93c67a24c8127f768 | 2 |  |  | The test of the change directory as a submodule asserts only the word submodule, which is fixed text of the message, so it passes when the reason does not name the submodule. |
| R-9 | 2 | 3 | should-fix | in-change | false-test | ["path","tests/test_openspec_review_gate_git.py",511] | resolved | resolved in round 3 from fixed 85d71ff6e950f3bfe62408f93c67a24c8127f768 | 2 |  |  | The test of the change directory as an untracked repository asserts only the words nested repository, which are fixed text of the message. It is the only test where repository_of() alone supplies the name, and it passes when the reason names none. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-gate-clean-git-config/.openspec.yaml | a5e0b03abce484fb9b1e3cac7b48e9aa91ce8116 |  |
| openspec/changes/openspec-review-gate-clean-git-config/design.md | d82a12a485fb49b7e96e477ef61cd409d89c83bb |  |
| openspec/changes/openspec-review-gate-clean-git-config/proposal.md | 7580b2f0889c065c461f8449a6225ed5d38b6e84 |  |
| openspec/changes/openspec-review-gate-clean-git-config/specs/openspec-review/spec.md | 16079982c2a92b479826ca08f587d5806dfcaf15 |  |
| openspec/changes/openspec-review-gate-clean-git-config/tasks.md | sha256:833287e4db66fc81cad91ecf7a34bda0a524da161f496b8f0732d1586009f968 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | 2060b7824c0f35e51cd192960f856f0d168cf8be | sha256:6200e342f123aaec3982a1f3b9e898909154f9489ec7ba499d53a531483e21d2 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | df0b1b2c14eb08a6d52db9162b2bd10e880aa8e6 | sha256:b0f9ccbc10abc1883a2d21f89035238b4d9c6586c2d8bfd59bc657258fd1d0d0 |
| tests/test_openspec_review_gate_git.py | 83bfd73a28c8031fbc0132117245acf23f84ac1f | sha256:4b540732cad66a70456d2e132c7b59a1316d51d3bea0b1638ef443f116423504 |
