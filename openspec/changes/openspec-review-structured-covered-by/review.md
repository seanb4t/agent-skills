---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-29T21:05:20+00:00
head: 883a0566119328390146d074ab042917ceff3450
round: 3
next_id: 30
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
| R-18 | verify | blocker | in-change | The checker accepts a `test` that is a file path alone, such as `tests/t.py`, and a path with an extension outside TEST_FILE, such as `src/lib.rs::test_a`. name_problem() refuses a path only when TEST_FILE matches and `::` or `: ` follows it. The scenario asks for a line whenever `test` holds a file path. For the same reason a `file` of `src/a.rs and src/b.rs` passes, although it holds two files. | plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py:433 — "if re.match(TEST_FILE.pattern + r'(::\|: )', name):" | Refuse a `test` that starts with a file path, with or without `::` or `: ` after it and for any source extension, and refuse two paths of any extension in `file`. Add `tests/t.py` and `src/lib.rs::test_a` to the refused names of the test. If only the narrower rule of D1 is wanted, change the scenario to it. |  |  | unmet-requirement |
| R-19 | verify | blocker | in-change | A passed test with a `test_` name in a file that is not Python reads as `not-run`. For an item, missing_test() looks for `def <name>` in any file that exists. So `{file: src/lib.rs, test: test_cut}` with a passed `cargo test test_cut` is `not-run`, although the file defines `fn test_cut()`. A text cell skipped a `.rs` file, so this is a new false `not-run`, the fault that the change is to end. A shell function `test_one()` gets the same result. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:992 — "parts = [(item['file'], item['test'].partition('[')[0]) for item in items if 'test' in item]" | Look for `def` only in a language that uses it, such as `.py` and `.rb`, and skip the check or use the keyword of the language for each other file. Add a case with a `.rs` file that defines `fn test_cut()` and a passed run. |  | severity? should-fix 0.63 | wrong-behaviour |
| R-20 | verify | blocker | in-change | A run of another test of the same file proves a bare name. For the item `test_a` of `tests/test_t.py`, a passed `pytest tests/test_t.py::ToolTests::test_a` gives `pass`, although the module function `test_a` never ran. proves_test() compares only the file of the id and ignores the part between the file and the name. A run of `test_b[test_a]` proves `test_a` in the same way. The text cell `tests/test_t.py::test_a` needed the whole id, so the new form is weaker, against the goal that no absent run reads as a pass. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:942 — "if not (TEST_FILE.fullmatch(named) and not same_file(named, file)):" | When the command holds the name in a `<file>::` id, let the run prove the item only if the name is the whole part after the file. Keep the loose match for a failed run. Add a case with the item `test_a` and only a passed run of `ToolTests::test_a`, which must be `not-run`. |  |  | wrong-behaviour |
| R-21 | verify | blocker | in-change | The merge does not say why a row is `not-run` when the row of the agent has a `reason`. setdefault() keeps the text of the agent, so the review shows neither the hidden command, nor run 3, nor the test with no run. The checker and the agent text now tell the agent to put a note into `reason`, so such rows are normal. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1027 — "row.setdefault('reason', f'no verification run proves {unrun}')" | Write the reason of the merge first and add the reason of the agent after it. Add a test with an envelope row that has its own `reason` and an item that no run proves. |  | severity? should-fix 0.70 | unmet-requirement |
| R-25 | verify | blocker | in-change | the requirement 'A matrix row lists one test or run in each item' is PARTIAL: Scenario `A path in the wrong field` says that the checker prints a line when `the `test` holds a file path`. The item {file: tests/t.py, test: tests/t.py} gives no line, and so does the test `src/lib.rs::test_a`. No test tries them. The other scenarios hold. | review > requirement — "A matrix row lists one test or run in each item" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-26 | verify | blocker | in-change | the requirement 'The review record keeps the items of a row' is PARTIAL: Scenario `A run number with no line` asks for `a reason that names run 3`. When the envelope row has its own `reason`, setdefault() keeps that text and the review does not name run 3. The cell, the command and the text cell of an older review hold. | review > requirement — "The review record keeps the items of a row" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-27 | verify | blocker | in-change | the requirement 'A test item is proved by a run of its test' is PARTIAL: `not-run if it has no item or an item has no passed run that proves it, and else pass` breaks in two ways. The item `test_a` with only a passed run of `tests/test_t.py::ToolTests::test_a` is `pass`. The item `test_cut` of a Rust file that defines it, with a passed `cargo test test_cut`, is `not-run`. The reason of `One test of two has no run` has no assertion, and a reason of the agent hides it. | review > requirement — "A test item is proved by a run of its test" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-28 | verify | blocker | in-change | the requirement 'A run item is proved by the identical command' is PARTIAL: `the row SHALL say why` breaks when the envelope row has its own `reason`: the merge keeps that text and never names the filter. No test asserts the reason of a hidden command. The match of the identical command and the failed runs hold. | review > requirement — "A run item is proved by the identical command" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-29 | verify | blocker | in-change | the requirement 'Verification runs match the matrix rows' is PARTIAL: The code holds, but the tests of scenario `Runner keys` use text cells of an older review, and the scenario speaks of the row `whose item names it`. No item meets a run that spells `Class.method`, a suite file name below a directory, or a longer name that starts with the name of the item. A break of the item matcher there fails no test. | review > requirement — "Verification runs match the matrix rows" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-22 | verify | should-fix | in-change | The test of a hidden command asserts only `not-run` and `fail`. The scenario also asks for a reason that names the filter, and no test reads that reason, so a wrong or lost text passes. | tests/test_openspec_review.py:2716 — "self.assertEqual(self.judged(cell, [f'0 {hidden}']), 'not-run')" | Assert that the `reason` of the row holds `the secret filter hides`. |  |  | false-test |
| R-23 | verify | should-fix | in-change | The case of two tests with one run asserts only `not-run`. The scenario asks for a reason that names the test with no run. Only a text cell and a run item have an assertion on the reason, so a reason that names the wrong test item passes. | tests/test_openspec_review.py:2691 — "'one of two': ([self.item('test_a'), self.item('test_b')], [f'0 {t}::test_a'], 'not-run')," | Assert that the `reason` of this row names `test_b`. |  |  | false-test |
| R-24 | verify | should-fix | in-change | The test of a changed file with a name outside ASCII calls names_path() and cell_text() itself and never runs narrow_scope(). If narrow_scope() reads the raw cell again, the narrow round misses the file, which is the fault that D2 names, and this test still passes. The other narrow tests use ASCII paths, which also match in the raw JSON. | tests/test_openspec_review.py:2755 — "self.assertTrue(MERGE_MODULE.names_path(MERGE_MODULE.cell_text(cell)," | Add a case to NarrowTests in which a late commit changes a test file with a name outside ASCII, and assert that the round grades its requirement. |  |  | false-test |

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

