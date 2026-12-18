---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-18T19:52:15+00:00
head: e57cc3ff97417615edb26127124fadee7b66a35a
round: 4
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
| R-23 | verify | blocker | in-change | the requirement 'No setting hides a changed line from the plan' is PARTIAL: The sentence says: "A file with a NUL byte in its first 8,000 bytes and in its changed lines SHALL count as a file with no changed text line". A branch that moves tests/hooks/a.bin, with a NUL byte on its first line, to tests/hooks/b.bin with the same content gets a split move (classes test and hooks). binary() ran only for b.bin, so the deleted entry a.bin keeps its lines and quality_picks counts them. Each of the seven scenarios holds and has a test that fails without its behavior. See ver-1. | review > requirement — "No setting hides a changed line from the plan" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-24 | verify | blocker | in-change | plan() runs binary() before settle_moves(), and binary() sees only the new path of a rename. When settle_moves splits a moved file with a sensitive class into D and A, the D entry keeps every changed line, NUL bytes included, and quality_picks counts them. Example: a branch moves tests/hooks/a.bin, with a NUL byte on its first line, to tests/hooks/b.bin with the same content. The classes are test and hooks, so the move is split, b.bin counts 0 lines, and a.bin counts each of its lines. The A entry also loses its binary mark. | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:714 — "if binary(root, f['path'], changed.get(f['path'], [])):" | Run the binary() loop after settle_moves(), so it checks both entries of a split move and the A entry keeps its binary mark. Add a test that moves a binary file with the classes test and hooks, and asserts that the quality lane counts 0 lines. |  |  | unmet-requirement |
| R-25 | verify | should-fix | in-change | covered row 'Claude Code CLI review' has no verification run | review > not-run — "Claude Code CLI review" | run the covering test and record it in verification-runs.txt |  |  | unmet-requirement |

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

## Judge

