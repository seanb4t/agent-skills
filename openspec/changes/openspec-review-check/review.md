---
verdict: approve
phase: implementation
plan: skipped
reviewed_at: 2026-12-14T12:57:44+00:00
head: 235ebd8b1923fc7d9a10cbe2990be771888a7951
round: 9
next_id: 8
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
| 1 | plan | check | 416f40fab33ec6d386722ce998210da76eb3a05c | 3ae30e893c8621f175646b7f5f73219c9193b55a48f3a1f5353861cc9b4e19c5 | 1c126113d45a | approve | 0 | 0 | 0 | 0 |  |
| 2 | plan | check | 0e9982489c0b6e0b78f924c50415ea31afb212c2 | 17dda46020436e0c1d58f0650f4f5f622d420f0cab269a92a5fac0794f3c4ce8 | 1c126113d45a | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | f338756f2844a0e5f45a4f2a2e8eb578c8519d29 | f3fab05f26cb124de352dd11e742f50e25dda72081f541c06687e9bc7d95ee0c | 1c126113d45a | changes-requested | 3 | 0 | 0 | 0 |  |
| 4 | implementation | retry | 9ffcb2f81529fe1b870018a57ceeb70f9d18e7b8 | ad85f0d4e91973e3c4d700727cd96c5d0503335d2a6b22681c0bcb92765248a1 | 1c126113d45a | approve | 0 | 0 | 0 | 3 |  |
| 5 | implementation | pass | de8302243ff31345299fefaba8dd794bba11e1a7 | ad85f0d4e91973e3c4d700727cd96c5d0503335d2a6b22681c0bcb92765248a1 | 1c126113d45a | changes-requested | 2 | 0 | 0 | 0 | the fix of a review item changed the message of the record command |
| 6 | implementation | retry | deecbf40a5a4aae48cbba66cb5fd758b6bed65fc | ad85f0d4e91973e3c4d700727cd96c5d0503335d2a6b22681c0bcb92765248a1 | 1c126113d45a | changes-requested | 1 | 0 | 1 | 1 |  |
| 7 | implementation | retry | 10878a84ef3ead3835928daa0f432c5758b1b80e | ad85f0d4e91973e3c4d700727cd96c5d0503335d2a6b22681c0bcb92765248a1 | 1c126113d45a | approve | 0 | 0 | 0 | 2 |  |
| 8 | implementation | pass | 61c8c6c9cf673020b996b6eb79d589c7d82595bd | ad85f0d4e91973e3c4d700727cd96c5d0503335d2a6b22681c0bcb92765248a1 | 1c126113d45a | changes-requested | 1 | 1 | 0 | 0 | the merge of main changed three reviewed files |
| 9 | implementation | retry | 235ebd8b1923fc7d9a10cbe2990be771888a7951 | ad85f0d4e91973e3c4d700727cd96c5d0503335d2a6b22681c0bcb92765248a1 | 1c126113d45a | approve | 0 | 0 | 0 | 1 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A command reports whether a review record is current | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:442 — "if status is None and (lens not in required or (old_record and phase == 'implementation')):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:426 — "if check and (not isinstance(phase, str) or phase not in spec['phases']):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py:45 — "if change not in active_changes(root):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py:48 — "if schema != SCHEMA_NAME:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py:66 — "except Exception as error:  # fail closed: an error inside the decision is a failure"; tests/test_openspec_review.py:5781 — "def test_a_plan_record_of_the_retired_lenses_fails(self):"; tests/test_openspec_review.py:5779 — "self.fails('lists lens plan-edges as None')"; tests/test_openspec_review.py:5768 — "self.fails("says verdict 'approve'", "computes 'changes-requested'")"; tests/test_openspec_review.py:5810 — "self.fails('is no change under openspec/changes/', change=name)"; tests/test_openspec_review.py:5833 — "self.fails('failed closed: ValueError')" |  | 9 |
| The command covers each file of the change directory | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:393 — "paths = change_dir_files(root, review.parent, (current_sha, *roots), also=recorded)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:922 — "return sorted({*under, *(path for path in also if path.startswith(f'{folder}/'))} - {review})"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:401 — "before = recorded.get(path) or (content_id(root, reviewed_sha, path, marks=marks) if reviewed_sha else 'none')"; tests/test_openspec_review.py:5872 — "def test_an_exempt_path_does_not_hide_a_plan_file(self):"; tests/test_openspec_review.py:5882 — "def test_a_code_edit_after_an_implementation_review_passes(self):"; tests/test_openspec_review.py:5845 — "def test_task_marks_keep_the_record_current(self):" |  | 8 |
| The plan merge records the files of the change | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1420 — "pending = uncommitted(repo_root, change_root)"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1423 — "reviewed = change_dir_rows(repo_root, change_root, args.head)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:929 — "return [{'path': path, 'content': content_id(repo_root, head, path, marks=path == tasks)}"; tests/test_openspec_review.py:5942 — "self.assertNotIn(f'{self.FOLDER}/review.md', later)"; tests/test_openspec_review.py:5963 — "self.assertEqual(self.check()[0], 0, self.check()[1])" |  | 8 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A current plan record | tests/test_openspec_review.py: CheckTests.test_a_current_plan_record_passes | covered | pass | 9 |
| A current implementation record | tests/test_openspec_review.py: CheckTests.test_a_current_implementation_record_passes | covered | pass | 9 |
| A change with no record | tests/test_openspec_review.py: CheckTests.test_a_missing_record_names_the_change_and_the_plan_review | covered | pass | 9 |
| A record that asks for changes | tests/test_openspec_review.py: CheckTests.test_a_record_that_asks_for_changes_fails | covered | pass | 9 |
| An approval over an open blocker row | tests/test_openspec_review.py: CheckTests.test_an_approval_over_an_open_blocker_fails | covered | pass | 9 |
| A record of a skipped plan pass | tests/test_openspec_review.py: CheckTests.test_a_skipped_plan_pass_passes | covered | pass | 9 |
| A plan record that lacks a plan lens | tests/test_openspec_review.py: CheckTests.test_a_plan_record_without_a_plan_lens_fails, CheckTests.test_a_plan_record_of_the_retired_lenses_fails | covered | pass | 9 |
| A change of another schema | tests/test_openspec_review.py: CheckTests.test_a_change_of_another_schema_needs_no_record | covered | pass | 9 |
| A change that names no schema | tests/test_openspec_review.py: CheckTests.test_the_schema_falls_back_to_the_project_configuration | covered | pass | 9 |
| A change with no metadata file | tests/test_openspec_review.py: CheckTests.test_the_schema_falls_back_to_the_project_configuration | covered | pass | 9 |
| A name that is no change | tests/test_openspec_review.py: CheckTests.test_a_name_that_is_no_change_fails | covered | pass | 9 |
| A record that does not parse | tests/test_openspec_review.py: CheckTests.test_a_record_that_does_not_parse_fails | covered | pass | 9 |
| A design edit after a plan review | tests/test_openspec_review.py: CheckTests.test_a_design_edit_after_a_plan_review_fails | covered | pass | 8 |
| A design edit after an implementation review | tests/test_openspec_review.py: CheckTests.test_a_design_edit_after_an_implementation_review_fails | covered | pass | 8 |
| Task marks after the review | tests/test_openspec_review.py: CheckTests.test_task_marks_keep_the_record_current | covered | pass | 8 |
| A new task line after the review | tests/test_openspec_review.py: CheckTests.test_a_new_task_line_fails | covered | pass | 8 |
| A new file in the change directory | tests/test_openspec_review.py: CheckTests.test_a_new_file_in_the_change_directory_fails | covered | pass | 8 |
| A file that leaves the change directory | tests/test_openspec_review.py: CheckTests.test_a_file_that_leaves_the_change_directory_fails | covered | pass | 8 |
| An exempt path that holds the change | tests/test_openspec_review.py: CheckTests.test_an_exempt_path_does_not_hide_a_plan_file | covered | pass | 8 |
| A code edit after an implementation review | tests/test_openspec_review.py: CheckTests.test_a_code_edit_after_an_implementation_review_passes | covered | pass | 8 |
| A record with no table and a head that is gone | tests/test_openspec_review.py: CheckTests.test_a_record_with_no_table_and_a_lost_head_fails | covered | pass | 8 |
| The record of a plan merge | tests/test_openspec_review.py: PlanRecordTests.test_the_plan_merge_records_the_files_of_the_change | covered | pass | 8 |
| A plan merge over a file that is not committed | tests/test_openspec_review.py: PlanRecordTests.test_a_file_that_is_not_committed_gives_no_record | covered | pass | 8 |
| A plan merge at a head that is no commit | tests/test_openspec_review.py: PlanRecordTests.test_a_head_that_is_no_commit_gives_no_record | covered | pass | 8 |
| A rebase with no edit | tests/test_openspec_review.py: PlanRecordTests.test_a_rebase_with_no_edit_keeps_the_record_current | covered | pass | 8 |
| A rebase that edits the proposal | tests/test_openspec_review.py: PlanRecordTests.test_a_rebase_that_edits_the_proposal_fails | covered | pass | 8 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::GateTests`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests`
- exit 0: `mise run test tests/test_openspec_review.py::PlanRecordTests`
- exit 0: `mise run lint`
- exit 0: `mise run check`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_plan_record_of_the_retired_lenses_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_change_of_another_schema_needs_no_record`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_code_edit_after_an_implementation_review_passes`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_current_implementation_record_passes`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_current_plan_record_passes`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_design_edit_after_a_plan_review_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_design_edit_after_an_implementation_review_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_file_that_leaves_the_change_directory_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_missing_record_names_the_change_and_the_plan_review`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_name_that_is_no_change_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_new_file_in_the_change_directory_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_new_task_line_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_plan_record_without_a_plan_lens_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_record_that_asks_for_changes_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_record_that_does_not_parse_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_record_with_no_table_and_a_lost_head_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_a_skipped_plan_pass_passes`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_an_approval_over_an_open_blocker_fails`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_an_exempt_path_does_not_hide_a_plan_file`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_task_marks_keep_the_record_current`
- exit 0: `mise run test tests/test_openspec_review.py::CheckTests::test_the_schema_falls_back_to_the_project_configuration`
- exit 0: `mise run test tests/test_openspec_review.py::PlanRecordTests::test_a_file_that_is_not_committed_gives_no_record`
- exit 0: `mise run test tests/test_openspec_review.py::PlanRecordTests::test_a_head_that_is_no_commit_gives_no_record`
- exit 0: `mise run test tests/test_openspec_review.py::PlanRecordTests::test_a_rebase_that_edits_the_proposal_fails`
- exit 0: `mise run test tests/test_openspec_review.py::PlanRecordTests::test_a_rebase_with_no_edit_keeps_the_record_current`
- exit 0: `mise run test tests/test_openspec_review.py::PlanRecordTests::test_the_plan_merge_records_the_files_of_the_change`

## Dropped

None.

## Lens notes

- verify: R-7 is fixed: openspec_review_gate.py:442 now skips a missing required lens for an old record only when the phase is implementation, so a plan record of the retired lenses fails on plan-approach. test_a_plan_record_of_the_retired_lenses_fails (line 5781) records OLD_PLAN_REVIEW and asserts the reason; with the old condition every plan lens is skipped and the command exits 0, so the test fails without the fix.
- verify: The default path of the gate keeps its decision: with check=False the phase is always implementation at line 442, so the added phase test is always true there. The GateTests run passed.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["tasks.md","3. Integration"],"- [ ] 3.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none"] | resolved | resolved in round 4 from fixed 9ffcb2f81529fe1b870018a57ceeb70f9d18e7b8 | 3 |  |  | Task 3.1 is not done: "- [ ] 3.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none". Its only step is `mise run check`, not this review or the archive. |
| R-2 | 3 | 4 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",5858] | resolved | resolved in round 4 from fixed eccc1be2e7f37a3eb5110e26428fe62961176b8e | 3 |  |  | The assertion that the plan table holds no row for review.md cannot fail. The test merges at a head committed before any review.md exists (the honest-change fixture has none), so ls-tree never lists review.md. The `- {review}` of change_dir_files can be removed and this test still passes. |
| R-3 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The plan merge records the files of the change"] | resolved | resolved in round 4 from fixed eccc1be2e7f37a3eb5110e26428fe62961176b8e | 3 |  |  | the requirement 'The plan merge records the files of the change' is PARTIAL: The code meets the sentence. The scenario 'The record of a plan merge' states 'the table holds no row for review.md', and its only test asserts that at a head that holds no review.md, so the assertion cannot fail when the exclusion is removed (ver-2). |
| R-4 | 5 | 6 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py",44] | resolved | resolved in round 6 from fixed deecbf40a5a4aae48cbba66cb5fd758b6bed65fc | 5 |  | severity? should-fix 0.77 | An empty change name passes the name guard: Path joins '' to openspec/changes/ itself, which is a directory. When openspec/config.yaml names a schema other than spec-driven-reviewed (or none), change_schema(root, '') reads the config and the command exits 0 with 'needs no review record'. The scenario 'A name that is no change' says the command exits 1. A CI job that passes an unset $CHANGE then passes silently. |
| R-5 | 5 | 8 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A command reports whether a review record is current"] | resolved | resolved in round 7 from fixed 10878a84ef3ead3835928daa0f432c5758b1b80e | 6 |  |  | the requirement 'A command reports whether a review record is current' is PARTIAL: The sentence says 'In every other case it SHALL exit 1'. With openspec/config.yaml at `schema: spec-driven`, the empty name '' passes the guard of openspec_review_check.py:44, because openspec/changes/'' is the changes directory, and the command exits 0 (ver-1). Each other scenario holds in the code and has a test that fails without it. |
| R-6 | 6 | 7 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py",62] | resolved | resolved in round 7 from fixed 10878a84ef3ead3835928daa0f432c5758b1b80e | 6 |  |  | The command prints the change name raw. main() folds the whitespace of the text but not of args.change, so a name that holds a newline (for example 'a\\nb') prints two lines. The requirement says the command SHALL print one reason line in every case other than a current record. |
| R-7 | 8 | 9 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py",439] | resolved | resolved in round 9 from fixed 235ebd8b1923fc7d9a10cbe2990be771888a7951 | 8 |  |  | With check, a plan record whose lens map lists every retired lens (approach, fit, test-coverage, test-honesty, invariants) skips each missing plan lens, because old_record applies in the plan phase too. A plan record shaped like OLD_PLAN_REVIEW, with no plan-edges, passes the lens rule and the command exits 0. The scenario 'A plan record that lacks a plan lens' says it exits 1, and D2 says the map must hold each lens of the phase that the record names. |

## Reviewed files

| path | content |
|---|---|
| openspec/changes/openspec-review-check/.openspec.yaml | 376d6a1f7c47e91cc6bb1387dd500a08edad9d31 |
| openspec/changes/openspec-review-check/clarify.md | 1225c1c327e688c252425fecd4b093a0bc75e4e4 |
| openspec/changes/openspec-review-check/design.md | aabdfa52dd7fd118894a9052e45c77b2b6188334 |
| openspec/changes/openspec-review-check/proposal.md | 90af7d8b6309658df9065b016d8baf77a5f27ff3 |
| openspec/changes/openspec-review-check/specs/openspec-review/spec.md | b62578765532b83679b4a577567cce2447b6f03c |
| openspec/changes/openspec-review-check/tasks.md | sha256:402750a3d36214a93f8a105b0f1398c8353af4bdb9323a9e27ef1487c980a6b1 |
| openspec/review.json | absent |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | 0f989ab0055f57e9680d17345de4cb9b32c3f71e |
| tests/test_openspec_review.py | 1b6157cbcda55743a990bf97fcc6be1fc11bdb33 |

## Plan review (2026-12-14)

Verdict approve at head 0e9982489c0b6e0b78f924c50415ea31afb212c2.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
