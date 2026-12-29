---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-29T21:50:15+00:00
head: 18142951e76e24a9d83b0cf228480c10937941c7
round: 4
next_id: 33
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
| R-20 | verify | blocker | in-change | A run of a case of another test still proves a bare name when the case id holds a space. For the item `test_a` of `tests/test_t.py`, the one passed run `pytest 'tests/test_t.py::test_b[x test_a]'` gives `pass`. A space before the name empties the token, so proves_test() no longer sees the `<file>::` id and reads the command as one that names no file. The form without a space, `test_b[test_a]`, is fixed. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:944 — "token = '' if not before or command[found.start() - 1].isspace() else before[-1]" | Skip a match of the bare name that lies inside an open `[` of the command. Add the case to test_a_run_of_another_test_of_the_file_proves_no_bare_name. | regression | severity? should-fix 0.70 | wrong-behaviour |
| R-27 | verify | blocker | in-change | the requirement 'A test item is proved by a run of its test' is PARTIAL: Each scenario has a good test, but the sentence breaks in two parts. `A failed run of any part fails an item of the whole`: the item `ToolTest` with a passed `--tests ToolTest` and a failed `--tests ToolTest.unknownFlag` is `pass`. `a run of a part proves only that part`: the item `TestParse` with only a passed `go test -run '^TestParse$/^empty$'` is `pass`, and so is `test_a` with only a passed `tests/test_t.py::test_b[x test_a]`. | review > requirement — "A test item is proved by a run of its test" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-28 | verify | blocker | in-change | the requirement 'A run item is proved by the identical command' is PARTIAL: `the row SHALL say why` breaks for a row with an unproved test item before the hidden run item: the reason names only the test and never the filter. The match of the identical command, the failed runs and the row with the hidden command alone hold, and their tests prove them. | review > requirement — "A run item is proved by the identical command" | change the code or the test so that the requirement is met, or change the delta spec | regression |  | unmet-requirement |
| R-29 | verify | blocker | in-change | The case `a longer test name` passes with the whole-word match removed. Its item `test_ver` takes the default file `tests/test_t.py`, which setUp() writes with `test_a` and `test_b` alone. So missing_test() marks the row `not-run` before item_runs() compares the name with the command. No other case tries a longer name that starts with the name of a test item, which R-29 asked for. | tests/test_openspec_review.py:2726 — "'a longer test name': ([self.item('test_ver')], ['0 pytest tests/test_t.py::test_version'], 'not-run')," | Use a name that the file defines, such as the item `test_a` with a passed run of `tests/test_t.py::test_abc`, so that only the whole-word match can give `not-run`. | regression | severity? should-fix 0.71 | false-test |
| R-30 | verify | blocker | in-change | A failed run of a method in the `Class.method` form does not fail an item that names the class. For the item `ToolTest` of `T.kt`, a passed `gradlew test --tests ToolTest` and a failed `gradlew test --tests ToolTest.unknownFlag` give `pass`, because the match in item_runs() refuses a `.` after the name. The same runs in the `::` form give `fail`. live_runs() uses the same match, so a retry also drops that failed run. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:970 — "if any(re.search(r'(?<![\\w.-])' + re.escape(name) + r'(?![\\w.-])', command) for name in spellings)}" | In the match for a failed run, accept a `.` and an identifier after the name, but not a source file suffix such as `test_a.py`. Add the Gradle case to test_a_failed_run_is_never_a_pass. |  | severity? should-fix 0.72 | wrong-behaviour |
| R-31 | verify | blocker | in-change | A passed run of a part proves the whole when the runner puts another character after the name. For the item `TestParse`, the one passed run `go test -run '^TestParse$/^empty$'` gives `pass`. For the item `ToolTest` of a Java file, `mvn test -Dtest=ToolTest#unknownFlag` gives `pass`. The pattern refuses only a word character, `.`, `[`, `/`, `:` and `-` directly after the name, so `$/` and `#` pass. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:939 — "keys = [re.escape(name) + r'(?![\\w.\\[/:-])' for name in spellings]" | Also refuse `#` and `$/` after the name in proves_test(), for the bare name and for the case. Add both commands to test_an_unproved_item_is_never_a_pass, and name the two forms in D4. |  | severity? should-fix 0.66 | wrong-behaviour |
| R-32 | verify | blocker | in-change | The reason of a row names only its first unproved item. For a row with the item `test_b`, which has no run, and then a run item whose command the filter hides, the reason is `no verification run proves test_b` and never names the filter. The operator runs `test_b`, and only the next merge says that the row can never pass. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1029 — "unrun = next((label for label, _, proved in found if not any(runs[i][0] == 0 for i in proved)), None)" | Collect each unproved item and join their reasons. Add a row with a missing test and a hidden command to the test of the reasons. |  | severity? should-fix 0.68 | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 401102121540651eb6c2e54a0c7e545f3b948f56 | 8b74243f0add55161a5e593ba599595d757b9f1592271a7bb5d1503e2c1e277f | 344eeb8e8180 | changes-requested | 17 | 0 | 0 | 0 |  |
| 2 | plan | check | f3a5f84c39cddc9c32f447730bdb3e4dfd4e7690 | d058110801cda5b0611ef50b7de55614e22b0751545d2bccdc71ba95e021f2c9 | 24ede82c6fb3 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | 883a0566119328390146d074ab042917ceff3450 | d04cb5dc0ccb0dbe9b12771b5f08d248f2c1ee554c4b5f452f620adbccfdfbe5 | 24ede82c6fb3 | changes-requested | 12 | 0 | 0 | 17 |  |
| 4 | implementation | retry | 18142951e76e24a9d83b0cf228480c10937941c7 | d04cb5dc0ccb0dbe9b12771b5f08d248f2c1ee554c4b5f452f620adbccfdfbe5 | 24ede82c6fb3 | changes-requested | 3 | 0 | 4 | 8 |  |