judge: 2 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The judge reads one file at a time | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:434 — "kept = secret_free([text for _, text in lines])"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:438 — "for start in range(0, len(text) or 1, room - 2):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:563 — "code = [f for f in code if f['status'] != 'R']"; tests/test_suite_review.py:350 — "[f'--- old.py\\n-{check}\\n', f'--- views.py\\n-{check}\\n'])"; tests/test_suite_review.py:580 — "self.assertEqual(call['state'], f'--- a.py\\n+{sr.DROPPED}\\n')"; tests/test_suite_review.py:602 — "self.assertEqual(call['state'], '--- tool.py\\nmode 100644 -> 100755\\nstatus M, no changed text line\\n')" |  | 4 |
| A change of the git attributes fires the trigger | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:230 — "if 'hooks' in parts[:-1] or 'hook' in name.lower() or name.lower() == '.gitattributes':"; tests/test_suite_review.py:485 — "for path in ('.gitattributes', 'src/.gitattributes', '.GitAttributes'):"; tests/test_suite_review.py:489 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class hooks: {path}')" |  | 4 |
| A new commit of a submodule fires the trigger | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:359 — "marks = {'submodule': True} if SUBMODULE in (old_mode, new_mode) else {}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:389 — "classes = path_classes(path) \| ({'third-party'} if f.get('submodule') else set())"; tests/test_suite_review.py:471 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class third-party: vendor/lib')"; tests/test_suite_review.py:482 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class third-party: vendor/lib')" |  | 4 |
| Docs prose alone never fires | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:255 — "return parts[0] in ('docs', 'openspec') or (len(parts) == 1 and name.startswith(('README', 'CHANGELOG')))"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:266 — "return docs_only(path) and path_classes(path) == {'docs'}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:565 — "return False, 'skip (docs and moved files only)'"; tests/test_suite_review.py:144 — "(False, 'skip (docs only)'))"; tests/test_suite_review.py:264 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class agent-instructions: {path}')"; tests/test_suite_review.py:641 — "self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'security')['reason'], 'skip (docs and moved files only)')" |  | 4 |
| The judge decides the unclassified remainder | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:541 — "if decides(answer):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:543 — "if highest is None or answer['probability'] > highest['probability']:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:581 — "return False, f'skip (judge p={answer["probability"]:.2f})'"; tests/test_suite_review.py:320 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge p=0.55'))"; tests/test_suite_review.py:326 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (judge p=0.20)')"; tests/test_suite_review.py:182 — "self.assertEqual((security['runs'], security['reason']), (False, 'skip (judge p=0.08)'))" |  | 4 |
| The trigger fails toward running | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:571 — "if hidden_chars(code, changed) > JUDGE_HIDDEN_CHARS:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:574 — "if len(pieces) > JUDGE_PIECES:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:578 — "return True, f'judge unavailable ({answer.problem})'"; tests/test_suite_review.py:333 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge unavailable (no key file)'))"; tests/test_suite_review.py:395 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge text over 100 pieces')"; tests/test_suite_review.py:403 — "self.assertEqual((runs, reason, ask.call_count), (False, 'skip (judge p=0.08)', 100))"; tests/test_suite_review.py:409 — "self.assertEqual((security['runs'], security['reason']), (True, 'over 20000 characters hidden from the judge'))" |  | 4 |
| A file that only moved has no changed content | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:343 — "return (modes[0] == modes[1] and modes[0] in ('100644', '100755') and path_classes(old) == path_classes(new)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:406 — "if f['status'] == 'R' and set(f['classes']) & set(FIRE):"; tests/test_suite_review.py:632 — "self.assertEqual(self.files(result), [('lib/a.py', 'R', 'src/a.py')])"; tests/test_suite_review.py:708 — "self.assertEqual(self.files(result), [(new, 'A', None), (old, 'D', None)])" |  | 4 |
| No setting hides a changed line from the plan | PARTIAL | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:709 — "'--no-color', '--no-ext-diff', '--no-textconv', '--text', '--no-renames', '--submodule=short',"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:714 — "if binary(root, f['path'], changed.get(f['path'], [])):"; tests/test_suite_review.py:436 — "self.assertEqual(self.lane(result, 'security')['reason'], 'judge p=0.90')" | The sentence says: "A file with a NUL byte in its first 8,000 bytes and in its changed lines SHALL count as a file with no changed text line". A branch that moves tests/hooks/a.bin, with a NUL byte on its first line, to tests/hooks/b.bin with the same content gets a split move (classes test and hooks). binary() ran only for b.bin, so the deleted entry a.bin keeps its lines and quality_picks counts them. Each of the seven scenarios holds and has a test that fails without its behavior. See ver-1. | 4 |
| The record file of a change is a document | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:213 — "if (suffix in DOC_EXT and docs_only(path)) or change_record(path):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:261 — "return parts[:2] == ('openspec', 'changes') and parts[-1] == '.openspec.yaml'"; tests/test_suite_review.py:721 — "self.assertEqual([lane['lane'] for lane in result['lanes'] if lane['runs']], ['lint', 'scope'])"; tests/test_suite_review.py:728 — "self.assertEqual(result['files'][0]['classes'], ['config'])" |  | 4 |
| A small change gets one quality reviewer | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:586 — "return sum(max(1, math.ceil(len(text) / LINE_CHARS)) for text in texts)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:603 — "return [{'agent': agents[0], 'reason': f'small change ({lines} lines): {path}'}], lines, True"; tests/test_suite_review.py:754 — "self.assertEqual(found, (['code-reviewer'], True, 4, 'small change (4 lines): mod.py'))"; tests/test_suite_review.py:766 — "self.assertEqual([sr.line_count([text]) for text in ('', 'x' * 200, 'x' * 201)], [1, 1, 2])" |  | 4 |
| The plan step writes the lint report | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:640 — "if line is None or any(CREDENTIAL.search(text) for text in (line, *(str(item[key]) for key in texts))):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:721 — "score = bool(lint['nominations']) and not no_judge and judge_command(judge)[0] is not None"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:990 — "(run / 'lint.txt').write_text(json.dumps(lint, indent=2) + '\\n')"; tests/test_suite_review.py:859 — "self.assertNotIn(AWS_KEY[:8], (run / 'lint.txt').read_text())"; tests/test_suite_review.py:876 — "self.assertEqual(finding['evidence'], f'tests/test_a.py:1: {sr.DROPPED}')" |  | 4 |
| The plan estimates the tokens of each lane | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:656 — "if not lane['runs'] or not all(agent is None or agent in ESTIMATE for agent in agents):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:658 — "return sum(ESTIMATE[agent] for agent in agents if agent)"; tests/test_suite_review.py:918 — "self.assertTrue(0 < estimates[0] < estimates[1], estimates)"; tests/test_suite_review.py:928 — "self.assertIsNone(self.lane(result, name)['estimate_tokens'])" |  | 4 |
| The merged report records the tokens of each lane | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:844 — "entry['tokens'] = 0 if lane.get('agent', '') is None else tokens.get(lane['lane'])"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:823 — "usable = {lane: value for lane, value in recorded.items() if lane in LANES and type(value) is int and value >= 0}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:820 — "except (OSError, ValueError, RecursionError) as error:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:876 — "f'{"not reported" if l["tokens"] is None else format(l["tokens"], ",")} \|' for l in report['lanes']]"; tests/test_suite_review.py:1074 — "self.assertEqual((tokens, errors), ({**self.NO_TOKENS, 'scope': 87000}, ''))"; tests/test_suite_review.py:1084 — "self.assertEqual((tokens['scope'], tokens['lint']), (0, 0))"; tests/test_suite_review.py:1067 — "self.assertEqual(report['status'], 'DONE_WITH_CONCERNS')"; tests/test_suite_review.py:1096 — "self.assertIn('impact, quality, scope', errors)"; tests/test_suite_review.py:1099 — "for text in ('[1', '[1]', '5'):" |  | 4 |
| The plan names each lane and why | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:723 — "{'lane': 'lint', 'runs': True, 'reason': 'always', 'agent': 'review-lint' if score else None},"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:605 — "picks += [{'agent': agent, 'reason': f'class {cls}: {path}'} for agent in agents]"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:562 — "return False, 'skip (docs only)'"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:732 — "{'lane': 'second-reader', 'runs': second_reader,"; tests/test_suite_review.py:143 — "self.assertEqual((self.lane(result, 'security')['runs'], self.lane(result, 'security')['reason']),"; tests/test_suite_review.py:948 — "self.assertEqual(picks, {'pr-review-toolkit:code-reviewer': 'class code: mod.py',"; tests/test_suite_review.py:943 — "repo.commit({'mod.py': 'def f():\\n    return 2\\n' + 'x = 1\\n' * 100," |  | 4 |
| Claude Code runs the lanes as subagents | MET | plugins/sb-agent-skills/skills/suite-review/SKILL.md:77 — "- `lint`, `scope`, `impact`: for each lane with an `agent` in the plan, spawn"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:91 — "- `security`: spawn `sb-agent-skills:fable-security-reviewer`. The target is this branch's"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:93 — "- When the session cannot spawn another suite agent, run that lane inline. Read the"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:781 — "checked = gate_check(gate_script, raw, LANE_AGENT.get(lane['lane']))"; tests/test_suite_review.py:903 — "self.assertEqual(named, [None, 'review-scope', 'review-impact'])"; tests/test_suite_review.py:809 — "self.assertEqual((lane['status'], lane['defects'], lane['tokens']), ('DONE', [], 0))" |  | 4 |
| Codex runs the lanes with its own reviewers | MET | plugins/sb-agent-skills/skills/suite-review/SKILL.md:105 — "- `lint`, `scope`, `impact`: for each lane with an `agent` in the plan, spawn"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:110 — "- `quality`: run the plan's `codex` command (`codex review --base <base>`)"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:114 — "- `security`: follow the method of the `sb-agent-skills:fable-security-review` skill inline,"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:730 — "'reviewers': picks, 'codex': f'codex review --base {base}'},"; tests/test_suite_review.py:906 — "self.assertTrue((ROOT / f'plugins/sb-agent-skills/codex-agents/{agent}.toml').is_file())"; tests/test_suite_review.py:907 — "self.assertEqual(self.lane(plan, 'quality')['codex'], 'codex review --base main')" |  | 4 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A removed check | tests/test_suite_review.py: SecurityTriggerTest.test_the_judge_reads_a_removed_line_with_its_sign | covered | pass | 4 |
| A large file | tests/test_suite_review.py: SecurityTriggerTest.test_a_large_file_gives_several_pieces_that_hold_each_line | covered | pass | 4 |
| One line over the limit | tests/test_suite_review.py: SecurityTriggerTest.test_one_line_over_the_limit_reaches_the_judge_whole | covered | pass | 4 |
| Documents beside code | tests/test_suite_review.py: SecurityTriggerTest.test_the_judge_reads_no_document_and_no_moved_file | covered | pass | 4 |
| A secret in a removed line | tests/test_suite_review.py: SecurityTriggerTest.test_a_secret_in_a_removed_line_never_reaches_the_judge | covered | pass | 4 |
| A secret at the cut of a long line | tests/test_suite_review.py: SecurityTriggerTest.test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut | covered | pass | 4 |
| A new mode | tests/test_suite_review.py: SecurityTriggerTest.test_a_file_with_no_changed_text_reaches_the_judge_by_its_path | covered | pass | 4 |
| A file with no text | tests/test_suite_review.py: SecurityTriggerTest.test_a_file_with_no_changed_text_reaches_the_judge_by_its_path | covered | pass | 4 |
| A filter for code | tests/test_suite_review.py: SecurityTriggerTest.test_a_change_of_gitattributes_starts_the_security_lane | covered | pass | 4 |
| A submodule moves to another commit | tests/test_suite_review.py: SecurityTriggerTest.test_a_new_commit_of_a_submodule_is_third_party | covered | pass | 4 |
| Plan update | tests/test_suite_review.py: SecurityTriggerTest.test_docs_only_skips | covered | pass | 4 |
| Agent instructions under docs | tests/test_suite_review.py: SecurityTriggerTest.test_agent_instructions_under_docs_or_openspec_are_not_docs_only | covered | pass | 4 |
| Documents and moved code | tests/test_suite_review.py: MovedFilesTest.test_a_document_beside_moved_code_needs_no_judge | covered | pass | 4 |
| Low probability | tests/test_suite_review.py: SecurityTriggerTest.test_judge_low_probability_skips | covered | pass | 4 |
| High probability | tests/test_suite_review.py: SecurityTriggerTest.test_judge_high_probability_fires | covered | pass | 4 |
| Several low answers | tests/test_suite_review.py: SecurityTriggerTest.test_the_highest_low_answer_is_the_reason_of_a_skip | covered | pass | 4 |
| One high answer among several files | tests/test_suite_review.py: SecurityTriggerTest.test_one_high_answer_among_several_files_fires | covered | pass | 4 |
| No judge | tests/test_suite_review.py: SecurityTriggerTest.test_no_judge_command_fires_and_names_the_reason | covered | pass | 4 |
| A judge path that does not exist | tests/test_suite_review.py: SecurityTriggerTest.test_a_judge_path_that_does_not_exist_fires_and_names_the_path | covered | pass | 4 |
| Judge down | tests/test_suite_review.py: SecurityTriggerTest.test_judge_unavailable_fires_with_the_reason | covered | pass | 4 |
| Judge down for one piece | tests/test_suite_review.py: SecurityTriggerTest.test_a_judge_that_fails_for_one_piece_fires | covered | pass | 4 |
| Diff too large for the judge | tests/test_suite_review.py: SecurityTriggerTest.test_over_100_pieces_fire_without_asking | covered | pass | 4 |
| The last allowed piece | tests/test_suite_review.py: SecurityTriggerTest.test_100_pieces_reach_the_judge | covered | pass | 4 |
| One file over the limit of pieces | tests/test_suite_review.py: SecurityTriggerTest.test_one_file_over_the_limit_of_pieces_fires_without_asking | covered | pass | 4 |
| Much text behind the marker | tests/test_suite_review.py: SecurityTriggerTest.test_much_text_behind_the_marker_fires_without_asking | covered | pass | 4 |
| Forced | tests/test_suite_review.py: SecurityTriggerTest.test_forced_on_docs | covered | pass | 4 |
| Moved module | tests/test_suite_review.py: MovedFilesTest.test_a_moved_module_runs_impact_and_no_reviewer_of_content | covered | pass | 4 |
| A move that is not committed | tests/test_suite_review.py: MovedFilesTest.test_a_moved_module_runs_impact_and_no_reviewer_of_content (stage_only=True) | covered | pass | 4 |
| A move to another class | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (another class) | covered | pass | 4 |
| A document that leaves the docs directory | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (a document that leaves docs) | covered | pass | 4 |
| A move that makes a file executable | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (executable) | covered | pass | 4 |
| A moved hook | tests/test_suite_review.py: MovedFilesTest.test_a_moved_file_of_each_sensitive_class_starts_the_security_lane | covered | pass | 4 |
| A moved script with a shell command | tests/test_suite_review.py: MovedFilesTest.test_a_moved_file_with_a_sensitive_line_starts_the_security_lane | covered | pass | 4 |
| A move with an edit | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file (an edit, lines 4) | covered | pass | 4 |
| Attributes that hide code | tests/test_suite_review.py: SecurityTriggerTest.test_gitattributes_of_the_branch_hide_no_line | covered | pass | 4 |
| A worktree file in another encoding | tests/test_suite_review.py: SecurityTriggerTest.test_an_encoding_of_the_worktree_hides_no_line | covered | pass | 4 |
| Other prefixes in the diff | tests/test_suite_review.py: SecurityTriggerTest.test_the_prefix_settings_of_the_operator_hide_no_line | covered | pass | 4 |
| A removed line like a header | tests/test_suite_review.py: SecurityTriggerTest.test_a_removed_line_like_a_header_counts | covered | pass | 4 |
| A script with an early NUL byte | tests/test_suite_review.py: SecurityTriggerTest.test_an_early_nul_byte_hides_no_line_of_code | covered | pass | 4 |
| A late NUL byte | tests/test_suite_review.py: SecurityTriggerTest.test_a_late_nul_byte_hides_no_line (setup.ps1) | covered | pass | 4 |
| An image | tests/test_suite_review.py: SecurityTriggerTest.test_a_binary_file_reaches_the_judge_by_its_path | covered | pass | 4 |
| Archive of a change | tests/test_suite_review.py: MovedFilesTest.test_an_archive_of_a_change_runs_lint_and_scope_only | covered | pass | 4 |
| The same name in another place | tests/test_suite_review.py: MovedFilesTest.test_an_openspec_yaml_in_another_place_is_a_configuration | covered | pass | 4 |
| Small change with a test | tests/test_suite_review.py: SmallChangeTest.test_a_small_change_gets_the_general_reviewer | covered | pass | 4 |
| Small change of tests only | tests/test_suite_review.py: SmallChangeTest.test_a_small_change_of_tests_gets_the_test_reviewer | covered | pass | 4 |
| The limit | tests/test_suite_review.py: SmallChangeTest.test_the_limit_is_100_lines | covered | pass | 4 |
| One very long line | tests/test_suite_review.py: SmallChangeTest.test_a_long_line_counts_for_each_200_characters_that_it_starts | covered | pass | 4 |
| A change of the git attributes | tests/test_suite_review.py: SmallChangeTest.test_a_change_of_gitattributes_is_not_small | covered | pass | 4 |
| A line at the edge of the count | tests/test_suite_review.py: SmallChangeTest.test_a_long_line_counts_for_each_200_characters_that_it_starts (line_count of 200 and 201 characters) | covered | pass | 4 |
| Removed code | tests/test_suite_review.py: SmallChangeTest.test_removed_lines_count | covered | pass | 4 |
| Code with no changed line | tests/test_suite_review.py: SmallChangeTest.test_code_with_no_changed_line_gets_a_reviewer | covered | pass | 4 |
| A large document beside a small fix | tests/test_suite_review.py: SmallChangeTest.test_a_document_does_not_count | covered | pass | 4 |
| Clean change | tests/test_suite_review.py: LintStepTest.test_a_clean_change_needs_no_lint_agent | covered | pass | 4 |
| A gate fires | tests/test_suite_review.py: LintStepTest.test_a_gate_becomes_a_finding_with_the_line_as_evidence | covered | pass | 4 |
| A nomination with a judge | tests/test_suite_review.py: LintStepTest.test_a_nomination_with_a_judge_starts_the_lint_agent | covered | pass | 4 |
| A nomination with no judge | tests/test_suite_review.py: LintStepTest.test_a_nomination_with_no_judge_is_listed_with_no_score | covered | pass | 4 |
| The script fails | tests/test_suite_review.py: LintStepTest.test_a_lint_script_that_fails_blocks_the_lane | covered | pass | 4 |
| A credential in a line | tests/test_suite_review.py: LintStepTest.test_a_credential_stays_out_of_the_lint_report | covered | pass | 4 |
| A credential in the reason of a gate | tests/test_suite_review.py: LintStepTest.test_no_field_holds_a_credential_of_the_line (reason) | covered | pass | 4 |
| A line that the plan cannot find | tests/test_suite_review.py: LintStepTest.test_a_worktree_file_in_another_encoding_shows_no_text | covered | pass | 4 |
| A credential at the cut of a long line | tests/test_suite_review.py: LintStepTest.test_no_field_holds_a_credential_of_the_line (cut) | covered | pass | 4 |
| Small change | tests/test_suite_review.py: EstimateTest.test_the_estimate_of_a_lane_is_the_sum_of_its_agents | covered | pass | 4 |
| A skipped lane | tests/test_suite_review.py: EstimateTest.test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate | covered | pass | 4 |
| The second reader | tests/test_suite_review.py: EstimateTest.test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate | covered | pass | 4 |
| Lint with no agent | tests/test_suite_review.py: EstimateTest.test_the_estimate_of_a_lane_is_the_sum_of_its_agents | covered | pass | 4 |
| Recorded tokens | tests/test_suite_review.py: MergeTest.test_the_report_records_the_tokens_of_a_lane | covered | pass | 4 |
| The number 0 | tests/test_suite_review.py: MergeTest.test_the_number_0_is_a_reported_number | covered | pass | 4 |
| A lane with no number | tests/test_suite_review.py: MergeTest.test_a_missing_tokens_file_changes_nothing_else | covered | pass | 4 |
| A bad number | tests/test_suite_review.py: MergeTest.test_a_bad_number_is_not_reported_and_named | covered | pass | 4 |
| A file that is no JSON object | tests/test_suite_review.py: MergeTest.test_a_tokens_file_that_is_no_object_is_not_used | covered | pass | 4 |
| Docs-only branch | tests/test_suite_review.py: SecurityTriggerTest.test_docs_only_skips | covered | pass | 4 |
| Quality reviewers by file class | tests/test_suite_review.py: LanesTest.test_quality_picks_by_file_class | covered | pass | 4 |
| Claude Code CLI review | tests/test_suite_review.py: LintStepTest.test_the_plan_names_the_suite_agents_that_both_harnesses_have; LintStepTest.test_a_clean_change_needs_no_lint_agent; MergeTest.test_prose_lane_is_blocked_and_kept | covered | not-run | 4 |
| Codex CLI review | tests/test_suite_review.py: LintStepTest.test_the_plan_names_the_suite_agents_that_both_harnesses_have | covered | pass | 4 |