## Judge

judge: 14 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A matrix row lists one test or run in each item | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py:433 — "if re.match(TEST_FILE.pattern + r'(::\|: )', name):"; plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py:447 — "if not isinstance(item, dict) or set(item) not in ENVELOPE_ITEM_FORMS:"; tests/test_openspec_review.py:1689 — "self.assertIn(word, self.lines([{'file': 'tests/t.py', 'test': name}]))" | Scenario `A path in the wrong field` says that the checker prints a line when `the `test` holds a file path`. The item {file: tests/t.py, test: tests/t.py} gives no line, and so does the test `src/lib.rs::test_a`. No test tries them. The other scenarios hold. | 3 |
| The review record keeps the items of a row | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1027 — "row.setdefault('reason', f'no verification run proves {unrun}')"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:917 — "return json.dumps(stored, sort_keys=True, separators=(',', ':')) if stored else ''"; tests/test_openspec_review.py:2731 — "self.assertEqual(json.loads(rows['Version flag']['covered by']), [{'command': command}])" | Scenario `A run number with no line` asks for `a reason that names run 3`. When the envelope row has its own `reason`, setdefault() keeps that text and the review does not name run 3. The cell, the command and the text cell of an older review hold. | 3 |
| A test item is proved by a run of its test | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:942 — "if not (TEST_FILE.fullmatch(named) and not same_file(named, file)):"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:992 — "parts = [(item['file'], item['test'].partition('[')[0]) for item in items if 'test' in item]"; tests/test_openspec_review.py:2655 — "self.assertEqual(self.judged(covered_by, runs), want)" | `not-run if it has no item or an item has no passed run that proves it, and else pass` breaks in two ways. The item `test_a` with only a passed run of `tests/test_t.py::ToolTests::test_a` is `pass`. The item `test_cut` of a Rust file that defines it, with a passed `cargo test test_cut`, is `not-run`. The reason of `One test of two has no run` has no assertion, and a reason of the agent hides it. | 3 |
| A run item is proved by the identical command | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:951 — "same = {i for i, (_, command) in enumerate(runs) if command == item['command']}"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1027 — "row.setdefault('reason', f'no verification run proves {unrun}')"; tests/test_openspec_review.py:2716 — "self.assertEqual(self.judged(cell, [f'0 {hidden}']), 'not-run')" | `the row SHALL say why` breaks when the envelope row has its own `reason`: the merge keeps that text and never names the filter. No test asserts the reason of a hidden command. The match of the identical command and the failed runs hold. | 3 |
| Verification runs match the matrix rows | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:964 — "if any(re.search(r'(?<![\\w.-])' + re.escape(name) + r'(?![\\w.-])', command) for name in spellings)}"; tests/test_openspec_review.py:3163 — "rows = self.text_cells({'Version flag': 'tests/test_tool.py::test_version', 'Unknown flag': 'ToolTest.unknownFlag'}," | The code holds, but the tests of scenario `Runner keys` use text cells of an older review, and the scenario speaks of the row `whose item names it`. No item meets a run that spells `Class.method`, a suite file name below a directory, or a longer name that starts with the name of the item. A break of the item matcher there fails no test. | 3 |
| The merge accepts a post-merge row only for its proof task | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1077 — "task = cell if items is None else items[0].get('task', '') if len(items) == 1 else ''"; tests/test_openspec_review.py:2746 — "self.assertEqual(len(MERGE_MODULE.unproven_rows([row], self.change)), found)"; tests/test_openspec_review.py:4855 — "self.assertIn('verdict: changes-requested', result.stdout)"; tests/test_openspec_review.py:4899 — "self.assertEqual((row['status'], row.get('verified', '')), ('post-merge', ''))" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A list of items | tests/test_openspec_review.py: CoveredByCheckerTests.test_every_item_form_passes | covered | pass | 3 |
| A text cell | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_text_cell_names_the_item_forms | covered | pass | 3 |
| Two names in one item | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_name_that_packs_more_than_one_thing_is_refused | covered | pass | 3 |
| A compact parameter list | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_name_that_packs_more_than_one_thing_is_refused | covered | pass | 3 |
| A note or a run number in a name | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_name_that_packs_more_than_one_thing_is_refused | covered | pass | 3 |
| A path in the wrong field | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_file_that_holds_more_than_a_path_is_refused | partial | pass | 3 |
| A run number with no line | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_run_number_with_no_line_in_the_runs_file_beside_the_envelope | covered | pass | 3 |
| Names that stay legal | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_legal_name_stays_legal | covered | pass | 3 |
| A secret in an item | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_secret_in_an_item | covered | pass | 3 |
| A task item outside a post-merge row | tests/test_openspec_review.py: CoveredByCheckerTests.test_a_task_item_belongs_to_a_post_merge_row_alone | covered | pass | 3 |
| A run number becomes its command | tests/test_openspec_review.py: CoveredByTests.test_the_cell_holds_the_command_and_reads_back_unchanged | covered | pass | 3 |
| A command with a pipe and a backslash | tests/test_openspec_review.py: CoveredByTests.test_the_cell_holds_the_command_and_reads_back_unchanged | covered | pass | 3 |
| A run number with no line | tests/test_openspec_review.py: CoveredByTests.test_a_run_number_with_no_line_outside_the_handoff | covered | pass | 3 |
| A text cell of an older review | tests/test_openspec_review.py: NarrowTests.test_a_kept_text_row_of_an_older_review | covered | pass | 3 |
| A case and a run of the whole function | tests/test_openspec_review.py: CoveredByTests.test_the_forms_of_the_six_issues_pass | covered | pass | 3 |
| A case with a failed run of another case | tests/test_openspec_review.py: CoveredByTests.test_a_failed_run_is_never_a_pass | covered | pass | 3 |
| A bare function and one case | tests/test_openspec_review.py: CoveredByTests.test_an_unproved_item_is_never_a_pass | covered | pass | 3 |
| Two full ids | tests/test_openspec_review.py: CoveredByTests.test_the_forms_of_the_six_issues_pass | covered | pass | 3 |
| One test of two has no run | tests/test_openspec_review.py: CoveredByTests.test_an_unproved_item_is_never_a_pass | partial | pass | 3 |
| A covered row with an empty list | tests/test_openspec_review.py: CoveredByTests.test_an_unproved_item_is_never_a_pass | covered | pass | 3 |
| A part of a class or of a Go test | tests/test_openspec_review.py: CoveredByTests.test_an_unproved_item_is_never_a_pass | covered | pass | 3 |
| A failed part | tests/test_openspec_review.py: CoveredByTests.test_a_failed_run_is_never_a_pass | covered | pass | 3 |
| A failed run beside a missing run | tests/test_openspec_review.py: CoveredByTests.test_a_failed_run_is_never_a_pass | covered | pass | 3 |
| A case id with dots and slashes | tests/test_openspec_review.py: CoveredByTests.test_a_case_id_with_dots_slashes_or_a_test_word | covered | pass | 3 |
| A node id of another file | tests/test_openspec_review.py: CoveredByTests.test_an_unproved_item_is_never_a_pass | covered | pass | 3 |
| A file item | tests/test_openspec_review.py: CoveredByTests.test_an_unproved_item_is_never_a_pass | covered | pass | 3 |
| A file item with a failed run | tests/test_openspec_review.py: CoveredByTests.test_a_failed_run_is_never_a_pass | covered | pass | 3 |
| A name that its file does not define | tests/test_openspec_review.py: CoveredByTests.test_an_unproved_item_is_never_a_pass | covered | pass | 3 |
| A command that only contains the item | tests/test_openspec_review.py: CoveredByTests.test_an_unproved_item_is_never_a_pass | covered | pass | 3 |
| A failed run of the command | tests/test_openspec_review.py: CoveredByTests.test_a_failed_run_is_never_a_pass | covered | pass | 3 |
| Two commands that the filter hides | tests/test_openspec_review.py: CoveredByTests.test_a_command_that_the_filter_hides_proves_nothing | partial | pass | 3 |
| Runner keys | tests/test_openspec_review.py: MergeTests.test_runs_match_each_runner_key | partial | pass | 3 |
| A retry keeps a post-merge row | tests/test_openspec_review.py: VerifyTests.test_a_retry_keeps_a_post_merge_row | covered | pass | 3 |
| A row for its proof task | tests/test_openspec_review.py: VerifyTests.test_a_post_merge_row_for_its_proof_task_approves | covered | pass | 3 |
| A row for an ordinary task | tests/test_openspec_review.py: VerifyTests.test_a_post_merge_row_for_an_ordinary_task_blocks | covered | pass | 3 |
| A row for another requirement | tests/test_openspec_review.py: VerifyTests.test_a_post_merge_row_for_another_requirement_blocks | covered | pass | 3 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py` (round 3)
- exit 0: `mise run check` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_file_that_holds_more_than_a_path_is_refused` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_legal_name_stays_legal` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_name_that_packs_more_than_one_thing_is_refused` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_run_number_with_no_line_in_the_runs_file_beside_the_envelope` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_secret_in_an_item` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_task_item_belongs_to_a_post_merge_row_alone` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_a_text_cell_names_the_item_forms` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByCheckerTests::test_every_item_form_passes` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_a_case_id_with_dots_slashes_or_a_test_word` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_a_command_that_the_filter_hides_proves_nothing` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_a_run_number_with_no_line_outside_the_handoff` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_the_cell_holds_the_command_and_reads_back_unchanged` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::CoveredByTests::test_the_forms_of_the_six_issues_pass` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::MergeTests::test_runs_match_each_runner_key` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::NarrowTests::test_a_kept_text_row_of_an_older_review` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_an_ordinary_task_blocks` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_another_requirement_blocks` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_post_merge_row_for_its_proof_task_approves` (round 3)
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_a_retry_keeps_a_post_merge_row` (round 3)

