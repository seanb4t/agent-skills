---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-15T02:57:20+00:00
head: 7fb7fdff1ea360c756d553eb8e6dc175d3d72c2b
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
| R-17 | verify | blocker | in-change | comparable_tasks splits a proof task at its first `Covers:`, but the task's Covers list is its last `Covers:` (COVERS). A proof task whose text names `Covers:` before `Verify with`, such as `- [ ] 3.1 Check the `Covers:` names. Verify with `cmd a`. Covers: R`, keeps no `Verify with` in parts[0], so its command stays in the hash. spec_check, the merge and proof all accept that task, yet a corrected command (`cmd a` to `cmd b`) makes the gate deny it as stale. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1032 — "parts = COVERS_LABEL.split(joined, maxsplit=1)" | Split the joined proof task at its last `Covers:` label, as COVERS reads it, and add a test of a corrected command in a proof task whose text names `Covers:` before `Verify with`. |  |  | unmet-requirement |
| R-18 | verify | blocker | in-change | the requirement 'The gate compares reviewed content, not paths' is PARTIAL: The sentence says 'A difference at the current commit, task marks and proof commands of `tasks.md` cleared, SHALL make the review stale'. For a proof task that names `Covers:` before `Verify with`, a corrected command alone makes the gate deny as stale (ver-1, openspec_review_lib.py:1032). | review > requirement — "The gate compares reviewed content, not paths" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-19 | verify | blocker | in-change | the requirement 'The verify pass checks tasks, decisions and invariants' is PARTIAL: The agent text holds each rule, but both scenarios are model-driven (what the envelope holds), and no recorded run on a fixture proves them: evals/osr-verify-open-gate-task and evals/osr-verify-invariant-elsewhere have no recorded run, and no eval case leaves a proof task open. | review > requirement — "The verify pass checks tasks, decisions and invariants" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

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

## Judge

judge: 2 questions, 0.000 USD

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
| The gate compares reviewed content, not paths | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1045 — "return 'sha256:' + hashlib.sha256(comparable_tasks(shown.stdout).encode()).hexdigest()"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:408 — "before = recorded.get(path) or (content_id(root, reviewed_sha, path, marks=marks) if reviewed_sha else 'none')"; tests/test_openspec_review.py:5583 — "def test_a_corrected_proof_command_is_not_stale(self):"; tests/test_openspec_review.py:5606 — "def test_a_changed_command_of_an_ordinary_task_is_stale(self):" | The sentence says 'A difference at the current commit, task marks and proof commands of `tasks.md` cleared, SHALL make the review stale'. For a proof task that names `Covers:` before `Verify with`, a corrected command alone makes the gate deny as stale (ver-1, openspec_review_lib.py:1032). | 3 |
| The verify pass checks tasks, decisions and invariants | PARTIAL | plugins/sb-agent-skills/agents/osr-verify.md:32 — "The exceptions are a task whose only step is this review or the archive after it, and a proof task."; plugins/sb-agent-skills/agents/osr-verify.md:64 — "\| `invariant-elsewhere` \| `blocker` \| `wrong-behaviour` \|"; tests/test_openspec_review.py:368 — "self.assertIn('this review or the archive after it, and a proof task.', self.rendered('osr-verify'))" | The agent text holds each rule, but both scenarios are model-driven (what the envelope holds), and no recorded run on a fixture proves them: evals/osr-verify-open-gate-task and evals/osr-verify-invariant-elsewhere have no recorded run, and no eval case leaves a proof task open. | 3 |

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
| A squash merge with the same content | tests/test_openspec_review.py: test_a_squash_merge_with_the_same_content | covered | pass | 3 |
| A delta spec edit that is not committed | tests/test_openspec_review.py: test_a_spec_edit_that_is_not_committed_is_denied | covered | pass | 3 |
| A reviewed head that is no commit | tests/test_openspec_review.py: test_head_not_a_commit_with_a_record | covered | pass | 3 |
| A removed file stays removed | tests/test_openspec_review.py: test_a_removed_file_stays_removed | covered | pass | 3 |
| A removed file is back | tests/test_openspec_review.py: test_a_removed_file_is_back | covered | pass | 3 |
| A recorded file changed | tests/test_openspec_review.py: test_a_recorded_file_changed | covered | pass | 3 |
| Task marks only | tests/test_openspec_review.py: test_task_marks_only_on_a_branch | covered | pass | 3 |
| The default branch merged into the change | tests/test_openspec_review.py: test_default_branch_merged | covered | pass | 3 |
| A new file of the change | tests/test_openspec_review.py: test_new_file_of_the_change | covered | pass | 3 |
| The review committed after its round | tests/test_openspec_review.py: test_review_committed_after_round | covered | pass | 3 |
| A change file after a merge to the default branch | tests/test_openspec_review.py: test_change_file_after_merge | covered | pass | 3 |
| A record from the old merge | tests/test_openspec_review.py: test_record_from_old_merge | covered | pass | 3 |
| A record with no patch hash | tests/test_openspec_review.py: test_a_record_with_no_patch_column | covered | pass | 3 |
| No record and no ancestor | tests/test_openspec_review.py: test_no_record_no_ancestor_and_no_commit | covered | pass | 3 |
| A corrected proof command | tests/test_openspec_review.py: test_a_corrected_proof_command_is_not_stale | covered | pass | 3 |
| A changed proof task | tests/test_openspec_review.py: test_a_changed_covers_line_of_a_proof_task_is_stale; test_a_removed_proof_task_is_stale | covered | pass | 3 |
| A changed command of an ordinary task | tests/test_openspec_review.py: test_a_changed_command_of_an_ordinary_task_is_stale | covered | pass | 3 |
| An open task | evals/osr-verify-open-gate-task (no recorded run) | missing | not-run | 3 |
| An invariant enforced elsewhere | evals/osr-verify-invariant-elsewhere (no recorded run) | missing | not-run | 3 |

