---
verdict: approve-with-notes
phase: implementation
reviewed_at: 2026-12-30T14:41:50+00:00
head: 83f481e2ba6ebbcf96dca7c4c7810d56867598ab
round: 4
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
| R-20 | verify | blocker | in-change | A marked path keeps each `..`, also one after a readable part, so is_change_dir and archive_place misread `archive/../<name>`. With `cd openspec/changes/archive && mv ../"$N" .` the second reading finds nothing: the old decision says that review.md is missing, or allows when only an active change uses the reviewed schema. `cd "$W/openspec/changes/archive" && mv ../alpha .` is allowed. The fix for R-20 covers only a `..` or a link above openspec/. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:462 — "if place is None or not unreadable(str(source)) or archive_place(source) is not None:" | In unreadable_reason, fold each `..` that follows a readable part of the source and the destination before is_change_dir and archive_place read them, and keep a `..` after an unreadable part. Test `cd openspec/changes/archive && mv ../"$N" .` (also with the reviewed schema only on an active change), `cd openspec/changes/alpha && mv ../"$N" ../archive/`, and `cd "$W/openspec/changes/archive" && mv ../alpha .`. | regression |  | wrong-behaviour |
| R-23 | verify | blocker | in-change | the requirement 'The gate denies an archive in a directory that it cannot read' is PARTIAL: Each scenario holds and is tested, and each `openspec archive` form holds. The sentence says "IF the directory of an archive stage holds a shell expansion that the gate cannot read, THEN the gate SHALL deny", and an `mv` into the archive is an archive stage. The gate allows `cd "$W/openspec/changes/archive" && mv ../alpha .` (ver-1). | review > requirement — "The gate denies an archive in a directory that it cannot read" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-24 | verify | blocker | in-change | the requirement 'The gate denies a change name that it cannot read' is PARTIAL: Each scenario holds and is tested. The sentence covers each archive stage and says "It SHALL NOT say that a review is missing." For `cd openspec/changes/archive && mv ../"$N" .` the gate says that review.md of `$N` is missing (ver-1). | review > requirement — "The gate denies a change name that it cannot read" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-25 | verify | blocker | in-change | the requirement 'The gate denies a move that may be an archive' is PARTIAL: Each scenario holds and is tested, and the -t forms of R-22 hold. The sentence denies when "the destination is the archive directory or a path in it and the gate cannot read the source". With the reviewed schema only on an active change, the gate allows `cd openspec/changes/archive && mv ../"$N" .` (ver-1). | review > requirement — "The gate denies a move that may be an archive" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-26 | verify | blocker | in-change | the requirement 'The gate denies a move of a change that it cannot locate' is PARTIAL: Each scenario holds and is tested. The sentence says "IF a source of `mv` is a change directory with an unreadable directory above it, and the destination is in an archive, THEN the gate SHALL deny." The gate allows `cd "$W/openspec/changes/archive" && mv ../alpha .` (ver-1). | review > requirement — "The gate denies a move of a change that it cannot locate" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-27 | verify | should-fix | in-change | covered row 'Words that are literal' has no verification run | review > not-run — "Words that are literal" | run the covering test and record it in verification-runs.txt |  |  | unmet-requirement |
| R-28 | verify | should-fix | in-change | covered row 'A change name in a move' has no verification run | review > not-run — "A change name in a move" | run the covering test and record it in verification-runs.txt |  |  | unmet-requirement |

## Repeats

None.

## Accepted

| id | severity | disposition | reason | ticket |
|---|---|---|---|---|
| R-20 | blocker | accepted | Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |
| R-23 | blocker | accepted | Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |
| R-24 | blocker | accepted | Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |
| R-25 | blocker | accepted | Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |
| R-26 | blocker | accepted | Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |
| R-27 | should-fix | accepted | Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |
| R-28 | should-fix | accepted | Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 5bd77a4a007639d02b224047bc2a1c6002fe48d4 | aa4cc64b30f5c70a8e294b3f95349ffe8e9f9a4dff31d0752c5442511f6672d2 | 0575db4236f0 | changes-requested | 19 | 0 | 0 | 0 |  |
| 2 | plan | check | d754a5d3ea5f3d43bf3d5ef2e3f718d96b95aa38 | fd849242fae5f3a5cee321755aec104a96a62439ce8172f2c581008c2d0ade9e | 8f8e89512938 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | dfd8a1a28b43c6391bcd4dfc4ec2edd65ccc19cf | 217fb3004f8688bbfae2679c8ff8f9b07984928b5395ba871e38db59243a2a5f | e5cb30034a10 | changes-requested | 7 | 0 | 0 | 19 |  |
| 4 | implementation | retry | 83f481e2ba6ebbcf96dca7c4c7810d56867598ab | 5107cc488d5aa7ef6c09df7f6cd4fc4708ad0f2cef7b938a64a6efa8e87d818b | e5cb30034a10 | changes-requested | 2 | 0 | 5 | 2 |  |

