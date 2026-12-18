---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-18T20:58:33+00:00
head: 3d9ad7c0162050293295a3fce70afbd5fac06015
round: 7
next_id: 27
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
| R-26 | verify | blocker | in-change | The test for the scenario 'Claude Code CLI review' asserts that the plan names no lint agent, but it runs the plan with --no-judge. The plan then names no lint agent whatever the script nominates, because `not no_judge` in `score` gives False first. If `bool(lint['nominations'])` is removed from `score`, the assertion of the lint agent still passes. The scenario's condition 'the lint script nominates nothing' does not decide the result in this test. The behavior is still caught by LintStepTest::test_a_gate_becomes_a_finding_with_the_line_as_evidence, which has a judge on, so the grade stays MET. | tests/test_suite_review.py:969 — "plan, _ = self.planned({'mod.py': 'x = 1\\n'}, '--no-judge')" | In test_the_plan_names_the_suite_agents_that_both_harnesses_have, run the plan with judge=FIXTURES / 'judge' and without '--no-judge', so that only the empty list of nominations keeps the lint agent out. |  | severity? should-fix 0.73 | false-test |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 45fb87b720776d88cc6d3bea014af27fb88521e8 | df36275a465d7fab75f82d1b799abc2a0bea760d2d60b1fc58014b399737d6de | c8864a9b0f4a | changes-requested | 14 | 0 | 0 | 0 |  |
| 2 | plan | check | 8e5c533b322137c29b7cbc2f7996ecca2846a892 | 25bbae9d06994811cdc47526d6be5fc9181c98015e027c9606427b7099098423 | 5c06430b3b87 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | 86a97bf7c0fa19532b73599b476b8c6ce2afe643 | 92d7529e92735bd28c2c3b323e1a26fb516c6cd9d7c6172c2efaed2f1d1ca0a6 | 10bccae1bb84 | changes-requested | 9 | 0 | 0 | 14 |  |
| 4 | implementation | pass | e57cc3ff97417615edb26127124fadee7b66a35a | 0ddc72dd090f451477f316257f7332fb6dd20656a3808cdb3814cf0f83755ab8 | 34c9e503a717 | changes-requested | 2 | 0 | 1 | 8 |  |
| 5 | implementation | retry | 23ea5fb7594787b2d4bcd453b68589facb193313 | 0ddc72dd090f451477f316257f7332fb6dd20656a3808cdb3814cf0f83755ab8 | 34c9e503a717 | approve | 0 | 0 | 0 | 3 |  |
| 6 | implementation | pass | 4e37c159eb718f806a62dc76abd90406e6f963f7 | 2d58de51503c2d8c8fe78450e1d075a581c7f2f8ea1210491c2b6f2e69c7adc3 | c52444c03fd9 | approve | 0 | 0 | 0 | 0 |  |
| 7 | implementation | pass | 3d9ad7c0162050293295a3fce70afbd5fac06015 | 9b7aba5428a26eead644cbe331e4fa0ea900701855347d67bc99ecfd99d574c8 | a73188b871cb | changes-requested | 1 | 0 | 0 | 0 |  |

## Judge

