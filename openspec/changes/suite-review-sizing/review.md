---
verdict: approve
phase: implementation
reviewed_at: 2026-12-18T20:42:34+00:00
head: 4e37c159eb718f806a62dc76abd90406e6f963f7
round: 6
next_id: 26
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
| 1 | plan | pass | 45fb87b720776d88cc6d3bea014af27fb88521e8 | df36275a465d7fab75f82d1b799abc2a0bea760d2d60b1fc58014b399737d6de | c8864a9b0f4a | changes-requested | 14 | 0 | 0 | 0 |  |
| 2 | plan | check | 8e5c533b322137c29b7cbc2f7996ecca2846a892 | 25bbae9d06994811cdc47526d6be5fc9181c98015e027c9606427b7099098423 | 5c06430b3b87 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | 86a97bf7c0fa19532b73599b476b8c6ce2afe643 | 92d7529e92735bd28c2c3b323e1a26fb516c6cd9d7c6172c2efaed2f1d1ca0a6 | 10bccae1bb84 | changes-requested | 9 | 0 | 0 | 14 |  |
| 4 | implementation | pass | e57cc3ff97417615edb26127124fadee7b66a35a | 0ddc72dd090f451477f316257f7332fb6dd20656a3808cdb3814cf0f83755ab8 | 34c9e503a717 | changes-requested | 2 | 0 | 1 | 8 |  |
| 5 | implementation | retry | 23ea5fb7594787b2d4bcd453b68589facb193313 | 0ddc72dd090f451477f316257f7332fb6dd20656a3808cdb3814cf0f83755ab8 | 34c9e503a717 | approve | 0 | 0 | 0 | 3 |  |
| 6 | implementation | pass | 4e37c159eb718f806a62dc76abd90406e6f963f7 | 2d58de51503c2d8c8fe78450e1d075a581c7f2f8ea1210491c2b6f2e69c7adc3 | c52444c03fd9 | approve | 0 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The judge reads one file at a time | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:461 — "header = f'--- {f["path"]}\\n' + (f'mode {f["mode"]}\\n' if 'mode' in f else '')"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:464 — "kept = secret_free([text for _, text in lines])"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:594 — "code = [f for f in code if f['status'] != 'R']"; tests/test_suite_review.py:350 — "[f'--- old.py\\n-{check}\\n', f'--- views.py\\n-{check}\\n'])"; tests/test_suite_review.py:580 — "self.assertEqual(call['state'], f'--- a.py\\n+{sr.DROPPED}\\n')"; tests/test_suite_review.py:602 — "self.assertEqual(call['state'], '--- tool.py\\nmode 100644 -> 100755\\nstatus M, no changed text line\\n')" |  | 6 |
| A change of the git attributes fires the trigger | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:230 — "if 'hooks' in parts[:-1] or 'hook' in name.lower() or name.lower() == '.gitattributes':"; tests/test_suite_review.py:485 — "for path in ('.gitattributes', 'src/.gitattributes', '.GitAttributes'):"; tests/test_suite_review.py:489 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class hooks: {path}')" |  | 6 |
| A new commit of a submodule fires the trigger | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:370 — "marks = {'submodule': True} if SUBMODULE in (old_mode, new_mode) else {}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:400 — "classes = path_classes(path) \| ({'third-party'} if f.get('submodule') else set())"; tests/test_suite_review.py:471 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class third-party: vendor/lib')"; tests/test_suite_review.py:482 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class third-party: vendor/lib')" |  | 6 |
| Docs prose alone never fires | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:255 — "return parts[0] in ('docs', 'openspec') or (len(parts) == 1 and name.startswith(('README', 'CHANGELOG')))"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:252 — "if parts[-1] in INSTRUCTIONS:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:596 — "return False, 'skip (docs and moved files only)'"; tests/test_suite_review.py:264 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class agent-instructions: {path}')"; tests/test_suite_review.py:641 — "self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'security')['reason'], 'skip (docs and moved files only)')"; tests/test_suite_review.py:733 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (judge p=0.10)')" |  | 6 |
| The judge decides the unclassified remainder | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:553 — "return not answer.ok or answer['probability'] >= JUDGE_THRESHOLD"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:573 — "if highest is None or answer['probability'] > highest['probability']:"; tests/test_suite_review.py:320 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge p=0.55'))"; tests/test_suite_review.py:326 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (judge p=0.20)')" |  | 6 |
| The trigger fails toward running | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:602 — "if hidden_chars(code, changed) > JUDGE_HIDDEN_CHARS:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:605 — "if len(pieces) > JUDGE_PIECES:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:609 — "return True, f'judge unavailable ({answer.problem})'"; tests/test_suite_review.py:403 — "self.assertEqual((runs, reason, ask.call_count), (False, 'skip (judge p=0.08)', 100))"; tests/test_suite_review.py:395 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge text over 100 pieces')"; tests/test_suite_review.py:333 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge unavailable (no key file)'))" |  | 6 |
| A file that only moved has no changed content | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:353 — "return (modes[0] == modes[1] and modes[0] in ('100644', '100755') and path_classes(old) == path_classes(new)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:435 — "if f['status'] == 'R' and (set(f['classes']) & set(FIRE) or f.get('review_record')):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:441 — "changed.pop(f['path'], None)"; tests/test_suite_review.py:632 — "self.assertEqual(self.files(result), [('lib/a.py', 'R', 'src/a.py')])"; tests/test_suite_review.py:652 — "self.assertEqual(self.files(result), sorted([(old, 'D', None), (new, 'A', None)]))"; tests/test_suite_review.py:713 — "self.assertEqual(self.lane(result, 'security')['reason'], f'class {cls}: {new}')" |  | 6 |
| No setting hides a changed line from the plan | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:740 — "'--no-color', '--no-ext-diff', '--no-textconv', '--text', '--no-renames', '--submodule=short',"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:742 — "'--src-prefix=a/', '--dst-prefix=b/'))"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:336 — "return b'\\0' in start and not start.startswith(b'#!')"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:628 — "small = lines <= SMALL_LINES and not any(PurePosixPath(f['path']).name.lower() == '.gitattributes'"; tests/test_suite_review.py:436 — "self.assertEqual(self.lane(result, 'security')['reason'], 'judge p=0.90')"; tests/test_suite_review.py:588 — "self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'quality')['lines'], 101)"; tests/test_suite_review.py:559 — "('setup.ps1', '# text\\n' * 2000 + '\\0\\nrun()\\n')):" |  | 6 |
| The record file of a change is a document | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:213 — "if (suffix in DOC_EXT and docs_only(path)) or change_record(path):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:425 — "f = dict(f, review_record=True) if not new else f"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:591 — "code = [f for f in files if f['classes'] != ['docs'] or not skipped_document(f['path']) or f.get('review_record')]"; tests/test_suite_review.py:725 — "self.assertEqual([lane['lane'] for lane in result['lanes'] if lane['runs']], ['lint', 'scope'])"; tests/test_suite_review.py:735 — "self.assertEqual(call['state'], f'--- {record}\\n-schema: spec-driven-reviewed\\n+schema: spec-driven\\n')"; tests/test_suite_review.py:783 — "self.assertEqual(result['files'][0]['classes'], ['config'])" |  | 6 |
| A small change gets one quality reviewer | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:617 — "return sum(max(1, math.ceil(len(text) / LINE_CHARS)) for text in texts)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:623 — "source = [f for f in files if {'code', 'test'} & set(f['classes']) and f['status'] != 'R']"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:634 — "return [{'agent': agents[0], 'reason': f'small change ({lines} lines): {path}'}], lines, True"; tests/test_suite_review.py:809 — "self.assertEqual(found, (['code-reviewer'], True, 4, 'small change (4 lines): mod.py'))"; tests/test_suite_review.py:821 — "self.assertEqual([sr.line_count([text]) for text in ('', 'x' * 200, 'x' * 201)], [1, 1, 2])"; tests/test_suite_review.py:792 — "self.assertFalse(self.lane(result, 'quality')['small'])" |  | 6 |
| The plan step writes the lint report | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:665 — "return {'status': 'BLOCKED', 'notes': f'review_lint.py failed: {error}', 'findings': [], 'nominations': []}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:671 — "if line is None or any(CREDENTIAL.search(text) for text in (line, *(str(item[key]) for key in texts))):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:752 — "score = bool(lint['nominations']) and not no_judge and judge_command(judge)[0] is not None"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:1021 — "(run / 'lint.txt').write_text(json.dumps(lint, indent=2) + '\\n')"; tests/test_suite_review.py:873 — "('LINT-1', 'minor', 'CONFIRMED', 2, 'tests/test_mod.py:2: time.sleep(2)'))"; tests/test_suite_review.py:878 — "self.assertFalse((run / 'lint.txt').exists())"; tests/test_suite_review.py:914 — "self.assertNotIn(AWS_KEY[:8], (run / 'lint.txt').read_text())"; tests/test_suite_review.py:931 — "self.assertEqual(finding['evidence'], f'tests/test_a.py:1: {sr.DROPPED}')" |  | 6 |
| The plan estimates the tokens of each lane | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:687 — "if not lane['runs'] or not all(agent is None or agent in ESTIMATE for agent in agents):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:689 — "return sum(ESTIMATE[agent] for agent in agents if agent)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:767 — "lane['estimate_tokens'] = estimate(lane)"; tests/test_suite_review.py:973 — "self.assertTrue(0 < estimates[0] < estimates[1], estimates)"; tests/test_suite_review.py:974 — "self.assertEqual(self.lane(one, 'lint')['estimate_tokens'], 0)"; tests/test_suite_review.py:983 — "self.assertIsNone(self.lane(result, name)['estimate_tokens'])" |  | 6 |
| The merged report records the tokens of each lane | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:854 — "usable = {lane: value for lane, value in recorded.items() if lane in LANES and type(value) is int and value >= 0}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:875 — "entry['tokens'] = 0 if lane.get('agent', '') is None else tokens.get(lane['lane'])"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:907 — "f'{"not reported" if l["tokens"] is None else format(l["tokens"], ",")} \|' for l in report['lanes']]"; tests/test_suite_review.py:1130 — "self.assertRegex(markdown, r'\\\| scope \\\| .* \\\| 87,000 \\\|')"; tests/test_suite_review.py:1151 — "self.assertIn('impact, quality, scope', errors)"; tests/test_suite_review.py:1122 — "self.assertEqual(report['status'], 'DONE_WITH_CONCERNS')" |  | 6 |
| The plan names each lane and why | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:754 — "{'lane': 'lint', 'runs': True, 'reason': 'always', 'agent': 'review-lint' if score else None},"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:763 — "{'lane': 'second-reader', 'runs': second_reader,"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:1022 — "print(json.dumps(result, indent=2))"; tests/test_suite_review.py:143 — "self.assertEqual((self.lane(result, 'security')['runs'], self.lane(result, 'security')['reason']),"; tests/test_suite_review.py:1003 — "self.assertEqual(picks, {'pr-review-toolkit:code-reviewer': 'class code: mod.py'," |  | 6 |
| Claude Code runs the lanes as subagents | MET | plugins/sb-agent-skills/skills/suite-review/SKILL.md:77 — "- `lint`, `scope`, `impact`: for each lane with an `agent` in the plan, spawn"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:91 — "- `security`: spawn `sb-agent-skills:fable-security-reviewer`. The target is this branch's"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:93 — "- When the session cannot spawn another suite agent, run that lane inline. Read the"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:812 — "checked = gate_check(gate_script, raw, LANE_AGENT.get(lane['lane']))"; tests/test_suite_review.py:958 — "self.assertEqual(named, [None, 'review-scope', 'review-impact'])"; tests/test_suite_review.py:1062 — "self.assertEqual(lanes['impact']['status'], 'BLOCKED')" |  | 6 |
| Codex runs the lanes with its own reviewers | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:761 — "'reviewers': picks, 'codex': f'codex review --base {base}'},"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:110 — "- `quality`: run the plan's `codex` command (`codex review --base <base>`)"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:114 — "- `security`: follow the method of the `sb-agent-skills:fable-security-review` skill inline,"; tests/test_suite_review.py:961 — "self.assertTrue((ROOT / f'plugins/sb-agent-skills/codex-agents/{agent}.toml').is_file())"; tests/test_suite_review.py:962 — "self.assertEqual(self.lane(plan, 'quality')['codex'], 'codex review --base main')" |  | 6 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A removed check | tests/test_suite_review.py: SecurityTriggerTest::test_the_judge_reads_a_removed_line_with_its_sign | covered | pass | 6 |
| A large file | tests/test_suite_review.py: SecurityTriggerTest::test_a_large_file_gives_several_pieces_that_hold_each_line | covered | pass | 6 |
| One line over the limit | tests/test_suite_review.py: SecurityTriggerTest::test_one_line_over_the_limit_reaches_the_judge_whole | covered | pass | 6 |
| Documents beside code | tests/test_suite_review.py: SecurityTriggerTest::test_the_judge_reads_no_document_and_no_moved_file | covered | pass | 6 |
| A secret in a removed line | tests/test_suite_review.py: SecurityTriggerTest::test_a_secret_in_a_removed_line_never_reaches_the_judge | covered | pass | 6 |
| A secret at the cut of a long line | tests/test_suite_review.py: SecurityTriggerTest::test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut | covered | pass | 6 |
| A new mode | tests/test_suite_review.py: SecurityTriggerTest::test_a_file_with_no_changed_text_reaches_the_judge_by_its_path | covered | pass | 6 |
| A file with no text | tests/test_suite_review.py: SecurityTriggerTest::test_a_file_with_no_changed_text_reaches_the_judge_by_its_path | covered | pass | 6 |
| A filter for code | tests/test_suite_review.py: SecurityTriggerTest::test_a_change_of_gitattributes_starts_the_security_lane | covered | pass | 6 |
| A submodule moves to another commit | tests/test_suite_review.py: SecurityTriggerTest::test_a_new_commit_of_a_submodule_is_third_party | covered | pass | 6 |
| A changed record of a change | tests/test_suite_review.py: MovedFilesTest::test_a_changed_record_of_a_change_reaches_the_judge | covered | pass | 6 |
| Plan update | tests/test_suite_review.py: SecurityTriggerTest::test_docs_only_skips | covered | pass | 6 |
| Agent instructions under docs | tests/test_suite_review.py: SecurityTriggerTest::test_agent_instructions_under_docs_or_openspec_are_not_docs_only | covered | pass | 6 |
| Documents and moved code | tests/test_suite_review.py: MovedFilesTest::test_a_document_beside_moved_code_needs_no_judge | covered | pass | 6 |
| Low probability | tests/test_suite_review.py: SecurityTriggerTest::test_judge_low_probability_skips | covered | pass | 6 |
| High probability | tests/test_suite_review.py: SecurityTriggerTest::test_judge_high_probability_fires | covered | pass | 6 |
| Several low answers | tests/test_suite_review.py: SecurityTriggerTest::test_the_highest_low_answer_is_the_reason_of_a_skip | covered | pass | 6 |
| One high answer among several files | tests/test_suite_review.py: SecurityTriggerTest::test_one_high_answer_among_several_files_fires | covered | pass | 6 |
| No judge | tests/test_suite_review.py: SecurityTriggerTest::test_no_judge_command_fires_and_names_the_reason | covered | pass | 6 |
| A judge path that does not exist | tests/test_suite_review.py: SecurityTriggerTest::test_a_judge_path_that_does_not_exist_fires_and_names_the_path | covered | pass | 6 |
| Judge down | tests/test_suite_review.py: SecurityTriggerTest::test_judge_unavailable_fires_with_the_reason | covered | pass | 6 |
| Judge down for one piece | tests/test_suite_review.py: SecurityTriggerTest::test_a_judge_that_fails_for_one_piece_fires | covered | pass | 6 |
| Diff too large for the judge | tests/test_suite_review.py: SecurityTriggerTest::test_over_100_pieces_fire_without_asking | covered | pass | 6 |
| The last allowed piece | tests/test_suite_review.py: SecurityTriggerTest::test_100_pieces_reach_the_judge | covered | pass | 6 |
| One file over the limit of pieces | tests/test_suite_review.py: SecurityTriggerTest::test_one_file_over_the_limit_of_pieces_fires_without_asking | covered | pass | 6 |
| Much text behind the marker | tests/test_suite_review.py: SecurityTriggerTest::test_much_text_behind_the_marker_fires_without_asking | covered | pass | 6 |
| Forced | tests/test_suite_review.py: SecurityTriggerTest::test_forced_on_docs | covered | pass | 6 |
| Moved module | tests/test_suite_review.py: MovedFilesTest.test_a_moved_module_runs_impact_and_no_reviewer_of_content | covered | pass | 6 |
| A move that is not committed | tests/test_suite_review.py: MovedFilesTest.test_a_moved_module_runs_impact_and_no_reviewer_of_content (stage_only=True) | covered | pass | 6 |
| A move to another class | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (another class) | covered | pass | 6 |
| A document that leaves the docs directory | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (a document that leaves docs) | covered | pass | 6 |
| A move that makes a file executable | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (executable) | covered | pass | 6 |
| A move to a name that Python runs | tests/test_suite_review.py: MovedFilesTest.test_a_move_to_or_from_a_name_that_python_runs_is_no_move | covered | pass | 6 |
| A moved hook | tests/test_suite_review.py: MovedFilesTest.test_a_moved_file_of_each_sensitive_class_starts_the_security_lane (hooks) | covered | pass | 6 |
| A moved script with a shell command | tests/test_suite_review.py: MovedFilesTest.test_a_moved_file_with_a_sensitive_line_starts_the_security_lane (shell-network) | covered | pass | 6 |
| A move with an edit | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (an edit) | covered | pass | 6 |
| Attributes that hide code | tests/test_suite_review.py: SecurityTriggerTest.test_gitattributes_of_the_branch_hide_no_line | covered | pass | 6 |
| A worktree file in another encoding | tests/test_suite_review.py: SecurityTriggerTest.test_an_encoding_of_the_worktree_hides_no_line | covered | pass | 6 |
| Other prefixes in the diff | tests/test_suite_review.py: SecurityTriggerTest.test_the_prefix_settings_of_the_operator_hide_no_line | covered | pass | 6 |
| A removed line like a header | tests/test_suite_review.py: SecurityTriggerTest.test_a_removed_line_like_a_header_counts | covered | pass | 6 |
| A script with an early NUL byte | tests/test_suite_review.py: SecurityTriggerTest.test_an_early_nul_byte_hides_no_line_of_code (tool) | covered | pass | 6 |
| A late NUL byte | tests/test_suite_review.py: SecurityTriggerTest.test_a_late_nul_byte_hides_no_line (setup.ps1) | covered | pass | 6 |
| An image | tests/test_suite_review.py: SecurityTriggerTest.test_a_binary_file_reaches_the_judge_by_its_path | covered | pass | 6 |
| Archive of a change | tests/test_suite_review.py: MovedFilesTest.test_an_archive_of_a_change_runs_lint_and_scope_only | covered | pass | 6 |
| A changed schema | tests/test_suite_review.py: MovedFilesTest.test_a_changed_record_of_a_change_reaches_the_judge | covered | pass | 6 |
| A record added to a change of the base | tests/test_suite_review.py: MovedFilesTest.test_a_record_added_or_moved_into_a_change_of_the_base_reaches_the_judge (added) | covered | pass | 6 |
| A new change | tests/test_suite_review.py: MovedFilesTest.test_the_record_of_a_new_change_needs_no_judge | covered | pass | 6 |
| The same name in another place | tests/test_suite_review.py: MovedFilesTest.test_an_openspec_yaml_in_another_place_is_a_configuration | covered | pass | 6 |
| Small change with a test | tests/test_suite_review.py: SmallChangeTest.test_a_small_change_gets_the_general_reviewer | covered | pass | 6 |
| Small change of tests only | tests/test_suite_review.py: SmallChangeTest.test_a_small_change_of_tests_gets_the_test_reviewer | covered | pass | 6 |
| The limit | tests/test_suite_review.py: SmallChangeTest.test_the_limit_is_100_lines | covered | pass | 6 |
| One very long line | tests/test_suite_review.py: SmallChangeTest.test_a_long_line_counts_for_each_200_characters_that_it_starts | covered | pass | 6 |
| A change of the git attributes | tests/test_suite_review.py: SmallChangeTest.test_a_change_of_gitattributes_is_not_small | covered | pass | 6 |
| A line at the edge of the count | tests/test_suite_review.py: SmallChangeTest.test_a_long_line_counts_for_each_200_characters_that_it_starts | covered | pass | 6 |
| Removed code | tests/test_suite_review.py: SmallChangeTest.test_removed_lines_count | covered | pass | 6 |
| Code with no changed line | tests/test_suite_review.py: SmallChangeTest.test_code_with_no_changed_line_gets_a_reviewer | covered | pass | 6 |
| A large document beside a small fix | tests/test_suite_review.py: SmallChangeTest.test_a_document_does_not_count | covered | pass | 6 |
| Clean change | tests/test_suite_review.py: LintStepTest.test_a_clean_change_needs_no_lint_agent | covered | pass | 6 |
| A gate fires | tests/test_suite_review.py: LintStepTest.test_a_gate_becomes_a_finding_with_the_line_as_evidence | covered | pass | 6 |
| A nomination with a judge | tests/test_suite_review.py: LintStepTest.test_a_nomination_with_a_judge_starts_the_lint_agent | covered | pass | 6 |
| A nomination with no judge | tests/test_suite_review.py: LintStepTest.test_a_nomination_with_no_judge_is_listed_with_no_score | covered | pass | 6 |
| The script fails | tests/test_suite_review.py: LintStepTest.test_a_lint_script_that_fails_blocks_the_lane | covered | pass | 6 |
| A credential in a line | tests/test_suite_review.py: LintStepTest.test_a_credential_stays_out_of_the_lint_report | covered | pass | 6 |
| A credential in the reason of a gate | tests/test_suite_review.py: LintStepTest.test_no_field_holds_a_credential_of_the_line (reason) | covered | pass | 6 |
| A line that the plan cannot find | tests/test_suite_review.py: LintStepTest.test_a_worktree_file_in_another_encoding_shows_no_text | covered | pass | 6 |
| A credential at the cut of a long line | tests/test_suite_review.py: LintStepTest.test_no_field_holds_a_credential_of_the_line (cut) | covered | pass | 6 |
| Small change | tests/test_suite_review.py: EstimateTest.test_the_estimate_of_a_lane_is_the_sum_of_its_agents | covered | pass | 6 |
| A skipped lane | tests/test_suite_review.py: EstimateTest.test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate | covered | pass | 6 |
| The second reader | tests/test_suite_review.py: EstimateTest.test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate; LanesTest.test_second_reader_only_when_asked | covered | pass | 6 |
| Lint with no agent | tests/test_suite_review.py: EstimateTest.test_the_estimate_of_a_lane_is_the_sum_of_its_agents | covered | pass | 6 |
| Recorded tokens | tests/test_suite_review.py: MergeTest.test_the_report_records_the_tokens_of_a_lane | covered | pass | 6 |
| The number 0 | tests/test_suite_review.py: MergeTest.test_the_number_0_is_a_reported_number | covered | pass | 6 |
| A lane with no number | tests/test_suite_review.py: MergeTest.test_a_missing_tokens_file_changes_nothing_else | covered | pass | 6 |
| A bad number | tests/test_suite_review.py: MergeTest.test_a_bad_number_is_not_reported_and_named | covered | pass | 6 |
| A file that is no JSON object | tests/test_suite_review.py: MergeTest.test_a_tokens_file_that_is_no_object_is_not_used | covered | pass | 6 |
| Docs-only branch | tests/test_suite_review.py: SecurityTriggerTest.test_docs_only_skips | covered | pass | 6 |
| Quality reviewers by file class | tests/test_suite_review.py: LanesTest.test_quality_picks_by_file_class | covered | pass | 6 |
| Claude Code CLI review | tests/test_suite_review.py: LintStepTest.test_the_plan_names_the_suite_agents_that_both_harnesses_have; MergeTest.test_prose_lane_is_blocked_and_kept | covered | pass | 6 |
| Codex CLI review | tests/test_suite_review.py: LintStepTest.test_the_plan_names_the_suite_agents_that_both_harnesses_have | covered | pass | 6 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_suite_review.py` (round 6)
- exit 0: `mise run lint` (round 6)
- exit 0: `mise run check` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_judge_reads_a_removed_line_with_its_sign` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_large_file_gives_several_pieces_that_hold_each_line` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_line_over_the_limit_reaches_the_judge_whole` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_judge_reads_no_document_and_no_moved_file` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_secret_in_a_removed_line_never_reaches_the_judge` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_file_with_no_changed_text_reaches_the_judge_by_its_path` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_change_of_gitattributes_starts_the_security_lane` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_new_commit_of_a_submodule_is_third_party` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_docs_only_skips` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_agent_instructions_under_docs_or_openspec_are_not_docs_only` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_document_beside_moved_code_needs_no_judge` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_low_probability_skips` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_high_probability_fires` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_highest_low_answer_is_the_reason_of_a_skip` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_high_answer_among_several_files_fires` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_no_judge_command_fires_and_names_the_reason` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_judge_path_that_does_not_exist_fires_and_names_the_path` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_unavailable_fires_with_the_reason` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_judge_that_fails_for_one_piece_fires` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_over_100_pieces_fire_without_asking` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_100_pieces_reach_the_judge` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_file_over_the_limit_of_pieces_fires_without_asking` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_much_text_behind_the_marker_fires_without_asking` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_forced_on_docs` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_module_runs_impact_and_no_reviewer_of_content` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_file_of_each_sensitive_class_starts_the_security_lane` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_file_with_a_sensitive_line_starts_the_security_lane` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_gitattributes_of_the_branch_hide_no_line` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_an_encoding_of_the_worktree_hides_no_line` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_prefix_settings_of_the_operator_hide_no_line` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_removed_line_like_a_header_counts` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_an_early_nul_byte_hides_no_line_of_code` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_late_nul_byte_hides_no_line` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_binary_file_reaches_the_judge_by_its_path` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_an_archive_of_a_change_runs_lint_and_scope_only` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_an_openspec_yaml_in_another_place_is_a_configuration` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_small_change_gets_the_general_reviewer` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_small_change_of_tests_gets_the_test_reviewer` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_the_limit_is_100_lines` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_long_line_counts_for_each_200_characters_that_it_starts` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_change_of_gitattributes_is_not_small` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_removed_lines_count` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_code_with_no_changed_line_gets_a_reviewer` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_document_does_not_count` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_clean_change_needs_no_lint_agent` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_gate_becomes_a_finding_with_the_line_as_evidence` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_nomination_with_a_judge_starts_the_lint_agent` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_nomination_with_no_judge_is_listed_with_no_score` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_lint_script_that_fails_blocks_the_lane` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_credential_stays_out_of_the_lint_report` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_no_field_holds_a_credential_of_the_line` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_worktree_file_in_another_encoding_shows_no_text` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::EstimateTest::test_the_estimate_of_a_lane_is_the_sum_of_its_agents` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::EstimateTest::test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_the_report_records_the_tokens_of_a_lane` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_the_number_0_is_a_reported_number` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_missing_tokens_file_changes_nothing_else` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_bad_number_is_not_reported_and_named` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_tokens_file_that_is_no_object_is_not_used` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LanesTest::test_quality_picks_by_file_class` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_the_plan_names_the_suite_agents_that_both_harnesses_have` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_prose_lane_is_blocked_and_kept` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_changed_record_of_a_change_reaches_the_judge` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_move_to_or_from_a_name_that_python_runs_is_no_move` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_record_added_or_moved_into_a_change_of_the_base_reaches_the_judge` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_the_record_of_a_new_change_needs_no_judge` (round 6)
- exit 0: `mise run test tests/test_suite_review.py::LanesTest::test_second_reader_only_when_asked` (round 6)