## Judge

judge: 2 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The archive gate runs from the plugin hooks and allows outside its scope | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:457 — "if env.get('OPENSPEC_REVIEW_GATE', '').lower() == 'off' or bypassed(command):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:497 — "if change_schema(root, change) != SCHEMA_NAME:"; tests/test_openspec_review.py:9150 — "self.assertIsNone(self.decision('openspec archive alpha', cwd=self.tmp))"; tests/test_openspec_review.py:9159 — "self.assertIsNone(self.decision('openspec archive alpha', OPENSPEC_REVIEW_GATE='off'))"; tests/test_openspec_review.py:7924 — "self.assertEqual(set(answer), {'hookSpecificOutput'})"; tests/test_hooks.py:131 — "self.assertEqual(codex, [command.replace('--harness claude', '--harness codex') for command in claude])" |  | 3 |
| The gate denies an archive in a directory that it cannot read | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:440 — "if unreadable(str(target['cwd'])):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:462 — "if place is None or not unreadable(str(source)) or archive_place(source) is not None:"; tests/test_openspec_review.py:8774 — "self.reads_as(f'{verb} {operand}; openspec archive alpha'," | Each scenario holds and is tested, and each `openspec archive` form holds. The sentence says "IF the directory of an archive stage holds a shell expansion that the gate cannot read, THEN the gate SHALL deny", and an `mv` into the archive is an archive stage. The gate allows `cd "$W/openspec/changes/archive" && mv ../alpha .` (ver-1). | 4 |
| The gate denies a change name that it cannot read | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:446 — "return cannot_read('change name', change)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:462 — "if place is None or not unreadable(str(source)) or archive_place(source) is not None:"; tests/test_openspec_review.py:8830 — "self.reads_as(f'openspec archive {operand} --yes', word, 'change name')" | Each scenario holds and is tested. The sentence covers each archive stage and says "It SHALL NOT say that a review is missing." For `cd openspec/changes/archive && mv ../"$N" .` the gate says that review.md of `$N` is missing (ver-1). | 4 |
| The gate denies a move that may be an archive | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:466 — "return unreadable_path('directory', source) if reviewed_root(place) else None"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:462 — "if place is None or not unreadable(str(source)) or archive_place(source) is not None:"; tests/test_openspec_review.py:8846 — "('mv -vt openspec/changes/archive "$S"', '$S')" | Each scenario holds and is tested, and the -t forms of R-22 hold. The sentence denies when "the destination is the archive directory or a path in it and the gate cannot read the source". With the reviewed schema only on an active change, the gate allows `cd openspec/changes/archive && mv ../"$N" .` (ver-1). | 4 |
| The gate denies a move of a change that it cannot locate | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:454 — "return unreadable_path('directory', root) if moves else None"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:450 — "if is_change_dir(source):"; tests/test_openspec_review.py:8867 — "self.reads_as(command, '$W', 'directory')" | Each scenario holds and is tested. The sentence says "IF a source of `mv` is a change directory with an unreadable directory above it, and the destination is in an archive, THEN the gate SHALL deny." The gate allows `cd "$W/openspec/changes/archive" && mv ../alpha .` (ver-1). | 4 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| Other repositories | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_other_repositories_and_schemas_are_allowed"}] | covered | pass | 3 |
| Escape variable | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_escape_variable_disables_the_gate"}] | covered | pass | 3 |
| The Codex hooks | [{"file":"tests/test_hooks.py","test":"HookFileTests::test_each_hook_file_holds_the_expected_commands_and_matchers"},{"file":"tests/test_hooks.py","test":"HookFileTests::test_the_shell_hooks_of_codex_are_the_shell_hooks_of_claude_code"}] | covered | pass | 3 |
| The same decision in Codex | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_gate_decides_the_same_in_codex"}] | covered | pass | 3 |
| An answer that both read | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_deny_answer_holds_only_the_keys_that_both_read"}] | covered | pass | 3 |
| A directory in a variable | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_directory_denies_over_an_approval"}] | covered | pass | 4 |
| No openspec root in the session directory | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_directory_denies_without_an_openspec_root"}] | covered | pass | 4 |
| Every form of expansion | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_directory_denies_over_an_approval"}] | covered | pass | 4 |
| Going up from an unreadable directory | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 4 |
| A wrapper that moves the directory | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 4 |
| A script that another shell reads | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 4 |
| A heredoc script after the cd | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_heredoc_script_runs_in_an_unreadable_directory"}] | covered | pass | 4 |
| A heredoc of data before the cd | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 4 |
| A group in braces | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 4 |
| A later literal absolute cd | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_later_literal_cd_and_literal_words_decide_as_before"}] | covered | pass | 4 |
| Words that are literal | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_later_literal_cd_and_literal_words_decide_as_before"},{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_directory_of_another_stage_leaves_a_heredoc_script_alone"}] | covered | not-run | 4 |
| Commands that are no archive | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_variables_in_ordinary_commands_are_allowed"}] | covered | pass | 4 |
| The escape variable | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_escape_variable_covers_an_unreadable_word"}] | covered | pass | 4 |
| A name in a variable | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_change_name_denies"}] | covered | pass | 4 |
| Other forms | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_change_name_denies"}] | covered | pass | 4 |
| A script that another shell reads | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_change_name_denies"}] | covered | pass | 4 |
| A repository on another schema | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_name_on_another_schema_is_allowed"}] | covered | pass | 4 |
| A literal name with a variable elsewhere | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_later_literal_cd_and_literal_words_decide_as_before"}] | covered | pass | 4 |
| An unreadable source | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_move_with_one_unreadable_side_denies"}] | covered | pass | 4 |
| An unreadable destination | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_move_with_one_unreadable_side_denies"}] | covered | pass | 4 |
| A change on another schema | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_name_on_another_schema_is_allowed"}] | covered | pass | 4 |
| Moves that are no archive | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_moves_that_are_no_archive_are_allowed"},{"file":"tests/test_openspec_review.py","test":"GateTests::test_variables_in_ordinary_commands_are_allowed"}] | covered | pass | 4 |
| A variable before the openspec directory | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_move_in_an_unreadable_place_denies"},{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_source_place_with_a_literal_archive_denies"}] | covered | pass | 4 |
| One word that holds both sides | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_brace_list_that_holds_both_sides_of_a_move_denies"}] | covered | pass | 4 |
| A change name in a move | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_move_in_an_unreadable_place_denies"},{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_path_through_a_parent_or_a_link_still_names_the_change_name"}] | covered | not-run | 4 |