### Not run

- Claude Code CLI review: no verification run names MergeTest.test_prose_lane_is_blocked_and_kept

## Verification runs

- exit 0: `mise run test tests/test_suite_review.py` (round 4)
- exit 0: `mise run lint` (round 4)
- exit 0: `mise run check` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_judge_reads_a_removed_line_with_its_sign` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_large_file_gives_several_pieces_that_hold_each_line` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_line_over_the_limit_reaches_the_judge_whole` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_judge_reads_no_document_and_no_moved_file` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_secret_in_a_removed_line_never_reaches_the_judge` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_file_with_no_changed_text_reaches_the_judge_by_its_path` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_change_of_gitattributes_starts_the_security_lane` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_new_commit_of_a_submodule_is_third_party` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_docs_only_skips` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_agent_instructions_under_docs_or_openspec_are_not_docs_only` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_document_beside_moved_code_needs_no_judge` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_low_probability_skips` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_high_probability_fires` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_highest_low_answer_is_the_reason_of_a_skip` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_high_answer_among_several_files_fires` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_no_judge_command_fires_and_names_the_reason` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_judge_path_that_does_not_exist_fires_and_names_the_path` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_unavailable_fires_with_the_reason` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_judge_that_fails_for_one_piece_fires` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_over_100_pieces_fire_without_asking` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_100_pieces_reach_the_judge` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_file_over_the_limit_of_pieces_fires_without_asking` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_much_text_behind_the_marker_fires_without_asking` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_forced_on_docs` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_module_runs_impact_and_no_reviewer_of_content` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_file_of_each_sensitive_class_starts_the_security_lane` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_file_with_a_sensitive_line_starts_the_security_lane` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_small_edit_of_a_large_moved_file_is_no_move` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_gitattributes_of_the_branch_hide_no_line` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_an_encoding_of_the_worktree_hides_no_line` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_prefix_settings_of_the_operator_hide_no_line` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_removed_line_like_a_header_counts` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_an_early_nul_byte_hides_no_line_of_code` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_late_nul_byte_hides_no_line` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_binary_file_reaches_the_judge_by_its_path` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_an_archive_of_a_change_runs_lint_and_scope_only` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_an_openspec_yaml_in_another_place_is_a_configuration` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_small_change_gets_the_general_reviewer` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_small_change_of_tests_gets_the_test_reviewer` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_the_limit_is_100_lines` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_long_line_counts_for_each_200_characters_that_it_starts` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_change_of_gitattributes_is_not_small` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_removed_lines_count` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_code_with_no_changed_line_gets_a_reviewer` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_document_does_not_count` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_clean_change_needs_no_lint_agent` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_gate_becomes_a_finding_with_the_line_as_evidence` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_nomination_with_a_judge_starts_the_lint_agent` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_nomination_with_no_judge_is_listed_with_no_score` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_lint_script_that_fails_blocks_the_lane` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_credential_stays_out_of_the_lint_report` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_no_field_holds_a_credential_of_the_line` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_worktree_file_in_another_encoding_shows_no_text` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::EstimateTest::test_the_estimate_of_a_lane_is_the_sum_of_its_agents` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::EstimateTest::test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_the_report_records_the_tokens_of_a_lane` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_the_number_0_is_a_reported_number` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_missing_tokens_file_changes_nothing_else` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_bad_number_is_not_reported_and_named` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_tokens_file_that_is_no_object_is_not_used` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LanesTest::test_quality_picks_by_file_class` (round 4)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_the_plan_names_the_suite_agents_that_both_harnesses_have` (round 4)

## Dropped

None.

## Lens notes

- verify: All five read checks of tasks 2.2, 3.2 and 4.3 hold: SKILL.md lines 30-34, 46-53, 86-90, 96-101 and 112, and references/judge.md lines 24-26 make the statements.
- verify: Prior rows R-15, R-16, R-20 and R-21 of this batch are gone at head: the spec now uses a line of 20,000 characters and the test runs the whole plan, and the docs requirement names the root and a document extension as the code does.
- verify: The test of the scenario A filter for code asserts the reason but not an empty judge log. The class check returns before any judge call, and test_each_fire_class asserts the empty log for the same loop, so no finding.
- verify: ask_pieces: a worker that has dequeued an earlier piece but not yet checked `decided` can skip it when a later piece decides first. The trigger still fires, and only the reason can differ from the first deciding piece. The window is a few bytecodes against a subprocess call of a later piece, so no order of events with correct timing is named; no finding.
- verify: unlisted-edge: an instruction file with a template suffix, such as CLAUDE.md.tmpl outside a skills directory, does not match INSTRUCTIONS in path_classes, so it gets no class agent-instructions. No scenario and no line of Not covered names it.
- verify: The wait in test_a_deciding_answer_stops_the_calls_that_did_not_start holds: a worker takes a piece of 8 or more only after it finished a piece below 8, which set `decided` before it returned.
- verify: Prior rows R-17, R-18, R-19, R-22 and R-23 are gone at head: the scenario Attributes that hide code now puts .gitattributes in the base, test_a_late_nul_byte_hides_no_line has a setup.ps1 case that fails with read() of the whole file, and the requirement and D1 now state the exception for a name that is not UTF-8.
- verify: In test_a_line_that_the_plan_cannot_find_shows_no_text, the accent and form-feed subtests get the marker from the credential in the whole line, not from a missing line. The quoted-name subtest and test_a_worktree_file_in_another_encoding_shows_no_text do reach the branch for a missing line, so the scenario has a test.
- verify: The scenario The second reader is graded on the estimate assertion. The test does not assert that the lane runs. LanesTest.test_second_reader_only_when_asked covers that.
- verify: Batch 2 reads no read check of tasks.md. All tasks in apply.json are done.
- verify: unlisted-edge: tokens.json with a float that has a whole value, such as {"scope": 87000.0}, gives null, because recorded_tokens accepts only a JSON integer (type(value) is int, suite_review.py:823). The sentence says null for a number that is no whole number. I read 'whole number' as a JSON integer, as the test with 1.5 does, so I raise no defect. The session writes the sum of integer subagent_tokens, so it does not write such a value.
- verify: The SHALL sentences of 'Claude Code runs the lanes as subagents' and 'Codex runs the lanes with its own reviewers' about what the session spawns are skill text in SKILL.md (lines 73-115). Their scenarios at head assert the plan output and the merge gate, which the script tests prove. No eval run on a fixture was read for the session behavior.
- verify: SKILL.md line 106 names ~/.codex/agents/ where the requirement names plugins/sb-agent-skills/codex-agents/. README.md line 44 says the install copies codex-agents/ to ~/.codex/agents/, so both name the same files.
- verify: The full run of tests/test_suite_review.py exited 0, and each named test of this batch has its own passing run in verification-runs.txt, except test_second_reader_only_when_asked and test_prose_lane_is_blocked_and_kept, which pass in the full run.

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
| R-23 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"No setting hides a changed line from the plan"] | fixed | 25e38a070c4f5f5f89133346da12ac46d896feac | 4 |  |  | the requirement 'No setting hides a changed line from the plan' is PARTIAL: The scenario `Attributes that hide code` says "the judge receives the lines of the module". When the branch adds `.gitattributes`, the class `hooks` fires and the judge receives nothing. The only test of the scenario `A late NUL byte` passes without the limit of 8,000 bytes. |
| R-24 | 4 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py",714] | fixed | 25e38a070c4f5f5f89133346da12ac46d896feac | 4 |  |  | plan() runs binary() before settle_moves(), and binary() sees only the new path of a rename. When settle_moves splits a moved file with a sensitive class into D and A, the D entry keeps every changed line, NUL bytes included, and quality_picks counts them. Example: a branch moves tests/hooks/a.bin, with a NUL byte on its first line, to tests/hooks/b.bin with the same content. The classes are test and hooks, so the move is split, b.bin counts 0 lines, and a.bin counts each of its lines. The A entry also loses its binary mark. |
| R-25 | 4 | 4 | should-fix | in-change | unmet-requirement | ["artifact",["review","not-run"],"Claude Code CLI review"] | fixed | 25e38a070c4f5f5f89133346da12ac46d896feac | 4 |  |  | covered row 'Claude Code CLI review' has no verification run |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/suite-review-sizing/.openspec.yaml | 2f89f1befa219f2f180062b866c7ff51166c4b1f |  |
| openspec/changes/suite-review-sizing/clarify.md | 9e07bff5160861b39ec6082c999d4ec68a259402 |  |
| openspec/changes/suite-review-sizing/design.md | da4282375240d4fac742b7e1f42b17b4ef3ab122 |  |
| openspec/changes/suite-review-sizing/explore.md | 669a7b8e200cbd72f725bdea9e249a0e6c3e677e |  |
| openspec/changes/suite-review-sizing/proposal.md | 0ba4087f1e6567c198baa4b752ea863c822a073a |  |
| openspec/changes/suite-review-sizing/specs/security-trigger/spec.md | 92301be75c2ab9135c72f335928204f243a1ce38 |  |
| openspec/changes/suite-review-sizing/specs/suite-review/spec.md | 72f9b85acdb73fadca4fa2c07d0033c863e1e03e |  |
| openspec/changes/suite-review-sizing/tasks.md | sha256:412dc4322dddff2019071bb062829e5aacf0e3a56b40da6e4054a4e042f99304 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py | e20d89cd74ec9af4eecd9742cbd5c0419fe55cb5 | sha256:30a083aceb6aa5cc6ed0ba543cf6cfd20832549cb2b9cd49a2d16b7a5a445c06 |
| plugins/sb-agent-skills/skills/suite-review/SKILL.md | 6163eebc5bb7731527d0d77bc66717314f70ca01 | sha256:71ddc1fe7c4e88f39ede12091c724be46861ee53ce9ae0b686a00a3af7e4dab3 |
| plugins/sb-agent-skills/skills/suite-review/references/judge.md | ce4fba1829e69f3c0b266b8b098eefec97eceeb3 | sha256:25e49719c717698bafd61858389c7acd895bc23b9d574054836f24bb678b06ec |
| plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py | 247d6b4f1cecbdabbb13ac58b9f742680474246d | sha256:89abe25f89aee694bbab2cff5ecba72aeb500a2ea8ce7fb00fadeee0e08cea56 |
| tests/fixtures/self-merge/report.json | 1cb57cac480746822abb9707ade44badaa3f8093 | sha256:d613bdb01370f80cce51489d9588589a8bf76df218e8cbf5d85034837f7b784b |
| tests/fixtures/suite-review/judge | 33e4f16eb013a3c191379c92a1a9e8b625238252 | sha256:6222031dfe5075cb2bbed88e4434cc692463a0bf5074d59d53566c086dcb78e6 |
| tests/test_suite_review.py | f637bb55a518767d36538e915d0cc4ae17596db7 | sha256:3a8cd7404ac483dec21e2a4fc6a0a6636c71199a91e2ff428067625064f57ddc |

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