### Not run

- An open task: Model-driven: what osr-verify reports. The eval case exists, but no recorded run on its fixture is available, and no eval case has an open proof task.
- An invariant enforced elsewhere: Model-driven: what osr-verify reports. The eval case exists, but no recorded run on its fixture is available.

## Verification runs

- exit 0: `mise run test tests/test_spec_check.py`
- exit 0: `mise run test tests/test_openspec_review.py`
- exit 0: `mise run check`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_a_complete_proof_group`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_a_heading_with_no_number`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_other_headings_hold_no_proof_task`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_two_commands_in_one_proof_task`
- exit 0: `mise run test tests/test_spec_check.py::ProofTaskTests::test_a_proof_task_that_covers_nothing`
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
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_changed_covers_line_of_a_proof_task_is_stale`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_removed_proof_task_is_stale`
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_changed_command_of_an_ordinary_task_is_stale`

## Dropped

None.

## Lens notes

- verify: All seven tasks are done in apply.json, and the three verification runs exited 0.
- verify: The verify pass leaves a proof task open: its scenarios are text checks of the rendered agent files and SKILL.md, and they hold. No eval case records an agent run on a fixture with a proof task, so the agent behaviour itself is proven only by its text.
- verify: unlisted-edge: post_merge_problems() counts only `- `, `* `, `+ ` and `1. ` items at the first column, so a malformed line such as `-[ ] 2.2 run more` under `## Post-merge` is neither a task nor a reported problem, and spec_check.py and the gate both pass over it.
- verify: D4 says one function finds the landing commit and tests descent; the code has two library functions, change_landing() and descends(), and both proof and the gate call both, so no copy of the rule exists.
- verify: unlisted-edge: a record written before this change for a tasks.md that already has a `## Post-merge` group holds the clear_task_marks hash; the gate now hashes comparable_tasks(), so that record reads stale with no edit. D6 promises the old hash only for a tasks.md with no post-merge group.
- verify: unlisted-edge: comparable_tasks() joins the lines of a proof task, so a change of indentation, wrapping or a blank line inside a proof task leaves the hash. Only white space; I2 still holds for content.
- verify: I2 is enforced in openspec_review_lib.py (comparable_tasks, content_id) as design.md says, and its tests exist at tests/test_openspec_review.py lines 5583-5608.
- verify: D1 holds for spec_check.py: it imports tasks_of, covers_of and verify_commands_of from openspec_review_lib.py.
- verify: The rendered osr-verify.md holds the proof-task exception of open-task (line 32), decision-drift and invariant-elsewhere (lines 63-64); tests/test_openspec_review.py line 367 asserts the exception text.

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
| R-17 | 3 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",1032] | fixed | 127907a9e60445c8f3daafed39f3dc79919a834d | 3 |  |  | comparable_tasks splits a proof task at its first `Covers:`, but the task's Covers list is its last `Covers:` (COVERS). A proof task whose text names `Covers:` before `Verify with`, such as `- [ ] 3.1 Check the `Covers:` names. Verify with `cmd a`. Covers: R`, keeps no `Verify with` in parts[0], so its command stays in the hash. spec_check, the merge and proof all accept that task, yet a corrected command (`cmd a` to `cmd b`) makes the gate deny it as stale. |
| R-18 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate compares reviewed content, not paths"] | fixed | 127907a9e60445c8f3daafed39f3dc79919a834d | 3 |  |  | the requirement 'The gate compares reviewed content, not paths' is PARTIAL: The sentence says 'A difference at the current commit, task marks and proof commands of `tasks.md` cleared, SHALL make the review stale'. For a proof task that names `Covers:` before `Verify with`, a corrected command alone makes the gate deny as stale (ver-1, openspec_review_lib.py:1032). |
| R-19 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The verify pass checks tasks, decisions and invariants"] | fixed | 410a7a4b5721ff9dfee81d91e86afa6a559a34f2 | 3 |  |  | the requirement 'The verify pass checks tasks, decisions and invariants' is PARTIAL: The agent text holds each rule, but both scenarios are model-driven (what the envelope holds), and no recorded run on a fixture proves them: evals/osr-verify-open-gate-task and evals/osr-verify-invariant-elsewhere have no recorded run, and no eval case leaves a proof task open. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/osr-common.md | 8698064774f934a90723301367e2fb25713f3c8d | sha256:08f5dc360662645f16d3124a3ca2239d12c0264ebd701d505a8900a834d8c2c9 |
| agents/bodies/osr-plan-edges.md | e79102f77e37865caed730052c008b412c6217f8 | sha256:2d6c5fe7d3fe897fd08cdf6bcb6049b4b788f957988246d46e171fa07bd98a6b |
| agents/bodies/osr-verify.md | 3013f7d8cf8813ea6f1c249f1201f1216ed9684f | sha256:9507ffdf405e8032b69965495a6e793ec7de5dc3095bc833df801eb55a685760 |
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
| plugins/sb-agent-skills/agents/osr-verify.md | ec5f2b1298072b9b9c85222a3675b290d2b52061 | sha256:ba997379f4054138967442bbec17a7c1d6184e172a054fd1ba5f8aedd98fde35 |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml | 24eda618735d0fc84abda51bf1ee7919c142bdbe | sha256:077d423ce76c1854fca7544713d9734ebf7846616e438014934e5fff276b4d1a |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/review.md | 126d1002e30278be1b18677e0f69384097726def | sha256:681d38c9ed8ae7fc542f8f72a3f2c4f684a7d42ae4b3aaee5aa24126ccb22f89 |
| plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md | 4b505df6b187619183d07738143df25965fc966a | sha256:54ead41a3ea69c507251569f4db73d962eb6e7e35cd99453a46ca5c290e09a10 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 0a1729b1f53cec193dca49a5a0530da1e9ef14b6 | sha256:7139bada0b4ef793d30c30db64b3c18e9964ddc75ed2250746aefa2df09afd34 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py | 9569fbcdd17d93531f8e41526f2ae0dbdb53b249 | sha256:644a269ebca80d9b2fca63f708b13b39a2bfc1e35daa7c7a7ef0fe03f8a71687 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | 8355b96bf987a2ea660d5d6a709a2ee0b630a83f | sha256:887ef79982c22bc5c433c104395c84685545a0f17f93294428f2b1cea3cae66d |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | bda1173b53b7eaa73e82b22b669448172c9e96fb | sha256:dcda85d794212e750b4b3a28bb52f8ca86824cd6e1f78bc0e9fb5166c25bf127 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json | da83c68f8e789532d7d4dad7f24225f4e0894ff8 | sha256:4828be1da66cfbac6ea3f14dabbcc34f1c4970b1788140b355c299d68ca22b7b |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 75c1c1476868ec21091537961493018611800db0 | sha256:c4e3f4951559636ecc357fb34176261ec403de671973dd10db585c3cecc7a71d |
| plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py | aa210272476290fa6c4259f60ef8b48f86326aba | sha256:be2d40c8be53aa1db3ea5f7fc2bc8c03f529c31d428c8664b17bd384f77b2107 |
| tests/fixtures/openspec-review/setup-run/config.after.yaml | e4f40e401cd71cdbd9535c87ce47b65836ec4717 | sha256:1fbcbbbd112f8d02def24519ae68bf9e8ecdb898e928b19f566ad8f94bb80ba8 |
| tests/fixtures/openspec-review/setup-run/config.diff | 6760d7001a77610e0763ce4ee719c485af4f5f84 | sha256:1a1abee23841abf3c532712cbedfe285962b205fc42696721ec3b49b06d0d178 |
| tests/test_openspec_review.py | cd33659048bc9494bd45d7c37bec92f3cdfd0390 | sha256:14715391f4b88c29c8f49a01fb562158950ab2aa620507f5103ee919a1f814d3 |
| tests/test_spec_check.py | 6e8205e912d81d57c51542a60192c6ed39d69908 | sha256:f46c9183185d71fb755fba19dbe515ee70b196c8e1e9142af57e637f8caef693 |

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
