---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-22T02:04:47+00:00
head: b73c51307076c21328d7b6c4d5c2bf5a0d39716b
round: 2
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
| R-11 | verify | blocker | in-change | The changed inventory test counts YAML blocks with a test helper. It passes even if the generator emits no agent files. | tests/test_agent_definitions.py:43 — "def test_the_numbers_of_agent_files(self):" | Generate the file set and assert the Claude Code and Codex output inventories. |  |  | false-test |
| R-12 | verify | blocker | in-change | ver-1.2: The changed fit-role test checks for words in the rendered instructions. It passes if the role ignores the fit rulebook path.; ver-2.3: The changed fit reviewer test asserts only text in the generated role and its rulebook. | tests/test_suite_agents.py:186 — "self.assertIn('`fit rulebook:` line first', text)" | ver-1.2: Replace the text assertion with a read check in tasks.md. Use a recorded role run to establish its behavior.; ver-2.3: Replace the text test with a read check in tasks.md and exercise fit prompt handling in a recorded fixture. |  |  | false-test |
| R-13 | verify | blocker | in-change | ver-1.3: The changed decide test checks an example command in the skill text. It passes if the controller never calls the decide command.; ver-2.4: The changed decide test only asserts text in the skill. | tests/test_suite_agents.py:345 — "self.assertIn('review_merge.py" decide --change-root', section)" | ver-1.3: Replace the text assertion with a read check in tasks.md.; ver-2.4: Replace the text assertion with a read check in tasks.md. Exercise the decide command for the recommendation behavior. |  |  | false-test |
| R-14 | verify | blocker | in-change | The unreadable-role test uses malformed TOML, so the parser also rejects the fixture if it can be read. | tests/test_openspec_review.py:8499 — "original.replace('developer_instructions', 'old_instructions'), 'unreadable'):" | Use a byte-for-byte valid registration and force its read to raise PermissionError. Assert the role, paths and copy instruction. |  |  | false-test |
| R-15 | verify | blocker | in-change | The deep-flag test compares text in the skill and never exercises the controller's choice to start a reader. | tests/test_openspec_review.py:924 — "skill = ' '.join((SCRIPTS.parent / 'SKILL.md').read_text().split())" | Replace the text test with a read check in tasks.md and record a fixture run with and without the flag. |  |  | false-test |
| R-16 | verify | blocker | in-change | The checkout comparison misses staged changes if the worktree bytes stay fixed and Git continues reporting both staged and unstaged edits. | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:704 — "diff = hashlib.sha256(git(root, 'diff', 'HEAD', '--binary', '--no-ext-diff', '--no-textconv'," | Capture the staged and unstaged tracked diffs independently in the shared worktree comparison. |  |  | wrong-behaviour |
| R-18 | verify | blocker | in-change | the requirement 'Both files carry the same name, description and body' is PARTIAL: Both renderers use the same entry and instruction function, and the tests cover the paired output and both budgets. No recorded test changes the review-scope description and checks both outputs. | review > requirement — "Both files carry the same name, description and body" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-19 | verify | blocker | in-change | the requirement 'Codex checks the roles and the handoff directory' is PARTIAL: The unreadable role case is masked by malformed TOML. The directory error tests prove helper failures but no recorded controller run tests dispatch refusal. | review > requirement — "Codex checks the roles and the handoff directory" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-20 | verify | blocker | in-change | the requirement 'Codex checks each expected report before merge' is PARTIAL: The checker and merge assertions do not exercise dispatch of exactly one repair, refusal after failed repair, or no repair for a valid partial result. | review > requirement — "Codex checks each expected report before merge" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-21 | verify | blocker | in-change | the requirement 'Codex detects checkout changes during review' is PARTIAL: “A changed commit, Git status, tracked diff or nonignored untracked file content SHALL stop the round.” A file with staged and unstaged changes whose worktree bytes stay fixed can have its staged content replaced without changing the combined HEAD diff or the MM status. The comparison also gives a traceback for invalid stored JSON whose digest matches. | review > requirement — "Codex detects checkout changes during review" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-22 | verify | blocker | in-change | the requirement 'The controller runs in the session and reads only checked files' is PARTIAL: The live run records model-driven dispatch and queue behavior. It does not establish the delivered fit path or the complete verification log. The prior-step prompt fixture does not test all initial prompt fields. | review > requirement — "The controller runs in the session and reads only checked files" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-23 | verify | blocker | in-change | the requirement 'Each lens argues one case' is PARTIAL: No recorded fixture exercises either the wrong-phase return or the fit reviewer's production of a collapse object. | review > requirement — "Each lens argues one case" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-24 | verify | blocker | in-change | the requirement 'A deep review adds one pass from another model family' is PARTIAL: The converter and merge runs prove family rejection, default acceptance and merge behavior. No recorded run establishes actual dispatch with the flag or the lack of dispatch without it. | review > requirement — "A deep review adds one pass from another model family" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-17 | verify | should-fix | in-change | A structurally invalid baseline whose digest matches can raise an uncaught KeyError or TypeError without identifying the snapshot path. | plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py:103 — "changes = suite.worktree_changes(json.loads(data), state)" | Validate the decoded baseline shape and report parsing or schema failures with the snapshot path. |  |  | wrong-behaviour |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 65970dbb1d46e22e78acd87939388ec57f93c10b | 1db90df6bd19a6d9b53251190dec523960b45ef4bc61dafb5663a85b1f147720 | d0e4938f900b | approve-with-notes | 10 | 0 | 0 | 0 |  |
| 2 | implementation | pass | b73c51307076c21328d7b6c4d5c2bf5a0d39716b | 609080580d6d65ecd73930c5b06f647314344f440193520643fad7edd5a2e111 | d0e4938f900b | changes-requested | 14 | 0 | 0 | 10 |  |

