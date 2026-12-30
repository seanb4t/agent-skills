---
verdict: approve
phase: implementation
reviewed_at: 2026-12-30T16:16:52+00:00
head: 0efbed379559506341e5f05a80d5ac8e760e3ee1
round: 2
next_id: 8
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
| 1 | plan | pass | c8d6c8edac786622cd6d02a329c3aea8b82d1e28 | dae3f29c910f8fde08d5d19aeac53f9afe1be4c0efc4a037f357d7284b202f16 | 313bf8b97e9c | approve-with-notes | 7 | 0 | 0 | 0 |  |
| 2 | implementation | pass | 0efbed379559506341e5f05a80d5ac8e760e3ee1 | 4dd793785b2e3eb69459e7ab65f9d6479417aeec94904116453055085194aa9e | 93b4c1c73ec9 | approve | 0 | 0 | 0 | 7 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| An untracked file stops the plan | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:803 — "raise refuse_untracked(root, untracked)"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:799 — "if 'could not open directory' in warnings:"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:731 — "command = ['git', '-C', shown(str(root)), '--literal-pathspecs', 'add', '-N', '--', *map(shown, files)]"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:846 — "if untracked_names(worktree['entries']) != untracked:"; tests/test_suite_review.py:1280 — "self.assertIn('--literal-pathspecs add -N -- new_code.py', result.stderr)"; tests/test_suite_review.py:1288 — "self.assertEqual(sorted(path for path, _, _ in self.files(self.plan(repo, no_judge=True))), sorted(names))"; tests/test_suite_review.py:1342 — "self.assertIn('could not open directory', self.refusal(repo))"; tests/test_suite_review.py:1372 — "self.assertIn('changed during the plan', self.refusal(repo))"; tests/test_openspec_review.py:9660 — "self.assertEqual(set(map(os.fsencode, before['untracked'])), {raw, replacement})" |  | 2 |
| A review without the untracked files says so | MET | plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:844 — "result['not_reviewed'] = [shown(name) for name in untracked]"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:961 — "statuses.append('DONE_WITH_CONCERNS')"; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:989 — "lines += ['## Not reviewed', '', 'These untracked files were in no lane:', '',"; tests/test_suite_review.py:1378 — "self.assertEqual({lane['status'] for lane in report['lanes']}, {'DONE'})"; tests/test_suite_review.py:1379 — "self.assertEqual((report['status'], report['not_reviewed']), ('DONE_WITH_CONCERNS', ['new_code.py']))"; tests/test_suite_review.py:1386 — "self.assertNotIn('not_reviewed', report)"; tests/test_suite_review.py:1399 — "self.assertEqual(sorted(report['not_reviewed']), sorted(sr.shown(name) for name in names))" |  | 2 |
| Each lane reads the diff of the plan | MET | agents/bodies/review-scope.md:41 — "Read the whole diff (`git diff --merge-base <base>`) and its file list"; agents/bodies/review-impact.md:25 — "`git diff --merge-base <base> --name-only` and read the diff, without"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:115 — "diff before merge, `git diff --merge-base <base>`."; plugins/sb-agent-skills/skills/suite-review/SKILL.md:141 — "read-only, on `git diff --merge-base <base>`, and convert what you find."; plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py:834 — "'; reads commits only, not the uncommitted changes' if entries else ''"; tests/test_suite_review.py:1419 — "self.assertIn('reads commits only', self.lane(result, 'second-reader')['reason'])"; tests/test_suite_review.py:1421 — "self.assertNotIn('commits only', self.lane(result, 'second-reader')['reason'])" |  | 2 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A new code file | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_new_code_file_stops_the_plan"}] | covered | pass | 2 |
| The command works | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_the_printed_command_adds_each_name"},{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_name_that_is_not_utf_8_is_quoted_byte_for_byte"},{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_file_added_with_intent_is_reviewed"}] | covered | pass | 2 |
| A directory that git cannot open | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_directory_that_git_cannot_open_stops_the_plan"}] | covered | pass | 2 |
| A space in the path of the repository | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_the_command_works_with_a_space_in_the_repository_path"}] | covered | pass | 2 |
| An untracked directory | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_an_untracked_directory_names_each_file"}] | covered | pass | 2 |
| A nested repository | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_nested_repository_is_named_apart"},{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_only_a_nested_repository_prints_no_command"}] | covered | pass | 2 |
| An ignored file | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_an_ignored_file_does_not_stop_the_plan"}] | covered | pass | 2 |
| A file added with intent | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_file_added_with_intent_is_reviewed"}] | covered | pass | 2 |
| A run from a subdirectory | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_run_from_a_subdirectory_sees_the_whole_worktree"}] | covered | pass | 2 |
| A file that appears during the plan | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_file_that_appears_during_the_plan_stops_it"},{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_new_code_file_stops_the_plan"}] | covered | pass | 2 |
| Only untracked files | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_only_untracked_files_are_named_as_not_reviewed"}] | covered | pass | 2 |
| A name that is not one line of text | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_name_that_is_not_one_line_of_text_reaches_the_report"},{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_a_name_that_is_not_utf_8_is_quoted_byte_for_byte"}] | covered | pass | 2 |
| No untracked file | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_with_no_untracked_file_the_report_has_no_new_part"}] | covered | pass | 2 |
| An uncommitted change and the second reader | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_the_second_reader_says_that_it_reads_commits_only"}] | covered | pass | 2 |
| Committed changes and the second reader | [{"file":"tests/test_suite_review.py","test":"UntrackedTest::test_the_second_reader_says_that_it_reads_commits_only"}] | covered | pass | 2 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_suite_review.py` (round 2)
- exit 0: `mise run check` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_a_directory_that_git_cannot_open_stops_the_plan` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_a_file_added_with_intent_is_reviewed` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_a_file_that_appears_during_the_plan_stops_it` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_a_name_that_is_not_one_line_of_text_reaches_the_report` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_a_name_that_is_not_utf_8_is_quoted_byte_for_byte` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_a_nested_repository_is_named_apart` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_a_new_code_file_stops_the_plan` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_a_run_from_a_subdirectory_sees_the_whole_worktree` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_an_ignored_file_does_not_stop_the_plan` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_an_untracked_directory_names_each_file` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_only_a_nested_repository_prints_no_command` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_only_untracked_files_are_named_as_not_reviewed` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_the_command_works_with_a_space_in_the_repository_path` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_the_printed_command_adds_each_name` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_the_second_reader_says_that_it_reads_commits_only` (round 2)
- exit 0: `mise run test tests/test_suite_review.py::UntrackedTest::test_with_no_untracked_file_the_report_has_no_new_part` (round 2)