## Dropped

None.

## Lens notes

- verify: The three read checks of task 3.1 hold: SKILL.md lines 472 to 490, osr-common.md lines 135 to 146 and osr-verify.md line 53 make the statements.
- verify: The spec says that a passed run of a whole class proves `each case of it`. The code reads a case as a name with brackets, as D4 does, so a passed run of `ToolTests` leaves the item `ToolTests::test_a` as `not-run`. The delta spec calls a method a part, so this is no finding, but the sentence can be read the other way.
- verify: A failed run of the class `ToolTests` does not fail the item `ToolTests::test_a` that has its own passed run. The failure is not lost, because the merge adds a ctl-unmatched blocker for it.
- verify: The numbers 0 and -1 are tested only with no runs file beside the envelope, and the assertion is that the output is not empty. The code names each number with a runs file too.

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
| R-18 | 3 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py",433] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | The checker accepts a `test` that is a file path alone, such as `tests/t.py`, and a path with an extension outside TEST_FILE, such as `src/lib.rs::test_a`. name_problem() refuses a path only when TEST_FILE matches and `::` or `: ` follows it. The scenario asks for a line whenever `test` holds a file path. For the same reason a `file` of `src/a.rs and src/b.rs` passes, although it holds two files. |
| R-19 | 3 | 3 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",992] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  | severity? should-fix 0.63 | A passed test with a `test_` name in a file that is not Python reads as `not-run`. For an item, missing_test() looks for `def <name>` in any file that exists. So `{file: src/lib.rs, test: test_cut}` with a passed `cargo test test_cut` is `not-run`, although the file defines `fn test_cut()`. A text cell skipped a `.rs` file, so this is a new false `not-run`, the fault that the change is to end. A shell function `test_one()` gets the same result. |
| R-20 | 3 | 3 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",942] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | A run of another test of the same file proves a bare name. For the item `test_a` of `tests/test_t.py`, a passed `pytest tests/test_t.py::ToolTests::test_a` gives `pass`, although the module function `test_a` never ran. proves_test() compares only the file of the id and ignores the part between the file and the name. A run of `test_b[test_a]` proves `test_a` in the same way. The text cell `tests/test_t.py::test_a` needed the whole id, so the new form is weaker, against the goal that no absent run reads as a pass. |
| R-21 | 3 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",1027] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  | severity? should-fix 0.70 | The merge does not say why a row is `not-run` when the row of the agent has a `reason`. setdefault() keeps the text of the agent, so the review shows neither the hidden command, nor run 3, nor the test with no run. The checker and the agent text now tell the agent to put a note into `reason`, so such rows are normal. |
| R-22 | 3 | 3 | should-fix | in-change | false-test | ["path","tests/test_openspec_review.py",2716] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | The test of a hidden command asserts only `not-run` and `fail`. The scenario also asks for a reason that names the filter, and no test reads that reason, so a wrong or lost text passes. |
| R-23 | 3 | 3 | should-fix | in-change | false-test | ["path","tests/test_openspec_review.py",2691] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | The case of two tests with one run asserts only `not-run`. The scenario asks for a reason that names the test with no run. Only a text cell and a run item have an assertion on the reason, so a reason that names the wrong test item passes. |
| R-24 | 3 | 3 | should-fix | in-change | false-test | ["path","tests/test_openspec_review.py",2755] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | The test of a changed file with a name outside ASCII calls names_path() and cell_text() itself and never runs narrow_scope(). If narrow_scope() reads the raw cell again, the narrow round misses the file, which is the fault that D2 names, and this test still passes. The other narrow tests use ASCII paths, which also match in the raw JSON. |
| R-25 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A matrix row lists one test or run in each item"] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | the requirement 'A matrix row lists one test or run in each item' is PARTIAL: Scenario `A path in the wrong field` says that the checker prints a line when `the `test` holds a file path`. The item {file: tests/t.py, test: tests/t.py} gives no line, and so does the test `src/lib.rs::test_a`. No test tries them. The other scenarios hold. |
| R-26 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The review record keeps the items of a row"] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | the requirement 'The review record keeps the items of a row' is PARTIAL: Scenario `A run number with no line` asks for `a reason that names run 3`. When the envelope row has its own `reason`, setdefault() keeps that text and the review does not name run 3. The cell, the command and the text cell of an older review hold. |
| R-27 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A test item is proved by a run of its test"] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | the requirement 'A test item is proved by a run of its test' is PARTIAL: `not-run if it has no item or an item has no passed run that proves it, and else pass` breaks in two ways. The item `test_a` with only a passed run of `tests/test_t.py::ToolTests::test_a` is `pass`. The item `test_cut` of a Rust file that defines it, with a passed `cargo test test_cut`, is `not-run`. The reason of `One test of two has no run` has no assertion, and a reason of the agent hides it. |
| R-28 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A run item is proved by the identical command"] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | the requirement 'A run item is proved by the identical command' is PARTIAL: `the row SHALL say why` breaks when the envelope row has its own `reason`: the merge keeps that text and never names the filter. No test asserts the reason of a hidden command. The match of the identical command and the failed runs hold. |
| R-29 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Verification runs match the matrix rows"] | fixed | 83ba5c54fa9fce1e60f04ddf509242f79e0c79db | 3 |  |  | the requirement 'Verification runs match the matrix rows' is PARTIAL: The code holds, but the tests of scenario `Runner keys` use text cells of an older review, and the scenario speaks of the row `whose item names it`. No item meets a run that spells `Class.method`, a suite file name below a directory, or a longer name that starts with the name of the item. A break of the item matcher there fails no test. |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/osr-common.md | 8e7dcacd9c9532d95f62f1e1c8d961e692903650 | sha256:50717c47c315e54fe5529354135e471189f59a55aa310e4b8302f60891c55992 |
| agents/bodies/osr-verify.md | f2cd31f3ad678c681f0646c92f7836bebdff59fe | sha256:8a29f360251695de563921515bfa5093a7ed4b4c1e85760c3e60db2d8e0c7b8f |
| evals/osr-verify-narrow-late-break/fixture.py | 5ba2ab04b26dde7b8e8570616d7e0305de4f05fe | sha256:1dff5b5f5069b6433c57d7bb4f58fbb7b5af31adf8d18707257ef2c71e2087aa |
| evals/osr-verify-retry-still-broken/fixture.py | 2d2fe6f12b671a97f3eb1f4c1eb4a778f9d6a452 | sha256:1e84398633963835e0de03a8ae6e7b00c4427d95daa3483ea30a5277aa5c7520 |
| openspec/changes/openspec-review-structured-covered-by/.openspec.yaml | 1e4b4ff2e45a9c2f9f4e0c1cb9e512645ae914cc |  |
| openspec/changes/openspec-review-structured-covered-by/clarify.md | 59a6b1d70e3f03d8006e0f76ae0a7ead68b3dc3c |  |
| openspec/changes/openspec-review-structured-covered-by/design.md | 7c2352eee94d9ce6e80242e96579e6ffeeba790b |  |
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
| plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py | b0266c0387cc03cbcb6a933ec75608c8bef449bc | sha256:fb1f52c56972754acfcf8440aa80496611aa91c9350690b2a2f4a3560e293e44 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | d5bed73562230445735446fa03cf6f2deb8158c2 | sha256:de1fe2c568351d345cdcf6ee8d06e80f883c9557df0576e19778d8b44dd39780 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json | 569748d892dbbb906932fac88dd06b0574ee61d4 | sha256:75f8739c18eb7df63c74e1f71a7f7ead8397c58d4326a55a8be576eba797ea60 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 97b2955af938b119751796a9a0811881a70213be | sha256:eb99243d6fe8f47981334869fc2bb6b858727742bc2d78ba3c41b23f38ed78b6 |
| tests/fixtures/openspec-review/envelopes/osr-plan-fit.json | db5ca30f1fa610a25107bbf1b1995d22a8b53eac | sha256:721a3f87741c46d461e24dfcea3bf9589cc267aef0dcad710be88b67e227c5e0 |
| tests/fixtures/openspec-review/honest-change/records/osr-verify.json | 41daadab25234491915b8c8e0a5b889344476988 | sha256:9da1e9556a4b2c79f5884d64dd91acec37fb2c5728a7ecfc5461cd70cdd180b5 |
| tests/test_openspec_review.py | e02d11a062f7f28cd6fbf113dc1150cf7f8d6e0a | sha256:0ff39f5a28d05a1ded30808f17a4bce7e879e9de5c30e7929b119c9adba4fd8c |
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