### Not run

- Words that are literal: no verification run proves GateTests::test_an_unreadable_directory_of_another_stage_leaves_a_heredoc_script_alone
- A change name in a move: no verification run proves GateTests::test_a_path_through_a_parent_or_a_link_still_names_the_change_name

## Verification runs

- exit 0: `mise run test tests/test_hooks.py::HookFileTests::test_each_hook_file_holds_the_expected_commands_and_matchers` (round 4)
- exit 0: `mise run test tests/test_hooks.py::HookFileTests::test_the_shell_hooks_of_codex_are_the_shell_hooks_of_claude_code` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_brace_list_that_holds_both_sides_of_a_move_denies` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_deny_answer_holds_only_the_keys_that_both_read` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_heredoc_script_runs_in_an_unreadable_directory` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_later_literal_cd_and_literal_words_decide_as_before` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_move_in_an_unreadable_place_denies` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_move_with_one_unreadable_side_denies` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_change_name_denies` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_directory_denies_over_an_approval` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_directory_denies_without_an_openspec_root` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_name_on_another_schema_is_allowed` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_source_place_with_a_literal_archive_denies` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_moves_that_are_no_archive_are_allowed` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_other_repositories_and_schemas_are_allowed` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_escape_variable_covers_an_unreadable_word` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_escape_variable_disables_the_gate` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_gate_decides_the_same_in_codex` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_variables_in_ordinary_commands_are_allowed` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests` (round 4)
- exit 0: `mise run check` (round 4)

## Dropped

None.

## Lens notes

