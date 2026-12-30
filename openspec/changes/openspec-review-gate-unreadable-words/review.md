---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-30T14:17:21+00:00
head: dfd8a1a28b43c6391bcd4dfc4ec2edd65ccc19cf
round: 3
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
| R-20 | verify | blocker | in-change | For an mv with an unreadable change name, the second reading compares the resolved archive root with an unresolved source root. With a path through `..` or a symlink, as in `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/`, the two differ, so the second reading finds nothing. The old decision then denies with the missing-review reason for a change `$N`, or allows when only an active change uses the reviewed schema. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:442 — "moves = place == root or unreadable(str(destination))" | In the branch for an unreadable source name, resolve the readable root before the comparison: `root = source.parents[2].resolve()`. Add a test with a `../<checkout>/` path and one through a symlinked directory, each with a literal archive destination. |  |  | unmet-requirement |
| R-21 | verify | blocker | in-change | An unreadable directory of any stage becomes the directory of every heredoc script. For `git -C "$W" status`, then `bash <<'EOF'` with `openspec archive alpha`, the archive runs in the session directory and alpha is approved. The gate allowed this before the change and now denies it, naming `$W` as the directory. The same happens when the `cd "$W"` comes after the heredoc. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:336 — "unread = unread or next((d for d in (current, stage_dir) if hooklib().unreadable(str(d))), None)" | In the marked reading, give each heredoc body the directory of the stage that opens it: record stage_dir when a stage holds the heredoc operator and feeds a shell, and use it only when it is unreadable. Add a test with an unreadable directory in an unrelated stage and an approved change. |  |  | unmet-requirement |
| R-22 | verify | blocker | in-change | The mv reader knows `-t` only as a token of its own. For `mv -vt openspec/changes/archive "$S"` it drops `-vt` and takes the archive as the source, and for `mv -topenspec/changes/archive "$S"` it drops the destination. The gate allows both, although the destination is the archive directory and the source is unreadable. The reader is older than this change and misses the same forms with literal words. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:368 — "if token in ('-t', '--target-directory') and rest:" | Read `t` in a short option cluster of mv, with its value attached or in the next token, and add both forms to test_a_move_with_one_unreadable_side_denies. If the forms are to stay out, list them under `## Not covered` of design.md. |  |  | unmet-requirement |
| R-23 | verify | blocker | in-change | the requirement 'The gate denies an archive in a directory that it cannot read' is PARTIAL: Each denial holds and is tested. The scenario `Words that are literal` says that with a variable elsewhere "the gate decides as it did before this requirement". With an approved alpha, `git -C "$W" status` and then a `bash <<'EOF'` body with `openspec archive alpha` was allowed and is now denied (ver-2). | review > requirement — "The gate denies an archive in a directory that it cannot read" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-24 | verify | blocker | in-change | the requirement 'The gate denies a change name that it cannot read' is PARTIAL: The `openspec archive` form holds. The sentence covers each archive stage, and says "It SHALL NOT say that a review is missing." For `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/` the gate says that review.md is missing (ver-1). | review > requirement — "The gate denies a change name that it cannot read" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-25 | verify | blocker | in-change | the requirement 'The gate denies a move that may be an archive' is PARTIAL: Each scenario holds and is tested. The sentence denies when "the destination is the archive directory or a path in it and the gate cannot read the source". The gate allows `mv -vt openspec/changes/archive "$S"` (ver-3). | review > requirement — "The gate denies a move that may be an archive" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-26 | verify | blocker | in-change | the requirement 'The gate denies a move of a change that it cannot locate' is PARTIAL: The unreadable directory holds and is tested. "IF the name of that change directory is unreadable, THEN the change name requirement applies." For `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/` the gate gives the missing-review reason, not the change name reason (ver-1). | review > requirement — "The gate denies a move of a change that it cannot locate" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 5bd77a4a007639d02b224047bc2a1c6002fe48d4 | aa4cc64b30f5c70a8e294b3f95349ffe8e9f9a4dff31d0752c5442511f6672d2 | 0575db4236f0 | changes-requested | 19 | 0 | 0 | 0 |  |
| 2 | plan | check | d754a5d3ea5f3d43bf3d5ef2e3f718d96b95aa38 | fd849242fae5f3a5cee321755aec104a96a62439ce8172f2c581008c2d0ade9e | 8f8e89512938 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | dfd8a1a28b43c6391bcd4dfc4ec2edd65ccc19cf | 217fb3004f8688bbfae2679c8ff8f9b07984928b5395ba871e38db59243a2a5f | e5cb30034a10 | changes-requested | 7 | 0 | 0 | 19 |  |