## Judge

judge: 10 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A matrix row lists one test or run in each item | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py:435 — "if re.match(SOURCE_FILE.pattern + r'(::\|: \|$)', name):"; plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py:456 — "if any(mark in file for mark in ('::', ': ', ';', ',')) or len(SOURCE_FILE.findall(file)) > 1:"; tests/test_openspec_review.py:1690 — "self.assertIn(word, self.lines([{'file': 'tests/t.py', 'test': name}]))"; tests/test_openspec_review.py:1696 — "self.assertIn('"file"', self.lines([{'file': name}]))" |  | 4 |
| The review record keeps the items of a row | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:920 — "stored = [{'command': commands[item['run']]} if item.get('run') in commands else item for item in items]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1036 — "row['reason'] = '; '.join(filter(None, (said, row.get('reason'))))"; tests/test_openspec_review.py:2771 — "self.assertEqual(json.loads(rows['Version flag']['covered by']), [{'command': command}])"; tests/test_openspec_review.py:2741 — "self.assertTrue(row['reason'].endswith('; a note'), row['reason'])" |  | 4 |
| A test item is proved by a run of its test | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:970 — "if any(re.search(r'(?<![\\w.-])' + re.escape(name) + r'(?![\\w.-])', command) for name in spellings)}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:939 — "keys = [re.escape(name) + r'(?![\\w.\\[/:-])' for name in spellings]"; tests/test_openspec_review.py:2679 — "'a method of a class': ([self.item('ToolTests')], [f'0 {t}::ToolTests', f'1 {t}::ToolTests::test_a'], 'fail')," | Each scenario has a good test, but the sentence breaks in two parts. `A failed run of any part fails an item of the whole`: the item `ToolTest` with a passed `--tests ToolTest` and a failed `--tests ToolTest.unknownFlag` is `pass`. `a run of a part proves only that part`: the item `TestParse` with only a passed `go test -run '^TestParse$/^empty$'` is `pass`, and so is `test_a` with only a passed `tests/test_t.py::test_b[x test_a]`. | 4 |
| A run item is proved by the identical command | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:957 — "same = {i for i, (_, command) in enumerate(runs) if command == item['command']}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1029 — "unrun = next((label for label, _, proved in found if not any(runs[i][0] == 0 for i in proved)), None)"; tests/test_openspec_review.py:2733 — "([{'run': 1}], [f'0 {hidden}'], 'the secret filter hides')," | `the row SHALL say why` breaks for a row with an unproved test item before the hidden run item: the reason names only the test and never the filter. The match of the identical command, the failed runs and the row with the hidden command alone hold, and their tests prove them. | 4 |
| Verification runs match the matrix rows | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1027 — "found = [item_runs(item, runs) for item in items]"; tests/test_openspec_review.py:2722 — "'Class.method': ([self.item('ToolTest.unknownFlag', 'T.kt')], ['1 ./gradlew test --tests ToolTest.unknownFlag'], 'fail')"; tests/test_openspec_review.py:2674 — "'the test': ([self.item('test_a')], [f'1 {t}::test_a'], 'fail')," |  | 4 |
| The merge accepts a post-merge row only for its proof task | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1077 — "task = cell if items is None else items[0].get('task', '') if len(items) == 1 else ''"; tests/test_openspec_review.py:2746 — "self.assertEqual(len(MERGE_MODULE.unproven_rows([row], self.change)), found)"; tests/test_openspec_review.py:4855 — "self.assertIn('verdict: changes-requested', result.stdout)"; tests/test_openspec_review.py:4899 — "self.assertEqual((row['status'], row.get('verified', '')), ('post-merge', ''))" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A retry keeps a post-merge row | tests/test_openspec_review.py: VerifyTests.test_a_retry_keeps_a_post_merge_row | covered | pass | 3 |
| A row for its proof task | tests/test_openspec_review.py: VerifyTests.test_a_post_merge_row_for_its_proof_task_approves | covered | pass | 3 |
| A row for an ordinary task | tests/test_openspec_review.py: VerifyTests.test_a_post_merge_row_for_an_ordinary_task_blocks | covered | pass | 3 |
| A row for another requirement | tests/test_openspec_review.py: VerifyTests.test_a_post_merge_row_for_another_requirement_blocks | covered | pass | 3 |
| A list of items | tests/test_openspec_review.py::CoveredByCheckerTests::test_every_item_form_passes | covered | pass | 4 |
| A text cell | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_text_cell_names_the_item_forms | covered | pass | 4 |
| Two names in one item | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_name_that_packs_more_than_one_thing_is_refused | covered | pass | 4 |
| A compact parameter list | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_name_that_packs_more_than_one_thing_is_refused | covered | pass | 4 |
| A note or a run number in a name | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_name_that_packs_more_than_one_thing_is_refused | covered | pass | 4 |
| A path in the wrong field | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_name_that_packs_more_than_one_thing_is_refused | covered | pass | 4 |
| A run number with no line | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_run_number_with_no_line_in_the_runs_file_beside_the_envelope | covered | pass | 4 |
| Names that stay legal | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_legal_name_stays_legal | covered | pass | 4 |
| A secret in an item | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_secret_in_an_item | covered | pass | 4 |
| A task item outside a post-merge row | tests/test_openspec_review.py::CoveredByCheckerTests::test_a_task_item_belongs_to_a_post_merge_row_alone | covered | pass | 4 |
| A run number becomes its command | tests/test_openspec_review.py::CoveredByTests::test_the_cell_holds_the_command_and_reads_back_unchanged | covered | pass | 4 |
| A command with a pipe and a backslash | tests/test_openspec_review.py::CoveredByTests::test_the_cell_holds_the_command_and_reads_back_unchanged | covered | pass | 4 |
| A run number with no line | tests/test_openspec_review.py::CoveredByTests::test_a_run_number_with_no_line_outside_the_handoff | covered | pass | 4 |
| A text cell of an older review | tests/test_openspec_review.py::NarrowTests::test_a_kept_text_row_of_an_older_review | covered | pass | 4 |
| A case and a run of the whole function | tests/test_openspec_review.py::CoveredByTests::test_the_forms_of_the_six_issues_pass | covered | pass | 4 |
| A case with a failed run of another case | tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass | covered | pass | 4 |
| A bare function and one case | tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass | covered | pass | 4 |
| Two full ids | tests/test_openspec_review.py::CoveredByTests::test_the_forms_of_the_six_issues_pass | covered | pass | 4 |
| One test of two has no run | tests/test_openspec_review.py::CoveredByTests::test_the_reason_of_the_merge_stands_before_the_note_of_the_agent | covered | pass | 4 |
| A covered row with an empty list | tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass | covered | pass | 4 |
| A part of a class or of a Go test | tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass | covered | pass | 4 |
| A failed part | tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass | covered | pass | 4 |
| A failed run beside a missing run | tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass | covered | pass | 4 |
| A case id with dots and slashes | tests/test_openspec_review.py::CoveredByTests::test_a_case_id_with_dots_slashes_or_a_test_word | covered | pass | 4 |
| A node id of another file | tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass | covered | pass | 4 |
| A file item | tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass | covered | pass | 4 |
| A file item with a failed run | tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass | covered | pass | 4 |
| A name that its file does not define | tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass | covered | pass | 4 |
| A command that only contains the item | tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass | covered | pass | 4 |
| A failed run of the command | tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass | covered | pass | 4 |
| Two commands that the filter hides | tests/test_openspec_review.py::CoveredByTests::test_the_reason_of_the_merge_stands_before_the_note_of_the_agent | covered | pass | 4 |
| Runner keys | tests/test_openspec_review.py::CoveredByTests::test_runner_keys_of_an_item | covered | pass | 4 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py` (round 4)
- exit 0: `mise run check` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_file_that_holds_more_than_a_path_is_refused` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_legal_name_stays_legal` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_name_that_packs_more_than_one_thing_is_refused` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_run_number_with_no_line_in_the_runs_file_beside_the_envelope` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_secret_in_an_item` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_task_item_belongs_to_a_post_merge_row_alone` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_text_cell_names_the_item_forms` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_every_item_form_passes` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_a_case_id_with_dots_slashes_or_a_test_word` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_a_command_that_the_filter_hides_proves_nothing` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_a_run_number_with_no_line_outside_the_handoff` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_the_cell_holds_the_command_and_reads_back_unchanged` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_the_forms_of_the_six_issues_pass` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::MergeTests::test_runs_match_each_runner_key` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_kept_text_row_of_an_older_review` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_an_ordinary_task_blocks` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_another_requirement_blocks` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_its_proof_task_approves` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_retry_keeps_a_post_merge_row` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_runner_keys_of_an_item` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_the_reason_of_the_merge_stands_before_the_note_of_the_agent` (round 4)