- verify: R-21 is gone: archive_targets pairs each heredoc script with the directory of the stage that opens it, and test_an_unreadable_directory_of_another_stage_leaves_a_heredoc_script_alone proves it.
- verify: R-22 is gone: the marked reading takes -vt <dir>, -t<dir> and -ft<dir>, and test_a_move_with_one_unreadable_side_denies proves each form.
- verify: The input that R-20 names is fixed (`../wt/openspec/changes/"$N"` and a link above openspec/). ver-1 is the same fault with the `..` next to the name.
- verify: No test covers the rule that an active change alone makes the reviewed schema apply to an unreadable name. No scenario asks for it, and reviewed_root holds it.
- verify: unlisted-edge: `mv openspec/changes/archive/"$O" openspec/changes/archive/x` is allowed. The gate can read that the source is in the archive, so the move is no archive.
- verify: unlisted-edge: for `cd $'/tmp/x'` the gate denies, and the reason holds only the `$` of the word.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies an archive in a directory that it cannot read"],"IF the directory of an archive stage holds a shell expansion that the gate cannot read, THEN the gate SHALL deny, whatever the session directory holds."] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | D2 says that `$W/..` keeps its mark because both resolve_dir functions leave it unnormalized, but command_tokens resolves the directory of every stage again. Path.resolve() folds `<mark>W/..` into the session directory, so `cd "$W/.."; openspec archive <change>` loses the mark and an approved change of the session checkout still passes. |
| R-2 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: Every form of expansion"],"an unquoted glob or brace list, `~+` or `-`"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | No decision makes `cd -` unreadable. D2 marks a fixed list of characters that does not hold `-`, and the current reader keeps the directory unchanged for `cd -`, so the archive after it is still decided in the wrong directory. |
| R-3 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: Words that are literal"],"or the directory is in single quotes, or it is `~` or `~/<path>`"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | D2 marks each active `~` and calls each word with a mark unreadable, so `cd ~/<path> && openspec archive <change>` is denied. The spec asks for the decision of today there, and choice C6 of explore.md limits the unreadable forms to those that the gate does not resolve. |
| R-4 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A directory in a variable"],"the gate denies, and the reason names `$W` as the directory"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The reason must name `$W`, but D2 replaces seven different characters with one private-use character and carries the directory on as a path. command_start gives back only that path, so neither the original character nor the word is left for the reason, and no decision says how to get it back. |
| R-5 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: Other repositories"],"or the change uses `spec-driven`"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The move requirement and D4 have no schema condition, so `mv openspec/changes/<change> "$D"` is denied also when the change uses `spec-driven`. The scenario Other repositories says that the hook allows that command, and today the gate does allow it. |
| R-6 | 1 | 3 | blocker | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies a move that may be an archive"],"IF one side of `mv` names a change directory or a path under `openspec/changes/archive/`, and the gate cannot read the other side, THEN the gate SHALL deny."] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | An unquoted command substitution that holds a space is split into several words, and only its first word gets a mark. `mv openspec/changes/alpha openspec/changes/archive/$(date +%F)-alpha` then has the unmarked destination `+%F)-alpha`, and `env -C $(git rev-parse --show-toplevel) openspec archive alpha` gets the command word `rev-parse`. The gate allows both today with no review.md (probed), and the marked reading of D2 finds neither. |
| R-7 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: Other repositories"],"**WHEN** the session's working directory has no `openspec/` root, or the change uses `spec-driven`"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | For `mv openspec/changes/beta "$D"` with beta on `spec-driven`, two requirements give opposite results. The hook SHALL allow a change on another schema, and the move requirement SHALL deny with no schema condition. The gate allows this command and `mv "$S" openspec/changes/archive/x` in a `spec-driven` repository today (probed). |
| R-8 | 1 | 3 | should-fix | deviates-design | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies a move that may be an archive"],"IF one side of `mv` names a change directory or a path under `openspec/changes/archive/`"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The requirement denies when either side names a change directory or an archive path. D4 looks only at a change directory as the source and an archive path as the destination, so `mv "$S" openspec/changes/<change>` and `mv openspec/changes/archive/x "$D"` pass against the requirement, with no recorded reason. |
| R-9 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: The move form"],"A marked pass looks at an `mv` only when the source is a change directory or the destination is under `openspec/changes/archive/`."] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The move requirement covers either side of `mv`, and D4 looks only at a change directory as the source or an archive path as the destination. For `mv "$S" openspec/changes/alpha` and `mv openspec/changes/archive/old "$D"` the requirement denies and D4 allows. Neither command is an archive. |
| R-10 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Scenario: An unreadable source"],"**WHEN** the command is `mv \\"$S\\" openspec/changes/archive/x`"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | No scenario or task tests the archive directory itself as the destination, as in `mv "$S" openspec/changes/archive/` or `mv -t openspec/changes/archive "$S"`. resolve_dir drops the trailing slash, so a check for a path under the directory misses this common form. The scenario tests only `archive/x`. |
| R-11 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies a move that may be an archive"],"A change directory or a directory above it that the gate cannot read SHALL also deny."] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | No scenario or task tests operands that are part variable and part literal, such as `mv "$W/openspec/changes/alpha" "$W/openspec/changes/archive/x"`. The gate allows it today with no review (probed). The requirement denies a directory above the change that it cannot read, but the out-of-scope line for two unreadable sides can be read as allowing it. |
| R-12 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Scenario: A wrapper that moves the directory"],"a `cd` before `bash -c`"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The plan has no test of a single-quoted `-c` script, as in `bash -c 'cd "$W" && openspec archive alpha'`. A scanner that follows the quotes of the outer command leaves this `$` unmarked, yet the inner shell expands it. The planned wrapper scenario has only a `cd` before `bash -c`. |
| R-13 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies a change name that it cannot read"],"The reason SHALL name the word, call it the change name and ask for the literal name."] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | Each reason must name the word, and the planned reading cannot restore it for every form. One mark stands for seven characters, so `*` and a backquote look the same as `$` afterwards. tokens_of also cuts a closing parenthesis, so `"$(cat name)"` becomes `$(cat name`. The scenarios for the other forms ask only for a denial. |
| R-14 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Risks / Trade-offs"],"An apostrophe in a shell comment confuses the scanner"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  | severity? blocker 0.70 | The plan does not say that heredoc bodies are stripped before the scanner follows the quotes. With a data body that holds `don't`, the quote state stays open, so a later `cd "$W" && openspec archive alpha` gets no mark and the old decision can allow it. No task tests this, or a heredoc body that feeds a shell and holds a variable. |
| R-15 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["design.md","Invariants"],"Test: `test_a_denied_command_stays_denied`."] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | I1 names the test `test_a_denied_command_stays_denied`, and no task plans it. Task 1.1 lists its tests and leaves this one out, so the guarantee that nothing gets looser can ship with no test. |
| R-16 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","Reuse"],"Its quote states follow `shell_stages` there."] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The new scanner of the gate would be a second copy of the shell quote and escape rule of shell_stages. The design says its states follow that function but shares no code, and the library row names rg_hooklib for shell command reading. |
| R-17 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","Reuse"],"The scanner and the unreadable check go into `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | Reuse puts the unreadable check in the gate, but D2 also makes rg_hooklib.resolve_dir test for the mark. The mark character and its test would then exist in two files. |
| R-18 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D4: The move form"],"A marked pass looks at an `mv` only when the source is a change directory"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | D4 needs the test for a change directory that decide already holds inline, with its case rule. The design names no shared helper, so the marked pass would copy it. |
| R-19 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D2: Mark the expansions before the words are split"],"(`$`, a backquote, `*`, `?`, `[`, `{`, `~`)"] | resolved | resolved in round 3 from fixed e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | No scenario covers a brace group, as in `{ cd "$W"; openspec archive alpha; }`. D2 lists `{` as a character to mark, and the shared reader skips a group only when the word is exactly `{`. A marked group word becomes the command word, and the second reading misses the `cd`. |
| R-20 | 3 | 4 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py",442] | accepted | ticket: none; reason: Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. | 3 | operator override |  | For an mv with an unreadable change name, the second reading compares the resolved archive root with an unresolved source root. With a path through `..` or a symlink, as in `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/`, the two differ, so the second reading finds nothing. The old decision then denies with the missing-review reason for a change `$N`, or allows when only an active change uses the reviewed schema. |
| R-21 | 3 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py",336] | resolved | resolved in round 4 from fixed 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | An unreadable directory of any stage becomes the directory of every heredoc script. For `git -C "$W" status`, then `bash <<'EOF'` with `openspec archive alpha`, the archive runs in the session directory and alpha is approved. The gate allowed this before the change and now denies it, naming `$W` as the directory. The same happens when the `cd "$W"` comes after the heredoc. |
| R-22 | 3 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py",368] | resolved | resolved in round 4 from fixed 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | The mv reader knows `-t` only as a token of its own. For `mv -vt openspec/changes/archive "$S"` it drops `-vt` and takes the archive as the source, and for `mv -topenspec/changes/archive "$S"` it drops the destination. The gate allows both, although the destination is the archive directory and the source is unreadable. The reader is older than this change and misses the same forms with literal words. |
| R-23 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate denies an archive in a directory that it cannot read"] | accepted | ticket: none; reason: Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. | 3 | operator override |  | the requirement 'The gate denies an archive in a directory that it cannot read' is PARTIAL: Each denial holds and is tested. The scenario `Words that are literal` says that with a variable elsewhere "the gate decides as it did before this requirement". With an approved alpha, `git -C "$W" status` and then a `bash <<'EOF'` body with `openspec archive alpha` was allowed and is now denied (ver-2). |
| R-24 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate denies a change name that it cannot read"] | accepted | ticket: none; reason: Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. | 3 | operator override |  | the requirement 'The gate denies a change name that it cannot read' is PARTIAL: The `openspec archive` form holds. The sentence covers each archive stage, and says "It SHALL NOT say that a review is missing." For `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/` the gate says that review.md is missing (ver-1). |
| R-25 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate denies a move that may be an archive"] | accepted | ticket: none; reason: Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. | 3 | operator override |  | the requirement 'The gate denies a move that may be an archive' is PARTIAL: Each scenario holds and is tested. The sentence denies when "the destination is the archive directory or a path in it and the gate cannot read the source". The gate allows `mv -vt openspec/changes/archive "$S"` (ver-3). |
| R-26 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate denies a move of a change that it cannot locate"] | accepted | ticket: none; reason: Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. | 3 | operator override |  | the requirement 'The gate denies a move of a change that it cannot locate' is PARTIAL: The unreadable directory holds and is tested. "IF the name of that change directory is unreadable, THEN the change name requirement applies." For `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/` the gate gives the missing-review reason, not the change name reason (ver-1). |
| R-27 | 4 | 4 | should-fix | in-change | unmet-requirement | ["artifact",["review","not-run"],"Words that are literal"] | accepted | ticket: none; reason: Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |  |  | covered row 'Words that are literal' has no verification run |
| R-28 | 4 | 4 | should-fix | in-change | unmet-requirement | ["artifact",["review","not-run"],"A change name in a move"] | accepted | ticket: none; reason: Accepted by the operator: a move written from inside openspec/changes/archive with a parent step keeps the old decision. It is no regression. |  |  |  | covered row 'A change name in a move' has no verification run |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-gate-unreadable-words/.openspec.yaml | 54f4eee153a612849471fbe2536e32212c3c2c70 |  |
| openspec/changes/openspec-review-gate-unreadable-words/clarify.md | f5544dc3968ec22de2697eb3705f7caef6fd94f6 |  |
| openspec/changes/openspec-review-gate-unreadable-words/design.md | 2a00183acd94bfb6e62b6574aec9f2551ac11833 |  |
| openspec/changes/openspec-review-gate-unreadable-words/explore.md | b01262678aef92ff7ed977285e306085bbf06131 |  |
| openspec/changes/openspec-review-gate-unreadable-words/proposal.md | 7001603e7b421a53ed1058c04ef82342fe6b34d1 |  |
| openspec/changes/openspec-review-gate-unreadable-words/specs/openspec-review/spec.md | 763b0362046a5ae3c0b61f766bc2255eb06361af |  |
| openspec/changes/openspec-review-gate-unreadable-words/tasks.md | sha256:eb24a7dbecf48583797518421d72b984d62c6bf0270080e3453dcb08a1720a44 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/grepping/hooks/rg_hooklib.py | 125aa80ad64d75983d67fd2528d3fe9aa0cd10a5 | sha256:e1c793b6e51f0566f72321aa0d88839e59e36920a7c73338a5f71d6348a3c527 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | d969b029b177d6ea0e86a08748511920a4d42daa | sha256:d5f12eb509c0ce36cc56fada15a9d48021bbf7f15573b7bd2a4f62c8e1fe0025 |
| tests/test_openspec_review.py | a24c23370f3566fdb5ffc1e12bc34428a12208da | sha256:90258db79b4ceae99593a8e875e8d03640d6a1b24da3d226da7aa1f3d26a2309 |

## Plan review (2026-12-30)

Verdict approve at head d754a5d3ea5f3d43bf3d5ef2e3f718d96b95aa38.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