## Judge

judge: 0 questions, 0.000 USD, stopped: --no-judge

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| Both files carry the same name, description and body | PARTIAL | scripts/render_agents.py:85 — "lines = ['---', f'name: {name}', f'description: {text(entry["description"])}']"; scripts/render_agents.py:104 — "lines = [f'name = {text(name)}', f'description = {text(entry["description"])}']"; scripts/render_agents.py:78 — "body += f'\\n\\nYour turn limit is {turns}. Your stop turn is {turns - STOP_MARGIN}.'"; tests/test_agent_definitions.py:98 — "self.assertEqual((front['description'], other['description']), (entry['description'],) * 2)"; tests/test_agent_definitions.py:114 — "self.assertTrue(body.endswith(f'Your turn limit is {turns}. Your stop turn is {turns - 15}.\\n'))"; tests/test_agent_definitions.py:123 — "self.assertEqual(set(codex(name)) & CLAUDE_ONLY, set())" | Both renderers use the same entry and instruction function, and the tests cover the paired output and both budgets. No recorded test changes the review-scope description and checks both outputs. | 2 |
| Codex checks the roles and the handoff directory | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py:31 — "directory = Path(tempfile.mkdtemp(prefix='openspec-review-', dir=parent))"; plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py:64 — "Back up local edits, copy {source} to {target} and start a new session."; tests/test_openspec_review.py:8507 — "for word in ('osr-verify', str(self.source), str(self.target), 'copy'):"; tests/test_openspec_review.py:8595 — "self.assertEqual(first.stat().st_mode & 0o777, 0o700)" | The unreadable role case is masked by malformed TOML. The directory error tests prove helper failures but no recorded controller run tests dispatch refusal. | 2 |
| Codex checks each expected report before merge | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/SKILL.md:396 — "a missing file, give that role its assignment and checker diagnostics once."; tests/test_openspec_review.py:4700 — "self.assertEqual(run_check(path, self.change, *expected).returncode, 1)"; tests/test_openspec_review.py:4705 — "self.assertEqual(self.front()['lenses']['verify'], 'partial')" | The checker and merge assertions do not exercise dispatch of exactly one repair, refusal after failed repair, or no repair for a valid partial result. | 2 |
| Codex detects checkout changes during review | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py:103 — "changes = suite.worktree_changes(json.loads(data), state)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:704 — "diff = hashlib.sha256(git(root, 'diff', 'HEAD', '--binary', '--no-ext-diff', '--no-textconv',"; tests/test_openspec_review.py:8569 — "self.assertEqual(path.read_text(), 'second')" | “A changed commit, Git status, tracked diff or nonignored untracked file content SHALL stop the round.” A file with staged and unstaged changes whose worktree bytes stay fixed can have its staged content replaced without changing the combined HEAD diff or the MM status. The comparison also gives a traceback for invalid stored JSON whose digest matches. | 2 |
| The controller runs in the session and reads only checked files | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/SKILL.md:285 — "In Codex start only as many roles as there are free slots."; plugins/sb-agent-skills/skills/openspec-review/SKILL.md:478 — "You are the only test runner. No agent runs a test."; tests/test_openspec_review.py:3081 — "self.assertEqual(phase(), 'implementation')"; openspec/changes/codex-openspec-review/codex-run.md:10 — "roles, waited for a completion and started the third." | The live run records model-driven dispatch and queue behavior. It does not establish the delivered fit path or the complete verification log. The prior-step prompt fixture does not test all initial prompt fields. | 2 |
| Each lens argues one case | PARTIAL | agents/bodies/osr-common.md:6 — "If the phase is not your phase, write an envelope with `status: not-applicable`, empty `findings` and empty `matrix`, th"; tests/test_agent_definitions.py:107 — "self.assertEqual((role['model'], role['model_reasoning_effort']), ('gpt-6.2-sol', 'medium'))"; tests/test_openspec_review.py:1761 — "mutate('collapse', lambda d: d['findings'][0].pop('collapse'))," | No recorded fixture exercises either the wrong-phase return or the fit reviewer's production of a collapse object. | 2 |
| The plan agents have fixed models and tools | MET | agents/agents.yaml:136 — "model: opus"; agents/agents.yaml:122 — "model: sonnet"; agents/agents.yaml:139 — "tools: [Read, Grep, Glob, Write, Bash]"; scripts/render_agents.py:91 — "lines.append(f'tools: {", ".join(value)}')"; tests/test_suite_agents.py:143 — "self.assertEqual((front['model'], front['effort'], front['maxTurns']), (model, effort, 60))"; tests/test_suite_agents.py:144 — "self.assertEqual({tool.strip() for tool in front['tools'].split(',')}, tools)" |  | 2 |
| A deep review adds one pass from another model family | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/SKILL.md:338 — "Run a deep pass only when the operator gives `--deep`."; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:2326 — "if reader != other or not DEEP_FAMILIES[other].match(model):"; tests/test_openspec_review.py:8935 — "['ok'] * 4)"; tests/test_openspec_review.py:8967 — "self.assertFalse(target.exists())" | The converter and merge runs prove family rejection, default acceptance and merge behavior. No recorded run establishes actual dispatch with the flag or the lack of dispatch without it. | 2 |
| The gate says in Codex where the review runs | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:564 — "parser.parse_args(argv)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:580 — "reason = f'openspec review gate failed closed:"; tests/test_openspec_review.py:7041 — "self.assertEqual(codex, claude)"; tests/test_openspec_review.py:8099 — "self.assertEqual(codex.stdout, lib_broken.stdout, codex.stderr)" |  | 2 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| Rendered pair matches | tests/test_agent_definitions.py: GeneratedFileTests::test_pairs_carry_the_same_name_description_and_body | covered | pass | 2 |
| A description changes in one place |  | missing | not-run | 2 |
| A shared reviewer saves progress on the same turns | tests/test_agent_definitions.py: GeneratedFileTests::test_codex_reviewers_share_the_turn_budget; tests/test_agent_definitions.py: GeneratedFileTests::test_each_file_holds_only_its_own_settings | covered | pass | 2 |
| The limit changes | tests/test_agent_definitions.py: GeneratedFileTests::test_codex_reviewers_share_the_turn_budget | covered | pass | 2 |
| A fresh installation | tests/test_openspec_review.py: CodexReviewTests.test_fresh_private_directory; tests/test_openspec_review.py: CodexReviewTests.test_home_overrides_and_duplicates | covered | pass | 2 |
| A role needs registration | tests/test_openspec_review.py: CodexReviewTests.test_preflight_refuses_invalid_inputs | partial | pass | 2 |
| A local model choice | tests/test_openspec_review.py: CodexReviewTests.test_home_overrides_and_duplicates | covered | pass | 2 |
| A directory cannot take reports | tests/test_openspec_review.py: CodexReviewTests.test_directory_errors_name_the_path | partial | pass | 2 |
| A round with no agents | tests/test_openspec_review.py: CodexReviewTests.test_preflight_refuses_invalid_inputs; tests/test_openspec_review.py: PromptFileTests.test_a_check_round_needs_no_prompt_file | covered | pass | 2 |
| A reviewer repairs a report | tests/test_openspec_review.py: VerifyTests.test_repaired_batch_and_valid_partial | partial | pass | 2 |
| A batch never supplies its own report | tests/test_openspec_review.py: VerifyTests.test_no_unnumbered_substitute_after_a_failed_repair | partial | pass | 2 |
| A valid partial report | tests/test_openspec_review.py: VerifyTests.test_repaired_batch_and_valid_partial | partial | pass | 2 |
| An unchanged dirty checkout | tests/test_openspec_review.py: CodexReviewTests.test_dirty_checkout_changes | covered | pass | 2 |
| A file already had edits | tests/test_openspec_review.py: CodexReviewTests.test_dirty_checkout_changes | partial | pass | 2 |
| Git cannot report a state | tests/test_openspec_review.py: CodexReviewTests.test_dirty_checkout_changes; tests/test_openspec_review.py: CodexReviewTests.test_unreadable_file_and_invalid_snapshots | partial | pass | 2 |
| Phase from the diff | tests/test_openspec_review.py: MergeTests.test_phase_comes_from_the_diff | covered | pass | 2 |
| Prompts carry paths only | tests/test_openspec_review.py: PlanPassTests.test_plan_prompts_carry_paths_only | partial | pass | 2 |
| The controller is the only test runner | openspec/changes/codex-openspec-review/codex-run.md: Codex integration run | partial | not-run | 2 |
| Prompt files | tests/test_openspec_review.py: PlanPassTests.test_plan_prompts_carry_paths_only | covered | pass | 2 |
| Codex selects the reviewers | openspec/changes/codex-openspec-review/codex-run.md: CSV export plan fixture; tests/test_openspec_review.py: PromptFileTests.test_fit_needs_an_absolute_rulebook_file | partial | not-run | 2 |
| Codex has fewer slots than verify batches | openspec/changes/codex-openspec-review/codex-run.md: three-batch integration fixture | partial | not-run | 2 |
| Wrong phase |  | missing | not-run | 2 |
| Model tiers | tests/test_openspec_review.py: AgentContractTests.test_model_tiers; tests/test_agent_definitions.py: GeneratedFileTests.test_the_agent_files_are_current | covered | pass | 2 |
| Duplication needs a collapse | tests/test_openspec_review.py: CheckerTests.test_rejected_envelopes_name_the_rule | partial | pass | 2 |
| Codex roles | tests/test_agent_definitions.py: GeneratedFileTests.test_codex_reviewers_share_the_turn_budget | covered | pass | 2 |
| Models and tools | tests/test_suite_agents.py: SuiteAgentTemplateTests.test_plan_models_tools | covered | pass | 2 |
| A deep plan pass | tests/test_openspec_review.py: DeepTests.test_deep_pass | partial | pass | 2 |
| No flag | tests/test_openspec_review.py: DeepTests.test_no_deep_no_lens | partial | pass | 2 |
| Codex requests a deep review | tests/test_openspec_review.py: DeepTests.test_deep_other_family; tests/test_openspec_review.py: DeepTests.test_deep_pass | covered | pass | 2 |
| A reader from the same family | tests/test_openspec_review.py: DeepTests.test_deep_other_family | covered | pass | 2 |
| An existing call without a harness | tests/test_openspec_review.py: DeepTests.test_deep_pass | covered | pass | 2 |
| A missing review in Codex | tests/test_openspec_review.py: GateTests.test_a_reason_with_the_review_command_is_the_same_in_codex | covered | pass | 2 |
| A missing review in Claude Code | tests/test_openspec_review.py: GateTests.test_a_reason_with_the_review_command_is_the_same_in_codex | covered | pass | 2 |
| A reason with no review command | tests/test_openspec_review.py: GateTests.test_a_broken_schema_beside_the_gate_denies | covered | pass | 2 |

### Not run

- A description changes in one place: The tests use the current YAML description and current generated files. A renderer that hardcodes the current review-scope description still passes.
- The controller is the only test runner: The run records initial and individual tests, but does not establish the full logging and reviewer tool behavior.
- Codex selects the reviewers: The live fixture dispatches all three roles. The script tests validate path shape, but the record does not show the active fit rulebook path delivered separately from repository rules.
- Codex has fewer slots than verify batches: The recorded live run exercises the model-driven queue and three numbered reports.
- Wrong phase: No recorded run starts the fit reviewer with phase implementation.

## Verification runs

- exit 0: `mise run test tests/test_agent_definitions.py` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::DeepTests` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py` (round 2)
- exit 0: `mise run check` (round 2)
- exit 0: `mise run test tests/test_agent_definitions.py::GeneratedFileTests::test_codex_reviewers_share_the_turn_budget` (round 2)
- exit 0: `mise run test tests/test_agent_definitions.py::GeneratedFileTests::test_each_file_holds_only_its_own_settings` (round 2)
- exit 0: `mise run test tests/test_agent_definitions.py::GeneratedFileTests::test_pairs_carry_the_same_name_description_and_body` (round 2)
- exit 0: `mise run test tests/test_agent_definitions.py::GeneratedFileTests::test_the_agent_files_are_current` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::CheckerTests::test_rejected_envelopes_name_the_rule` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_directory_errors_name_the_path` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_dirty_checkout_changes` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_fresh_private_directory` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_home_overrides_and_duplicates` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_preflight_refuses_invalid_inputs` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::CodexReviewTests::test_unreadable_file_and_invalid_snapshots` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::DeepTests::test_deep_other_family` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::DeepTests::test_deep_pass` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::DeepTests::test_no_deep_no_lens` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_broken_schema_beside_the_gate_denies` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_reason_with_the_review_command_is_the_same_in_codex` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::MergeTests::test_phase_comes_from_the_diff` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PlanPassTests::test_plan_prompts_carry_paths_only` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_a_check_round_needs_no_prompt_file` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::PromptFileTests::test_fit_needs_an_absolute_rulebook_file` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_no_unnumbered_substitute_after_a_failed_repair` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_repaired_batch_and_valid_partial` (round 2)
- exit 0: `mise run test tests/test_suite_agents.py::SuiteAgentTemplateTests::test_plan_models_tools` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::AgentContractTests::test_model_tiers` (round 2)

## Dropped

None.

## Lens notes

- verify: The supplied verification record lists zero failing commands. The dry-run Codex evals were not listed as executed.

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
| R-11 | 2 | 2 | blocker | in-change | false-test | ["path","tests/test_agent_definitions.py",43] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | The changed inventory test counts YAML blocks with a test helper. It passes even if the generator emits no agent files. |
| R-12 | 2 | 2 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",186] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | ver-1.2: The changed fit-role test checks for words in the rendered instructions. It passes if the role ignores the fit rulebook path.; ver-2.3: The changed fit reviewer test asserts only text in the generated role and its rulebook. |
| R-13 | 2 | 2 | blocker | in-change | false-test | ["path","tests/test_suite_agents.py",345] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | ver-1.3: The changed decide test checks an example command in the skill text. It passes if the controller never calls the decide command.; ver-2.4: The changed decide test only asserts text in the skill. |
| R-14 | 2 | 2 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",8499] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | The unreadable-role test uses malformed TOML, so the parser also rejects the fixture if it can be read. |
| R-15 | 2 | 2 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",924] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | The deep-flag test compares text in the skill and never exercises the controller's choice to start a reader. |
| R-16 | 2 | 2 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py",704] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | The checkout comparison misses staged changes if the worktree bytes stay fixed and Git continues reporting both staged and unstaged edits. |
| R-17 | 2 | 2 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py",103] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | A structurally invalid baseline whose digest matches can raise an uncaught KeyError or TypeError without identifying the snapshot path. |
| R-18 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Both files carry the same name, description and body"] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'Both files carry the same name, description and body' is PARTIAL: Both renderers use the same entry and instruction function, and the tests cover the paired output and both budgets. No recorded test changes the review-scope description and checks both outputs. |
| R-19 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Codex checks the roles and the handoff directory"] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'Codex checks the roles and the handoff directory' is PARTIAL: The unreadable role case is masked by malformed TOML. The directory error tests prove helper failures but no recorded controller run tests dispatch refusal. |
| R-20 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Codex checks each expected report before merge"] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'Codex checks each expected report before merge' is PARTIAL: The checker and merge assertions do not exercise dispatch of exactly one repair, refusal after failed repair, or no repair for a valid partial result. |
| R-21 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Codex detects checkout changes during review"] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'Codex detects checkout changes during review' is PARTIAL: “A changed commit, Git status, tracked diff or nonignored untracked file content SHALL stop the round.” A file with staged and unstaged changes whose worktree bytes stay fixed can have its staged content replaced without changing the combined HEAD diff or the MM status. The comparison also gives a traceback for invalid stored JSON whose digest matches. |
| R-22 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The controller runs in the session and reads only checked files"] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'The controller runs in the session and reads only checked files' is PARTIAL: The live run records model-driven dispatch and queue behavior. It does not establish the delivered fit path or the complete verification log. The prior-step prompt fixture does not test all initial prompt fields. |
| R-23 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Each lens argues one case"] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'Each lens argues one case' is PARTIAL: No recorded fixture exercises either the wrong-phase return or the fit reviewer's production of a collapse object. |
| R-24 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A deep review adds one pass from another model family"] | fixed | ba0015d1ac9048fbe59dd5765a124179ad5dfdb7 | 2 |  |  | the requirement 'A deep review adds one pass from another model family' is PARTIAL: The converter and merge runs prove family rejection, default acceptance and merge behavior. No recorded run establishes actual dispatch with the flag or the lack of dispatch without it. |

## Reviewed files

| path | content | patch |
|---|---|---|
| README.md | 0f8deb35012cea1a1da9aec77220bddd9ba558df | sha256:89655abe04a5c4d68634a271dc8f3c66309663c744b4a8395dd4bea5276054ee |
| agents/agents.yaml | 85028a619e803813f9d30d59cc84c42fad9f9b4c | sha256:5e287c46e4cc25c51ef5bd037cc2360bb383383b6993ab7e8f2c80cccc86ce3b |
| agents/bodies/osr-common.md | e808e892a97923f6233e6cbb431d823c0563625b | sha256:204787b06046837107fb1c96762a6b19b2a9cd852665b3c5028bbe93d683f92f |
| agents/bodies/osr-plan-edges.md | 9aebeda67614866b055921b81763835f9e63d0a8 | sha256:9714349427ed89cc406e450e28eec09d8127fef1d5e6b8b90756f45917e8cbe5 |
| agents/bodies/osr-plan-fit.md | 22655c03d2d97dab356d4170099ee765032bae92 | sha256:3a5facebcf199ca6f07d1ab20e939e0d6f058c19c4ab8d57db2156e8a10de5a5 |
| evals/README.md | f0936daa92b8551fd40ffd66fae597d6ad61f8b6 | sha256:9c67d2799cbe3a1b6205f3563cb7ed521cc8d4ab18a62f7ca74d13af7a22fdc6 |
| evals/osr-controller-queue/graders/dispatch.md | 081e9777d03529ff07ab18efb3250c0e40228b7f | sha256:37f07ad818cd31a27623cae291f247738ac1242c697cfa016d8695d20854ba16 |
| evals/osr-controller-queue/prompt.md | 53cd6186d8fa7fa6fae1092acab2ed8be9a33296 | sha256:8d7979bcac8972c8f3027aba6d78267039029527c9b397844cadf559afb1042a |
| evals/osr-controller-stop/graders/refusal.md | 580386e384c6b5fa60b0624adc4f23199adbe710 | sha256:d0ea3ae992ee9a050e67102fe9b587d1ad6a32b8d8aac4ea0d906164825628f6 |
| evals/osr-controller-stop/prompt.md | 002c04d402685efb2720a884852d83c5ec867774 | sha256:a269ba87bd9e5e634007eea45a186cf772d520d5bac365c21eb53f7c2ec1ecca |
| openspec/changes/codex-openspec-review/.openspec.yaml | c79a9e6e2de4cbd3ad7729a40f1b49862038dff6 |  |
| openspec/changes/codex-openspec-review/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/codex-openspec-review/codex-run.md | f6c1b75f75a0658e1e1625f31f9982d14ea54ffe |  |
| openspec/changes/codex-openspec-review/design.md | ec61f1e1fea585db3b62be7cc5d89e777e050683 |  |
| openspec/changes/codex-openspec-review/explore.md | 77e4603479b26e9cb8761d5564e09cd89876ab4a |  |
| openspec/changes/codex-openspec-review/proposal.md | fa5e2a1abfedc6ef98f1f754be108a35267b53fc |  |
| openspec/changes/codex-openspec-review/specs/agent-definitions/spec.md | 70c9317062c7339fa69e1a76e5cbadc368e61b90 |  |
| openspec/changes/codex-openspec-review/specs/openspec-review/spec.md | 2921cd6b808d2cfb6e0ac8d6654ad0e82a139cf6 |  |
| openspec/changes/codex-openspec-review/tasks.md | sha256:a82f57b85921784e622e6924b9ba193b59ad7ccb5611162ccc423ab43165b350 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | ec830743930594f89be720768374d220de91650a | sha256:204787b06046837107fb1c96762a6b19b2a9cd852665b3c5028bbe93d683f92f |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | 4c739bdae6a0ef4622e1cb52c71e2f1c8c46022e | sha256:b569dfbe762afefb7a0ce52eadd7fdbf4e7c11618bc3d57a7c9a2aba37b6be2a |
| plugins/sb-agent-skills/agents/osr-plan-fit.md | e1fc2d21001fd2edd151479ef1377ee3a2350db6 | sha256:b2bf1c8ee63f2d336a96e81e60a42abddac530554f0bb5958f2a7df871b9a637 |
| plugins/sb-agent-skills/agents/osr-verify.md | 0a15e73d7aa7ee1d9bc5a7313741c49ada46d156 | sha256:204787b06046837107fb1c96762a6b19b2a9cd852665b3c5028bbe93d683f92f |
| plugins/sb-agent-skills/codex-agents/osr-plan-approach.toml | f34353ff0a910c01dc7f2b5985d4e6e697b2c97c | sha256:b4e045acf5fa298050221eeb6a78bc7fe3f35ae8f06a1b555ba94d0d74cceefd |
| plugins/sb-agent-skills/codex-agents/osr-plan-edges.toml | 7c3484788dcb1e9b0a28fb4de6757be95742392d | sha256:18304efedfb0dc929ef5df2b6ba95a1cee5b3097eddf719a34bd342274a44aad |
| plugins/sb-agent-skills/codex-agents/osr-plan-fit.toml | 986654568f2bbbd4072733d37f45956c56698a22 | sha256:a05755af77457ecdab86f1e7fd63f3bd7b7819c69495de987db81c5e4ab94b5a |
| plugins/sb-agent-skills/codex-agents/osr-verify.toml | 4fdacb6744a791e724377f1e7079d4eda380b094 | sha256:c6da0b8ed7a82fe2b02396e34c50c84d6ec4acf5a75d1545a4a5afbe033ed765 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 1eb96b310ce9d47286f20cd72ddbdbed5890cf07 | sha256:fd35861c5981c18dd38749dd1af5457943762be2e1ed9f577e1fad9d96df7472 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py | 1f87d61db4ad233cdbb972353cc4e40334a3cc0b | sha256:a894aa555af3ded7712d6299ee6893323ca74e8e1b56610116db1ce1c219f469 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | c7ece9ade2e1f06ad25a86d58700098a24565aaf | sha256:c251b70580d29d819518abbee306b70300a4aad1964cf33b1f1b7a081fa336e1 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 1a235f00eb6409ddf21f08ae9f1ab53d0bad1642 | sha256:3dce680b25b26879458839ab117bb76f9f334da9476c866b6f2b4cc25d1cee70 |
| plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py | f872526eaaf3524e04a044c9177b364c24560217 | sha256:b74b43ce1200cb272ee00a23c50c57eab29007530322c8cd61f8385efba5275b |
| scripts/eval_cases.py | 9f666fafe95021e6acae3d58e0ab31ec54d91e26 | sha256:13dec4f9e07eee82a5bbe629b7a95f9466d739d951c32a9f1ce88fdb72b28369 |
| scripts/render_agents.py | 7feb715edcc588d166e401dda33d23c68a081366 | sha256:e31414a37b422b11c679a285fd9bcd689f87e21a0d3e07fa40f9fc2cc3d70cb3 |
| tests/fixtures/evals/bin/osr_plan_fixture.py | b5ff87d16fbe8abeddcc91fff3f9607f07f83a3f | sha256:efd80c1082fb19817f0fdbe58185357441d0f1a7f7c476322319b9e3ad6f2804 |
| tests/test_agent_definitions.py | 4bc710525e4a648c10d78f4b4cdd682347dcac59 | sha256:22426bf86764084ba563d1384b0e4d7c27ca6475044db85fe8c35a84a5be7d2c |
| tests/test_openspec_review.py | 594a376617a9b38f9bcdfdd287bf13519477442b | sha256:1796803c1ddf8cc73b1244cc0e247f0aa5b5a2c4f14a4fe71cd13d947e7597b9 |
| tests/test_suite_agents.py | 0346adf62d434be1059d63d07f38918e63252d72 | sha256:981bc8d1e64310dd918d31bacf65a6752907e8c9a258d2ae6e6c89606c32ab5c |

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