## Dropped

None.

## Lens notes

- verify: The code of R-18, R-19, R-21, R-22, R-23, R-24, R-25 and R-26 holds at the head, and each has a test that fails without its fix.
- verify: unlisted-edge: a `test` with a path and then a space, such as `tests/t.py test_a`, gives no checker line. D1 lists the refused forms and no other, so this follows the design, and the row reads as `not-run` at worst.
- verify: unlisted-edge: a legal case id with a path and `::` in its brackets, such as `test_a[dir/f.py::x]`, is refused as a path in the wrong field, because SOURCE_FILE reads across the bracket.
- verify: unlisted-edge: a `file` item that names a directory, such as `tests/unit`, is proved by a passed run of one file below it.
- verify: A passed run of a class does not prove an item of one of its methods, and a passed Go test does not prove an item of its subtest. The spec calls these a part and D4 names only the bracket case, so I read `each case of it` as the bracket form.
- verify: The fix of ver-4 also makes the reason name run 3 in a row whose earlier item has no run.
- verify: The checker line for a run number with no line names the number but does not say what to write in its place.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A compact parameter list"],"the `test` of an item is `test_a[failed,missing]` or `test_a[failed\|missing]`"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  | severity? should-fix 0.66 | The name rule of D1 accepts names that the specs refuse. It splits only outside brackets, so a compact parameter list such as test_a[failed,missing] passes, and it refuses only packed names, so a note after a name and `run 20` pass too. |
| R-2 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"The agent texts and the skill text of `openspec-review` describe the new form, for Claude Code and for Codex."] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | No requirement and no read check carries the agent texts. The one read check of task 3.1 reads SKILL.md and states how the controller runs an item, not that osr-verify learns to write one. An agent text that still teaches a text cell would pass each check of the task, and the checker would refuse each envelope. |
| R-3 | 1 | 3 | blocker | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: A test item is proved by a run of its test"],"`not-run` if an item has no run that proves it, and else `pass`"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  | severity? should-fix 0.67 | A `covered` row with an empty `covered_by` list has no failed run and no unproved item, so the verdict rule of the requirement reads it as `pass`. Today such a row is `not-run`. The checker rules do not refuse the empty list, and I2 speaks only of a row with an item. |
| R-4 | 1 | 3 | should-fix | deviates-design | wrong-behaviour | ["artifact",["design.md","D4: Matching by item"],"The file of a test item does not have to stand in the command, as today, because some runners name no file."] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | D4 says that the file does not have to stand in the command `as today`. That is so only for a cell with a `: ` prefix. A cell that holds a full pytest id has the whole id as its one key, so today only a run of that file proves it. The new form drops the check, and a passed test with the same name in another file proves the row. |
| R-5 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D3: A run number is resolved in the merge"],"The controller only appends lines, so the number that the agent read stays right until the merge."] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  | severity? blocker 0.63 | pap-4: D3 rests on a rule that no text states: that the controller only appends to the runs file. SKILL.md says to write every run there and never forbids to reorder, replace or remove a line between the agent and the merge. A moved line makes a run number name another command, and a passed one then proves the row.; ped-7: A run number is right only while no line of the runs file is removed, reordered or inserted between the read of the agent and the merge. D3 states this as a fact of the controller. `SKILL.md` never says it, `## Invariants` does not list it, and the read check of task 3.1 does not cover it. A shifted line makes a row pass on the run of another command. |
| R-6 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D2: The cell is compact JSON"],"before any reader of rows runs, so the other code keeps one string per row"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  | severity? blocker 0.66 | D2 says that the other code keeps one string per row, but the checker reads the envelope before the merge makes that string. Its rule for secret-looking text reads covered_by through text(), which gives an empty string for a list. So the rule stops to cover the file and the test of an item, and the merge writes them to review.md. |
| R-7 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["proposal.md","Impact"],"the `osr-verify` agent sources under `agents/`, `SKILL.md`, and the tests"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The Impact list misses two eval fixtures that write a text covered_by into an envelope. The fixture script merges that report with review_merge.py, which refuses an envelope that fails the checker, so both osr-verify eval cases stop before the model runs. The command of task 2.2 runs only the pytest file and does not show it. |
| R-8 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["proposal.md","What Changes"],"The checker refuses a text `covered_by`"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | Two eval fixtures write a text `covered_by` in the report that `osr_verify_fixture.py` passes through `review_merge.py`, and other cases reuse them through `LIKE`. The merge refuses that text after this change, so each of these cases stops before the model starts. Task 2.2 speaks of tests and fixtures, and its command runs one pytest file, which does not build an eval case. |
| R-9 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py",382] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The secret rule of the checker reads `covered_by` only as a string. A list reads as empty text, so a secret in `file` or `test` passes the checker and the merge writes it to `review.md`. The current spec says that the checker rejects a secret-looking string, and no task moves the rule to the items. |
| R-10 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Requirement: The review record keeps the items of a row"],"IF a run number names no line of the runs file, THEN the row SHALL be `not-run`."] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The scenario says that a run number with no line gives a `not-run` row. The merge runs the checker on each envelope and refuses on any problem line, and the runs file lies in the handoff directory in a real round. So the merge exits 2 and writes no row. The existing merge tests keep the runs file outside the handoff directory, so a test would pass on a path that no review takes. |
| R-11 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: Matching by item"],"A bare name is proved only where no `[` follows it"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | D4 stops a bare name from being proved only when `[` follows it. An item that names the class `ToolTests` is proved by a passed run of `ToolTests::test_version`, and an item `TestParse` by a passed run of the Go subtest `TestParse/empty`. A probe of the whole-word rule matched both, so a part of the tests proves the whole. |
| R-12 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The review record keeps the items of a row"],"a row names run 9, and the runs file has 2 lines"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The only planned run numbers with no line are far past the end. Nothing states or tests 0, a negative number, one past the last line, or the number of a blank line, which the reader counts and skips. An index `n - 1` turns 0 into the last line, so a passed last run would prove the row. |
| R-13 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D4: Matching by item"],"A test item uses the whole-word rule of today on its name, in the `.` and the `::` spelling."] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The spelling rule of D4 also rewrites the text in the brackets of a case. `ToolTests.test_a[1.5]` becomes `ToolTests::test_a[1::5]`, and a `/` or a file suffix in the brackets drops the `::` spelling. A probe found no match with the run `ToolTests::test_a[1.5]`, so a passed case stays `not-run`. The name check likewise reads a `test_` word in the brackets as a function to look for. |
| R-14 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D2: The cell is compact JSON"],"The merge turns each envelope list into one ASCII JSON text at once"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The cell escapes non-ASCII text, and the narrow round searches the raw cell for the path of a changed file. A probe found that a path with a letter such as `\\u00e9` no longer matches its own cell, while the text cell of today matches. If the evidence of another requirement names the file, the round skips the requirement of this row and keeps its old grade. |
| R-15 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D1: A list of items in the envelope"],"refuses the name only if each part starts like a test identifier, so a test title of another runner stays legal"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | D1 promises that a test title of another runner stays legal, and every planned checker case is a refusal of a name. No scenario passes the near side of a rule: `login and logout`, `parse (empty input)`, a pytest id with a comma or a path in its brackets, or the Go subtest `TestParse/empty`. The words `starts like a test identifier` and `holds a file path` do not decide them. A refused legal name blocks an honest envelope. |
| R-16 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D1: A list of items in the envelope"],"refuses the name only if each part starts like a test identifier"] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | D1 has the checker decide what is a test file or test identifier, but the merge already holds those patterns in review_merge.py. The plan neither shares nor moves them, so handoff_check.py gets a second copy. |
| R-17 | 1 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D3: A run number is resolved in the merge"],"The number is the line number of `verification-runs.txt`, counted as `read_runs` counts it."] | resolved | resolved in round 3 from fixed 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The checker must count the lines of verification-runs.txt, but the only reader, read_runs, is in review_merge.py. D3 plans no shared reader, so handoff_check.py gets a second line-counting rule. |
| R-18 | 3 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py",433] | resolved | resolved in round 4 from fixed 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | The checker accepts a `test` that is a file path alone, such as `tests/t.py`, and a path with an extension outside TEST_FILE, such as `src/lib.rs::test_a`. name_problem() refuses a path only when TEST_FILE matches and `::` or `: ` follows it. The scenario asks for a line whenever `test` holds a file path. For the same reason a `file` of `src/a.rs and src/b.rs` passes, although it holds two files. |
| R-19 | 3 | 4 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",992] | resolved | resolved in round 4 from fixed 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  | severity? should-fix 0.63 | A passed test with a `test_` name in a file that is not Python reads as `not-run`. For an item, missing_test() looks for `def <name>` in any file that exists. So `{file: src/lib.rs, test: test_cut}` with a passed `cargo test test_cut` is `not-run`, although the file defines `fn test_cut()`. A text cell skipped a `.rs` file, so this is a new false `not-run`, the fault that the change is to end. A shell function `test_one()` gets the same result. |
| R-20 | 3 | 4 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",942] | fixed | 34aa242202316f69ca07aeddb78038e1a10d1de0 | 4 |  | severity? should-fix 0.70 | A run of another test of the same file proves a bare name. For the item `test_a` of `tests/test_t.py`, a passed `pytest tests/test_t.py::ToolTests::test_a` gives `pass`, although the module function `test_a` never ran. proves_test() compares only the file of the id and ignores the part between the file and the name. A run of `test_b[test_a]` proves `test_a` in the same way. The text cell `tests/test_t.py::test_a` needed the whole id, so the new form is weaker, against the goal that no absent run reads as a pass. |
| R-21 | 3 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1027] | resolved | resolved in round 4 from fixed 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  | severity? should-fix 0.70 | The merge does not say why a row is `not-run` when the row of the agent has a `reason`. setdefault() keeps the text of the agent, so the review shows neither the hidden command, nor run 3, nor the test with no run. The checker and the agent text now tell the agent to put a note into `reason`, so such rows are normal. |
| R-22 | 3 | 4 | should-fix | in-change | false-test | ["path","tests/test_openspec_review.py",2716] | resolved | resolved in round 4 from fixed 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | The test of a hidden command asserts only `not-run` and `fail`. The scenario also asks for a reason that names the filter, and no test reads that reason, so a wrong or lost text passes. |
| R-23 | 3 | 4 | should-fix | in-change | false-test | ["path","tests/test_openspec_review.py",2691] | resolved | resolved in round 4 from fixed 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | The case of two tests with one run asserts only `not-run`. The scenario asks for a reason that names the test with no run. Only a text cell and a run item have an assertion on the reason, so a reason that names the wrong test item passes. |
| R-24 | 3 | 4 | should-fix | in-change | false-test | ["path","tests/test_openspec_review.py",2755] | resolved | resolved in round 4 from fixed 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | The test of a changed file with a name outside ASCII calls names_path() and cell_text() itself and never runs narrow_scope(). If narrow_scope() reads the raw cell again, the narrow round misses the file, which is the fault that D2 names, and this test still passes. The other narrow tests use ASCII paths, which also match in the raw JSON. |
| R-25 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A matrix row lists one test or run in each item"] | resolved | resolved in round 4 from fixed 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | the requirement 'A matrix row lists one test or run in each item' is PARTIAL: Scenario `A path in the wrong field` says that the checker prints a line when `the `test` holds a file path`. The item {file: tests/t.py, test: tests/t.py} gives no line, and so does the test `src/lib.rs::test_a`. No test tries them. The other scenarios hold. |
| R-26 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The review record keeps the items of a row"] | resolved | resolved in round 4 from fixed 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | the requirement 'The review record keeps the items of a row' is PARTIAL: Scenario `A run number with no line` asks for `a reason that names run 3`. When the envelope row has its own `reason`, setdefault() keeps that text and the review does not name run 3. The cell, the command and the text cell of an older review hold. |
| R-27 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A test item is proved by a run of its test"] | fixed | 34aa242202316f69ca07aeddb78038e1a10d1de0 | 4 |  |  | the requirement 'A test item is proved by a run of its test' is PARTIAL: `not-run if it has no item or an item has no passed run that proves it, and else pass` breaks in two ways. The item `test_a` with only a passed run of `tests/test_t.py::ToolTests::test_a` is `pass`. The item `test_cut` of a Rust file that defines it, with a passed `cargo test test_cut`, is `not-run`. The reason of `One test of two has no run` has no assertion, and a reason of the agent hides it. |
| R-28 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A run item is proved by the identical command"] | fixed | 34aa242202316f69ca07aeddb78038e1a10d1de0 | 4 |  |  | the requirement 'A run item is proved by the identical command' is PARTIAL: `the row SHALL say why` breaks when the envelope row has its own `reason`: the merge keeps that text and never names the filter. No test asserts the reason of a hidden command. The match of the identical command and the failed runs hold. |
| R-29 | 3 | 4 | blocker | in-change | false-test | ["artifact",["review","requirement"],"Verification runs match the matrix rows"] | fixed | 34aa242202316f69ca07aeddb78038e1a10d1de0 | 4 |  | severity? should-fix 0.71 | the requirement 'Verification runs match the matrix rows' is PARTIAL: The code holds, but the tests of scenario `Runner keys` use text cells of an older review, and the scenario speaks of the row `whose item names it`. No item meets a run that spells `Class.method`, a suite file name below a directory, or a longer name that starts with the name of the item. A break of the item matcher there fails no test. |
| R-30 | 4 | 4 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",970] | fixed | 34aa242202316f69ca07aeddb78038e1a10d1de0 | 4 |  | severity? should-fix 0.72 | A failed run of a method in the `Class.method` form does not fail an item that names the class. For the item `ToolTest` of `T.kt`, a passed `gradlew test --tests ToolTest` and a failed `gradlew test --tests ToolTest.unknownFlag` give `pass`, because the match in item_runs() refuses a `.` after the name. The same runs in the `::` form give `fail`. live_runs() uses the same match, so a retry also drops that failed run. |
| R-31 | 4 | 4 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",939] | fixed | 34aa242202316f69ca07aeddb78038e1a10d1de0 | 4 |  | severity? should-fix 0.66 | A passed run of a part proves the whole when the runner puts another character after the name. For the item `TestParse`, the one passed run `go test -run '^TestParse$/^empty$'` gives `pass`. For the item `ToolTest` of a Java file, `mvn test -Dtest=ToolTest#unknownFlag` gives `pass`. The pattern refuses only a word character, `.`, `[`, `/`, `:` and `-` directly after the name, so `$/` and `#` pass. |
| R-32 | 4 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1029] | fixed | 34aa242202316f69ca07aeddb78038e1a10d1de0 | 4 |  | severity? should-fix 0.68 | The reason of a row names only its first unproved item. For a row with the item `test_b`, which has no run, and then a run item whose command the filter hides, the reason is `no verification run proves test_b` and never names the filter. The operator runs `test_b`, and only the next merge says that the row can never pass. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/osr-common.md | 8e7dcacd9c9532d95f62f1e1c8d961e692903650 | sha256:50717c47c315e54fe5529354135e471189f59a55aa310e4b8302f60891c55992 |
| agents/bodies/osr-verify.md | f2cd31f3ad678c681f0646c92f7836bebdff59fe | sha256:8a29f360251695de563921515bfa5093a7ed4b4c1e85760c3e60db2d8e0c7b8f |
| evals/osr-verify-narrow-late-break/fixture.py | 5ba2ab04b26dde7b8e8570616d7e0305de4f05fe | sha256:1dff5b5f5069b6433c57d7bb4f58fbb7b5af31adf8d18707257ef2c71e2087aa |
| evals/osr-verify-retry-still-broken/fixture.py | 2d2fe6f12b671a97f3eb1f4c1eb4a778f9d6a452 | sha256:1e84398633963835e0de03a8ae6e7b00c4427d95daa3483ea30a5277aa5c7520 |
| openspec/changes/openspec-review-structured-covered-by/.openspec.yaml | 1e4b4ff2e45a9c2f9f4e0c1cb9e512645ae914cc |  |
| openspec/changes/openspec-review-structured-covered-by/clarify.md | 59a6b1d70e3f03d8006e0f76ae0a7ead68b3dc3c |  |
| openspec/changes/openspec-review-structured-covered-by/design.md | 8199965dd62f32bca378a19371b7112449fd2ab8 |  |
| openspec/changes/openspec-review-structured-covered-by/explore.md | 0a89d529a4079ba535f69696cf8c441a17e4d169 |  |
| openspec/changes/openspec-review-structured-covered-by/proposal.md | 790e207bfd581ca7861702414dcf58f9778d718d |  |
| openspec/changes/openspec-review-structured-covered-by/specs/openspec-review/spec.md | 86af0b0c3a91906350b0e7b17ff203f825a4d906 |  |
| openspec/changes/openspec-review-structured-covered-by/tasks.md | sha256:f67659cec429f50d535acc6162f7bddf3ee0aba4c6cad31c1342e81bcbe96c54 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | 24a03e383d3717faf2a2af02e052235c2d6f2168 | sha256:50717c47c315e54fe5529354135e471189f59a55aa310e4b8302f60891c55992 |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | 5c2385b5ea28751392092e1b367b7f278a3104da | sha256:50717c47c315e54fe5529354135e471189f59a55aa310e4b8302f60891c55992 |
| plugins/sb-agent-skills/agents/osr-plan-fit.md | 6f135029fd807147fe336f75672de1a21c52a30b | sha256:50717c47c315e54fe5529354135e471189f59a55aa310e4b8302f60891c55992 |
| plugins/sb-agent-skills/agents/osr-verify.md | 58df22efe3aa8a01a24944f3e0c3c3c571bfa294 | sha256:79ef61a0bcad701159b82bade3f2ee9a30a4806088f83ce8607dcd0eb39266c5 |
| plugins/sb-agent-skills/codex-agents/osr-plan-approach.toml | 6135cc0a4ef02b07fbe94c7366f3a1e3ebbde648 | sha256:7bab4e54a78a928b44c6229d4a49eeba93504d9a645645d55ec2a911656de34a |
| plugins/sb-agent-skills/codex-agents/osr-plan-edges.toml | 3c9241a3d7b89ac0ba06d2abdafe0a647b831308 | sha256:ca0477500d1fd677067a67e8d8753ad4c729647abff723bd2a98215df6e8d1a9 |
| plugins/sb-agent-skills/codex-agents/osr-plan-fit.toml | 9656dbe8e3fcfaf30e4f6d416e08814f815c2dcb | sha256:543dca088f765d04adee4851462d99577ad404ed5a9751cca8476c478c97fb7b |
| plugins/sb-agent-skills/codex-agents/osr-verify.toml | aaebd5936b1fca0a16b126cf250b7336251edb47 | sha256:07765f8ec6bbd50becacd09f8d6729869b14529c4c1820b7a1fd93cd8a462e00 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 02157c45a1f369fe539184bca4a4d434222f75ca | sha256:3ef4003222aed22e562bd70eacf9e40f28347b2081809ef4a0b7b17cf3b11642 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py | 8a70fba04c010685c5784a268746bd2cdf57a15d | sha256:01548e9767efbb870ff60ab81f7b06f59c3aaf6c0df8138a06ff9efc715c7946 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | d5bed73562230445735446fa03cf6f2deb8158c2 | sha256:de1fe2c568351d345cdcf6ee8d06e80f883c9557df0576e19778d8b44dd39780 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json | 569748d892dbbb906932fac88dd06b0574ee61d4 | sha256:75f8739c18eb7df63c74e1f71a7f7ead8397c58d4326a55a8be576eba797ea60 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 7063c3e2ca9e66571686e0a24fdb39a146e3c071 | sha256:6cd10ecce4ebeef7f0a618889ed658f63c78882fc5a9086cd8367f88246bc0d8 |
| tests/fixtures/openspec-review/envelopes/osr-plan-fit.json | db5ca30f1fa610a25107bbf1b1995d22a8b53eac | sha256:721a3f87741c46d461e24dfcea3bf9589cc267aef0dcad710be88b67e227c5e0 |
| tests/fixtures/openspec-review/honest-change/records/osr-verify.json | 41daadab25234491915b8c8e0a5b889344476988 | sha256:9da1e9556a4b2c79f5884d64dd91acec37fb2c5728a7ecfc5461cd70cdd180b5 |
| tests/test_openspec_review.py | a06280dc7bad6fc8a112643caa479d063438df3f | sha256:c45a2bff046f094b37225a0ad48034717cae7e1e59abb96c1ee178c90388dd35 |
| tests/test_suite_agents.py | ceee41757527e57604256d8784a5ead021b279cf | sha256:1f44b12c6f027a395f16ec714861f220789ceccb390d3ea9593ab0c01ea1b7bc |

## Plan review (2026-12-29)

Verdict approve at head f3a5f84c39cddc9c32f447730bdb3e4dfd4e7690.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