## Dropped

None.

## Lens notes

- verify: All six read checks of tasks 2.2, 3.2 and 4.3 hold at head: SKILL.md lines 29-38, 46-53, 86-90, 96-101 and 112, and references/judge.md lines 24-26.
- verify: No task is open in apply.json (11 of 11 done).
- verify: Invariants I3, I4 and I5 are enforced in suite_review.py (ask_pieces, judge_pieces with secret_free before the cut, the piece loop) and have the named tests.
- verify: ask_pieces (suite_review.py 555-563): a worker skips its piece when `decided` is already set, also when its piece comes before the deciding one. If a worker that holds piece b is not scheduled between its dequeue and the is_set check for as long as a later worker needs for a whole judge call, b is never asked and a later piece gives the reason. The lane still fires, so only the reason text can differ from the first deciding piece. The window is a few bytecodes against a subprocess run, so I write no finding. A fix is to keep the lowest deciding index and skip only the pieces after it.
- verify: test_a_change_of_gitattributes_starts_the_security_lane asserts the class reason but not that the judge log is empty; the class branch of security_decision returns before any judge call, so the reason implies it.
- verify: test_a_document_beside_moved_code_needs_no_judge uses --no-judge, and no test runs a docs-and-moved diff with SB_AGENT_SKILLS_JUDGE unset; a reorder of the judge_command check above the moved-file filter would pass the tests.
- verify: No task of apply.json is open, so batch 2 has no open-task finding. Read checks of tasks.md belong to batch 1.
- verify: Decisions D1, D2, D3, D5 and D6 match the code at head: the raw rename call with -M100%, change_record and mark_records, the diff call with --text, --no-textconv and fixed prefixes, binary() after settle_moves, line_count with ceil(len/200) and at least 1, and lint_report with the merge base and the credential check of the whole line.
- verify: Invariants I1, I2 and I6 are enforced in suite_review.py (settle_moves, quality_picks, lint_report) and have the tests that design.md names.
- verify: The test of the scenario 'A move to a name that Python runs' asserts the header `--- tests/conftest.py` in the judge text and not the lines themselves. The split entries keep their lines through the same code that test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file proves with its count of 4, so the row is graded covered.
- verify: In test_the_prefix_settings_of_the_operator_hide_no_line, the diff.mnemonicPrefix subtest alone would pass without --src-prefix and --dst-prefix, because changed_lines strips any two-character prefix with target[2:]. The diff.noprefix subtest fails without them, so the test still proves the scenario.
- verify: unlisted-edge: a path whose name holds a known credential form, such as a test file named with an access key, stays in the `path` and `evidence` fields of a lint finding, because lint_report replaces only excerpt, reason and detail. No scenario covers it, and design.md Not covered does not list it; the name is already public in the diff.
- verify: unlisted-edge: tokens.json with a float of whole value, such as {"scope": 87000.0}, gives null and a stderr line, because recorded_tokens accepts only type int. SKILL.md tells the session to write the integer subagent_tokens, so the producer of the file does not write this form.
- verify: unlisted-edge: one number in tokens.json with more than 4,300 digits makes json.loads raise ValueError, so every lane of the file gets null, not only that lane. The merge still writes the report with the same status.
- verify: estimate() at suite_review.py:687 also returns None for a running lane with an agent that ESTIMATE does not hold. D7 does not state this branch, but each agent that QUALITY, the plan and the extra picks can name is in ESTIMATE, so no input reaches it today.
- verify: SKILL.md:106 spawns the Codex suite agents from ~/.codex/agents/, where README.md:44 says the install copies codex-agents/ of the plugin. This matches the requirement's source plugins/sb-agent-skills/codex-agents/ through the install, so no finding.
- verify: All 67 verification runs passed (0 failed), including each test cited in this batch's matrix.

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

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/suite-review-sizing/.openspec.yaml | 2f89f1befa219f2f180062b866c7ff51166c4b1f |  |
| openspec/changes/suite-review-sizing/clarify.md | 9e07bff5160861b39ec6082c999d4ec68a259402 |  |
| openspec/changes/suite-review-sizing/design.md | 98e73c4d3878025e91049f98be36a070a3df1e59 |  |
| openspec/changes/suite-review-sizing/explore.md | 669a7b8e200cbd72f725bdea9e249a0e6c3e677e |  |
| openspec/changes/suite-review-sizing/proposal.md | 0ba4087f1e6567c198baa4b752ea863c822a073a |  |
| openspec/changes/suite-review-sizing/specs/security-trigger/spec.md | a728ae181101ec582f4653ecab3ffadefb1a7deb |  |
| openspec/changes/suite-review-sizing/specs/suite-review/spec.md | 6ec472efdb584aebac7c6bf26f57b58e64f5dfec |  |
| openspec/changes/suite-review-sizing/tasks.md | sha256:412dc4322dddff2019071bb062829e5aacf0e3a56b40da6e4054a4e042f99304 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py | e20d89cd74ec9af4eecd9742cbd5c0419fe55cb5 | sha256:30a083aceb6aa5cc6ed0ba543cf6cfd20832549cb2b9cd49a2d16b7a5a445c06 |
| plugins/sb-agent-skills/skills/suite-review/SKILL.md | 6163eebc5bb7731527d0d77bc66717314f70ca01 | sha256:71ddc1fe7c4e88f39ede12091c724be46861ee53ce9ae0b686a00a3af7e4dab3 |
| plugins/sb-agent-skills/skills/suite-review/references/judge.md | ce4fba1829e69f3c0b266b8b098eefec97eceeb3 | sha256:25e49719c717698bafd61858389c7acd895bc23b9d574054836f24bb678b06ec |
| plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py | 109b34fd3d2952688b5ab88685653f952638d5c1 | sha256:00dd0a5e9a14ea7cfbefc92cd2cd6ed07d77f1c15dfa6941dd070652a7854184 |
| tests/fixtures/self-merge/report.json | 1cb57cac480746822abb9707ade44badaa3f8093 | sha256:d613bdb01370f80cce51489d9588589a8bf76df218e8cbf5d85034837f7b784b |
| tests/fixtures/suite-review/judge | 33e4f16eb013a3c191379c92a1a9e8b625238252 | sha256:6222031dfe5075cb2bbed88e4434cc692463a0bf5074d59d53566c086dcb78e6 |
| tests/test_suite_review.py | 603e06f4329b5482e1acc8bb67d80618322164cc | sha256:79b95201d14a1a1c5f00af4ea1730d1bf2dbf1742015218c99b32ea39785cd63 |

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