## Dropped

None.

## Lens notes

- verify: test_the_printed_command_adds_a_name_that_is_not_utf_8 skips, and test_a_name_that_is_not_one_line_of_text_reaches_the_report drops its second name in silence, when the file system refuses the name. macOS does so. verification-runs.txt records only exit codes, so it does not show whether they ran in full. The check workflow runs on ubuntu-latest, where they can run. No finding, because the decode and the quoting each have a test that runs on every platform.
- verify: The last part of test_the_second_reader_says_that_it_reads_commits_only uses a branch with no commit of its own. A commit in that repository would match the scenario of committed changes more closely.
- verify: test_the_printed_command_adds_each_name compares only the paths, not the status A. The tests of the intent-to-add file and of the repository path with a space assert the status on the same code.
- verify: The lanes of the third requirement read their diff as the agent and skill texts say. No scenario covers that part, so it rests on the read checks of tasks 2.1 and 2.2, which hold. No recorded run of an agent shows it.
- verify: unlisted-edge: a repository directory whose name ends with a space or a newline. plan() strips the output of git rev-parse --show-toplevel, as it did before this change, so git fails and the plan stops with an error and prints no command.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","Invariants"],"Each untracked file that git does not ignore is in the diff or in `not_reviewed`, or the plan fails."] | resolved | resolved in round 2 from fixed 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | git ls-files exits 0 when it cannot open a directory, so the listing of D1 and the check of D2 both miss an untracked file in an unreadable directory, and I1 does not hold. |
| R-2 | 1 | 2 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D2: The end of the plan checks the list"],"When the untracked entries of that record differ from the list, the plan fails."] | resolved | resolved in round 2 from fixed 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  | severity? blocker 0.60 | ped-2: No scenario passes --without-untracked with a name that is not UTF-8. The end record decodes names with a replacement character, so a byte-exact list never equals it, and the check of D2 can refuse every such plan.; pfi-1: D1 adds a second way to list untracked files (ls-files) beside the `??` entries of worktree_state, and D2 compares the two. The record decodes non-UTF-8 names with U+FFFD, so a byte-exact ls-files list would never match it. |
| R-3 | 1 | 2 | should-fix | in-change | false-test | ["artifact",["specs/suite-review/spec.md","Scenario: Only untracked files"],"the merged report names the file under Not reviewed, with the status `DONE_WITH_CONCERNS`"] | resolved | resolved in round 2 from fixed 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | The test of the raised status can pass with no code that raises it: each valid lane fixture already has the status DONE_WITH_CONCERNS, and the task does not ask for lanes that are all DONE. |
| R-4 | 1 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Requirement: Each lane reads the diff of the plan"],"The lanes that run in the session or as suite agents SHALL read the changes from the merge base to the worktree"] | resolved | resolved in round 2 from fixed 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | The requirement binds the lanes that run in the session, but the read check of task 2.2 proves only the operator choice. A SKILL.md with no diff for the security lane passes each check of the plan. |
| R-5 | 1 | 2 | should-fix | in-change | wrong-behaviour | ["artifact",["tasks.md","2. The texts"],"the agent reads uncommitted changes of tracked and intent-to-add files"] | resolved | resolved in round 2 from fixed 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | Task 2.1 changes one diff command, but the report example of the scope agent also uses the three-dot diff as proof of missing work. Its read check does not reach the example, which reports an uncommitted file as missing. |
| R-6 | 1 | 2 | suggestion | in-change |  | ["artifact",["design.md","D1: Refuse, and list the files with git"],"The printed command is `git -C <root> --literal-pathspecs add -N -- <names>`"] | resolved | resolved in round 2 from fixed 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | No scenario has a repository root with a space or a quote in its path. D1 puts the root into the printed command and states a quoting rule for names only. |
| R-7 | 1 | 2 | suggestion | in-change |  | ["artifact",["specs/suite-review/spec.md","Scenario: An uncommitted change and the second reader"],"the plan has `--second-reader`, and a file is added but not committed"] | resolved | resolved in round 2 from fixed 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  | severity? should-fix 0.61 | The scenarios of the second reader cover only a file that was added. An edit that is not staged, and an untracked file with --without-untracked, are also changes that it does not read. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/review-impact.md | 4988366810a110a12c9689a0eb182df6f1752799 | sha256:898138fc049599afa796918d5e65ee7c441e8fb030ab9d1642a5bd14c4924bd5 |
| agents/bodies/review-scope.md | f9fbea0b7572277bed0d9367533087ee5646e747 | sha256:75e1fc8bb7c10cddab5e44acd10dee6ce3163c2994aced730ccaf319657ec28d |
| openspec/changes/suite-review-untracked-files/.openspec.yaml | 9fcc5d148c658f15ccd4021a9a0129476bdcfa5b |  |
| openspec/changes/suite-review-untracked-files/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/suite-review-untracked-files/design.md | 38d2ade533d44f308ad32cac2f43199cb3058646 |  |
| openspec/changes/suite-review-untracked-files/explore.md | ccebe925771d22d50c4a9010d6ef3a5fd6e23e3c |  |
| openspec/changes/suite-review-untracked-files/proposal.md | dc4044d0974afe19012954c2d48c9d6aa207b37c |  |
| openspec/changes/suite-review-untracked-files/specs/suite-review/spec.md | 265dc7fa3cdaa463e9cd3126074ecf8c635f8e18 |  |
| openspec/changes/suite-review-untracked-files/tasks.md | sha256:0cf4d3068f888cfa1ac647f3e990a894f39c8d5c217206c0f7280c9feb019857 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/review-impact.md | 9b1ae3bf9411a7dbfd06e987043fbb7c3e289239 | sha256:898138fc049599afa796918d5e65ee7c441e8fb030ab9d1642a5bd14c4924bd5 |
| plugins/sb-agent-skills/agents/review-scope.md | 11f5fe6fab6ec7faee73049602a4972e813fc63b | sha256:75e1fc8bb7c10cddab5e44acd10dee6ce3163c2994aced730ccaf319657ec28d |
| plugins/sb-agent-skills/codex-agents/review-impact.toml | 76813383fc42c8395dc9301e1cdcc485919e929e | sha256:df8f23ac73963040cd0c6e709286fd36ec1b525333507ab5d41eb937dfdcc011 |
| plugins/sb-agent-skills/codex-agents/review-scope.toml | 047872bb02af37c3c5f4530ee7284cc9df7339bb | sha256:d067434e9cc2c41a5c5df9638eba0e465fcb54dab283f70495a1ad1331e51054 |
| plugins/sb-agent-skills/skills/suite-review/SKILL.md | 24a0369da618de46d52e5ca22083c5478ba66ab2 | sha256:1ff0d06608b754fa70f7404b325f430e643b7739ef1b9ba90e3e079630c2df7b |
| plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py | 49a4d125d43e5a7e1c5d315f48b4d8182b165d00 | sha256:f606e9d986cff145f89f904cbaa7ca0511a760c70977f08075783bf99f4924b3 |
| tests/test_suite_review.py | 989312bfd114334a8a9e63b787fa801588622fa8 | sha256:45e1211204a9ec4fc4b867233fce47b43fa791bcdbdb414158253cd5fa89a9df |

