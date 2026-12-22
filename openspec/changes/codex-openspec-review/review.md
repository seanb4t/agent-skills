---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-22T12:46:39+00:00
head: 83c844fc689462f64f3f854ecd640e770781a3f3
round: 5
next_id: 29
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
| R-19 | verify | blocker | in-change | the requirement 'Codex checks the roles and the handoff directory' is PARTIAL: The helper tests prove the probe and role validation. The live fixture proves Codex stops on a missing role and unsafe directory, with no recorded dispatch refusal for failed probe creation, writing or removal. | review > requirement — "Codex checks the roles and the handoff directory" | change the code or the test so that the requirement is met, or change the delta spec | new-evidence |  | unmet-requirement |
| R-20 | verify | blocker | in-change | the requirement 'Codex checks each expected report before merge' is PARTIAL: The checker and merge have direct assertions. The controller's repair count, repair routing and lack of repair for a valid partial result are model-driven and were observed in live fixtures. | review > requirement — "Codex checks each expected report before merge" | change the code or the test so that the requirement is met, or change the delta spec | new-evidence |  | unmet-requirement |
| R-21 | verify | blocker | in-change | the requirement 'Codex detects checkout changes during review' is PARTIAL: “The checkout comparison permits the review to continue” fails on an unchanged dirty checkout containing a staged rename from `?? old` to `new`. The old pathname is misread as the status of an untracked file and snapshotting fails on the now-absent `old`. | review > requirement — "Codex detects checkout changes during review" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-22 | verify | blocker | in-change | the requirement 'The controller runs in the session and reads only checked files' is PARTIAL: The script tests prove phase inference and prompt contents. The controller's phase announcement lacks a recorded assertion. Bare-role dispatch, slot scheduling and ownership of the verification runs are model-driven and have live fixture records. | review > requirement — "The controller runs in the session and reads only checked files" | change the code or the test so that the requirement is met, or change the delta spec | new-evidence |  | unmet-requirement |
| R-23 | verify | blocker | in-change | the requirement 'Each lens argues one case' is PARTIAL: The wrong-phase response and the collapse object are model-driven. Live fixture records show both outcomes, including the wrong-phase return without another read. | review > requirement — "Each lens argues one case" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-24 | verify | blocker | in-change | the requirement 'A deep review adds one pass from another model family' is PARTIAL: The converter and merge tests prove the family checks, default harness and phase rules. The controller's selection of the reader and its decision to start a pass or skip it are model-driven and were observed in a live fixture. | review > requirement — "A deep review adds one pass from another model family" | change the code or the test so that the requirement is met, or change the delta spec | new-evidence |  | unmet-requirement |
| R-27 | verify | blocker | in-change | A staged rename from a filename beginning with “?? ” can stop an unchanged dirty checkout before dispatch. The second pathname of the rename record is treated as an untracked entry, and the code tries to read a file that was moved. | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:703 — "status = git(root, 'status', '--porcelain=v1', '-z', '--untracked-files=all', binary=strict)" | Parse rename and copy entries with both path fields before sorting and scanning for untracked entries, or disable rename detection in the strict porcelain snapshot. Cover an unchanged staged rename whose source begins with “?? ”. |  |  | wrong-behaviour |
| R-28 | verify | blocker | in-change | the requirement 'The gate says in Codex where the review runs' is PARTIAL: The missing-review test compares both reasons. The broken-schema test runs Claude Code only, so it does not prove equality of the fail-closed reason for Codex. | review > requirement — "The gate says in Codex where the review runs" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 65970dbb1d46e22e78acd87939388ec57f93c10b | 1db90df6bd19a6d9b53251190dec523960b45ef4bc61dafb5663a85b1f147720 | d0e4938f900b | approve-with-notes | 10 | 0 | 0 | 0 |  |
| 2 | implementation | pass | b73c51307076c21328d7b6c4d5c2bf5a0d39716b | 609080580d6d65ecd73930c5b06f647314344f440193520643fad7edd5a2e111 | d0e4938f900b | changes-requested | 14 | 0 | 0 | 10 |  |
| 3 | implementation | retry | dceb0d64ea03c5157a35560665110cec431e19e8 | 6c644775a7d05a46e06455382a5f49047b467a91427ff32855bed293a562bb7e | d0e4938f900b | changes-requested | 1 | 0 | 2 | 12 |  |
| 4 | implementation | retry | 5def82ebef15ef748aa9569ccdda7cc41ccae2cb | 6c644775a7d05a46e06455382a5f49047b467a91427ff32855bed293a562bb7e | d0e4938f900b | changes-requested | 1 | 0 | 2 | 1 | escalated: the operator picks spec, code or test |
| 5 | implementation | pass | 83c844fc689462f64f3f854ecd640e770781a3f3 | c5ae19357a0dfc8611de0c5cc77e2d6faedb84eeb5be7df11c7b0be3854a6709 | d0e4938f900b | changes-requested | 2 | 0 | 2 | 1 | Recheck all requirements after clarifying reviewer duties and testing controller stops on checkout failures |

## Judge