judge: 2 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The judge reads one file at a time | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:472 — "kept = secret_free([text for _, text in lines])"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:476 — "for start in range(0, len(text) or 1, room - 2):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:599 — "code = [f for f in files if f['classes'] != ['docs'] or not skipped_document(f['path']) or f.get('review_record')]"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:602 — "code = [f for f in code if f['status'] != 'R']"; tests/test_suite_review.py:371 — "self.assertEqual(sorted(line for body in bodies for line in body.splitlines()), sorted(f'+{line}' for line in lines))"; tests/test_suite_review.py:383 — "self.assertEqual(sum(map(len, parts)), len(line))"; tests/test_suite_review.py:580 — "self.assertEqual(call['state'], f'--- a.py\\n+{sr.DROPPED}\\n')"; tests/test_suite_review.py:602 — "self.assertEqual(call['state'], '--- tool.py\\nmode 100644 -> 100755\\nstatus M, no changed text line\\n')" |  | 7 |
| A change of the git attributes fires the trigger | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:231 — "if 'hooks' in parts[:-1] or 'hook' in name.lower() or name.lower() == '.gitattributes':"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:595 — "return True, f'class {cls}: {path}'"; tests/test_suite_review.py:489 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class hooks: {path}')"; tests/test_suite_review.py:113 — "self.assertEqual(self.judge_calls(), [])" |  | 7 |
| A new commit of a submodule fires the trigger | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:376 — "marks = {'submodule': True} if SUBMODULE in (old_mode, new_mode) else {}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:406 — "classes = path_classes(path) \| ({'third-party'} if f.get('submodule') else set())"; tests/test_suite_review.py:471 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class third-party: vendor/lib')" |  | 7 |
| Docs prose alone never fires | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:214 — "if (suffix in DOC_EXT and docs_only(path)) or change_record(path):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:256 — "return parts[0] in ('docs', 'openspec') or (len(parts) == 1 and name.startswith(('README', 'CHANGELOG')))"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:604 — "return False, 'skip (docs and moved files only)'"; tests/test_suite_review.py:733 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (judge p=0.10)')"; tests/test_suite_review.py:264 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class agent-instructions: {path}')"; tests/test_suite_review.py:641 — "self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'security')['reason'], 'skip (docs and moved files only)')" |  | 7 |
| The judge decides the unclassified remainder | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:579 — "if decides(answer):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:581 — "if highest is None or answer['probability'] > highest['probability']:"; tests/test_suite_review.py:326 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (judge p=0.20)')"; tests/test_suite_review.py:320 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge p=0.55'))"; tests/test_suite_review.py:512 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge p=0.40')" |  | 7 |
| The trigger fails toward running | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:610 — "if hidden_chars(code, changed) > JUDGE_HIDDEN_CHARS:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:613 — "if len(pieces) > JUDGE_PIECES:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:617 — "return True, f'judge unavailable ({answer.problem})'"; tests/test_suite_review.py:403 — "self.assertEqual((runs, reason, ask.call_count), (False, 'skip (judge p=0.08)', 100))"; tests/test_suite_review.py:395 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge text over 100 pieces')"; tests/test_suite_review.py:409 — "self.assertEqual((security['runs'], security['reason']), (True, 'over 20000 characters hidden from the judge'))"; tests/test_suite_review.py:333 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge unavailable (no key file)'))" |  | 7 |
| A file that only moved has no changed content | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:359 — "return (modes[0] == modes[1] and modes[0] in ('100644', '100755') and path_classes(old) == path_classes(new)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:443 — "if f['status'] == 'R' and (set(f['classes']) & set(FIRE) or f.get('review_record')):"; tests/test_suite_review.py:632 — "self.assertEqual(self.files(result), [('lib/a.py', 'R', 'src/a.py')])"; tests/test_suite_review.py:712 — "self.assertEqual(self.files(result), [(new, 'A', None), (old, 'D', None)])" |  | 7 |
| No setting hides a changed line from the plan | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:748 — "'--no-color', '--no-ext-diff', '--no-textconv', '--text', '--no-renames', '--submodule=short',"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:339 — "start = content.read(8000)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:636 — "small = lines <= SMALL_LINES and not any(PurePosixPath(f['path']).name.lower() == '.gitattributes'"; tests/test_suite_review.py:436 — "self.assertEqual(self.lane(result, 'security')['reason'], 'judge p=0.90')"; tests/test_suite_review.py:559 — "('setup.ps1', '# text\\n' * 2000 + '\\0\\nrun()\\n')):" |  | 7 |
| The record file of a change is a document | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:214 — "if (suffix in DOC_EXT and docs_only(path)) or change_record(path):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:431 — "new = (f['status'] in 'AR' and not in_base(PurePosixPath(f['path']).parent)"; tests/test_suite_review.py:725 — "self.assertEqual([lane['lane'] for lane in result['lanes'] if lane['runs']], ['lint', 'scope'])"; tests/test_suite_review.py:735 — "self.assertEqual(call['state'], f'--- {record}\\n-schema: spec-driven-reviewed\\n+schema: spec-driven\\n')" |  | 7 |
| A small change gets one quality reviewer | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:625 — "return sum(max(1, math.ceil(len(text) / LINE_CHARS)) for text in texts)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:642 — "return [{'agent': agents[0], 'reason': f'small change ({lines} lines): {path}'}], lines, True"; tests/test_suite_review.py:822 — "self.assertEqual(found, (['code-reviewer'], True, 4, 'small change (4 lines): mod.py'))"; tests/test_suite_review.py:834 — "self.assertEqual([sr.line_count([text]) for text in ('', 'x' * 200, 'x' * 201)], [1, 1, 2])" |  | 7 |
| The plan step writes the lint report | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:760 — "score = bool(lint['nominations']) and not no_judge and judge_command(judge)[0] is not None"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:679 — "if line is None or any(CREDENTIAL.search(text) for text in (line, *(str(item[key]) for key in texts))):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:673 — "return {'status': 'BLOCKED', 'notes': f'review_lint.py failed: {error}', 'findings': [], 'nominations': []}"; tests/test_suite_review.py:886 — "('LINT-1', 'minor', 'CONFIRMED', 2, 'tests/test_mod.py:2: time.sleep(2)'))"; tests/test_suite_review.py:927 — "self.assertNotIn(AWS_KEY[:8], (run / 'lint.txt').read_text())"; tests/test_suite_review.py:944 — "self.assertEqual(finding['evidence'], f'tests/test_a.py:1: {sr.DROPPED}')" |  | 7 |
| The plan estimates the tokens of each lane | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:695 — "if not lane['runs'] or not all(agent is None or agent in ESTIMATE for agent in agents):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:697 — "return sum(ESTIMATE[agent] for agent in agents if agent)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:775 — "lane['estimate_tokens'] = estimate(lane)"; tests/test_suite_review.py:986 — "self.assertTrue(0 < estimates[0] < estimates[1], estimates)"; tests/test_suite_review.py:987 — "self.assertEqual(self.lane(one, 'lint')['estimate_tokens'], 0)"; tests/test_suite_review.py:996 — "self.assertIsNone(self.lane(result, name)['estimate_tokens'])" |  | 7 |
| The merged report records the tokens of each lane | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:862 — "usable = {lane: value for lane, value in recorded.items() if lane in LANES and type(value) is int and value >= 0}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:883 — "entry['tokens'] = 0 if lane.get('agent', '') is None else tokens.get(lane['lane'])"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:915 — "f'{"not reported" if l["tokens"] is None else format(l["tokens"], ",")} \|' for l in report['lanes']]"; tests/test_suite_review.py:1142 — "self.assertEqual((tokens, errors), ({**self.NO_TOKENS, 'scope': 87000}, ''))"; tests/test_suite_review.py:1164 — "self.assertIn('impact, quality, scope', errors)"; tests/test_suite_review.py:1135 — "self.assertEqual(report['status'], 'DONE_WITH_CONCERNS')" |  | 7 |
| The plan names each lane and why | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:762 — "{'lane': 'lint', 'runs': True, 'reason': 'always', 'agent': 'review-lint' if score else None},"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:771 — "{'lane': 'second-reader', 'runs': second_reader,"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:1030 — "print(json.dumps(result, indent=2))"; tests/test_suite_review.py:146 — "(False, 'no code changed'))"; tests/test_suite_review.py:1016 — "self.assertEqual(picks, {'pr-review-toolkit:code-reviewer': 'class code: mod.py'," |  | 7 |
| Claude Code runs the lanes as subagents | MET | plugins/sb-agent-skills/skills/suite-review/SKILL.md:77 — "`lint`, `scope`, `impact`: for each lane with an `agent` in the plan, spawn"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:91 — "`security`: spawn `sb-agent-skills:fable-security-reviewer`."; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:820 — "checked = gate_check(gate_script, raw, LANE_AGENT.get(lane['lane']))"; tests/test_suite_review.py:971 — "self.assertEqual(named, [None, 'review-scope', 'review-impact'])"; tests/test_suite_review.py:881 — "self.assertIsNone(self.lane(plan, 'lint')['agent'])"; tests/test_suite_review.py:1075 — "self.assertEqual(lanes['impact']['status'], 'BLOCKED')" |  | 7 |
| Codex runs the lanes with its own reviewers | MET | plugins/sb-agent-skills/skills/suite-review/SKILL.md:110 — "`quality`: run the plan's `codex` command (`codex review --base <base>`)"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:114 — "`security`: follow the method of the `sb-agent-skills:fable-security-review` skill inline,"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:769 — "'reviewers': picks, 'codex': f'codex review --base {base}'},"; tests/test_suite_review.py:974 — "self.assertTrue((ROOT / f'plugins/sb-agent-skills/codex-agents/{agent}.toml').is_file())"; tests/test_suite_review.py:975 — "self.assertEqual(self.lane(plan, 'quality')['codex'], 'codex review --base main')" |  | 7 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A removed check | tests/test_suite_review.py: SecurityTriggerTest.test_the_judge_reads_a_removed_line_with_its_sign | covered | pass | 7 |
| A large file | tests/test_suite_review.py: SecurityTriggerTest.test_a_large_file_gives_several_pieces_that_hold_each_line | covered | pass | 7 |
| One line over the limit | tests/test_suite_review.py: SecurityTriggerTest.test_one_line_over_the_limit_reaches_the_judge_whole | covered | pass | 7 |
| Documents beside code | tests/test_suite_review.py: SecurityTriggerTest.test_the_judge_reads_no_document_and_no_moved_file | covered | pass | 7 |
| A secret in a removed line | tests/test_suite_review.py: SecurityTriggerTest.test_a_secret_in_a_removed_line_never_reaches_the_judge | covered | pass | 7 |
| A secret at the cut of a long line | tests/test_suite_review.py: SecurityTriggerTest.test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut | covered | pass | 7 |
| A new mode | tests/test_suite_review.py: SecurityTriggerTest.test_a_file_with_no_changed_text_reaches_the_judge_by_its_path | covered | pass | 7 |
| A file with no text | tests/test_suite_review.py: SecurityTriggerTest.test_a_file_with_no_changed_text_reaches_the_judge_by_its_path | covered | pass | 7 |
| A filter for code | tests/test_suite_review.py: SecurityTriggerTest.test_a_change_of_gitattributes_starts_the_security_lane; tests/test_suite_review.py: SecurityTriggerTest.test_each_fire_class | covered | pass | 7 |
| A submodule moves to another commit | tests/test_suite_review.py: SecurityTriggerTest.test_a_new_commit_of_a_submodule_is_third_party | covered | pass | 7 |
| A changed record of a change | tests/test_suite_review.py: MovedFilesTest.test_a_changed_record_of_a_change_reaches_the_judge | covered | pass | 7 |
| Plan update | tests/test_suite_review.py: SecurityTriggerTest.test_docs_only_skips | covered | pass | 7 |
| Agent instructions under docs | tests/test_suite_review.py: SecurityTriggerTest.test_agent_instructions_under_docs_or_openspec_are_not_docs_only | covered | pass | 7 |
| Documents and moved code | tests/test_suite_review.py: MovedFilesTest.test_a_document_beside_moved_code_needs_no_judge | covered | pass | 7 |
| Low probability | tests/test_suite_review.py: SecurityTriggerTest.test_judge_low_probability_skips | covered | pass | 7 |
| High probability | tests/test_suite_review.py: SecurityTriggerTest.test_judge_high_probability_fires | covered | pass | 7 |
| Several low answers | tests/test_suite_review.py: SecurityTriggerTest.test_the_highest_low_answer_is_the_reason_of_a_skip | covered | pass | 7 |
| One high answer among several files | tests/test_suite_review.py: SecurityTriggerTest.test_one_high_answer_among_several_files_fires | covered | pass | 7 |
| No judge | tests/test_suite_review.py: SecurityTriggerTest.test_no_judge_command_fires_and_names_the_reason | covered | pass | 7 |
| A judge path that does not exist | tests/test_suite_review.py: SecurityTriggerTest.test_a_judge_path_that_does_not_exist_fires_and_names_the_path | covered | pass | 7 |
| Judge down | tests/test_suite_review.py: SecurityTriggerTest.test_judge_unavailable_fires_with_the_reason | covered | pass | 7 |
| Judge down for one piece | tests/test_suite_review.py: SecurityTriggerTest.test_a_judge_that_fails_for_one_piece_fires | covered | pass | 7 |
| Diff too large for the judge | tests/test_suite_review.py: SecurityTriggerTest.test_over_100_pieces_fire_without_asking | covered | pass | 7 |
| The last allowed piece | tests/test_suite_review.py: SecurityTriggerTest.test_100_pieces_reach_the_judge | covered | pass | 7 |
| One file over the limit of pieces | tests/test_suite_review.py: SecurityTriggerTest.test_one_file_over_the_limit_of_pieces_fires_without_asking | covered | pass | 7 |
| Much text behind the marker | tests/test_suite_review.py: SecurityTriggerTest.test_much_text_behind_the_marker_fires_without_asking | covered | pass | 7 |
| Forced | tests/test_suite_review.py: SecurityTriggerTest.test_forced_on_docs | covered | pass | 7 |
| Moved module | tests/test_suite_review.py: MovedFilesTest.test_a_moved_module_runs_impact_and_no_reviewer_of_content | covered | pass | 7 |
| A move that is not committed | tests/test_suite_review.py: MovedFilesTest.test_a_moved_module_runs_impact_and_no_reviewer_of_content (stage_only=True) | covered | pass | 7 |
| A move to another class | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (another class) | covered | pass | 7 |
| A document that leaves the docs directory | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (a document that leaves docs) | covered | pass | 7 |
| A move that makes a file executable | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (executable) | covered | pass | 7 |
| A move to a name that Python runs | tests/test_suite_review.py: MovedFilesTest.test_a_move_to_or_from_a_name_that_python_runs_is_no_move | covered | pass | 7 |
| A moved hook | tests/test_suite_review.py: MovedFilesTest.test_a_moved_file_of_each_sensitive_class_starts_the_security_lane (hooks) | covered | pass | 7 |
| A moved script with a shell command | tests/test_suite_review.py: MovedFilesTest.test_a_moved_file_with_a_sensitive_line_starts_the_security_lane (shell-network) | covered | pass | 7 |
| A move with an edit | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (an edit, lines 4) | covered | pass | 7 |
| Attributes that hide code | tests/test_suite_review.py: SecurityTriggerTest.test_gitattributes_of_the_branch_hide_no_line | covered | pass | 7 |
| A worktree file in another encoding | tests/test_suite_review.py: SecurityTriggerTest.test_an_encoding_of_the_worktree_hides_no_line | covered | pass | 7 |
| Other prefixes in the diff | tests/test_suite_review.py: SecurityTriggerTest.test_the_prefix_settings_of_the_operator_hide_no_line | covered | pass | 7 |
| A removed line like a header | tests/test_suite_review.py: SecurityTriggerTest.test_a_removed_line_like_a_header_counts | covered | pass | 7 |
| A script with an early NUL byte | tests/test_suite_review.py: SecurityTriggerTest.test_an_early_nul_byte_hides_no_line_of_code | covered | pass | 7 |
| A late NUL byte | tests/test_suite_review.py: SecurityTriggerTest.test_a_late_nul_byte_hides_no_line (setup.ps1) | covered | pass | 7 |
| An image | tests/test_suite_review.py: SecurityTriggerTest.test_a_binary_file_reaches_the_judge_by_its_path | covered | pass | 7 |
| Archive of a change | tests/test_suite_review.py: MovedFilesTest.test_an_archive_of_a_change_runs_lint_and_scope_only | covered | pass | 7 |
| A changed schema | tests/test_suite_review.py: MovedFilesTest.test_a_changed_record_of_a_change_reaches_the_judge | covered | pass | 7 |
| A record added to a change of the base | tests/test_suite_review.py: MovedFilesTest.test_a_record_added_or_moved_into_a_change_of_the_base_reaches_the_judge (added) | covered | pass | 7 |
| A change of the base in other letters | tests/test_suite_review.py: MovedFilesTest.test_a_record_in_another_letter_case_or_unicode_form_of_a_change_of_the_base_is_reviewed | covered | pass | 7 |
| A new change | tests/test_suite_review.py: MovedFilesTest.test_the_record_of_a_new_change_needs_no_judge | covered | pass | 7 |
| The same name in another place | tests/test_suite_review.py: MovedFilesTest.test_an_openspec_yaml_in_another_place_is_a_configuration | covered | pass | 7 |
| Small change with a test | tests/test_suite_review.py: SmallChangeTest.test_a_small_change_gets_the_general_reviewer | covered | pass | 7 |
| Small change of tests only | tests/test_suite_review.py: SmallChangeTest.test_a_small_change_of_tests_gets_the_test_reviewer | covered | pass | 7 |
| The limit | tests/test_suite_review.py: SmallChangeTest.test_the_limit_is_100_lines | covered | pass | 7 |
| One very long line | tests/test_suite_review.py: SmallChangeTest.test_a_long_line_counts_for_each_200_characters_that_it_starts | covered | pass | 7 |
| A change of the git attributes | tests/test_suite_review.py: SmallChangeTest.test_a_change_of_gitattributes_is_not_small | covered | pass | 7 |
| A line at the edge of the count | tests/test_suite_review.py: SmallChangeTest.test_a_long_line_counts_for_each_200_characters_that_it_starts | covered | pass | 7 |
| Removed code | tests/test_suite_review.py: SmallChangeTest.test_removed_lines_count | covered | pass | 7 |
| Code with no changed line | tests/test_suite_review.py: SmallChangeTest.test_code_with_no_changed_line_gets_a_reviewer | covered | pass | 7 |
| A large document beside a small fix | tests/test_suite_review.py: SmallChangeTest.test_a_document_does_not_count | covered | pass | 7 |
| Clean change | tests/test_suite_review.py: LintStepTest.test_a_clean_change_needs_no_lint_agent | covered | pass | 7 |
| A gate fires | tests/test_suite_review.py: LintStepTest.test_a_gate_becomes_a_finding_with_the_line_as_evidence | covered | pass | 7 |
| A nomination with a judge | tests/test_suite_review.py: LintStepTest.test_a_nomination_with_a_judge_starts_the_lint_agent | covered | pass | 7 |
| A nomination with no judge | tests/test_suite_review.py: LintStepTest.test_a_nomination_with_no_judge_is_listed_with_no_score | covered | pass | 7 |
| The script fails | tests/test_suite_review.py: LintStepTest.test_a_lint_script_that_fails_blocks_the_lane | covered | pass | 7 |
| A credential in a line | tests/test_suite_review.py: LintStepTest.test_a_credential_stays_out_of_the_lint_report | covered | pass | 7 |
| A credential in the reason of a gate | tests/test_suite_review.py: LintStepTest.test_no_field_holds_a_credential_of_the_line (reason) | covered | pass | 7 |
| A line that the plan cannot find | tests/test_suite_review.py: LintStepTest.test_a_worktree_file_in_another_encoding_shows_no_text; LintStepTest.test_a_line_that_the_plan_cannot_find_shows_no_text | covered | pass | 7 |
| A credential at the cut of a long line | tests/test_suite_review.py: LintStepTest.test_no_field_holds_a_credential_of_the_line (cut) | covered | pass | 7 |
| Small change | tests/test_suite_review.py: EstimateTest::test_the_estimate_of_a_lane_is_the_sum_of_its_agents | covered | pass | 7 |
| A skipped lane | tests/test_suite_review.py: EstimateTest::test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate | covered | pass | 7 |
| The second reader | tests/test_suite_review.py: EstimateTest::test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate; LanesTest::test_second_reader_only_when_asked | covered | pass | 7 |
| Lint with no agent | tests/test_suite_review.py: EstimateTest::test_the_estimate_of_a_lane_is_the_sum_of_its_agents | covered | pass | 7 |
| Recorded tokens | tests/test_suite_review.py: MergeTest::test_the_report_records_the_tokens_of_a_lane | covered | pass | 7 |
| The number 0 | tests/test_suite_review.py: MergeTest::test_the_number_0_is_a_reported_number | covered | pass | 7 |
| A lane with no number | tests/test_suite_review.py: MergeTest::test_a_missing_tokens_file_changes_nothing_else | covered | pass | 7 |
| A bad number | tests/test_suite_review.py: MergeTest::test_a_bad_number_is_not_reported_and_named | covered | pass | 7 |
| A file that is no JSON object | tests/test_suite_review.py: MergeTest::test_a_tokens_file_that_is_no_object_is_not_used | covered | pass | 7 |
| Docs-only branch | tests/test_suite_review.py: SecurityTriggerTest::test_docs_only_skips | covered | pass | 7 |
| Quality reviewers by file class | tests/test_suite_review.py: LanesTest::test_quality_picks_by_file_class | covered | pass | 7 |
| Claude Code CLI review | tests/test_suite_review.py: LintStepTest::test_the_plan_names_the_suite_agents_that_both_harnesses_have; LintStepTest::test_a_gate_becomes_a_finding_with_the_line_as_evidence; MergeTest::test_prose_lane_is_blocked_and_kept | covered | pass | 7 |
| Codex CLI review | tests/test_suite_review.py: LintStepTest::test_the_plan_names_the_suite_agents_that_both_harnesses_have; LanesTest::test_quality_picks_by_file_class | covered | pass | 7 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_suite_review.py` (round 7)
- exit 0: `mise run lint` (round 7)
- exit 0: `mise run check` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_judge_reads_a_removed_line_with_its_sign` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_large_file_gives_several_pieces_that_hold_each_line` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_line_over_the_limit_reaches_the_judge_whole` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_judge_reads_no_document_and_no_moved_file` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_secret_in_a_removed_line_never_reaches_the_judge` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_file_with_no_changed_text_reaches_the_judge_by_its_path` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_change_of_gitattributes_starts_the_security_lane` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_new_commit_of_a_submodule_is_third_party` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_docs_only_skips` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_agent_instructions_under_docs_or_openspec_are_not_docs_only` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_document_beside_moved_code_needs_no_judge` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_low_probability_skips` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_high_probability_fires` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_highest_low_answer_is_the_reason_of_a_skip` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_high_answer_among_several_files_fires` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_no_judge_command_fires_and_names_the_reason` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_judge_path_that_does_not_exist_fires_and_names_the_path` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_unavailable_fires_with_the_reason` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_judge_that_fails_for_one_piece_fires` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_over_100_pieces_fire_without_asking` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_100_pieces_reach_the_judge` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_file_over_the_limit_of_pieces_fires_without_asking` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_much_text_behind_the_marker_fires_without_asking` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_forced_on_docs` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_module_runs_impact_and_no_reviewer_of_content` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_file_of_each_sensitive_class_starts_the_security_lane` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_file_with_a_sensitive_line_starts_the_security_lane` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_gitattributes_of_the_branch_hide_no_line` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_an_encoding_of_the_worktree_hides_no_line` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_prefix_settings_of_the_operator_hide_no_line` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_removed_line_like_a_header_counts` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_an_early_nul_byte_hides_no_line_of_code` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_late_nul_byte_hides_no_line` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_binary_file_reaches_the_judge_by_its_path` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_an_archive_of_a_change_runs_lint_and_scope_only` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_an_openspec_yaml_in_another_place_is_a_configuration` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_small_change_gets_the_general_reviewer` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_small_change_of_tests_gets_the_test_reviewer` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_the_limit_is_100_lines` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_long_line_counts_for_each_200_characters_that_it_starts` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_change_of_gitattributes_is_not_small` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_removed_lines_count` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_code_with_no_changed_line_gets_a_reviewer` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_document_does_not_count` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_clean_change_needs_no_lint_agent` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_gate_becomes_a_finding_with_the_line_as_evidence` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_nomination_with_a_judge_starts_the_lint_agent` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_nomination_with_no_judge_is_listed_with_no_score` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_lint_script_that_fails_blocks_the_lane` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_credential_stays_out_of_the_lint_report` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_no_field_holds_a_credential_of_the_line` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_worktree_file_in_another_encoding_shows_no_text` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::EstimateTest::test_the_estimate_of_a_lane_is_the_sum_of_its_agents` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::EstimateTest::test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_the_report_records_the_tokens_of_a_lane` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_the_number_0_is_a_reported_number` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_missing_tokens_file_changes_nothing_else` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_bad_number_is_not_reported_and_named` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_tokens_file_that_is_no_object_is_not_used` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LanesTest::test_quality_picks_by_file_class` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_the_plan_names_the_suite_agents_that_both_harnesses_have` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_prose_lane_is_blocked_and_kept` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_changed_record_of_a_change_reaches_the_judge` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_move_to_or_from_a_name_that_python_runs_is_no_move` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_record_added_or_moved_into_a_change_of_the_base_reaches_the_judge` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_the_record_of_a_new_change_needs_no_judge` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LanesTest::test_second_reader_only_when_asked` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_each_fire_class` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_record_in_another_letter_case_or_unicode_form_of_a_change_of_the_base_is_reviewed` (round 7)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_line_that_the_plan_cannot_find_shows_no_text` (round 7)