## Plan review (2026-12-30)

Verdict approve-with-notes at head c8d6c8edac786622cd6d02a329c3aea8b82d1e28.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-edges | should-fix | in-change | git ls-files exits 0 when it cannot open a directory, so the listing of D1 and the check of D2 both miss an untracked file in an unreadable directory, and I1 does not hold. | design.md > Invariants — "Each untracked file that git does not ignore is in the diff or in `not_reviewed`, or the plan fails." | In D1, make the plan fail with the text of git when the listing command writes to stderr, and add a case to UntrackedTest with a directory of mode 000 that holds one file. Or list the unreadable directory in Not covered and narrow I1. |  |  | unmet-requirement |
| R-2 | plan-edges,plan-fit | should-fix | in-change | ped-2: No scenario passes --without-untracked with a name that is not UTF-8. The end record decodes names with a replacement character, so a byte-exact list never equals it, and the check of D2 can refuse every such plan.; pfi-1: D1 adds a second way to list untracked files (ls-files) beside the `??` entries of worktree_state, and D2 compares the two. The record decodes non-UTF-8 names with U+FFFD, so a byte-exact ls-files list would never match it. | design.md > D2: The end of the plan checks the list — "When the untracked entries of that record differ from the list, the plan fails." | ped-2: Say in D2 that both sides of the comparison use the same bytes. Add a case to UntrackedTest that plans and merges with --without-untracked for a name with a newline and a name with the byte 0xff, and asserts both printable names in the JSON and the Markdown report. Skip the 0xff case where the file system refuses the name, as APFS does.; pfi-1: In D1, D2 and Reuse, move the status read and the `??` filter of worktree_state into one helper that reads bytes (os.fsdecode). Use it for the first list and for the end check, and do not add ls-files. The same start read can tell D4 whether a change is uncommitted. |  | severity? blocker 0.60 | wrong-behaviour |
| R-3 | plan-edges | should-fix | in-change | The test of the raised status can pass with no code that raises it: each valid lane fixture already has the status DONE_WITH_CONCERNS, and the task does not ask for lanes that are all DONE. | specs/suite-review/spec.md > Scenario: Only untracked files — "the merged report names the file under Not reviewed, with the status `DONE_WITH_CONCERNS`" | In task 1.1, say that this test gives each lane that runs a report with the status DONE and no findings, and asserts DONE_WITH_CONCERNS. Assert DONE for the same lanes in the scenario No untracked file. |  |  | false-test |
| R-4 | plan-edges | should-fix | in-change | The requirement binds the lanes that run in the session, but the read check of task 2.2 proves only the operator choice. A SKILL.md with no diff for the security lane passes each check of the plan. | specs/suite-review/spec.md > Requirement: Each lane reads the diff of the plan — "The lanes that run in the session or as suite agents SHALL read the changes from the merge base to the worktree" | Add a second read check to task 2.2 for SKILL.md: the security lane reads the diff from the merge base to the worktree in Claude Code and in Codex. Set its Covers line to Each lane reads the diff of the plan. |  |  | unmet-requirement |
| R-5 | plan-edges | should-fix | in-change | Task 2.1 changes one diff command, but the report example of the scope agent also uses the three-dot diff as proof of missing work. Its read check does not reach the example, which reports an uncommitted file as missing. | tasks.md > 2. The texts — "the agent reads uncommitted changes of tracked and intent-to-add files" | In task 2.1, name each diff command of review-scope.md: line 41 with its --stat form, and the evidence and refute commands of the example on line 72. Extend the read check: no command of the agent compares only commits. |  |  | wrong-behaviour |
| R-6 | plan-edges | suggestion | in-change | No scenario has a repository root with a space or a quote in its path. D1 puts the root into the printed command and states a quoting rule for names only. | design.md > D1: Refuse, and list the files with git — "The printed command is `git -C <root> --literal-pathspecs add -N -- <names>`" | Say in D1 that the root is quoted like a name, and run the test of The command works in a repository whose directory name holds a space. |  |  |  |
| R-7 | plan-edges | suggestion | in-change | The scenarios of the second reader cover only a file that was added. An edit that is not staged, and an untracked file with --without-untracked, are also changes that it does not read. | specs/suite-review/spec.md > Scenario: An uncommitted change and the second reader — "the plan has `--second-reader`, and a file is added but not committed" | Say in D4 that any entry of the recorded worktree status sets the reason, and give the test three cases: a staged file, an edit that is not staged, and an untracked file with --without-untracked. |  | severity? should-fix 0.61 |  |

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
