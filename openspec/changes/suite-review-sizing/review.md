---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-18T19:33:30+00:00
head: 86a97bf7c0fa19532b73599b476b8c6ce2afe643
round: 3
next_id: 24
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
| R-15 | verify | blocker | in-change | The scenario `A secret at the cut of a long line` cannot hold. Its line of 30,000 characters looks like a secret, so it passes the limit of 20,000 hidden characters. `security_decision` then starts the lane with no call, and the judge receives nothing instead of the marker. The test does not show this, because it calls `judge_pieces` directly and never runs the trigger. | specs/security-trigger/spec.md > Scenario: A secret at the cut of a long line — "a diff adds a line of 30,000 characters with an access key across the limit of a piece" | Change the scenario to a line of at most 20,000 characters whose access key still crosses the limit of a piece, for example 20,000 characters with the key at the end. Run that diff through `plan` in the test and assert the exact state that the judge receives. The code needs no change, because the limit of hidden characters is the rule of `The trigger fails toward running`. |  |  | unmet-requirement |
| R-16 | verify | blocker | in-change | The requirement says that a change of only a README or changelog file never fires, with no limit on its place or name. The code skips only such a file at the root, and only with a document extension. A change of only `tools/README.md`, or of only a root file `README` with no extension, goes to the judge, and with `--no-judge` it fires with `judge off`. The module text and `SKILL.md` state the limit to the root, so the text of the requirement is the part that is wrong. | specs/security-trigger/spec.md > Requirement: Docs prose alone never fires — "or a README or changelog file, and no sensitive class matched, the trigger SHALL NOT fire" | In the delta spec, write `or a README or changelog file with a document extension at the root of the repository`. Keep the code, because an agent or a tool can read a README in another directory. |  | severity? should-fix 0.79 | unmet-requirement |
| R-17 | verify | blocker | in-change | The scenario `Attributes that hide code` cannot hold. Its branch adds `.gitattributes`, so the file has the class `hooks`, the security lane fires on the class, and the judge is never asked. The scenario says that the judge receives the lines of the module. The spec of security-trigger says the opposite for the same input. The test puts `.gitattributes` in the base, so it does not run the WHEN step. | specs/suite-review/spec.md > Scenario: Attributes that hide code — "the quality lane is not small, and the judge receives the lines of the module" | Change the WHEN step of the scenario: the base has `.gitattributes` with the line `*.py -diff`, and a branch adds a module of 102 lines. The present code and test then prove it. |  |  | unmet-requirement |
| R-18 | verify | blocker | in-change | test_a_late_nul_byte_hides_no_line does not test the limit of 8,000 bytes. `tool` has no extension and `tool.py` has an extension of code, so `binary()` returns False before it reads the file. If `read(8000)` becomes `read()`, each test still passes, and a text file with another extension and a late NUL byte loses its lines. The test with 7,999 characters covers only the other side of the limit. | tests/test_suite_review.py:546 — "for path, text in (('tool', " | Add a case with an extension that is not in CODE_EXT and with no `#!`, for example `setup.ps1` with a NUL byte after the first 8,000 bytes, and assert `judge p=0.90`. Use such a name in the scenario `A late NUL byte` too. |  | severity? should-fix 0.62 | false-test |
| R-19 | verify | blocker | in-change | `only_moved` has a condition that no artifact states: a path that is not UTF-8 never counts as only moved. For an exact rename of `src/a.py` to a name in `lib/` with the byte 0xE9, the requirement says one file with both paths, and the plan gives a deleted and an added file. The result is safe, because the review only gets larger, but neither the requirement, D1 nor `Not covered` names this exception. | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:344 — "'\\ufffd' not in old + new" | Keep the code. Add a line to `## Not covered` of design.md, beside the line of the moved empty file: a moved file whose name is not UTF-8 is listed as a deleted and an added file. Name the condition in D1 too. |  |  | unmet-requirement |
| R-20 | verify | blocker | in-change | the requirement 'The judge reads one file at a time' is PARTIAL: The scenario `A secret at the cut of a long line` says `the judge receives the marker and no part of the line`. For its input, a line of 30,000 characters with an access key, the trigger fires with `over 20000 characters hidden from the judge` and the judge receives nothing. The test calls judge_pieces alone, so it does not show this. The rest of the requirement holds. The scenario is wrong, not the code. | review > requirement — "The judge reads one file at a time" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-21 | verify | blocker | in-change | the requirement 'Docs prose alone never fires' is PARTIAL: The requirement says `or a README or changelog file, and no sensitive class matched, the trigger SHALL NOT fire`. A change of only `tools/README.md` is such an input, and with `--no-judge` the trigger fires with `judge off`. A root file `README` with no extension gives the same result. The three scenarios hold and have tests. The text of the requirement needs the limit that the code and SKILL.md state. | review > requirement — "Docs prose alone never fires" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-22 | verify | blocker | in-change | the requirement 'A file that only moved has no changed content' is PARTIAL: The sentence says: "the plan SHALL list one file with both paths and SHALL count no changed line for it". For an exact rename of `src/a.py` to a name in `lib/` with the byte 0xE9, `only_moved` returns False and the plan lists a deleted and an added file. No artifact names this exception. Each scenario holds and has a test. | review > requirement — "A file that only moved has no changed content" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-23 | verify | blocker | in-change | the requirement 'No setting hides a changed line from the plan' is PARTIAL: The scenario `Attributes that hide code` says "the judge receives the lines of the module". When the branch adds `.gitattributes`, the class `hooks` fires and the judge receives nothing. The only test of the scenario `A late NUL byte` passes without the limit of 8,000 bytes. | review > requirement — "No setting hides a changed line from the plan" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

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

