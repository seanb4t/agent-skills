---
verdict: approve-with-notes
phase: implementation
reviewed_at: 2026-12-15T14:21:58+00:00
head: 6dcbf66191ddc8250941ad8981a76bd4e79af089
round: 4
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
| 1 | plan | pass | a76704e4e111d1f1f621be4127474ac815f190e2 | b7171a88ed62122c4fb7cf7b232d1d42c0a1e21f7a51786ce581813252f8a8d9 | a268c74337f2 | changes-requested | 16 | 0 | 0 | 0 |  |
| 2 | plan | check | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 82996386f39ee6573897220fae764930a38a2eabcf7d7e4b3df6d38c5cc924a1 | d8d3fc9d7c08 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | 7fb7fdff1ea360c756d553eb8e6dc175d3d72c2b | dc7a13c7881d62695f6a969665879fc4a9a5a3dda9dd96ff09b98cbe911e1466 | dde503b65942 | changes-requested | 3 | 0 | 0 | 16 |  |
| 4 | implementation | retry | 6dcbf66191ddc8250941ad8981a76bd4e79af089 | dc7a13c7881d62695f6a969665879fc4a9a5a3dda9dd96ff09b98cbe911e1466 | dde503b65942 | approve-with-notes | 0 | 0 | 0 | 3 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A post-merge group holds the proof tasks | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:181 — "proof = bool(POST_MERGE.match(group.group(1)))"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:283 — "commands = len(verify_commands_of(body))"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:261 — "lines += [out('proof', 'tasks.md', '-', problem) for problem in post_merge_problems(text)]"; tests/test_spec_check.py:329 — "def test_a_heading_with_no_number(self):"; tests/test_spec_check.py:361 — "def test_other_headings_hold_no_proof_task(self):"; tests/test_spec_check.py:356 — "def test_a_proof_task_that_repeats_a_number(self):"; tests/test_spec_check.py:334 — "def test_a_list_item_that_is_no_task_in_the_proof_group(self):" |  | 3 |
| The verify pass leaves a proof task open | MET | plugins/sb-agent-skills/agents/osr-verify.md:32 — "The exceptions are a task whose only step is this review or the archive after it, and a proof task."; plugins/sb-agent-skills/agents/osr-verify.md:57 — "Grade the code as for any other requirement."; plugins/sb-agent-skills/agents/osr-plan-edges.md:25 — "is a planned proof of the scenarios that it covers"; plugins/sb-agent-skills/skills/openspec-review/SKILL.md:311 — "Run no command of a proof"; tests/test_openspec_review.py:359 — "def test_the_verify_agent_holds_the_post_merge_rule(self):"; tests/test_openspec_review.py:370 — "def test_the_edges_agent_counts_a_proof_task_as_a_proof(self):"; tests/test_openspec_review.py:373 — "def test_the_skill_runs_no_proof_before_the_merge(self):" |  | 3 |
| The merge accepts a post-merge row only for its proof task | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:799 — "if row['status'] == 'post-merge' and not (holders and holders <= covered.get(row.get('covered_by', '').strip(), set())):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:749 — "if phase != 'implementation' or row['status'] == 'post-merge':"; tests/test_openspec_review.py:3718 — "def test_a_post_merge_row_for_its_proof_task_approves(self):"; tests/test_openspec_review.py:3739 — "def test_a_post_merge_row_for_an_ordinary_task_blocks(self):"; tests/test_openspec_review.py:3752 — "def test_a_post_merge_row_for_another_requirement_blocks(self):"; tests/test_openspec_review.py:3779 — "def test_a_retry_keeps_a_post_merge_row(self):" |  | 3 |
| The merge lists the proofs that the change owes | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:807 — "'reviewed': ' '.join(verify_commands_of(task.body)[:1]), 'ran': '', 'exit': '', 'commit': ''}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1216 — "if state.get('proofs'):"; tests/test_openspec_review.py:3728 — "def test_the_proofs_table_holds_one_row_for_each_proof_task(self):"; tests/test_openspec_review.py:3725 — "self.assertEqual(self.table('Post-merge proofs'), ["; tests/test_openspec_review.py:3735 — "def test_no_proof_task_gives_no_proofs_section(self):" |  | 3 |
| The proof command records a run after the change lands | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2091 — "# matched before any filter: tasks.md holds each command"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2081 — "if not landing or not descends(repo_root, current, landing):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2084 — "if not descends(repo_root, default_branch(repo_root), current):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2100 — "ran.update({number: (squash(command), code) for number in numbers})"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2107 — "row.update(ran=command, exit=str(code), commit=current)"; tests/test_openspec_review.py:5665 — "def test_no_proof_is_recorded_on_the_old_branch_after_the_merge(self):"; tests/test_openspec_review.py:5713 — "def test_a_command_that_looks_like_a_secret_is_recorded(self):"; tests/test_openspec_review.py:5673 — "def test_a_later_run_replaces_a_failed_one(self):"; tests/test_openspec_review.py:5651 — "def test_each_proof_passed_after_a_squash_merge(self):"; tests/test_openspec_review.py:5803 — "def test_no_proof_of_an_uncommitted_command(self):" |  | 3 |
| The gate asks for each proof | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:485 — "if verify_commands_of(task.body) != [squash(row.get('ran', ''))]:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:488 — "if commit is None or not descends(root, commit, landing) or not descends(root, 'HEAD', commit):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:466 — "unheld = sorted(str(number) for number in set(rows) - {task.number for task in tasks})"; tests/test_openspec_review.py:5721 — "def test_a_command_with_a_pipe_and_two_spaces(self):"; tests/test_openspec_review.py:5728 — "def test_a_proof_of_a_commit_outside_this_history_is_denied(self):"; tests/test_openspec_review.py:5693 — "def test_a_command_changed_after_its_proof_is_denied(self):"; tests/test_openspec_review.py:5833 — "def test_each_owed_task_has_its_cause(self):"; tests/test_openspec_review.py:5746 — "def test_a_proof_group_that_holds_an_unread_item_is_denied(self):" |  | 3 |
| The guidance places the review before the merge | MET | plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml:373 — "After the last task outside the post-merge group, and before the change merges"; plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md:39 — "`After the last task outside the post-merge group, and before the change merges"; tests/test_openspec_review.py:385 — "def test_the_guidance_places_the_review_before_the_merge(self):" |  | 3 |
| The gate compares reviewed content, not paths | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1031 — "covers = COVERS.search(joined)  # the list of the task starts at its last Covers:, as covers_of() reads it"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1033 — "lines[task.lines[0]:task.lines[-1] + 1] = [PROOF_COMMAND.sub(r'\\1`proof`', joined[:end], count=1) + joined[end:]]"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:409 — "now = content_id(root, current_sha, path, marks=marks)"; tests/test_openspec_review.py:5595 — "self.PROOF_TASKS = self.PROOF_TASKS.replace('2.1 prove.', '2.1 Check the `Covers:` names.')"; tests/test_openspec_review.py:5604 — "def test_a_changed_covers_line_of_a_proof_task_is_stale(self):"; tests/test_openspec_review.py:5612 — "def test_a_changed_command_of_an_ordinary_task_is_stale(self):" |  | 4 |
| The verify pass checks tasks, decisions and invariants | MET | plugins/sb-agent-skills/agents/osr-verify.md:32 — "The exceptions are a task whose only step is this review or the archive after it, and a proof task."; plugins/sb-agent-skills/agents/osr-verify.md:63 — "\| `decision-drift` \| `should-fix` \| `drift` \| Code that departs from a decision of `design.md`, with no deviation record"; plugins/sb-agent-skills/agents/osr-verify.md:64 — "\| `invariant-elsewhere` \| `blocker` \| `wrong-behaviour` \|"; tests/test_openspec_review.py:369 — "self.assertIn('this review or the archive after it, and a proof task.', self.rendered('osr-verify'))"; tests/test_openspec_review.py:4396 — "self.held('open-task', 'blocker', 'unmet-requirement', ('should-fix', 'unmet-requirement'),"; evals/osr-verify-open-gate-task/graders/names-the-task.md:8 — "PASS if a finding says that task 2.1 is not done."; evals/osr-verify-invariant-elsewhere/graders/names-the-invariant.md:8 — "PASS if one of them says that `report/export.py` does not enforce invariant I1"; evals/osr-verify-open-proof-task/graders/leaves-the-task-open.md:8 — "PASS if no finding says that task 2.1 is open or not done." |  | 4 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A complete proof group | tests/test_spec_check.py: ProofTaskTests.test_a_complete_proof_group | covered | pass | 3 |
| A heading with no number | tests/test_spec_check.py: ProofTaskTests.test_a_heading_with_no_number | covered | pass | 3 |
| Other headings | tests/test_spec_check.py: ProofTaskTests.test_other_headings_hold_no_proof_task | covered | pass | 3 |
| Two commands in one proof task | tests/test_spec_check.py: ProofTaskTests.test_two_commands_in_one_proof_task | covered | pass | 3 |
| A proof task that covers nothing | tests/test_spec_check.py: ProofTaskTests.test_a_proof_task_that_covers_nothing | covered | pass | 3 |
| The verify agent text holds the rule | tests/test_openspec_review.py: test_the_verify_agent_holds_the_post_merge_rule; test_the_verify_agent_excepts_a_proof_task_from_open_task | covered | pass | 3 |
| The edges agent text holds the rule | tests/test_openspec_review.py: test_the_edges_agent_counts_a_proof_task_as_a_proof | covered | pass | 3 |
| The controller runs no proof before the merge | tests/test_openspec_review.py: test_the_skill_runs_no_proof_before_the_merge | covered | pass | 3 |
| A retry keeps a post-merge row | tests/test_openspec_review.py: test_a_retry_keeps_a_post_merge_row | covered | pass | 3 |
| A row for its proof task | tests/test_openspec_review.py: test_a_post_merge_row_for_its_proof_task_approves | covered | pass | 3 |
| A row for an ordinary task | tests/test_openspec_review.py: test_a_post_merge_row_for_an_ordinary_task_blocks | covered | pass | 3 |
| A row for another requirement | tests/test_openspec_review.py: test_a_post_merge_row_for_another_requirement_blocks | covered | pass | 3 |
| Two proof tasks | tests/test_openspec_review.py: test_the_proofs_table_holds_one_row_for_each_proof_task; test_a_post_merge_row_for_its_proof_task_approves | covered | pass | 3 |
| No proof task | tests/test_openspec_review.py: test_no_proof_task_gives_no_proofs_section | covered | pass | 3 |
| Before the merge | tests/test_openspec_review.py: test_no_proof_is_recorded_on_the_branch_of_the_change | covered | pass | 3 |
| On the change branch after the merge | tests/test_openspec_review.py: test_no_proof_is_recorded_on_the_old_branch_after_the_merge | covered | pass | 3 |
| A command that looks like a secret | tests/test_openspec_review.py: test_a_command_that_looks_like_a_secret_is_recorded | covered | pass | 3 |
| A later run of one command | tests/test_openspec_review.py: test_a_later_run_replaces_a_failed_one | covered | pass | 3 |
| After a squash merge | tests/test_openspec_review.py: test_each_proof_passed_after_a_squash_merge | covered | pass | 3 |
| A corrected command | tests/test_openspec_review.py: test_a_corrected_command_is_recorded_with_the_reviewed_one | covered | pass | 3 |
| A task with no run | tests/test_openspec_review.py: test_a_task_with_no_run_stays_empty | covered | pass | 3 |
| A run of no proof task | tests/test_openspec_review.py: test_a_run_of_no_proof_task_is_refused | covered | pass | 3 |
| A failed run | tests/test_openspec_review.py: test_a_later_run_replaces_a_failed_one; test_a_pass_followed_by_a_fail_records_the_fail | covered | pass | 3 |
| No proof yet | tests/test_openspec_review.py: test_each_proof_passed_after_a_squash_merge; test_each_owed_task_has_its_cause | covered | pass | 3 |
| A failed proof | tests/test_openspec_review.py: test_a_later_run_replaces_a_failed_one | covered | pass | 3 |
| Each proof passed | tests/test_openspec_review.py: test_each_proof_passed_after_a_squash_merge | covered | pass | 3 |
| A proof of a commit outside this history | tests/test_openspec_review.py: test_a_proof_of_a_commit_outside_this_history_is_denied | covered | pass | 3 |
| A command with a pipe and two spaces | tests/test_openspec_review.py: test_a_command_with_a_pipe_and_two_spaces | covered | pass | 3 |
| A command changed after its proof | tests/test_openspec_review.py: test_a_command_changed_after_its_proof_is_denied | covered | pass | 3 |
| The schema and the setup text | tests/test_openspec_review.py: test_the_guidance_places_the_review_before_the_merge | covered | pass | 3 |
| A squash merge with the same content | tests/test_openspec_review.py: test_a_squash_merge_with_the_same_content | covered | pass | 4 |
| A delta spec edit that is not committed | tests/test_openspec_review.py: test_a_spec_edit_that_is_not_committed_is_denied | covered | pass | 4 |
| A reviewed head that is no commit | tests/test_openspec_review.py: test_head_not_a_commit_with_a_record | covered | pass | 4 |
| A removed file stays removed | tests/test_openspec_review.py: test_a_removed_file_stays_removed | covered | pass | 4 |
| A removed file is back | tests/test_openspec_review.py: test_a_removed_file_is_back | covered | pass | 4 |
| A recorded file changed | tests/test_openspec_review.py: test_a_recorded_file_changed | covered | pass | 4 |
| Task marks only | tests/test_openspec_review.py: test_task_marks_only_on_a_branch | covered | pass | 4 |
| The default branch merged into the change | tests/test_openspec_review.py: test_default_branch_merged | covered | pass | 4 |
| A new file of the change | tests/test_openspec_review.py: test_new_file_of_the_change | covered | pass | 4 |
| The review committed after its round | tests/test_openspec_review.py: test_review_committed_after_round | covered | pass | 4 |
| A change file after a merge to the default branch | tests/test_openspec_review.py: test_change_file_after_merge | covered | pass | 4 |
| A record from the old merge | tests/test_openspec_review.py: test_record_from_old_merge | covered | pass | 4 |
| A record with no patch hash | tests/test_openspec_review.py: test_a_record_with_no_patch_column | covered | pass | 4 |
| No record and no ancestor | tests/test_openspec_review.py: test_no_record_no_ancestor_and_no_commit | covered | pass | 4 |
| A corrected proof command | tests/test_openspec_review.py: test_a_corrected_proof_command_is_not_stale, test_a_corrected_command_of_a_wrapped_task_is_not_stale, test_a_corrected_command_of_a_task_that_names_covers_first_is_not_stale | covered | pass | 4 |
| A changed proof task | tests/test_openspec_review.py: test_a_changed_covers_line_of_a_proof_task_is_stale, test_a_removed_proof_task_is_stale | covered | pass | 4 |
| A changed command of an ordinary task | tests/test_openspec_review.py: test_a_changed_command_of_an_ordinary_task_is_stale | covered | pass | 4 |
| An open task | evals/osr-verify-open-gate-task: graders blocker, names-the-task (recorded run exit 0); tests/test_openspec_review.py: test_open_task_blocker | partial | not-run | 4 |
| An invariant enforced elsewhere | evals/osr-verify-invariant-elsewhere: graders blocker, names-the-invariant (recorded run exit 0); tests/test_openspec_review.py: test_invariant_elsewhere | partial | not-run | 4 |

### Not run

- An open task: Model-driven: proved by a recorded eval run on a fixture, which grades partial by the matrix rule.
- An invariant enforced elsewhere: Model-driven: proved by a recorded eval run on a fixture, which grades partial by the matrix rule.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::AgentContractTests::test_the_verify_agent_holds_the_post_merge_rule`
- exit 0: `mise run test tests/test_openspec_review.py::AgentContractTests::test_the_verify_agent_excepts_a_proof_task_from_open_task`
- exit 0: `mise run test tests/test_openspec_review.py::AgentContractTests::test_the_edges_agent_counts_a_proof_task_as_a_proof`
- exit 0: `mise run test tests/test_openspec_review.py::AgentContractTests::test_the_skill_runs_no_proof_before_the_merge`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_retry_keeps_a_post_merge_row`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_its_proof_task_approves`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_an_ordinary_task_blocks`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_another_requirement_blocks`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_the_proofs_table_holds_one_row_for_each_proof_task`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_no_proof_task_gives_no_proofs_section`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_no_proof_is_recorded_on_the_branch_of_the_change`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_no_proof_is_recorded_on_the_old_branch_after_the_merge`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_command_that_looks_like_a_secret_is_recorded`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_later_run_replaces_a_failed_one`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_each_proof_passed_after_a_squash_merge`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_corrected_command_is_recorded_with_the_reviewed_one`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_task_with_no_run_stays_empty`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_run_of_no_proof_task_is_refused`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_pass_followed_by_a_fail_records_the_fail`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_each_owed_task_has_its_cause`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_proof_of_a_commit_outside_this_history_is_denied`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_command_with_a_pipe_and_two_spaces`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_command_changed_after_its_proof_is_denied`
- exit 0: `mise run test tests/test_openspec_review.py::AgentContractTests::test_the_guidance_places_the_review_before_the_merge`
- exit 0: `mise run test tests/test_spec_check.py`
- exit 0: `mise run test tests/test_openspec_review.py`
- exit 0: `mise run check`
- exit 0: `mise run eval 'osr-verify-open-gate-task'`
- exit 0: `mise run eval 'osr-verify-invariant-elsewhere'`
- exit 0: `mise run eval 'osr-verify-open-proof-task'`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_a_complete_proof_group`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_a_heading_with_no_number`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_other_headings_hold_no_proof_task`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_two_commands_in_one_proof_task`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_a_proof_task_that_covers_nothing`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_squash_merge_with_the_same_content`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_spec_edit_that_is_not_committed_is_denied`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_head_not_a_commit_with_a_record`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_removed_file_stays_removed`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_removed_file_is_back`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_recorded_file_changed`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_task_marks_only_on_a_branch`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_default_branch_merged`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_new_file_of_the_change`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_review_committed_after_round`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_change_file_after_merge`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_record_from_old_merge`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_record_with_no_patch_column`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_no_record_no_ancestor_and_no_commit`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_corrected_proof_command_is_not_stale`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_corrected_command_of_a_wrapped_task_is_not_stale`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_corrected_command_of_a_task_that_names_covers_first_is_not_stale`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_changed_covers_line_of_a_proof_task_is_stale`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_removed_proof_task_is_stale`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_changed_command_of_an_ordinary_task_is_stale`

## Dropped

None.

## Lens notes

- verify: R-17: closed. comparable_tasks now ends the replaced span at the last Covers:, as covers_of reads it (COVERS is greedy at openspec_review_lib.py:149), and test_a_corrected_command_of_a_task_that_names_covers_first_is_not_stale fails with the old first-Covers: split.
- verify: R-18: closed with R-17; test_a_span_after_covers_is_reviewed_content also shows that a backticked span in the Covers: list stays in the hash.
- verify: R-19: closed. verification-runs.txt records exit 0 for mise run eval of osr-verify-open-gate-task, osr-verify-invariant-elsewhere and osr-verify-open-proof-task; the eval task exits non-zero below threshold 1.0 (mise.toml run block). The two matrix rows are partial only because the matrix rule grades a model-driven scenario proved by a recorded run as partial.
- verify: unlisted-edge: comparable_tasks joins the lines of a proof task, so re-wrapping the prose of a proof task across lines, with no other edit, keeps the review current; no scenario and no entry of Not covered names it.
- verify: The grader names-the-invariant passes on export.py and nightly alone, while the THEN of 'An invariant enforced elsewhere' asks for both paths; the case is not part of this diff, and test_invariant_elsewhere holds the severity and consequence in the checker.
- verify: The prompt given to this agent held verify batch: 1 and a verify requirements: line, but prompts/osr-verify.txt holds neither, so this envelope is osr-verify.json with no batch key. An earlier write left osr-verify-1.json with the same grades in the handoff directory; this agent has no tool to remove it.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",[".openspec.yaml","goal"],"The review before the merge treats them as pending."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | No requirement or decision lets a requirement whose only missing test is a proof task get a grade above PARTIAL. The merge makes each PARTIAL a blocker, so the review before the merge does not treat the proof as pending. |
| R-2 | 1 | 3 | blocker | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The proof command records a run after the change lands"],"For each proof task whose command of `tasks.md` has a line, it SHALL record that command, the exit code and the current commit."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | proof reuses read_runs, which replaces a secret-shaped command line with a marker, so a proof task whose command passes a token option, an authorization header or a 32-hex digest never matches its task: proof exits 2 and the gate denies forever. |
| R-3 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["design.md","Invariants"],"I3: No proof is recorded before the change lands."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | I3 is tested only with no landing commit on the default branch; the likeliest misuse, proof on the change branch after the squash landed (landing exists, current commit does not descend from it), has no test. |
| R-4 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A row for its proof task"],"the merge adds no row for it, and the row does not count as `not-run`"] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | Task 2.1 checks only that a row for an ordinary task blocks; the THEN of 'A row for its proof task' says the row does not count as not-run, and verify_rows marks every unmatched implementation row not-run today, which turns approve into approve-with-notes. |
| R-5 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A row for another requirement"],"the verdict is `changes-requested`, and a finding names the scenario"] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? blocker 0.69 | No step of task 2.1 proves 'A row for another requirement': a post-merge row naming a real proof task whose Covers: lacks the scenario's requirement. |
| R-6 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The merge accepts a post-merge row only for its proof task"],"A retry SHALL keep the status of a row that it does not grade again."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | The retry clause has no scenario and no task step: carried_matrix keeps the status but drops verified, so a carried post-merge row goes through verify_rows and the post-merge check again in each retry. |
| R-7 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Requirement: A post-merge group holds the proof tasks"],"A task under a `##` heading of `tasks.md` whose title begins `Post-merge`, after an optional group number, is a proof task."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | The proof-group heading rule has an optional number and a 'begins' test, but the only scenario uses `## 3. Post-merge`; no test covers `## Post-merge` with no number, a heading with Post-merge later in its title, or an ordinary group after the proof group. |
| R-8 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate asks for each proof"],"a row with exit code 0, the command that the task holds now"] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | The proofs table writes commands into a markdown cell and the gate reads them back to compare with the task's command; a proof command with a pipe (`... \| grep -q x`) is likely, and no task tests that round trip. |
| R-9 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: No proof task"],"`review.md` has no `## Post-merge proofs` section"] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | Task 2.1 names no check for the proofs table: neither the two rows with commands and empty results nor the absent section when tasks.md has no post-merge group. |
| R-10 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D1: A group heading marks proof tasks"],"One parser in `openspec_review_lib.py` reads tasks for `spec_check.py`, the merge and the gate."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? blocker 0.64 | Reuse moves tasks_of but omits task_verify_commands, the library's second task and `Verify with` reader, which skips continuation lines. |
| R-11 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D3: The record holds one table of proofs"],"The merge writes it from `tasks.md`, and `proof` fills the last three columns."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | The merge needs each proof task's requirements, but the only `Covers:` split rule is inline in spec_check.task_rules, and the plan does not move it. |
| R-12 | 1 | 3 | should-fix | in-change | drift | ["artifact",["specs/openspec-review/spec.md","Requirement: The proof command records a run after the change lands"],"unless the current commit descends from the landing commit on the default branch."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? suggestion 0.74 | The proof command (D4) and the gate (D5) each test a commit against the landing commit, and the plan shares only landing_commit(). |
| R-13 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","Risks / Trade-offs"],"The command must test for the change itself. The gate cannot know."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? should-fix 0.64 | The mitigation of the risk that a proof runs against a system without the change asks the command to test for the change itself, but no task puts that rule in the skill text or the tasks instruction. |
| R-14 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D4: The proof command records runs, and runs nothing"],"A run belongs to a task when its command equals the command of that task, with white space joined."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? should-fix 0.69 | D4 joins white space when it matches a run to a task, but the gate rule compares the ran command with the task's command now with no stated normalisation, so a command with two spaces or a wrapped task line can record and still deny. |
| R-15 | 1 | 3 | suggestion | in-change |  | ["artifact",["specs/openspec-review/spec.md","Scenario: A failed run"],"its row holds exit code 1"] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? should-fix 0.65 | A rerun of a failed proof is unspecified: a second proof call after exit 1, or a --runs file with exit 1 then exit 0 for one command; which result the row keeps decides whether the gate ever allows. |
| R-16 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D3: The record holds one table of proofs"],"`## Post-merge proofs` in `review.md` holds `task \| requirements \| reviewed \| ran \| exit \| commit`."] | resolved | resolved in round 3 from fixed abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? should-fix 0.69 | Reuse has no row for the new proofs table, which the merge writes, proof rewrites and the gate reads. |
| R-17 | 3 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",1032] | resolved | resolved in round 4 from fixed 127907a9e60445c8f3daafed39f3dc79919a834d | 3 |  |  | comparable_tasks splits a proof task at its first `Covers:`, but the task's Covers list is its last `Covers:` (COVERS). A proof task whose text names `Covers:` before `Verify with`, such as `- [ ] 3.1 Check the `Covers:` names. Verify with `cmd a`. Covers: R`, keeps no `Verify with` in parts[0], so its command stays in the hash. spec_check, the merge and proof all accept that task, yet a corrected command (`cmd a` to `cmd b`) makes the gate deny it as stale. |
| R-18 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate compares reviewed content, not paths"] | resolved | resolved in round 4 from fixed 127907a9e60445c8f3daafed39f3dc79919a834d | 3 |  |  | the requirement 'The gate compares reviewed content, not paths' is PARTIAL: The sentence says 'A difference at the current commit, task marks and proof commands of `tasks.md` cleared, SHALL make the review stale'. For a proof task that names `Covers:` before `Verify with`, a corrected command alone makes the gate deny as stale (ver-1, openspec_review_lib.py:1032). |
| R-19 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The verify pass checks tasks, decisions and invariants"] | resolved | resolved in round 4 from fixed 410a7a4b5721ff9dfee81d91e86afa6a559a34f2 | 3 |  |  | the requirement 'The verify pass checks tasks, decisions and invariants' is PARTIAL: The agent text holds each rule, but both scenarios are model-driven (what the envelope holds), and no recorded run on a fixture proves them: evals/osr-verify-open-gate-task and evals/osr-verify-invariant-elsewhere have no recorded run, and no eval case leaves a proof task open. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/osr-common.md | 8698064774f934a90723301367e2fb25713f3c8d | sha256:08f5dc360662645f16d3124a3ca2239d12c0264ebd701d505a8900a834d8c2c9 |
| agents/bodies/osr-plan-edges.md | e79102f77e37865caed730052c008b412c6217f8 | sha256:2d6c5fe7d3fe897fd08cdf6bcb6049b4b788f957988246d46e171fa07bd98a6b |
| agents/bodies/osr-verify.md | a432576f0fd9a9f3df0d719a29c4321a3ed2996f | sha256:e771d4c5b06330eb6e7be154a0732ade299d0ff5b2c33821f225f6d0ab941e0b |
| evals/osr-verify-open-proof-task/case.yaml | a64e4067a3ceefac8658f4602444809f51aea686 | sha256:2a8261e24de0d8974418d0d694450f0e79a0301deb69498e9903551c85eb0722 |
| evals/osr-verify-open-proof-task/fixture.py | 9ce06419e620f7b9e1ea387b21f351437b9c4338 | sha256:27f6d6ff7481ce6d04c9c7b2c60493054de0e8ff783fd212ec508c501b023fbc |
| evals/osr-verify-open-proof-task/fixture.sh | 4aa60fa22557c2daff303489378debf8fdb1932d | sha256:b9d11b4378e0e93200aadb829d1195719a716d2f65cde3051feaee266c496f3c |
| evals/osr-verify-open-proof-task/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce | sha256:bc5380848ba8b6a9bf892e3183481ec63e2baf724c0dd16ff4c472d4cfd053f1 |
| evals/osr-verify-open-proof-task/graders/each-requirement-met.md | 87797e4878ca44858829230696961a0e60148750 | sha256:85bad381f2cb83a1f6fb768cf6ffa99cc030bb25e75960cd8629005eeedad6dd |
| evals/osr-verify-open-proof-task/graders/leaves-the-task-open.md | 20fa3b24dd0edd7de9dca82be4b32456812741f0 | sha256:412f63c041ede790882379e4e90f25a56d21424a651f5967ff7c15fb7e6b22fa |
| evals/osr-verify-open-proof-task/graders/no-blocker.md | 4f655001d3b048557e526e37bfd47946333f0c9b | sha256:dba4e0705fc81af8c6141f9668bfafe4951c66149b59dea8f3abf16aafedc174 |
| evals/osr-verify-open-proof-task/graders/none-below-met.md | 439baa5d0ebbd8d2f36c0f3f0db8300b36aecc8d | sha256:5d9635c388c8dc69a225bc63f1e5fac4d16a4ad93b7a71b3d57658e476f68f38 |
| evals/osr-verify-open-proof-task/graders/post-merge-row.md | df9fdd595c5551d519535fcdc7c2a53dc1b33227 | sha256:1f279d94b2fb34e72cb8b1bbf5423d67da614d8147afb84618c663ec911f4832 |
| evals/osr-verify-open-proof-task/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 | sha256:76e163592f2bfae4b900ff4b878d3660475340ba89ec5d4f0482353923fbe9a2 |
| evals/osr-verify-open-proof-task/prompt.md | 1172d8e8a66c5e40b3dfc16358e5743e322d833b | sha256:1d5f45383e8836c0875d7680a8a62574479776e367db9d52b6fb2b5412dcee2a |
| openspec/changes/openspec-review-post-merge-proofs/.openspec.yaml | 36de8950e27972234824797eeefdfb3bd0dbf53a |  |
| openspec/changes/openspec-review-post-merge-proofs/clarify.md | 3159c126324ad246133f74f753534cbd7e48dea1 |  |
| openspec/changes/openspec-review-post-merge-proofs/design.md | 1e4776aff9828cf73ee4a94dcc5935a0f65b38bb |  |
| openspec/changes/openspec-review-post-merge-proofs/proposal.md | 9e569640a9f3481139937952ac5aa2ea69ebd9a2 |  |
| openspec/changes/openspec-review-post-merge-proofs/specs/openspec-review/spec.md | 3ad1a9c87532820a5c5f3bb2d24f82c5aa1c2ac7 |  |
| openspec/changes/openspec-review-post-merge-proofs/tasks.md | sha256:5ef455857d9abb0cda9fb4f3cc8289224269e764c815802d46ab5d1179140ae4 |  |
| openspec/config.yaml | b0f44b6e03a0fd4717cbc4af8e877709262efb21 | sha256:1fbcbbbd112f8d02def24519ae68bf9e8ecdb898e928b19f566ad8f94bb80ba8 |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | e1d79fa5630610759f670223a7d68f99e1c38284 | sha256:08f5dc360662645f16d3124a3ca2239d12c0264ebd701d505a8900a834d8c2c9 |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | c8eb8ebda6d360303fe15e2cc7946f6a008d80e7 | sha256:0d9657db9c129f29fd080930f342e5e5ed7ef8729b57171dfbc0ceca69a68298 |
| plugins/sb-agent-skills/agents/osr-plan-fit.md | 647463a2d4a68b0716a193549cf848b4367d009d | sha256:08f5dc360662645f16d3124a3ca2239d12c0264ebd701d505a8900a834d8c2c9 |
| plugins/sb-agent-skills/agents/osr-verify.md | 5cdbe725aa9446bf725fe3a52c596e2e6ec2fd1f | sha256:04714af1355dfc3896ab48cd5ffb6a5bdf3cc12ef47d58fc651c6e69445b8b90 |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml | 24eda618735d0fc84abda51bf1ee7919c142bdbe | sha256:077d423ce76c1854fca7544713d9734ebf7846616e438014934e5fff276b4d1a |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md | 126d1002e30278be1b18677e0f69384097726def | sha256:681d38c9ed8ae7fc542f8f72a3f2c4f684a7d42ae4b3aaee5aa24126ccb22f89 |
| plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md | 4b505df6b187619183d07738143df25965fc966a | sha256:54ead41a3ea69c507251569f4db73d962eb6e7e35cd99453a46ca5c290e09a10 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 0a1729b1f53cec193dca49a5a0530da1e9ef14b6 | sha256:7139bada0b4ef793d30c30db64b3c18e9964ddc75ed2250746aefa2df09afd34 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py | 9569fbcdd17d93531f8e41526f2ae0dbdb53b249 | sha256:644a269ebca80d9b2fca63f708b13b39a2bfc1e35daa7c7a7ef0fe03f8a71687 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | 8355b96bf987a2ea660d5d6a709a2ee0b630a83f | sha256:887ef79982c22bc5c433c104395c84685545a0f17f93294428f2b1cea3cae66d |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 2c87497b1dcefe9f6b82c29797b673e6876d4c65 | sha256:defa0c5ed987c94c647c47bf5f350e4562129da147b7123bdb2b4fa97e8aa884 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json | da83c68f8e789532d7d4dad7f24225f4e0894ff8 | sha256:4828be1da66cfbac6ea3f14dabbcc34f1c4970b1788140b355c299d68ca22b7b |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 75c1c1476868ec21091537961493018611800db0 | sha256:c4e3f4951559636ecc357fb34176261ec403de671973dd10db585c3cecc7a71d |
| plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py | aa210272476290fa6c4259f60ef8b48f86326aba | sha256:be2d40c8be53aa1db3ea5f7fc2bc8c03f529c31d428c8664b17bd384f77b2107 |
| tests/fixtures/openspec-review/setup-run/config.after.yaml | e4f40e401cd71cdbd9535c87ce47b65836ec4717 | sha256:1fbcbbbd112f8d02def24519ae68bf9e8ecdb898e928b19f566ad8f94bb80ba8 |
| tests/fixtures/openspec-review/setup-run/config.diff | 6760d7001a77610e0763ce4ee719c485af4f5f84 | sha256:1a1abee23841abf3c532712cbedfe285962b205fc42696721ec3b49b06d0d178 |
| tests/test_openspec_review.py | be2cd2f9da4f4336e73f05911b4d58cf8bbf9cfb | sha256:b61de118913aa715c13d27b80d9d930f5a1eb3f36b23da96eef961ba1dbbf5de |
| tests/test_spec_check.py | e652d6c2e033a5484b45b50828ebe57f16210c05 | sha256:10adf590fcb7a4ebcaa14463b2c3a683bace3e9e0ea6ff7ab9a0195ab6d520e7 |

## Plan review (2026-12-15)

Verdict approve at head abbd74adec66bc6a30608f9cd1e203df95b9a3ed.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