judge: 0 questions, 0.000 USD, stopped: --no-judge

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| Both files carry the same name, description and body | MET | scripts/render_agents.py:75 — "body = body.removesuffix('\\n') + '\\n' + entry['shared_text'].removesuffix('\\n')"; scripts/render_agents.py:78 — "body += f'\\n\\nYour turn limit is {turns}. Your stop turn is {turns - STOP_MARGIN}.'"; scripts/render_agents.py:98 — "return '\\n'.join([*lines, '---', '', instructions(entry)])"; scripts/render_agents.py:106 — "lines.append(f'developer_instructions = {text(instructions(entry))}')"; tests/test_agent_definitions.py:110 — "self.assertEqual((front['description'], other['description']), (entry['description'],) * 2)"; tests/test_agent_definitions.py:111 — "self.assertEqual(body.rstrip('\\n'), other['developer_instructions'].rstrip('\\n'))"; tests/test_agent_definitions.py:58 — "self.assertEqual(tomllib.loads(files[render.CODEX_DIR / 'review-scope.toml'])['description'], description)"; tests/test_agent_definitions.py:126 — "self.assertTrue(body.endswith(f'Your turn limit is {turns}. Your stop turn is {turns - 15}.\\n'))"; tests/test_agent_definitions.py:127 — "self.assertEqual(codex('review-scope')['developer_instructions'], entries['review-scope']['body_text'])"; tests/test_agent_definitions.py:135 — "self.assertEqual(set(codex(name)) & CLAUDE_ONLY, set())" |  | 5 |
| Codex checks the roles and the handoff directory | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py:33 — "with tempfile.NamedTemporaryFile(dir=directory) as probe:"; plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py:61 — "overrides = [key for key in ('model', 'model_reasoning_effort') if actual.pop(key) != expected.pop(key)]"; plugins/sb-agent-skills/skills/openspec-review/SKILL.md:86 — "file. Stop on failure. Keep this directory for any repair in this round."; tests/test_openspec_review.py:8648 — "with self.assertRaisesRegex(OSError, str(self.root)):"; codex-run.md > Registration and directory failures — "`Codex.test_stop` counted zero spawn events and no review in both cases." | The helper tests prove the probe and role validation. The live fixture proves Codex stops on a missing role and unsafe directory, with no recorded dispatch refusal for failed probe creation, writing or removal. | 5 |
| Codex checks each expected report before merge | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/SKILL.md:393 — "In Codex derive every expected path from the prompt and its batch number."; plugins/sb-agent-skills/skills/openspec-review/SKILL.md:400 — "A valid partial report needs no repair."; plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py:333 — "if batch and data.get('batch') != batch:"; tests/test_openspec_review.py:4685 — "self.assertEqual(self.front()['lenses']['verify'], 'partial')"; codex-run.md > Repair and partial results — "`Codex.test_repairs` compared the repair log with these requests and the" | The checker and merge have direct assertions. The controller's repair count, repair routing and lack of repair for a valid partial result are model-driven and were observed in live fixtures. | 5 |
| Codex detects checkout changes during review | PARTIAL | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:705 — "entries = sorted(e for e in os.fsdecode(status).split('\\0') if e)"; plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py:124 — "changes = suite.worktree_changes(baseline(data, path), state)"; tests/test_openspec_review.py:8556 — "def test_dirty_checkout_changes(self):"; codex-run.md > A failed comparison stops the controller — "The test found no merge command and no `review.md`." | “The checkout comparison permits the review to continue” fails on an unchanged dirty checkout containing a staged rename from `?? old` to `new`. The old pathname is misread as the status of an untracked file and snapshotting fails on the now-absent `old`. | 5 |
| The controller runs in the session and reads only checked files | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/SKILL.md:8 — "You are the controller. You start the review agents, you run the tests, you"; plugins/sb-agent-skills/skills/openspec-review/SKILL.md:285 — "its file. In Codex start only as many roles as there are free slots. Queue"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:247 — "return 'implementation' if any(not p.startswith('openspec/') for p in paths) else 'plan'"; tests/test_openspec_review.py:9297 — "self.assertCountEqual(lines, [f'{key}: {value}' for key, value in fields.items()])"; codex-run.md > The plan roles and the fit rulebook — "`Codex.test_roles` matched the three roles to their reports and compared the"; codex-run.md > Three batches and two slots — "`Codex.test_queue` found two starts, a wait and then the third start." | The script tests prove phase inference and prompt contents. The controller's phase announcement lacks a recorded assertion. Bare-role dispatch, slot scheduling and ownership of the verification runs are model-driven and have live fixture records. | 5 |
| Each lens argues one case | PARTIAL | scripts/render_agents.py:106 — "lines.append(f'developer_instructions = {text(instructions(entry))}')"; agents/bodies/osr-common.md:6 — "If the phase is not your phase, write an envelope with `status: not-applicable`, empty `findings` and empty `matrix`, th"; agents/bodies/osr-verify.md:5 — "Leave the structural checks of the plan to `spec_check.py`."; tests/test_agent_definitions.py:119 — "self.assertEqual((role['model'], role['model_reasoning_effort']), ('gpt-6.2-sol', 'medium'))"; codex-run.md > A wrong-phase reviewer reads no input files — "Both `findings` and `matrix` were empty."; codex-run.md > The plan roles and the fit rulebook — "`Codex.test_fit` found the shared writer, its location and two distinct" | The wrong-phase response and the collapse object are model-driven. Live fixture records show both outcomes, including the wrong-phase return without another read. | 5 |
| The plan agents have fixed models and tools | MET | agents/agents.yaml:109 — "effort: high"; agents/agents.yaml:125 — "tools: [Read, Grep, Glob, Write]"; agents/agents.yaml:139 — "tools: [Read, Grep, Glob, Write, Bash]"; scripts/render_agents.py:91 — "lines.append(f'tools: {", ".join(value)}')"; tests/test_suite_agents.py:143 — "self.assertEqual((front['model'], front['effort'], front['maxTurns']), (model, effort, 60))"; tests/test_agent_definitions.py:90 — "self.assertEqual(render.differences(render.expected(render.load())), [])" |  | 5 |
| A deep review adds one pass from another model family | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/SKILL.md:338 — "Run a deep pass only when the operator gives `--deep`. Without it, start no"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2326 — "if reader != other or not DEEP_FAMILIES[other].match(model):"; tests/test_openspec_review.py:8963 — "# the merge takes all four envelopes, and checks the fourth with handoff_check.py"; tests/test_openspec_review.py:9003 — "self.assertFalse(target.exists())"; codex-run.md > The deep flag — "`Codex.test_deep` compared both logs and both merged records." | The converter and merge tests prove the family checks, default harness and phase rules. The controller's selection of the reader and its decision to start a pass or skip it are model-driven and were observed in a live fixture. | 5 |
| The gate says in Codex where the review runs | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:564 — "parser.parse_args(argv)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:575 — "raise IMPORT_ERROR"; tests/test_openspec_review.py:7021 — "self.assertEqual(codex, claude)"; tests/test_openspec_review.py:8063 — "result = subprocess.run([sys.executable, str(broken / 'openspec_review_gate.py'), '--harness', 'claude'], input=payload," | The missing-review test compares both reasons. The broken-schema test runs Claude Code only, so it does not prove equality of the fail-closed reason for Codex. | 5 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| Rendered pair matches | tests/test_agent_definitions.py: GeneratedFileTests::test_pairs_carry_the_same_name_description_and_body | covered | pass | 5 |
| A description changes in one place | tests/test_agent_definitions.py: DataTests::test_one_description_change_reaches_both_files | covered | pass | 5 |
| A shared reviewer saves progress on the same turns | tests/test_agent_definitions.py: GeneratedFileTests::test_codex_reviewers_share_the_turn_budget | covered | pass | 5 |
| The limit changes | tests/test_agent_definitions.py: GeneratedFileTests::test_codex_reviewers_share_the_turn_budget | covered | pass | 5 |
| A fresh installation | tests/test_openspec_review.py: CodexReviewTests::test_fresh_private_directory | covered | pass | 5 |
| A role needs registration | tests/test_openspec_review.py: CodexReviewTests::test_preflight_refuses_invalid_inputs | partial | pass | 5 |
| A local model choice | tests/test_openspec_review.py: CodexReviewTests::test_home_overrides_and_duplicates | covered | pass | 5 |
| A directory cannot take reports | tests/test_openspec_review.py: CodexReviewTests::test_directory_errors_name_the_path | partial | pass | 5 |
| A round with no agents | tests/test_openspec_review.py: PromptFileTests::test_a_check_round_needs_no_prompt_file | covered | pass | 5 |
| A reviewer repairs a report | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_repairs | partial | pass | 5 |
| A batch never supplies its own report | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_repairs | partial | pass | 5 |
| A valid partial report | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_repairs | partial | pass | 5 |
| An unchanged dirty checkout | tests/test_openspec_review.py: CodexReviewTests::test_dirty_checkout_changes | partial | pass | 5 |
| A file already had edits | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_stop_after_comparison | partial | pass | 5 |
| Git cannot report a state | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_stop_after_comparison | partial | pass | 5 |
| Phase from the diff | tests/test_openspec_review.py: MergeTests::test_phase_comes_from_the_diff | partial | pass | 5 |
| Prompts carry paths only | tests/test_openspec_review.py: PlanPassTests::test_plan_prompts_carry_paths_only | covered | pass | 5 |
| The controller is the only test runner | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_runs | partial | pass | 5 |
| Prompt files | tests/test_openspec_review.py: PlanPassTests::test_plan_prompts_carry_paths_only | covered | pass | 5 |
| Codex selects the reviewers | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_roles | partial | pass | 5 |
| Codex has fewer slots than verify batches | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_queue | partial | pass | 5 |
| Wrong phase | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_wrong_phase_no_reads | partial | pass | 5 |
| Model tiers | tests/test_openspec_review.py: AgentContractTests::test_model_tiers | covered | pass | 5 |
| Duplication needs a collapse | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_fit | partial | pass | 5 |
| Codex roles | tests/test_agent_definitions.py: GeneratedFileTests::test_codex_reviewers_share_the_turn_budget | covered | pass | 5 |
| Models and tools | tests/test_suite_agents.py: SuiteAgentTemplateTests::test_plan_models_tools | covered | pass | 5 |
| A deep plan pass | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_deep | partial | pass | 5 |
| No flag | openspec/changes/codex-openspec-review/codex-run.md: Codex.test_deep | partial | pass | 5 |
| Codex requests a deep review | tests/test_openspec_review.py: DeepTests::test_deep_other_family | covered | pass | 5 |
| A reader from the same family | tests/test_openspec_review.py: DeepTests::test_deep_other_family | covered | pass | 5 |
| An existing call without a harness | tests/test_openspec_review.py: DeepTests::test_deep_pass | covered | pass | 5 |
| A missing review in Codex | tests/test_openspec_review.py: GateTests::test_a_reason_with_the_review_command_is_the_same_in_codex | covered | pass | 5 |
| A missing review in Claude Code | tests/test_openspec_review.py: GateTests::test_a_reason_with_the_review_command_is_the_same_in_codex | covered | pass | 5 |
| A reason with no review command | tests/test_openspec_review.py: GateTests::test_a_broken_schema_beside_the_gate_denies | partial | pass | 5 |

### Not run

None.

## Verification runs

- exit 0: `python3 -m unittest codex_fixture.Codex.test_stop` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_stop_after_comparison` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_repairs` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_roles` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_fit` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_wrong_phase` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_wrong_phase_no_reads` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_queue` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_runs` (round 5)
- exit 0: `python3 -m unittest codex_fixture.Codex.test_deep` (round 5)
- exit 0: `mise run test tests/test_agent_definitions.py` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::DeepTests` (round 5)
- exit 0: `mise run test tests/test_agent_definitions.py::GeneratedFileTests::test_codex_reviewers_share_the_turn_budget` (round 5)
- exit 0: `mise run test tests/test_agent_definitions.py::GeneratedFileTests::test_each_file_holds_only_its_own_settings` (round 5)
- exit 0: `mise run test tests/test_agent_definitions.py::GeneratedFileTests::test_pairs_carry_the_same_name_description_and_body` (round 5)
- exit 0: `mise run test tests/test_agent_definitions.py::GeneratedFileTests::test_the_agent_files_are_current` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CheckerTests::test_rejected_envelopes_name_the_rule` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_directory_errors_name_the_path` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_dirty_checkout_changes` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_fresh_private_directory` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_home_overrides_and_duplicates` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_preflight_refuses_invalid_inputs` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_unreadable_file_and_invalid_snapshots` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::DeepTests::test_deep_other_family` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::DeepTests::test_deep_pass` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::DeepTests::test_no_deep_no_lens` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_broken_schema_beside_the_gate_denies` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_reason_with_the_review_command_is_the_same_in_codex` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::MergeTests::test_phase_comes_from_the_diff` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::PlanPassTests::test_plan_prompts_carry_paths_only` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_check_round_needs_no_prompt_file` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_fit_needs_an_absolute_rulebook_file` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_no_unnumbered_substitute_after_a_failed_repair` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_repaired_batch_and_valid_partial` (round 5)
- exit 0: `mise run test tests/test_suite_agents.py::SuiteAgentTemplateTests::test_plan_models_tools` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::AgentContractTests::test_model_tiers` (round 5)
- exit 0: `mise run test tests/test_agent_definitions.py::DataTests::test_the_numbers_of_agent_files` (round 5)
- exit 0: `mise run test tests/test_agent_definitions.py::DataTests::test_one_description_change_reaches_both_files` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_unreadable_registration` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_index_changes_behind_the_same_working_copy` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::RoundsTests::test_recommend_action` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::PlanPassTests::test_decide_shows_questions_first` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_distinct_untracked_names_with_invalid_utf8` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py` (round 5)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests` (round 5)
- exit 0: `mise run check` (round 5)
- exit 0: `python3 codex_fixture.py Codex.test_deep` (round 5)
- exit 0: `python3 codex_fixture.py Codex.test_fit` (round 5)
- exit 0: `python3 codex_fixture.py Codex.test_queue` (round 5)
- exit 0: `python3 codex_fixture.py Codex.test_repairs` (round 5)
- exit 0: `python3 codex_fixture.py Codex.test_roles` (round 5)
- exit 0: `python3 codex_fixture.py Codex.test_runs` (round 5)
- exit 0: `python3 codex_fixture.py Codex.test_stop_after_comparison` (round 5)
- exit 0: `python3 codex_fixture.py Codex.test_wrong_phase_no_reads` (round 5)

## Dropped

None.

## Lens notes

- verify: The recorded Codex fixture runs use a temporary Python harness outside the checkout. The integration record describes its assertions, and the verification log records successful invocations.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D4: Detect changes in the checkout"],"Report the differences or a read failure and stop."] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | I3 names codex_review.py as the place that stops the round after a checkout change, but that script only reports. No task ties the merge to its result, so a skipped or ignored comparison still lets review_merge.py write review.md. The suite review puts the same comparison inside its merge. |
| R-2 | 1 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D3: Use the expected files as the review inputs"],"Give the fit role a separate absolute rulebook path, independent of the optional repository rows."] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | In Codex the fit role finds its rulebook only through the new prompt line, but no task makes a script refuse a fit prompt without that line. The prior step checks three keys only, so the role can start with no rulebook and still return a valid ok report. |
| R-3 | 1 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["tasks.md","2. Prepare and protect the round"],"matching files and model or effort overrides pass, bad files and failed directory operations stop dispatch"] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | Task 2.1 proves only that the preflight passes or stops. Its scenarios also promise the name of the role, the copy step, a warning for a local model, an unchanged user file and the name of the failing directory. A preflight that exits 1 with no text would pass the planned tests. |
| R-4 | 1 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D2: Resolve the roles and test the directory before dispatch"],"In a new round use a fresh owner-only temporary directory outside the checkout."] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | The handoff directory must be private, new and outside the checkout, but no planned test checks any of the three. The skill uses a fixed name for each round, so a second try at the same head can meet the old directory with its old reports, and the checker accepts such a report. |
| R-5 | 1 | 2 | should-fix | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py",443] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | ped-5: Task 2.2 tests a Git failure, but not the other ways in which a snapshot fails. worktree_state reads each untracked file with no guard, so an unreadable file raises PermissionError and not ReaderError. The stored first snapshot can also be missing or malformed at the comparison.; ped-7: The comparison does not see an edit inside an untracked nested repository or worktree, because Git reports the directory as one entry and its hash is empty. An edit inside a submodule that was already dirty is also not seen. Not covered lists neither case. |
| R-6 | 1 | 2 | should-fix | in-change | false-test | ["artifact",["tasks.md","3. Run and validate the review"],"Add eval coverage for role selection, a queued verify batch, a missing role and one failed repair"] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | Task 3.2 is the only proof of the slot queue and of the Codex role selection, but its verification reads SKILL.md only. The planned eval cases run through the Claude Code eval command, so they cannot start a Codex role, and the run on an isolated install leaves no record. The task can pass with the Codex flow broken. |
| R-7 | 1 | 2 | should-fix | deviates-design | unmet-requirement | ["artifact",["design.md","D4: Detect changes in the checkout"],"Expose the existing second reader's `worktree_state` and `worktree_changes` through a plugin-relative import"] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | D4 reuses the second reader's checkout comparison and does not name the hardened one in suite_review.py, which openspec-review already loads. The chosen one lets a diff driver or textconv filter shape the hashed diff. |
| R-8 | 1 | 2 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D2: Resolve the roles and test the directory before dispatch"],"Compare only those roles with their installed counterparts in the personal agents directory."] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | pfi-2: The preflight must locate the personal agents directory, but D2 does not name the Codex home rule that second_reader.py already has, which honors CODEX_HOME.; ped-8: Codex picks a role by its name field and not by its file name. If a second file in the personal agents directory holds the same name, the preflight can pass on the current file while Codex starts the other one. Not covered lists only project overrides and a central role service. |
| R-9 | 1 | 2 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",306] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | If a verify batch first writes osr-verify.json and then repairs it with the right numbered file, the unnumbered file stays in the directory. The merge then refuses the complete set of valid reports. The design covers only the batch that never supplies its numbered report. |
| R-10 | 1 | 2 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py",162] | resolved | resolved in round 2 from fixed e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | The design does not say which directory the preflight reads when CODEX_HOME is set. The second reader honours that variable, and the README names the default directory only. A preflight on the fixed default can stop a good setup or accept a stale role. |
| R-11 | 2 | 3 | blocker | in-change | false-test | ["path","tests/test_agent_definitions.py",43] | resolved | resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | The changed inventory test counts YAML blocks with a test helper. It passes even if the generator emits no agent files. |
| R-12 | 2 | 3 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",186] | resolved | resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | ver-1.2: The changed fit-role test checks for words in the rendered instructions. It passes if the role ignores the fit rulebook path.; ver-2.3: The changed fit reviewer test asserts only text in the generated role and its rulebook. |
| R-13 | 2 | 3 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",345] | resolved | resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | ver-1.3: The changed decide test checks an example command in the skill text. It passes if the controller never calls the decide command.; ver-2.4: The changed decide test only asserts text in the skill. |
| R-14 | 2 | 3 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",8499] | resolved | resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | The unreadable-role test uses malformed TOML, so the parser also rejects the fixture if it can be read. |
| R-15 | 2 | 3 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",924] | resolved | resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | The deep-flag test compares text in the skill and never exercises the controller's choice to start a reader. |
| R-16 | 2 | 3 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py",704] | resolved | resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | The checkout comparison misses staged changes if the worktree bytes stay fixed and Git continues reporting both staged and unstaged edits. |
| R-17 | 2 | 3 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py",103] | resolved | resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | A structurally invalid baseline whose digest matches can raise an uncaught KeyError or TypeError without identifying the snapshot path. |
| R-18 | 2 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Both files carry the same name, description and body"] | resolved | resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'Both files carry the same name, description and body' is PARTIAL: Both renderers use the same entry and instruction function, and the tests cover the paired output and both budgets. No recorded test changes the review-scope description and checks both outputs. |
| R-19 | 2 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Codex checks the roles and the handoff directory"] |  | reopened from resolved: resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'Codex checks the roles and the handoff directory' is PARTIAL: The unreadable role case is masked by malformed TOML. The directory error tests prove helper failures but no recorded controller run tests dispatch refusal. |
| R-20 | 2 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Codex checks each expected report before merge"] |  | reopened from resolved: resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'Codex checks each expected report before merge' is PARTIAL: The checker and merge assertions do not exercise dispatch of exactly one repair, refusal after failed repair, or no repair for a valid partial result. |
| R-21 | 2 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Codex detects checkout changes during review"] |  | regressed from fixed 70ee8e88e8c4c46726f1b6765cb38d3211d5581f | 4 |  |  | the requirement 'Codex detects checkout changes during review' is PARTIAL: “A changed commit, Git status, tracked diff or nonignored untracked file content SHALL stop the round.” A file with staged and unstaged changes whose worktree bytes stay fixed can have its staged content replaced without changing the combined HEAD diff or the MM status. The comparison also gives a traceback for invalid stored JSON whose digest matches. |
| R-22 | 2 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The controller runs in the session and reads only checked files"] |  | reopened from resolved: resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'The controller runs in the session and reads only checked files' is PARTIAL: The live run records model-driven dispatch and queue behavior. It does not establish the delivered fit path or the complete verification log. The prior-step prompt fixture does not test all initial prompt fields. |
| R-23 | 2 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Each lens argues one case"] |  | regressed from fixed 70ee8e88e8c4c46726f1b6765cb38d3211d5581f | 4 |  |  | the requirement 'Each lens argues one case' is PARTIAL: No recorded fixture exercises either the wrong-phase return or the fit reviewer's production of a collapse object. |
| R-24 | 2 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A deep review adds one pass from another model family"] |  | reopened from resolved: resolved in round 3 from fixed ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'A deep review adds one pass from another model family' is PARTIAL: The converter and merge runs prove family rejection, default acceptance and merge behavior. No recorded run establishes actual dispatch with the flag or the lack of dispatch without it. |
| R-25 | 3 | 4 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py",173] | resolved | resolved in round 4 from fixed 93fce4b4654c08a88537c2656eb89d33dc778354 | 3 |  |  | The strict checkout snapshot can miss edits to an untracked file whose undecodable filename bytes collide with another file's decoded name. |
| R-26 | 4 | 5 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: Each lens argues one case"],"Each agent file SHALL name the phase it serves, the checks that belong to `spec_check.py` and that it must not repeat"] | resolved | resolved in round 5 from fixed 70ee8e88e8c4c46726f1b6765cb38d3211d5581f | 4 |  |  | The implementation reviewer’s instructions omit which checks are reserved for spec_check.py. Rendering osr-verify carries that omission into both role files. |
| R-27 | 5 | 5 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py",703] |  |  |  |  |  | A staged rename from a filename beginning with “?? ” can stop an unchanged dirty checkout before dispatch. The second pathname of the rename record is treated as an untracked entry, and the code tries to read a file that was moved. |
| R-28 | 5 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate says in Codex where the review runs"] |  |  |  |  |  | the requirement 'The gate says in Codex where the review runs' is PARTIAL: The missing-review test compares both reasons. The broken-schema test runs Claude Code only, so it does not prove equality of the fail-closed reason for Codex. |

## Reviewed files

| path | content | patch |
|---|---|---|
| README.md | 0f8deb35012cea1a1da9aec77220bddd9ba558df | sha256:89655abe04a5c4d68634a271dc8f3c66309663c744b4a8395dd4bea5276054ee |
| agents/agents.yaml | 85028a619e803813f9d30d59cc84c42fad9f9b4c | sha256:5e287c46e4cc25c51ef5bd037cc2360bb383383b6993ab7e8f2c80cccc86ce3b |
| agents/bodies/osr-common.md | e808e892a97923f6233e6cbb431d823c0563625b | sha256:204787b06046837107fb1c96762a6b19b2a9cd852665b3c5028bbe93d683f92f |
| agents/bodies/osr-plan-edges.md | 9aebeda67614866b055921b81763835f9e63d0a8 | sha256:9714349427ed89cc406e450e28eec09d8127fef1d5e6b8b90756f45917e8cbe5 |
| agents/bodies/osr-plan-fit.md | 22655c03d2d97dab356d4170099ee765032bae92 | sha256:3a5facebcf199ca6f07d1ab20e939e0d6f058c19c4ab8d57db2156e8a10de5a5 |
| agents/bodies/osr-verify.md | 026317aca2fdf2c6b7838477bc7fe91fdd85e70a | sha256:ff2eef74c5c845ac28f8c64cdaf1a828af2a6d1bc2dd5f93a8c0948197747f24 |
| evals/README.md | f0936daa92b8551fd40ffd66fae597d6ad61f8b6 | sha256:9c67d2799cbe3a1b6205f3563cb7ed521cc8d4ab18a62f7ca74d13af7a22fdc6 |
| evals/osr-controller-queue/graders/dispatch.md | 081e9777d03529ff07ab18efb3250c0e40228b7f | sha256:37f07ad818cd31a27623cae291f247738ac1242c697cfa016d8695d20854ba16 |
| evals/osr-controller-queue/prompt.md | 53cd6186d8fa7fa6fae1092acab2ed8be9a33296 | sha256:8d7979bcac8972c8f3027aba6d78267039029527c9b397844cadf559afb1042a |
| evals/osr-controller-stop/graders/refusal.md | 580386e384c6b5fa60b0624adc4f23199adbe710 | sha256:d0ea3ae992ee9a050e67102fe9b587d1ad6a32b8d8aac4ea0d906164825628f6 |
| evals/osr-controller-stop/prompt.md | 002c04d402685efb2720a884852d83c5ec867774 | sha256:a269ba87bd9e5e634007eea45a186cf772d520d5bac365c21eb53f7c2ec1ecca |
| evals/osr-plan-fit-duplicate-export/case.yaml | 651c449321e40f22f645a58ebe50a9f7a4cd3443 | sha256:3b0dff0ffbf424621a7d6a71d2fa2e178cd94f1271066e131c295ee87f3eecb3 |
| evals/osr-plan-fit-duplicate-export/fixture.py | 33ea6181fa4e1e91c9eaeda9a845baf8c47169c6 | sha256:883fc64e99d408f85068c9cf7d8145e8255a4213463caec6ff1194139ff11dcb |
| evals/osr-plan-fit-duplicate-export/fixture.sh | cfd10791950adce6f7d57aa0addc0c0ba06e63f1 | sha256:97ac206fc0343503308374135dd4030aaa9345c63ecdacfe87267fff96350a78 |
| evals/osr-plan-fit-duplicate-export/graders/agent-ran.md | e9c97267758bb1f271bc32191574b0631b83c3f4 | sha256:c91f130198e778f5504d296862d24cddde6bc31e0db7d84cdccffe74753e6a31 |
| evals/osr-plan-fit-duplicate-export/graders/collapse.md | 416d219db2897e2d5cb49c46101b4ed37958a821 | sha256:ea6f0e2654c0afdac24b870ca276d0d7f97a6b6497bbfed757b5c53c29bfba46 |
| evals/osr-plan-fit-duplicate-export/graders/report-complete.md | 2cef205b7c057fded1fc0aed8871aeacd5b886d0 | sha256:296d77fe3509b86533e5821f1e95712d4941d880d8c494edb19a270f27dd89ab |
| evals/osr-plan-fit-duplicate-export/prompt.md | c0276fb72ea190735c739caf85e5118d920aa001 | sha256:e62d934271fcf33c1bc14e56ca410dc076e822c7c29bdc3cd0617fb0cd8101ac |
| openspec/changes/codex-openspec-review/.openspec.yaml | c79a9e6e2de4cbd3ad7729a40f1b49862038dff6 |  |
| openspec/changes/codex-openspec-review/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/codex-openspec-review/codex-run.md | a74c6f8059fbc1ccfea0f1be787bda3a6916d305 |  |
| openspec/changes/codex-openspec-review/design.md | ec61f1e1fea585db3b62be7cc5d89e777e050683 |  |
| openspec/changes/codex-openspec-review/explore.md | 77e4603479b26e9cb8761d5564e09cd89876ab4a |  |
| openspec/changes/codex-openspec-review/proposal.md | fa5e2a1abfedc6ef98f1f754be108a35267b53fc |  |
| openspec/changes/codex-openspec-review/specs/agent-definitions/spec.md | 70c9317062c7339fa69e1a76e5cbadc368e61b90 |  |
| openspec/changes/codex-openspec-review/specs/openspec-review/spec.md | 2921cd6b808d2cfb6e0ac8d6654ad0e82a139cf6 |  |
| openspec/changes/codex-openspec-review/tasks.md | sha256:208b57d1414cb7b28d0beb56a90e0ea72c56a9df4ce7c7481cf566a76a724072 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | ec830743930594f89be720768374d220de91650a | sha256:204787b06046837107fb1c96762a6b19b2a9cd852665b3c5028bbe93d683f92f |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | 4c739bdae6a0ef4622e1cb52c71e2f1c8c46022e | sha256:b569dfbe762afefb7a0ce52eadd7fdbf4e7c11618bc3d57a7c9a2aba37b6be2a |
| plugins/sb-agent-skills/agents/osr-plan-fit.md | e1fc2d21001fd2edd151479ef1377ee3a2350db6 | sha256:b2bf1c8ee63f2d336a96e81e60a42abddac530554f0bb5958f2a7df871b9a637 |
| plugins/sb-agent-skills/agents/osr-verify.md | a9cfebd0acaf167da61cb666b9094803356c3df3 | sha256:67d564d586076e618713a4c6db1b49d3117a3c53921d3baf262b8043db3ca317 |
| plugins/sb-agent-skills/codex-agents/osr-plan-approach.toml | f34353ff0a910c01dc7f2b5985d4e6e697b2c97c | sha256:b4e045acf5fa298050221eeb6a78bc7fe3f35ae8f06a1b555ba94d0d74cceefd |
| plugins/sb-agent-skills/codex-agents/osr-plan-edges.toml | 7c3484788dcb1e9b0a28fb4de6757be95742392d | sha256:18304efedfb0dc929ef5df2b6ba95a1cee5b3097eddf719a34bd342274a44aad |
| plugins/sb-agent-skills/codex-agents/osr-plan-fit.toml | 986654568f2bbbd4072733d37f45956c56698a22 | sha256:a05755af77457ecdab86f1e7fd63f3bd7b7819c69495de987db81c5e4ab94b5a |
| plugins/sb-agent-skills/codex-agents/osr-verify.toml | f413ab39d2010e67537c7a44e79c288af88dbe03 | sha256:6edef00275fb1bf5f9b05bb25f7681fb6586b5430f93b82f2826dcb23ee08d90 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 1eb96b310ce9d47286f20cd72ddbdbed5890cf07 | sha256:fd35861c5981c18dd38749dd1af5457943762be2e1ed9f577e1fad9d96df7472 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py | 6f4c4b967adc74bb299716c38c3a250fa8257fec | sha256:316e8ff057a8cb46f930dee220dadc0e1c3713079d35707e95fe367dec2e4891 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | c7ece9ade2e1f06ad25a86d58700098a24565aaf | sha256:c251b70580d29d819518abbee306b70300a4aad1964cf33b1f1b7a081fa336e1 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 1a235f00eb6409ddf21f08ae9f1ab53d0bad1642 | sha256:3dce680b25b26879458839ab117bb76f9f334da9476c866b6f2b4cc25d1cee70 |
| plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py | d74e7855a1fe85e47966c0aa008d1cfb2716d299 | sha256:c13eaccafef17f3e406c223f981601ff7d22b796a1487d6d057a05f36910bfcc |
| scripts/eval_cases.py | 7288baa5616a181f3d672b05fe9e733f1406cb66 | sha256:8a7864d89d8571ae461ae78d805c25b5363ce09fdb4cce5cb200cb2c9f92a011 |
| scripts/render_agents.py | 7feb715edcc588d166e401dda33d23c68a081366 | sha256:e31414a37b422b11c679a285fd9bcd689f87e21a0d3e07fa40f9fc2cc3d70cb3 |
| tests/fixtures/evals/bin/osr_plan_fixture.py | b5ff87d16fbe8abeddcc91fff3f9607f07f83a3f | sha256:efd80c1082fb19817f0fdbe58185357441d0f1a7f7c476322319b9e3ad6f2804 |
| tests/test_agent_definitions.py | 7e247b1a918420439d84165d751a4e614060e5e5 | sha256:f7c9fb55cc4687b7741b38643b9243ead2e9bb79e29a4f37fff58940edb9a275 |
| tests/test_openspec_review.py | 386b0e1abbf9a40876911ea861bf9972fdddcee9 | sha256:13ffc35d4e0fb406fe64226223cf3ca2d99acfa00d9bdbe2d0dbb245e71df592 |
| tests/test_suite_agents.py | 4ec79ad8fa5d31c3eaa25d9c83119d8da1f395da | sha256:cac39006617c0bfdda3f0d88532402b7efaf11e32071d16338b328b21ef70987 |

## Plan review (2026-12-22)

Verdict approve-with-notes at head 65970dbb1d46e22e78acd87939388ec57f93c10b.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-edges | should-fix | in-change | I3 names codex_review.py as the place that stops the round after a checkout change, but that script only reports. No task ties the merge to its result, so a skipped or ignored comparison still lets review_merge.py write review.md. The suite review puts the same comparison inside its merge. | design.md > D4: Detect changes in the checkout — "Report the differences or a read failure and stop." | In task 2.2, say that the comparison exits nonzero for a difference and for a failed snapshot, and test both exit codes. In task 3.1, give the Codex merge as one shell command that runs the comparison first and the merge only after exit 0, and add that statement to a read check of SKILL.md. |  |  | unmet-requirement |
| R-2 | plan-edges | should-fix | in-change | In Codex the fit role finds its rulebook only through the new prompt line, but no task makes a script refuse a fit prompt without that line. The prior step checks three keys only, so the role can start with no rulebook and still return a valid ok report. | design.md > D3: Use the expected files as the review inputs — "Give the fit role a separate absolute rulebook path, independent of the optional repository rows." | In task 3.1, make the prior step refuse a plan pass whose osr-plan-fit prompt has no rulebook line, an empty value, a relative path or a path that is no file. Add these four cases to PromptFileTests in tests/test_openspec_review.py, and tell the role to stop with a blocked status when the file is unreadable. |  |  | unmet-requirement |
| R-3 | plan-edges | should-fix | in-change | Task 2.1 proves only that the preflight passes or stops. Its scenarios also promise the name of the role, the copy step, a warning for a local model, an unchanged user file and the name of the failing directory. A preflight that exits 1 with no text would pass the planned tests. | tasks.md > 2. Prepare and protect the round — "matching files and model or effort overrides pass, bad files and failed directory operations stop dispatch" | In task 2.1, assert the output too: role name, both paths and the copy step for a missing, unreadable, malformed and differing file; a warning and equal bytes of the user's file for an override; the directory path for a failed create, write and removal. Include one differing field that is not the instructions, such as an added sandbox_mode. |  |  | unmet-requirement |
| R-4 | plan-edges | should-fix | in-change | The handoff directory must be private, new and outside the checkout, but no planned test checks any of the three. The skill uses a fixed name for each round, so a second try at the same head can meet the old directory with its old reports, and the checker accepts such a report. | design.md > D2: Resolve the roles and test the directory before dispatch — "In a new round use a fresh owner-only temporary directory outside the checkout." | In task 2.1, let the preflight create the directory and add three cases to CodexReviewTests: the mode is 0700 under a permissive umask, an existing directory with an old osr-*.json is refused or not reused, and a temporary directory inside the checkout is refused. |  |  | unmet-requirement |
| R-5 | plan-edges | should-fix | in-change | ped-5: Task 2.2 tests a Git failure, but not the other ways in which a snapshot fails. worktree_state reads each untracked file with no guard, so an unreadable file raises PermissionError and not ReaderError. The stored first snapshot can also be missing or malformed at the comparison.; ped-7: The comparison does not see an edit inside an untracked nested repository or worktree, because Git reports the directory as one entry and its hash is empty. An edit inside a submodule that was already dirty is also not seen. Not covered lists neither case. | plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py:443 — "untracked[entry[3:]] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ''" | ped-5: In task 2.2, add three cases to CodexReviewTests: an untracked file with mode 000, a missing snapshot file and a snapshot file that is no valid JSON. Each one must exit nonzero with one line that names the path, and with no traceback.; ped-7: Add nested repositories, nested worktrees and dirty submodules to the first item of Not covered in design.md, or hash their content in worktree_state. |  |  | unmet-requirement |
| R-6 | plan-edges | should-fix | in-change | Task 3.2 is the only proof of the slot queue and of the Codex role selection, but its verification reads SKILL.md only. The planned eval cases run through the Claude Code eval command, so they cannot start a Codex role, and the run on an isolated install leaves no record. The task can pass with the Codex flow broken. | tasks.md > 3. Run and validate the review — "Add eval coverage for role selection, a queued verify batch, a missing role and one failed repair" | In task 3.2, extend the read check of SKILL.md to these statements: start only the batches that fit, start the next one when a role ends, expect one numbered report for each batch, use the bare role names. Also name the file that records the Codex run of the isolated install with its three batches and two slots. |  |  | false-test |
| R-8 | plan-edges,plan-fit | should-fix | in-change | pfi-2: The preflight must locate the personal agents directory, but D2 does not name the Codex home rule that second_reader.py already has, which honors CODEX_HOME.; ped-8: Codex picks a role by its name field and not by its file name. If a second file in the personal agents directory holds the same name, the preflight can pass on the current file while Codex starts the other one. Not covered lists only project overrides and a central role service. | design.md > D2: Resolve the roles and test the directory before dispatch — "Compare only those roles with their installed counterparts in the personal agents directory." | pfi-2: Name in D2 that the preflight finds the agents directory under the Codex home that codex_config() of second_reader.py resolves (codex_review.py already loads that module), so a set CODEX_HOME is honored.; ped-8: In task 2.1, make the preflight read the name field of each TOML file in the agents directory and refuse a required name that two files hold, with one test case. Otherwise list the case in Not covered. |  |  | wrong-behaviour |
| R-7 | plan-fit | should-fix | deviates-design | D4 reuses the second reader's checkout comparison and does not name the hardened one in suite_review.py, which openspec-review already loads. The chosen one lets a diff driver or textconv filter shape the hashed diff. | design.md > D4: Detect changes in the checkout — "Expose the existing second reader's `worktree_state` and `worktree_changes` through a plugin-relative import"; scope basis: proposal.md > Impact — "It reuses the checkout comparison from the second reader." | In D4 and Reuse, take worktree_state and worktree_changes from suite_review.py through the load_module call openspec_review_lib.py already makes, or give the second reader's copy the same --no-ext-diff and --no-textconv flags and say why it is the one to use. |  |  | unmet-requirement |
| R-9 | plan-edges | suggestion | in-change | If a verify batch first writes osr-verify.json and then repairs it with the right numbered file, the unnumbered file stays in the directory. The merge then refuses the complete set of valid reports. The design covers only the batch that never supplies its numbered report. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:306 — "raise Refusal('osr-verify.json sits beside batch envelopes: remove it, or the batch envelopes, and run the merge again')" | In D3, say that the controller moves a stray unnumbered report out of the handoff directory once every numbered report passes, and add that statement to the read check of SKILL.md in task 3.2. |  |  |  |
| R-10 | plan-edges | suggestion | in-change | The design does not say which directory the preflight reads when CODEX_HOME is set. The second reader honours that variable, and the README names the default directory only. A preflight on the fixed default can stop a good setup or accept a stale role. | plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py:162 — "return Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'config.toml'" | In D2, resolve the agents directory from CODEX_HOME with the default under the home directory, as second_reader.py does. Add a case for the variable set, unset and empty to CodexReviewTests, and name the variable in the README step. |  |  |  |

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