## Judge

judge: 10 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The judge reads one file at a time | PARTIAL | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:572 — "if hidden_chars(code, changed) > JUDGE_HIDDEN_CHARS:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:436 — "kept = secret_free([text for _, text in lines])"; tests/test_suite_review.py:565 — "piece, = sr.judge_pieces([{'path': 'a.py', 'status': 'A', 'classes': ['code']}], changed)" | The scenario `A secret at the cut of a long line` says `the judge receives the marker and no part of the line`. For its input, a line of 30,000 characters with an access key, the trigger fires with `over 20000 characters hidden from the judge` and the judge receives nothing. The test calls judge_pieces alone, so it does not show this. The rest of the requirement holds. The scenario is wrong, not the code. | 3 |
| A change of the git attributes fires the trigger | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:230 — "if 'hooks' in parts[:-1] or 'hook' in name.lower() or name == '.gitattributes':"; tests/test_suite_review.py:477 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class hooks: {path}')"; tests/test_suite_review.py:113 — "self.assertEqual(self.judge_calls(), [])" |  | 3 |
| A new commit of a submodule fires the trigger | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:363 — "if SUBMODULE in (old_mode, new_mode):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:391 — "classes = path_classes(path) \| ({'third-party'} if f.get('submodule') else set())"; tests/test_suite_review.py:470 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class third-party: vendor/lib')" |  | 3 |
| Docs prose alone never fires | PARTIAL | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:255 — "return parts[0] in ('docs', 'openspec') or (len(parts) == 1 and name.startswith(('README', 'CHANGELOG')))"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:566 — "return False, 'skip (docs and moved files only)'"; tests/test_suite_review.py:627 — "self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'security')['reason'], 'skip (docs and moved files only)')" | The requirement says `or a README or changelog file, and no sensitive class matched, the trigger SHALL NOT fire`. A change of only `tools/README.md` is such an input, and with `--no-judge` the trigger fires with `judge off`. A root file `README` with no extension gives the same result. The three scenarios hold and have tests. The text of the requirement needs the limit that the code and SKILL.md state. | 3 |
| The judge decides the unclassified remainder | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:539 — "for answer in pool.map(ask, pieces):"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:580 — "if answer['probability'] >= JUDGE_THRESHOLD:"; tests/test_suite_review.py:320 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge p=0.55'))"; tests/test_suite_review.py:326 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (judge p=0.20)')"; tests/test_suite_review.py:500 — "self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge p=0.40')" |  | 3 |
| The trigger fails toward running | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:575 — "if len(pieces) > JUDGE_PIECES:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:579 — "return True, f'judge unavailable ({answer.problem})'"; tests/test_suite_review.py:333 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge unavailable (no key file)'))"; tests/test_suite_review.py:389 — "self.assertEqual((security['runs'], security['reason']), (True, 'judge text over 100 pieces'))"; tests/test_suite_review.py:403 — "self.assertEqual((runs, reason, ask.call_count), (False, 'skip (judge p=0.08)', 100))" |  | 3 |
| A file that only moved has no changed content | PARTIAL | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:344 — "'\\ufffd' not in old + new"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:369 — "files.append({'path': target, 'status': 'R', 'from': path})"; tests/test_suite_review.py:618 — "self.assertEqual(self.files(result), [('lib/a.py', 'R', 'src/a.py')])" | The sentence says: "the plan SHALL list one file with both paths and SHALL count no changed line for it". For an exact rename of `src/a.py` to a name in `lib/` with the byte 0xE9, `only_moved` returns False and the plan lists a deleted and an added file. No artifact names this exception. Each scenario holds and has a test. | 3 |
| No setting hides a changed line from the plan | PARTIAL | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:709 — "'--no-color', '--no-ext-diff', '--no-textconv', '--text', '--no-renames'"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:558 — "return True, f'class {cls}: {path}'"; tests/test_suite_review.py:574 — "self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'quality')['lines'], 101)" | The scenario `Attributes that hide code` says "the judge receives the lines of the module". When the branch adds `.gitattributes`, the class `hooks` fires and the judge receives nothing. The only test of the scenario `A late NUL byte` passes without the limit of 8,000 bytes. | 3 |
| The record file of a change is a document | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:261 — "return parts[:2] == ('openspec', 'changes') and parts[-1] == '.openspec.yaml'"; tests/test_suite_review.py:707 — "self.assertEqual([lane['lane'] for lane in result['lanes'] if lane['runs']], ['lint', 'scope'])"; tests/test_suite_review.py:714 — "self.assertEqual(result['files'][0]['classes'], ['config'])" |  | 3 |
| A small change gets one quality reviewer | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:598 — "small = lines <= SMALL_LINES and not any("; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:587 — "return sum(max(1, math.ceil(len(text) / LINE_CHARS)) for text in texts)"; tests/test_suite_review.py:740 — "self.assertEqual(found, (['code-reviewer'], True, 4, 'small change (4 lines): mod.py'))"; tests/test_suite_review.py:746 — "(['code-reviewer'], True, 100))" |  | 3 |
| The plan step writes the lint report | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:719 — "score = bool(lint['nominations']) and not no_judge and judge_command(judge)[0] is not None"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:640 — "if line is None or any(CREDENTIAL.search(text)"; tests/test_suite_review.py:804 — "('LINT-1', 'minor', 'CONFIRMED', 2, 'tests/test_mod.py:2: time.sleep(2)'))"; tests/test_suite_review.py:845 — "self.assertNotIn(AWS_KEY[:8], (run / 'lint.txt').read_text())" |  | 3 |
| The plan estimates the tokens of each lane | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:658 — "return sum(ESTIMATE[agent] for agent in agents if agent)"; tests/test_suite_review.py:904 — "self.assertTrue(0 < estimates[0] < estimates[1], estimates)"; tests/test_suite_review.py:914 — "self.assertIsNone(self.lane(result, name)['estimate_tokens'])" |  | 3 |
| The merged report records the tokens of each lane | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:842 — "entry['tokens'] = 0 if lane.get('agent', '') is None else tokens.get(lane['lane'])"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:821 — "if lane in LANES and type(value) is int and value >= 0}"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:874 — ""not reported" if l["tokens"] is None else format(l["tokens"], ",")"; tests/test_suite_review.py:1060 — "self.assertEqual((tokens, errors), ({**self.NO_TOKENS, 'scope': 87000}, ''))"; tests/test_suite_review.py:1070 — "self.assertEqual((tokens['scope'], tokens['lint']), (0, 0))"; tests/test_suite_review.py:1077 — "self.assertRegex(markdown, r'\\\| scope \\\| .* \\\| not reported \\\|')"; tests/test_suite_review.py:1082 — "self.assertIn('impact, quality, scope', errors)"; tests/test_suite_review.py:1088 — "self.assertEqual(tokens, self.NO_TOKENS)" |  | 3 |
| The plan names each lane and why | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:721 — "{'lane': 'lint', 'runs': True, 'reason': 'always', 'agent': 'review-lint' if score else None},"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:605 — "picks += [{'agent': agent, 'reason': f'class {cls}: {path}'} for agent in agents]"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:730 — "{'lane': 'second-reader', 'runs': second_reader,"; tests/test_suite_review.py:144 — "(False, 'skip (docs only)'))"; tests/test_suite_review.py:146 — "(False, 'no code changed'))"; tests/test_suite_review.py:934 — "self.assertEqual(picks, {'pr-review-toolkit:code-reviewer': 'class code: mod.py'," |  | 3 |
| Claude Code runs the lanes as subagents | MET | plugins/sb-agent-skills/skills/suite-review/SKILL.md:77 — "`lint`, `scope`, `impact`: for each lane with an `agent` in the plan, spawn"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:91 — "`security`: spawn `sb-agent-skills:fable-security-reviewer`."; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:719 — "score = bool(lint['nominations']) and not no_judge and judge_command(judge)[0] is not None"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:779 — "checked = gate_check(gate_script, raw, LANE_AGENT.get(lane['lane']))"; tests/test_suite_review.py:889 — "self.assertEqual(named, [None, 'review-scope', 'review-impact'])"; tests/test_suite_review.py:799 — "self.assertIsNone(self.lane(plan, 'lint')['agent'])"; tests/test_suite_review.py:993 — "self.assertEqual(lanes['impact']['status'], 'BLOCKED')" |  | 3 |
| Codex runs the lanes with its own reviewers | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:728 — "'reviewers': picks, 'codex': f'codex review --base {base}'},"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:111 — "and convert its output. It is one reviewer at each size of the change."; plugins/sb-agent-skills/skills/suite-review/SKILL.md:114 — "`security`: follow the method of the `sb-agent-skills:fable-security-review` skill inline,"; tests/test_suite_review.py:892 — "self.assertTrue((ROOT / f'plugins/sb-agent-skills/codex-agents/{agent}.toml').is_file())"; tests/test_suite_review.py:893 — "self.assertEqual(self.lane(plan, 'quality')['codex'], 'codex review --base main')" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A removed check | tests/test_suite_review.py: SecurityTriggerTest.test_the_judge_reads_a_removed_line_with_its_sign | covered | pass | 3 |
| A large file | tests/test_suite_review.py: SecurityTriggerTest.test_a_large_file_gives_several_pieces_that_hold_each_line | covered | pass | 3 |
| One line over the limit | tests/test_suite_review.py: SecurityTriggerTest.test_one_line_over_the_limit_reaches_the_judge_whole | covered | pass | 3 |
| Documents beside code | tests/test_suite_review.py: SecurityTriggerTest.test_the_judge_reads_no_document_and_no_moved_file | covered | pass | 3 |
| A secret in a removed line | tests/test_suite_review.py: SecurityTriggerTest.test_a_secret_in_a_removed_line_never_reaches_the_judge | covered | pass | 3 |
| A secret at the cut of a long line | tests/test_suite_review.py: SecurityTriggerTest.test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut | partial | pass | 3 |
| A new mode | tests/test_suite_review.py: SecurityTriggerTest.test_a_file_with_no_changed_text_reaches_the_judge_by_its_path | covered | pass | 3 |
| A file with no text | tests/test_suite_review.py: SecurityTriggerTest.test_a_file_with_no_changed_text_reaches_the_judge_by_its_path | covered | pass | 3 |
| A filter for code | tests/test_suite_review.py: SecurityTriggerTest.test_a_change_of_gitattributes_starts_the_security_lane | covered | pass | 3 |
| A submodule moves to another commit | tests/test_suite_review.py: SecurityTriggerTest.test_a_new_commit_of_a_submodule_is_third_party | covered | pass | 3 |
| Plan update | tests/test_suite_review.py: SecurityTriggerTest.test_docs_only_skips | covered | pass | 3 |
| Agent instructions under docs | tests/test_suite_review.py: SecurityTriggerTest.test_agent_instructions_under_docs_or_openspec_are_not_docs_only | covered | pass | 3 |
| Documents and moved code | tests/test_suite_review.py: MovedFilesTest.test_a_document_beside_moved_code_needs_no_judge | covered | pass | 3 |
| Low probability | tests/test_suite_review.py: SecurityTriggerTest.test_judge_low_probability_skips | covered | pass | 3 |
| High probability | tests/test_suite_review.py: SecurityTriggerTest.test_judge_high_probability_fires | covered | pass | 3 |
| Several low answers | tests/test_suite_review.py: SecurityTriggerTest.test_the_highest_low_answer_is_the_reason_of_a_skip | covered | pass | 3 |
| One high answer among several files | tests/test_suite_review.py: SecurityTriggerTest.test_one_high_answer_among_several_files_fires | covered | pass | 3 |
| No judge | tests/test_suite_review.py: SecurityTriggerTest.test_no_judge_command_fires_and_names_the_reason | covered | pass | 3 |
| A judge path that does not exist | tests/test_suite_review.py: SecurityTriggerTest.test_a_judge_path_that_does_not_exist_fires_and_names_the_path | covered | pass | 3 |
| Judge down | tests/test_suite_review.py: SecurityTriggerTest.test_judge_unavailable_fires_with_the_reason | covered | pass | 3 |
| Judge down for one piece | tests/test_suite_review.py: SecurityTriggerTest.test_a_judge_that_fails_for_one_piece_fires | covered | pass | 3 |
| Diff too large for the judge | tests/test_suite_review.py: SecurityTriggerTest.test_over_100_pieces_fire_without_asking | covered | pass | 3 |
| The last allowed piece | tests/test_suite_review.py: SecurityTriggerTest.test_100_pieces_reach_the_judge | covered | pass | 3 |
| One file over the limit of pieces | tests/test_suite_review.py: SecurityTriggerTest.test_one_file_over_the_limit_of_pieces_fires_without_asking | covered | pass | 3 |
| Much text behind the marker | tests/test_suite_review.py: SecurityTriggerTest.test_much_text_behind_the_marker_fires_without_asking | covered | pass | 3 |
| Forced | tests/test_suite_review.py: SecurityTriggerTest.test_forced_on_docs | covered | pass | 3 |
| Moved module | tests/test_suite_review.py: MovedFilesTest.test_a_moved_module_runs_impact_and_no_reviewer_of_content | covered | pass | 3 |
| A move that is not committed | tests/test_suite_review.py: MovedFilesTest.test_a_moved_module_runs_impact_and_no_reviewer_of_content | covered | pass | 3 |
| A move to another class | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file | covered | pass | 3 |
| A document that leaves the docs directory | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file | covered | pass | 3 |
| A move that makes a file executable | tests/test_suite_review.py: MovedFilesTest.test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file | covered | pass | 3 |
| A moved hook | tests/test_suite_review.py: MovedFilesTest.test_a_moved_file_of_each_sensitive_class_starts_the_security_lane | covered | pass | 3 |
| A moved script with a shell command | tests/test_suite_review.py: MovedFilesTest.test_a_moved_file_with_a_sensitive_line_starts_the_security_lane | covered | pass | 3 |
| A move with an edit | tests/test_suite_review.py: MovedFilesTest.test_a_small_edit_of_a_large_moved_file_is_no_move | covered | pass | 3 |
| Attributes that hide code | tests/test_suite_review.py: SecurityTriggerTest.test_gitattributes_of_the_branch_hide_no_line | partial | pass | 3 |
| A worktree file in another encoding | tests/test_suite_review.py: SecurityTriggerTest.test_an_encoding_of_the_worktree_hides_no_line | covered | pass | 3 |
| Other prefixes in the diff | tests/test_suite_review.py: SecurityTriggerTest.test_the_prefix_settings_of_the_operator_hide_no_line | covered | pass | 3 |
| A removed line like a header | tests/test_suite_review.py: SecurityTriggerTest.test_a_removed_line_like_a_header_counts | covered | pass | 3 |
| A script with an early NUL byte | tests/test_suite_review.py: SecurityTriggerTest.test_an_early_nul_byte_hides_no_line_of_code | covered | pass | 3 |
| A late NUL byte | tests/test_suite_review.py: SecurityTriggerTest.test_a_late_nul_byte_hides_no_line | partial | pass | 3 |
| An image | tests/test_suite_review.py: SecurityTriggerTest.test_a_binary_file_reaches_the_judge_by_its_path | covered | pass | 3 |
| Archive of a change | tests/test_suite_review.py: MovedFilesTest.test_an_archive_of_a_change_runs_lint_and_scope_only | covered | pass | 3 |
| The same name in another place | tests/test_suite_review.py: MovedFilesTest.test_an_openspec_yaml_in_another_place_is_a_configuration | covered | pass | 3 |
| Small change with a test | tests/test_suite_review.py: SmallChangeTest.test_a_small_change_gets_the_general_reviewer | covered | pass | 3 |
| Small change of tests only | tests/test_suite_review.py: SmallChangeTest.test_a_small_change_of_tests_gets_the_test_reviewer | covered | pass | 3 |
| The limit | tests/test_suite_review.py: SmallChangeTest.test_the_limit_is_100_lines | covered | pass | 3 |
| One very long line | tests/test_suite_review.py: SmallChangeTest.test_a_long_line_counts_for_each_200_characters_that_it_starts | covered | pass | 3 |
| A change of the git attributes | tests/test_suite_review.py: SmallChangeTest.test_a_change_of_gitattributes_is_not_small | covered | pass | 3 |
| A line at the edge of the count | tests/test_suite_review.py: SmallChangeTest.test_a_long_line_counts_for_each_200_characters_that_it_starts | covered | pass | 3 |
| Removed code | tests/test_suite_review.py: SmallChangeTest.test_removed_lines_count | covered | pass | 3 |
| Code with no changed line | tests/test_suite_review.py: SmallChangeTest.test_code_with_no_changed_line_gets_a_reviewer | covered | pass | 3 |
| A large document beside a small fix | tests/test_suite_review.py: SmallChangeTest.test_a_document_does_not_count | covered | pass | 3 |
| Clean change | tests/test_suite_review.py: LintStepTest.test_a_clean_change_needs_no_lint_agent | covered | pass | 3 |
| A gate fires | tests/test_suite_review.py: LintStepTest.test_a_gate_becomes_a_finding_with_the_line_as_evidence | covered | pass | 3 |
| A nomination with a judge | tests/test_suite_review.py: LintStepTest.test_a_nomination_with_a_judge_starts_the_lint_agent | covered | pass | 3 |
| A nomination with no judge | tests/test_suite_review.py: LintStepTest.test_a_nomination_with_no_judge_is_listed_with_no_score | covered | pass | 3 |
| The script fails | tests/test_suite_review.py: LintStepTest.test_a_lint_script_that_fails_blocks_the_lane | covered | pass | 3 |
| A credential in a line | tests/test_suite_review.py: LintStepTest.test_a_credential_stays_out_of_the_lint_report | covered | pass | 3 |
| A credential in the reason of a gate | tests/test_suite_review.py: LintStepTest.test_no_field_holds_a_credential_of_the_line | covered | pass | 3 |
| A line that the plan cannot find | tests/test_suite_review.py: LintStepTest.test_a_worktree_file_in_another_encoding_shows_no_text | covered | pass | 3 |
| A credential at the cut of a long line | tests/test_suite_review.py: LintStepTest.test_no_field_holds_a_credential_of_the_line | covered | pass | 3 |
| Small change | tests/test_suite_review.py: EstimateTest.test_the_estimate_of_a_lane_is_the_sum_of_its_agents | covered | pass | 3 |
| A skipped lane | tests/test_suite_review.py: EstimateTest.test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate | covered | pass | 3 |
| The second reader | tests/test_suite_review.py: EstimateTest.test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate | covered | pass | 3 |
| Lint with no agent | tests/test_suite_review.py: EstimateTest.test_the_estimate_of_a_lane_is_the_sum_of_its_agents | covered | pass | 3 |
| Recorded tokens | tests/test_suite_review.py: MergeTest.test_the_report_records_the_tokens_of_a_lane | covered | pass | 3 |
| The number 0 | tests/test_suite_review.py: MergeTest.test_the_number_0_is_a_reported_number | covered | pass | 3 |
| A lane with no number | tests/test_suite_review.py: MergeTest.test_a_missing_tokens_file_changes_nothing_else | covered | pass | 3 |
| A bad number | tests/test_suite_review.py: MergeTest.test_a_bad_number_is_not_reported_and_named | covered | pass | 3 |
| A file that is no JSON object | tests/test_suite_review.py: MergeTest.test_a_tokens_file_that_is_no_object_is_not_used | covered | pass | 3 |
| Docs-only branch | tests/test_suite_review.py: SecurityTriggerTest.test_docs_only_skips | covered | pass | 3 |
| Quality reviewers by file class | tests/test_suite_review.py: LanesTest.test_quality_picks_by_file_class | covered | pass | 3 |
| Claude Code CLI review | tests/test_suite_review.py: LintStepTest.test_the_plan_names_the_suite_agents_that_both_harnesses_have | covered | pass | 3 |
| Codex CLI review | tests/test_suite_review.py: LintStepTest.test_the_plan_names_the_suite_agents_that_both_harnesses_have | covered | pass | 3 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_suite_review.py` (round 3)
- exit 0: `mise run lint` (round 3)
- exit 0: `mise run check` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_judge_reads_a_removed_line_with_its_sign` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_large_file_gives_several_pieces_that_hold_each_line` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_line_over_the_limit_reaches_the_judge_whole` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_judge_reads_no_document_and_no_moved_file` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_secret_in_a_removed_line_never_reaches_the_judge` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_file_with_no_changed_text_reaches_the_judge_by_its_path` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_change_of_gitattributes_starts_the_security_lane` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_new_commit_of_a_submodule_is_third_party` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_docs_only_skips` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_agent_instructions_under_docs_or_openspec_are_not_docs_only` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_document_beside_moved_code_needs_no_judge` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_low_probability_skips` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_high_probability_fires` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_highest_low_answer_is_the_reason_of_a_skip` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_high_answer_among_several_files_fires` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_no_judge_command_fires_and_names_the_reason` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_judge_path_that_does_not_exist_fires_and_names_the_path` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_judge_unavailable_fires_with_the_reason` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_judge_that_fails_for_one_piece_fires` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_over_100_pieces_fire_without_asking` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_100_pieces_reach_the_judge` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_one_file_over_the_limit_of_pieces_fires_without_asking` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_much_text_behind_the_marker_fires_without_asking` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_forced_on_docs` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_module_runs_impact_and_no_reviewer_of_content` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_file_of_each_sensitive_class_starts_the_security_lane` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_moved_file_with_a_sensitive_line_starts_the_security_lane` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_a_small_edit_of_a_large_moved_file_is_no_move` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_gitattributes_of_the_branch_hide_no_line` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_an_encoding_of_the_worktree_hides_no_line` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_the_prefix_settings_of_the_operator_hide_no_line` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_removed_line_like_a_header_counts` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_an_early_nul_byte_hides_no_line_of_code` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_late_nul_byte_hides_no_line` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SecurityTriggerTest::test_a_binary_file_reaches_the_judge_by_its_path` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_an_archive_of_a_change_runs_lint_and_scope_only` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MovedFilesTest::test_an_openspec_yaml_in_another_place_is_a_configuration` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_small_change_gets_the_general_reviewer` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_small_change_of_tests_gets_the_test_reviewer` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_the_limit_is_100_lines` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_long_line_counts_for_each_200_characters_that_it_starts` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_change_of_gitattributes_is_not_small` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_removed_lines_count` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_code_with_no_changed_line_gets_a_reviewer` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::SmallChangeTest::test_a_document_does_not_count` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_clean_change_needs_no_lint_agent` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_gate_becomes_a_finding_with_the_line_as_evidence` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_nomination_with_a_judge_starts_the_lint_agent` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_nomination_with_no_judge_is_listed_with_no_score` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_lint_script_that_fails_blocks_the_lane` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_credential_stays_out_of_the_lint_report` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_no_field_holds_a_credential_of_the_line` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_a_worktree_file_in_another_encoding_shows_no_text` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::EstimateTest::test_the_estimate_of_a_lane_is_the_sum_of_its_agents` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::EstimateTest::test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_the_report_records_the_tokens_of_a_lane` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_the_number_0_is_a_reported_number` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_missing_tokens_file_changes_nothing_else` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_bad_number_is_not_reported_and_named` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::MergeTest::test_a_tokens_file_that_is_no_object_is_not_used` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LanesTest::test_quality_picks_by_file_class` (round 3)
- exit 0: `mise run test tests/test_suite_review.py::LintStepTest::test_the_plan_names_the_suite_agents_that_both_harnesses_have` (round 3)

## Dropped

None.

## Lens notes

- verify: All six read checks of tasks 2.2, 3.2 and 4.3 hold in SKILL.md and references/judge.md. No task is open.
- verify: The submodule test never creates the directory vendor/lib. From a read alone, git then probably reports the submodule as deleted and not as modified. The test still fails without the submodule rule, because both cases use the same check of the modes.
- verify: ask_pieces checks `decided` after a worker takes a piece. If a worker stops between these two steps for as long as a whole later call takes, a later piece gives the reason. The lane still fires. This is too unlikely to be a finding.
- verify: unlisted-edge: a rename that also changes the file mode becomes a deleted and an added file with no `mode` key, so the judge sees the full text and not the two modes.
- verify: unlisted-edge: a submodule that only moves to another path at the same commit loses its `submodule` mark when git reports a rename. A change of .gitmodules normally goes with it and starts the lane.
- verify: unlisted-edge: on a file system that ignores case, git can read a file such as `.GitAttributes`, and the class hooks needs the exact name.
- verify: unlisted-edge: `binary()` reads a name such as `data.tmpl` as a name with no extension, so a file with an early NUL byte keeps its lines. The review only gets larger.
- verify: unlisted-edge: a value such as 87000.0 in tokens.json is a float in Python, so the merge writes null and names the lane on stderr.
- verify: In ask_pieces, a worker that took an earlier piece could stall before it reads the decided event while a later piece gets a full answer. The reason would then name the later answer, and the lane would still run. This needs a stall longer than one judge call, was not observed, and belongs to the requirements of another batch.
- verify: The spawn of agents by a session is skill text. The scenarios of the two harness requirements state only what the plan and the evidence gate do, so the script tests cover them.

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
| R-15 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/security-trigger/spec.md","Scenario: A secret at the cut of a long line"],"a diff adds a line of 30,000 characters with an access key across the limit of a piece"] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | The scenario `A secret at the cut of a long line` cannot hold. Its line of 30,000 characters looks like a secret, so it passes the limit of 20,000 hidden characters. `security_decision` then starts the lane with no call, and the judge receives nothing instead of the marker. The test does not show this, because it calls `judge_pieces` directly and never runs the trigger. |
| R-16 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/security-trigger/spec.md","Requirement: Docs prose alone never fires"],"or a README or changelog file, and no sensitive class matched, the trigger SHALL NOT fire"] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  | severity? should-fix 0.79 | The requirement says that a change of only a README or changelog file never fires, with no limit on its place or name. The code skips only such a file at the root, and only with a document extension. A change of only `tools/README.md`, or of only a root file `README` with no extension, goes to the judge, and with `--no-judge` it fires with `judge off`. The module text and `SKILL.md` state the limit to the root, so the text of the requirement is the part that is wrong. |
| R-17 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Scenario: Attributes that hide code"],"the quality lane is not small, and the judge receives the lines of the module"] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | The scenario `Attributes that hide code` cannot hold. Its branch adds `.gitattributes`, so the file has the class `hooks`, the security lane fires on the class, and the judge is never asked. The scenario says that the judge receives the lines of the module. The spec of security-trigger says the opposite for the same input. The test puts `.gitattributes` in the base, so it does not run the WHEN step. |
| R-18 | 3 | 3 | blocker | in-change | false-test | ["path","tests/test_suite_review.py",546] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  | severity? should-fix 0.62 | test_a_late_nul_byte_hides_no_line does not test the limit of 8,000 bytes. `tool` has no extension and `tool.py` has an extension of code, so `binary()` returns False before it reads the file. If `read(8000)` becomes `read()`, each test still passes, and a text file with another extension and a late NUL byte loses its lines. The test with 7,999 characters covers only the other side of the limit. |
| R-19 | 3 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py",344] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | `only_moved` has a condition that no artifact states: a path that is not UTF-8 never counts as only moved. For an exact rename of `src/a.py` to a name in `lib/` with the byte 0xE9, the requirement says one file with both paths, and the plan gives a deleted and an added file. The result is safe, because the review only gets larger, but neither the requirement, D1 nor `Not covered` names this exception. |
| R-20 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The judge reads one file at a time"] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | the requirement 'The judge reads one file at a time' is PARTIAL: The scenario `A secret at the cut of a long line` says `the judge receives the marker and no part of the line`. For its input, a line of 30,000 characters with an access key, the trigger fires with `over 20000 characters hidden from the judge` and the judge receives nothing. The test calls judge_pieces alone, so it does not show this. The rest of the requirement holds. The scenario is wrong, not the code. |
| R-21 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Docs prose alone never fires"] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | the requirement 'Docs prose alone never fires' is PARTIAL: The requirement says `or a README or changelog file, and no sensitive class matched, the trigger SHALL NOT fire`. A change of only `tools/README.md` is such an input, and with `--no-judge` the trigger fires with `judge off`. A root file `README` with no extension gives the same result. The three scenarios hold and have tests. The text of the requirement needs the limit that the code and SKILL.md state. |
| R-22 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A file that only moved has no changed content"] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | the requirement 'A file that only moved has no changed content' is PARTIAL: The sentence says: "the plan SHALL list one file with both paths and SHALL count no changed line for it". For an exact rename of `src/a.py` to a name in `lib/` with the byte 0xE9, `only_moved` returns False and the plan lists a deleted and an added file. No artifact names this exception. Each scenario holds and has a test. |
| R-23 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"No setting hides a changed line from the plan"] | fixed | cea88422a7ac0d45a8b0c4f676a37ed4a471d85a | 3 |  |  | the requirement 'No setting hides a changed line from the plan' is PARTIAL: The scenario `Attributes that hide code` says "the judge receives the lines of the module". When the branch adds `.gitattributes`, the class `hooks` fires and the judge receives nothing. The only test of the scenario `A late NUL byte` passes without the limit of 8,000 bytes. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/suite-review-sizing/.openspec.yaml | 2f89f1befa219f2f180062b866c7ff51166c4b1f |  |
| openspec/changes/suite-review-sizing/clarify.md | 9e07bff5160861b39ec6082c999d4ec68a259402 |  |
| openspec/changes/suite-review-sizing/design.md | 9d1a157cedb1184047b552755f1ad5ac99634c58 |  |
| openspec/changes/suite-review-sizing/explore.md | 669a7b8e200cbd72f725bdea9e249a0e6c3e677e |  |
| openspec/changes/suite-review-sizing/proposal.md | 29431ca10a08a679683de6f074723d3ebd85c3f3 |  |
| openspec/changes/suite-review-sizing/specs/security-trigger/spec.md | c0c30b181be89808ebd0eb04d2615858bf62b0d5 |  |
| openspec/changes/suite-review-sizing/specs/suite-review/spec.md | b3a9aa42bcdad15173ffea333df051100f6b4b29 |  |
| openspec/changes/suite-review-sizing/tasks.md | sha256:412dc4322dddff2019071bb062829e5aacf0e3a56b40da6e4054a4e042f99304 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py | e20d89cd74ec9af4eecd9742cbd5c0419fe55cb5 | sha256:30a083aceb6aa5cc6ed0ba543cf6cfd20832549cb2b9cd49a2d16b7a5a445c06 |
| plugins/sb-agent-skills/skills/suite-review/SKILL.md | 6163eebc5bb7731527d0d77bc66717314f70ca01 | sha256:71ddc1fe7c4e88f39ede12091c724be46861ee53ce9ae0b686a00a3af7e4dab3 |
| plugins/sb-agent-skills/skills/suite-review/references/judge.md | ce4fba1829e69f3c0b266b8b098eefec97eceeb3 | sha256:25e49719c717698bafd61858389c7acd895bc23b9d574054836f24bb678b06ec |
| plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py | a21530d5f1d81399369d797917682a90552331d2 | sha256:407b056436e75352c5f2dc3370ca07b8932de8fcbfa7d182d5314fa2a621c399 |
| tests/fixtures/self-merge/report.json | 1cb57cac480746822abb9707ade44badaa3f8093 | sha256:d613bdb01370f80cce51489d9588589a8bf76df218e8cbf5d85034837f7b784b |
| tests/fixtures/suite-review/judge | 33e4f16eb013a3c191379c92a1a9e8b625238252 | sha256:6222031dfe5075cb2bbed88e4434cc692463a0bf5074d59d53566c086dcb78e6 |
| tests/test_suite_review.py | 7db6c87488be10386115b2cac72f722bdaeb5ed5 | sha256:f018bedc0f6f92c2f3530d5e9238e2e8c5449486aa84d59d0b0d93e90e50653d |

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