## Judge

judge: 6 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The archive gate runs from the plugin hooks and allows outside its scope | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:457 — "if env.get('OPENSPEC_REVIEW_GATE', '').lower() == 'off' or bypassed(command):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:497 — "if change_schema(root, change) != SCHEMA_NAME:"; tests/test_openspec_review.py:9150 — "self.assertIsNone(self.decision('openspec archive alpha', cwd=self.tmp))"; tests/test_openspec_review.py:9159 — "self.assertIsNone(self.decision('openspec archive alpha', OPENSPEC_REVIEW_GATE='off'))"; tests/test_openspec_review.py:7924 — "self.assertEqual(set(answer), {'hookSpecificOutput'})"; tests/test_hooks.py:131 — "self.assertEqual(codex, [command.replace('--harness claude', '--harness codex') for command in claude])" |  | 3 |
| The gate denies an archive in a directory that it cannot read | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:427 — "return unreadable_path('directory', target['cwd'])"; tests/test_openspec_review.py:8774 — "self.reads_as(f'{verb} {operand}; openspec archive alpha',"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:387 — "targets.extend(archive_targets(body, unread or cwd, marking))" | Each denial holds and is tested. The scenario `Words that are literal` says that with a variable elsewhere "the gate decides as it did before this requirement". With an approved alpha, `git -C "$W" status` and then a `bash <<'EOF'` body with `openspec archive alpha` was allowed and is now denied (ver-2). | 3 |
| The gate denies a change name that it cannot read | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:432 — "return cannot_read('change name', change)"; tests/test_openspec_review.py:8830 — "self.reads_as(f'openspec archive {operand} --yes', word, 'change name')"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:442 — "moves = place == root or unreadable(str(destination))" | The `openspec archive` form holds. The sentence covers each archive stage, and says "It SHALL NOT say that a review is missing." For `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/` the gate says that review.md is missing (ver-1). | 3 |
| The gate denies a move that may be an archive | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:452 — "return unreadable_path('directory', source) if reviewed_root(place) else None"; tests/test_openspec_review.py:8851 — "self.assertIn(word, reason)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:368 — "if token in ('-t', '--target-directory') and rest:" | Each scenario holds and is tested. The sentence denies when "the destination is the archive directory or a path in it and the gate cannot read the source". The gate allows `mv -vt openspec/changes/archive "$S"` (ver-3). | 3 |
| The gate denies a move of a change that it cannot locate | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:440 — "return unreadable_path('directory', root) if moves else None"; tests/test_openspec_review.py:8865 — "self.reads_as(command, '$W', 'directory')"; tests/test_openspec_review.py:8866 — "self.reads_as('mv openspec/changes/"$N" openspec/changes/archive/"$N"', '$N', 'change name')"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:442 — "moves = place == root or unreadable(str(destination))" | The unreadable directory holds and is tested. "IF the name of that change directory is unreadable, THEN the change name requirement applies." For `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/` the gate gives the missing-review reason, not the change name reason (ver-1). | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| Other repositories | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_other_repositories_and_schemas_are_allowed"}] | covered | pass | 3 |
| Escape variable | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_escape_variable_disables_the_gate"}] | covered | pass | 3 |
| The Codex hooks | [{"file":"tests/test_hooks.py","test":"HookFileTests::test_each_hook_file_holds_the_expected_commands_and_matchers"},{"file":"tests/test_hooks.py","test":"HookFileTests::test_the_shell_hooks_of_codex_are_the_shell_hooks_of_claude_code"}] | covered | pass | 3 |
| The same decision in Codex | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_gate_decides_the_same_in_codex"}] | covered | pass | 3 |
| An answer that both read | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_deny_answer_holds_only_the_keys_that_both_read"}] | covered | pass | 3 |
| A directory in a variable | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_directory_denies_over_an_approval"}] | covered | pass | 3 |
| No openspec root in the session directory | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_directory_denies_without_an_openspec_root"}] | covered | pass | 3 |
| Every form of expansion | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_directory_denies_over_an_approval"}] | covered | pass | 3 |
| Going up from an unreadable directory | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 3 |
| A wrapper that moves the directory | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 3 |
| A script that another shell reads | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 3 |
| A heredoc script after the cd | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_heredoc_script_runs_in_an_unreadable_directory"}] | covered | pass | 3 |
| A heredoc of data before the cd | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 3 |
| A group in braces | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts"}] | covered | pass | 3 |
| A later literal absolute cd | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_later_literal_cd_and_literal_words_decide_as_before"}] | covered | pass | 3 |
| Words that are literal | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_later_literal_cd_and_literal_words_decide_as_before"}] | partial | pass | 3 |
| Commands that are no archive | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_variables_in_ordinary_commands_are_allowed"}] | covered | pass | 3 |
| The escape variable | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_the_escape_variable_covers_an_unreadable_word"}] | covered | pass | 3 |
| A name in a variable | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_change_name_denies"}] | covered | pass | 3 |
| Other forms | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_change_name_denies"}] | covered | pass | 3 |
| A script that another shell reads | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_change_name_denies"}] | covered | pass | 3 |
| A repository on another schema | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_name_on_another_schema_is_allowed"}] | covered | pass | 3 |
| A literal name with a variable elsewhere | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_later_literal_cd_and_literal_words_decide_as_before"}] | covered | pass | 3 |
| An unreadable source | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_move_with_one_unreadable_side_denies"}] | covered | pass | 3 |
| An unreadable destination | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_move_with_one_unreadable_side_denies"}] | covered | pass | 3 |
| A change on another schema | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_name_on_another_schema_is_allowed"}] | covered | pass | 3 |
| Moves that are no archive | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_moves_that_are_no_archive_are_allowed"},{"file":"tests/test_openspec_review.py","test":"GateTests::test_variables_in_ordinary_commands_are_allowed"}] | covered | pass | 3 |
| A variable before the openspec directory | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_move_in_an_unreadable_place_denies"},{"file":"tests/test_openspec_review.py","test":"GateTests::test_an_unreadable_source_place_with_a_literal_archive_denies"}] | covered | pass | 3 |
| One word that holds both sides | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_brace_list_that_holds_both_sides_of_a_move_denies"}] | covered | pass | 3 |
| A change name in a move | [{"file":"tests/test_openspec_review.py","test":"GateTests::test_a_move_in_an_unreadable_place_denies"}] | covered | pass | 3 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::GateTests` (round 3)
- exit 0: `mise run check` (round 3)
- exit 0: `mise run test tests/test_hooks.py::HookFileTests::test_each_hook_file_holds_the_expected_commands_and_matchers` (round 3)
- exit 0: `mise run test tests/test_hooks.py::HookFileTests::test_the_shell_hooks_of_codex_are_the_shell_hooks_of_claude_code` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_brace_list_that_holds_both_sides_of_a_move_denies` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_deny_answer_holds_only_the_keys_that_both_read` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_heredoc_script_runs_in_an_unreadable_directory` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_later_literal_cd_and_literal_words_decide_as_before` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_move_in_an_unreadable_place_denies` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_move_with_one_unreadable_side_denies` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_change_name_denies` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_directory_denies_over_an_approval` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_directory_denies_without_an_openspec_root` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_name_on_another_schema_is_allowed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_an_unreadable_source_place_with_a_literal_archive_denies` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_moves_that_are_no_archive_are_allowed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_other_repositories_and_schemas_are_allowed` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_directory_stays_unreadable_through_moves_and_scripts` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_escape_variable_covers_an_unreadable_word` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_escape_variable_disables_the_gate` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_gate_decides_the_same_in_codex` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_variables_in_ordinary_commands_are_allowed` (round 3)

## Dropped

None.

## Lens notes

- verify: No test has the reviewed schema only in an active change and an unreadable name, so the `any(...)` part of reviewed_root can go with no failing test. No scenario names that case.
- verify: D2 says that each body of `${...}` is also read as a command of its own. The code reads the bodies of `$(...)` and of backquotes only, and the body of `${...}` is no command.
- verify: All results come from a read of the code and of the tests. No command was run against the gate.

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
| R-20 | 3 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py",442] | fixed | 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | For an mv with an unreadable change name, the second reading compares the resolved archive root with an unresolved source root. With a path through `..` or a symlink, as in `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/`, the two differ, so the second reading finds nothing. The old decision then denies with the missing-review reason for a change `$N`, or allows when only an active change uses the reviewed schema. |
| R-21 | 3 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py",336] | fixed | 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | An unreadable directory of any stage becomes the directory of every heredoc script. For `git -C "$W" status`, then `bash <<'EOF'` with `openspec archive alpha`, the archive runs in the session directory and alpha is approved. The gate allowed this before the change and now denies it, naming `$W` as the directory. The same happens when the `cd "$W"` comes after the heredoc. |
| R-22 | 3 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py",368] | fixed | 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | The mv reader knows `-t` only as a token of its own. For `mv -vt openspec/changes/archive "$S"` it drops `-vt` and takes the archive as the source, and for `mv -topenspec/changes/archive "$S"` it drops the destination. The gate allows both, although the destination is the archive directory and the source is unreadable. The reader is older than this change and misses the same forms with literal words. |
| R-23 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate denies an archive in a directory that it cannot read"] | fixed | 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | the requirement 'The gate denies an archive in a directory that it cannot read' is PARTIAL: Each denial holds and is tested. The scenario `Words that are literal` says that with a variable elsewhere "the gate decides as it did before this requirement". With an approved alpha, `git -C "$W" status` and then a `bash <<'EOF'` body with `openspec archive alpha` was allowed and is now denied (ver-2). |
| R-24 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate denies a change name that it cannot read"] | fixed | 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | the requirement 'The gate denies a change name that it cannot read' is PARTIAL: The `openspec archive` form holds. The sentence covers each archive stage, and says "It SHALL NOT say that a review is missing." For `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/` the gate says that review.md is missing (ver-1). |
| R-25 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate denies a move that may be an archive"] | fixed | 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | the requirement 'The gate denies a move that may be an archive' is PARTIAL: Each scenario holds and is tested. The sentence denies when "the destination is the archive directory or a path in it and the gate cannot read the source". The gate allows `mv -vt openspec/changes/archive "$S"` (ver-3). |
| R-26 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The gate denies a move of a change that it cannot locate"] | fixed | 4c527e528331974022a5ac8d9a95c11d6cbd7550 | 3 |  |  | the requirement 'The gate denies a move of a change that it cannot locate' is PARTIAL: The unreadable directory holds and is tested. "IF the name of that change directory is unreadable, THEN the change name requirement applies." For `mv ../wt/openspec/changes/"$N" ../wt/openspec/changes/archive/` the gate gives the missing-review reason, not the change name reason (ver-1). |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-gate-unreadable-words/.openspec.yaml | 54f4eee153a612849471fbe2536e32212c3c2c70 |  |
| openspec/changes/openspec-review-gate-unreadable-words/clarify.md | f5544dc3968ec22de2697eb3705f7caef6fd94f6 |  |
| openspec/changes/openspec-review-gate-unreadable-words/design.md | 5e869d27a354c27cb5d177f82924efc76aab1bfa |  |
| openspec/changes/openspec-review-gate-unreadable-words/explore.md | b01262678aef92ff7ed977285e306085bbf06131 |  |
| openspec/changes/openspec-review-gate-unreadable-words/proposal.md | 7001603e7b421a53ed1058c04ef82342fe6b34d1 |  |
| openspec/changes/openspec-review-gate-unreadable-words/specs/openspec-review/spec.md | 763b0362046a5ae3c0b61f766bc2255eb06361af |  |
| openspec/changes/openspec-review-gate-unreadable-words/tasks.md | sha256:eb24a7dbecf48583797518421d72b984d62c6bf0270080e3453dcb08a1720a44 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/grepping/hooks/rg_hooklib.py | 125aa80ad64d75983d67fd2528d3fe9aa0cd10a5 | sha256:e1c793b6e51f0566f72321aa0d88839e59e36920a7c73338a5f71d6348a3c527 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | a095291ccea66263db754f1b9640c243692bd986 | sha256:fa8b44e056db640757f7172855a2f3c1d8c79dccc685c5533d50bcebd9bfb1fb |
| tests/test_openspec_review.py | d400b10336665f28f2a3fa3b2e3dbe2644153d1b | sha256:503b87c23c490f4f341104d801c2cd947dead545e762865731238baf8cb2e749 |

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