## Dropped

None.

## Lens notes

- verify: Read checks of tasks 2.2, 3.2 and 4.3 hold: SKILL.md lines 30-34 (added and removed lines, no prose documents, no moved file), judge.md lines 24-26 (several calls at the same time, at most 8), SKILL.md lines 86-90 (the five questions of a small lane), SKILL.md lines 52-53 (no lint agent), SKILL.md lines 46-50 and 96-101 and 112-113 (estimate and tokens.json in Claude Code, neither in Codex).
- verify: Invariants I3, I4 and I5 are enforced in suite_review.py (ask_pieces, secret_free before the cut in judge_pieces, judge_pieces cut loop) and their named tests exist at tests/test_suite_review.py lines 328, 283, 421, 574, 363, 373 and 429.
- verify: Prior rows R-9, R-10, R-15, R-16, R-20 and R-21 hold as fixed at head: the tests of several low answers and of exactly 100 pieces exist, the scenario of a secret at the cut uses a line of 20,000 characters and the test runs the whole plan, and the requirement of docs prose now limits README and changelog to a document extension at the root, as docs_only and path_classes do.
- verify: ask_pieces: a worker checks `decided` after it takes a piece, so in theory an earlier piece can return None when a later piece decided first, and the reason would then name the later answer. It needs a worker held between two bytecodes for a whole judge call, and the trigger fires in both orders, so no finding.
- verify: Requirements of other batches, and decisions D1, D2, D5 to D8 and invariants I1, I2 and I6, were left to the other verify batches.
- verify: Batch 2 grades five requirements; read checks of tasks.md belong to batch 1. No task of apply.json is open.
- verify: R-22 (non-UTF-8 name) is closed at head: the requirement sentence and D1 now name the exception, and only_moved rejects U+FFFD in either name.
- verify: R-23 is closed at head: the scenario Attributes that hide code now puts .gitattributes in the base, and test_a_late_nul_byte_hides_no_line has a setup.ps1 case whose NUL byte lies past 8,000 bytes, so read() in place of read(8000) fails it.
- verify: R-24 is closed at head: plan() runs binary() after settle_moves(), so the D entry of a split binary move reads its NUL from the changed lines; test_a_moved_binary_file_with_a_sensitive_class_counts_no_line asserts 0 lines.
- verify: The row A move to a name that Python runs asserts the D and A entries in full and only the header of tests/conftest.py at the judge; no code path drops the lines of a D or A entry, so the row is graded covered.
- verify: Commit 3d9ad7c (case folding and compiled names in autoloaded) matches D1 and is asserted by test_each_name_that_python_runs_on_its_own; it ran in the passing full-file run of tests/test_suite_review.py.
- verify: Batch 3 graded five requirements. No task of apply.json is open. The read checks of tasks.md belong to batch 1.
- verify: The SHALL sentences of 'Claude Code runs the lanes as subagents' and 'Codex runs the lanes with its own reviewers' describe what the session does, which no unit test can run. They were graded on a read of SKILL.md (lines 73-115), and their scenarios were graded on what the script produces, which the cited tests assert.
- verify: SKILL.md:106 spawns the Codex suite agents from ~/.codex/agents/, and README.md:44 says that the install copies codex-agents/ of the plugin there. This matches the source plugins/sb-agent-skills/codex-agents/ of the requirement, so no finding.
- verify: D7 says that no ledger or report holds the estimate. merge() builds each lane entry without estimate_tokens, and the skipped list holds only lane and reason, so the code follows D7.
- verify: No new or changed test of this batch waits on another component: each runs the plan or the merge in the same process or as one finished subprocess.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | in-change | wrong-behaviour | ["artifact",[".openspec.yaml","goal"],"A branch must not be able to lower"] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | A branch can lower its own review with a `.gitattributes` line such as `*.py -diff`. Git then prints no text lines for those files, so a code change of any size counts 0 lines in D5 and gets one reviewer, and in D4 the judge gets only the path and `no changed text line`. `.gitattributes` has the class `config`, which starts no security lane by itself. No decision reads the diff independently of the attributes of the branch, and `Not covered` does not list it. |
| R-2 | 1 | 3 | blocker | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Requirement: A small change gets one quality reviewer"],"The count SHALL hold the added and the removed lines"] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | A branch can hide its own changed lines with a .gitattributes file. Git reads the attributes from the working tree, so `*.py -diff` turns the text of each Python file into "Binary files differ". The line count is then 0, the quality lane is small, and the judge gets only the path. A probe of the present plan on a scratch repository confirmed it: 151 added lines with a subprocess call gave no line, no shell-network class, and a skipped security lane. |
| R-3 | 1 | 3 | blocker | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Scenario: The limit"],"the second plan picks the general code reviewer and the silent-failure reviewer"] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | With the git setting diff.mnemonicPrefix, the diff headers start with `c/` and `w/`. The reader of the diff strips only `b/`, so each line goes to a path that is not in the list of files. A probe confirmed it: a module with 151 added lines gave no line and a skipped security lane. The new count would be 0, so each change is small and each piece says that no text line changed. |
| R-4 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Requirement: A file that only moved has no changed content"],"A file with a sensitive class, or a document that leaves the places where documents are skipped, SHALL NOT count as only moved."] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  | severity? blocker 0.64 | D1 tests only the classes of `path_classes`, but `classify` gives a file two sensitive classes from its lines: `shell-network`, and `third-party` for a script with inline dependencies. A moved script with such lines therefore counts as only moved and starts no security lane. The requirement excludes a file with a sensitive class, and choice C3 says that the security lane starts for such a move as today. Today both kinds of moved script start it. The design does not say that the line classes are left out. |
| R-5 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Scenario: A credential in a line"],"the lint report names the path and the line number, and does not hold the credential"] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | D6 replaces only the line that matches the credential pattern, but the claim of a lint finding also holds the reason of the gate. For `renovate-invisible-pin` and `time-based-test` the reason is the matched part of the same line. An added `pip install --index-url` with a credential in the URL and a pinned package puts the credential into the claim, and so into `lint.txt` and the report that can go to a pull request. |
| R-6 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Requirement: The plan estimates the tokens of each lane"],"The second reader and a lane that does not run SHALL have no estimate."] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | D7 gives each lane that runs the sum over its agents. The second reader runs with `--second-reader` and has no agent in the plan, so D7 gives it 0, which reads as free. The requirement says that it has no estimate, and no scenario tests it. |
| R-7 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["design.md","D4: The judge reads one file in each piece"],"`secret_free` replaces a whole line before any cut, so no half of a secret passes."] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | I4 holds for a long line only if the marker replaces the line before the cut. No planned test fails if the order is the other way round. A credential that crosses the limit of 20,000 characters then reaches the judge in two parts that match no pattern. |
| R-8 | 1 | 3 | should-fix | deviates-design | unmet-requirement | ["artifact",["design.md","Invariants"],"I1: A file with a sensitive class never counts as only moved."] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | I1 says that a file with a sensitive class never counts as only moved, but D1 asks only path_classes. The classes shell-network and third-party can also come from the lines of a file. D1 drops those lines before classify reads them. A moved script with a dependency block, a moved module with a subprocess call, and docs prose with a shell command that moves to README.md each start the security lane today. All three would count as only moved. |
| R-9 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/security-trigger/spec.md","Requirement: The judge decides the unclassified remainder"],"Otherwise it SHALL report the highest probability."] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | No scenario gives different low answers for several files. The requirement says that a skip reports the highest probability. The scenario of a large file uses 0.08 for each piece, so a plan that reports the first or the last answer passes each planned test. |
| R-10 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/security-trigger/spec.md","Scenario: Diff too large for the judge"],"an unclassified diff adds 101 files"] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The limit of 100 pieces has a test only on the far side, with 101 files. No test shows that exactly 100 pieces still reach the judge. No test shows that the limit counts pieces and not files: one large file with more than 100 pieces can send more than 100 calls. |
| R-11 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/suite-review/spec.md","Requirement: A small change gets one quality reviewer"],"a line SHALL count once for each 200 characters that it starts"] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The rule that a line counts once for each 200 characters that it starts has no test at its edge. The one test uses a line of 30,000 characters, which counts about 150 with a floor, a ceiling or a limit of 250. So a wrong count of a line of 200 or 201 characters passes. |
| R-12 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Scenario: A credential in a line"],"does not hold the credential"] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The lint script gives the text of a line in two fields, `excerpt` and `reason`. For renovate-invisible-pin, `reason` is the whole matched command. D6 replaces only the line, and the claim holds the gate and its reason. A probe with an install command that has a token in its index address found the token in both fields, so the report still holds it. |
| R-13 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py",274] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The lint script cuts each excerpt at 200 characters. A credential that crosses this cut no longer matches CREDENTIAL_PATTERN, so the plan step does not replace it. A probe left 19 of the 20 characters of an access key in the excerpt, and no field matched the pattern. |
| R-14 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/suite-review/spec.md","Requirement: The merged report records the tokens of each lane"],"A lint lane with no agent SHALL have the value 0."] | resolved | resolved in round 3 from fixed 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The value 0 of `tokens` has no scenario and no test. The requirement gives 0 to a lint lane with no agent and accepts a recorded 0. A merge that treats 0 as missing writes null and `not reported`, and it passes each planned test. |
| R-15 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["specs/security-trigger/spec.md","Scenario: A secret at the cut of a long line"],"a diff adds a line of 30,000 characters with an access key across the limit of a piece"] | resolved | resolved in round 4 from fixed cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | The scenario `A secret at the cut of a long line` cannot hold. Its line of 30,000 characters looks like a secret, so it passes the limit of 20,000 hidden characters. `security_decision` then starts the lane with no call, and the judge receives nothing instead of the marker. The test does not show this, because it calls `judge_pieces` directly and never runs the trigger. |
| R-16 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["specs/security-trigger/spec.md","Requirement: Docs prose alone never fires"],"or a README or changelog file, and no sensitive class matched, the trigger SHALL NOT fire"] | resolved | resolved in round 4 from fixed cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  | severity? should-fix 0.79 | The requirement says that a change of only a README or changelog file never fires, with no limit on its place or name. The code skips only such a file at the root, and only with a document extension. A change of only `tools/README.md`, or of only a root file `README` with no extension, goes to the judge, and with `--no-judge` it fires with `judge off`. The module text and `SKILL.md` state the limit to the root, so the text of the requirement is the part that is wrong. |
| R-17 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Scenario: Attributes that hide code"],"the quality lane is not small, and the judge receives the lines of the module"] | resolved | resolved in round 4 from fixed cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | The scenario `Attributes that hide code` cannot hold. Its branch adds `.gitattributes`, so the file has the class `hooks`, the security lane fires on the class, and the judge is never asked. The scenario says that the judge receives the lines of the module. The spec of security-trigger says the opposite for the same input. The test puts `.gitattributes` in the base, so it does not run the WHEN step. |
| R-18 | 3 | 4 | blocker | in-change | false-test | ["path","tests/test_suite_review.py",546] | resolved | resolved in round 4 from fixed cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  | severity? should-fix 0.62 | test_a_late_nul_byte_hides_no_line does not test the limit of 8,000 bytes. `tool` has no extension and `tool.py` has an extension of code, so `binary()` returns False before it reads the file. If `read(8000)` becomes `read()`, each test still passes, and a text file with another extension and a late NUL byte loses its lines. The test with 7,999 characters covers only the other side of the limit. |
| R-19 | 3 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py",344] | resolved | resolved in round 4 from fixed cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | `only_moved` has a condition that no artifact states: a path that is not UTF-8 never counts as only moved. For an exact rename of `src/a.py` to a name in `lib/` with the byte 0xE9, the requirement says one file with both paths, and the plan gives a deleted and an added file. The result is safe, because the review only gets larger, but neither the requirement, D1 nor `Not covered` names this exception. |
| R-20 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The judge reads one file at a time"] | resolved | resolved in round 4 from fixed cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | the requirement 'The judge reads one file at a time' is PARTIAL: The scenario `A secret at the cut of a long line` says `the judge receives the marker and no part of the line`. For its input, a line of 30,000 characters with an access key, the trigger fires with `over 20000 characters hidden from the judge` and the judge receives nothing. The test calls judge_pieces alone, so it does not show this. The rest of the requirement holds. The scenario is wrong, not the code. |
| R-21 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Docs prose alone never fires"] | resolved | resolved in round 4 from fixed cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | the requirement 'Docs prose alone never fires' is PARTIAL: The requirement says `or a README or changelog file, and no sensitive class matched, the trigger SHALL NOT fire`. A change of only `tools/README.md` is such an input, and with `--no-judge` the trigger fires with `judge off`. A root file `README` with no extension gives the same result. The three scenarios hold and have tests. The text of the requirement needs the limit that the code and SKILL.md state. |
| R-22 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A file that only moved has no changed content"] | resolved | resolved in round 4 from fixed cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | the requirement 'A file that only moved has no changed content' is PARTIAL: The sentence says: "the plan SHALL list one file with both paths and SHALL count no changed line for it". For an exact rename of `src/a.py` to a name in `lib/` with the byte 0xE9, `only_moved` returns False and the plan lists a deleted and an added file. No artifact names this exception. Each scenario holds and has a test. |
| R-23 | 3 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"No setting hides a changed line from the plan"] | resolved | resolved in round 5 from fixed 25e38a070c4f5f5f89133346da12ac46d896feac | 4 |  |  | the requirement 'No setting hides a changed line from the plan' is PARTIAL: The scenario `Attributes that hide code` says "the judge receives the lines of the module". When the branch adds `.gitattributes`, the class `hooks` fires and the judge receives nothing. The only test of the scenario `A late NUL byte` passes without the limit of 8,000 bytes. |
| R-24 | 4 | 5 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py",714] | resolved | resolved in round 5 from fixed 25e38a070c4f5f5f89133346da12ac46d896feac | 4 |  |  | plan() runs binary() before settle_moves(), and binary() sees only the new path of a rename. When settle_moves splits a moved file with a sensitive class into D and A, the D entry keeps every changed line, NUL bytes included, and quality_picks counts them. Example: a branch moves tests/hooks/a.bin, with a NUL byte on its first line, to tests/hooks/b.bin with the same content. The classes are test and hooks, so the move is split, b.bin counts 0 lines, and a.bin counts each of its lines. The A entry also loses its binary mark. |
| R-25 | 4 | 5 | should-fix | in-change | unmet-requirement | ["artifact",["review","not-run"],"Claude Code CLI review"] | resolved | resolved in round 5 from fixed 25e38a070c4f5f5f89133346da12ac46d896feac | 4 |  |  | covered row 'Claude Code CLI review' has no verification run |
| R-26 | 7 | 7 | blocker | in-change | false-test | ["path","tests/test_suite_review.py",969] | fixed | 52e19ab314cb1676873855b46f3765d2a9596ff5 | 7 |  | severity? should-fix 0.73 | The test for the scenario 'Claude Code CLI review' asserts that the plan names no lint agent, but it runs the plan with --no-judge. The plan then names no lint agent whatever the script nominates, because `not no_judge` in `score` gives False first. If `bool(lint['nominations'])` is removed from `score`, the assertion of the lint agent still passes. The scenario's condition 'the lint script nominates nothing' does not decide the result in this test. The behavior is still caught by LintStepTest::test_a_gate_becomes_a_finding_with_the_line_as_evidence, which has a judge on, so the grade stays MET. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/suite-review-sizing/.openspec.yaml | 2f89f1befa219f2f180062b866c7ff51166c4b1f |  |
| openspec/changes/suite-review-sizing/clarify.md | 9e07bff5160861b39ec6082c999d4ec68a259402 |  |
| openspec/changes/suite-review-sizing/design.md | cf4c45c421c8d0a4dc96d97ce8561400f54b8ffe |  |
| openspec/changes/suite-review-sizing/explore.md | 669a7b8e200cbd72f725bdea9e249a0e6c3e677e |  |
| openspec/changes/suite-review-sizing/proposal.md | 0ba4087f1e6567c198baa4b752ea863c822a073a |  |
| openspec/changes/suite-review-sizing/specs/security-trigger/spec.md | a728ae181101ec582f4653ecab3ffadefb1a7deb |  |
| openspec/changes/suite-review-sizing/specs/suite-review/spec.md | 5398b67f555b16e012e87c1941e0f32011580f49 |  |
| openspec/changes/suite-review-sizing/tasks.md | sha256:412dc4322dddff2019071bb062829e5aacf0e3a56b40da6e4054a4e042f99304 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py | e20d89cd74ec9af4eecd9742cbd5c0419fe55cb5 | sha256:30a083aceb6aa5cc6ed0ba543cf6cfd20832549cb2b9cd49a2d16b7a5a445c06 |
| plugins/sb-agent-skills/skills/suite-review/SKILL.md | 6163eebc5bb7731527d0d77bc66717314f70ca01 | sha256:71ddc1fe7c4e88f39ede12091c724be46861ee53ce9ae0b686a00a3af7e4dab3 |
| plugins/sb-agent-skills/skills/suite-review/references/judge.md | ce4fba1829e69f3c0b266b8b098eefec97eceeb3 | sha256:25e49719c717698bafd61858389c7acd895bc23b9d574054836f24bb678b06ec |
| plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py | d067cd82410d9fcb0c6551e91ff89fc375a8fdb1 | sha256:35e998201d9331a8427f77be66445bc09e3b3a37c5a329f2c577f39aa7bd3920 |
| tests/fixtures/self-merge/report.json | 1cb57cac480746822abb9707ade44badaa3f8093 | sha256:d613bdb01370f80cce51489d9588589a8bf76df218e8cbf5d85034837f7b784b |
| tests/fixtures/suite-review/judge | 33e4f16eb013a3c191379c92a1a9e8b625238252 | sha256:6222031dfe5075cb2bbed88e4434cc692463a0bf5074d59d53566c086dcb78e6 |
| tests/test_suite_review.py | 1d052f621248d1a1cb56a949ffea8d2a32d6cb0a | sha256:3a75bed36c368e66697b5fa37dc0f60a793512735746ae784fc70123a0f69409 |

## Plan review (2026-12-18)

Verdict approve at head 8e5c533b322137c29b7cbc2f7996ecca2846a892.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
