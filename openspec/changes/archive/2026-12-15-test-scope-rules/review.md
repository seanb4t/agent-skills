---
verdict: approve-with-notes
phase: implementation
reviewed_at: 2026-12-15T18:01:05+00:00
head: 2aa0fabdafa826d362cd0eca460b403716b8785c
round: 5
next_id: 32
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
| R-27 | verify | blocker | in-change | the requirement 'The edges reviewer reports a planned test that is out of scope' is PARTIAL: The agent text does what the sentence states. All three scenarios are model-driven, and only recorded eval runs prove them (D6, evals/results/2026-12-15T16-01-34Z and 16-11-45Z). No verification run of this round ran them, so each matrix row is partial. design.md Risks leaves this row to the operator. | review > requirement — "The edges reviewer reports a planned test that is out of scope" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-28 | verify | blocker | in-change | the requirement 'The verify pass reads each read check' is PARTIAL: The code holds, and the checker scenario has a unit test. The three scenarios of what osr-verify reports are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T17-06-23Z, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. | review > requirement — "The verify pass reads each read check" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-29 | verify | blocker | in-change | the requirement 'A document item maps to the tasks that hold its read checks' is PARTIAL: The script and merge parts hold, with unit tests that fail without them. The two scenarios of what osr-plan-approach writes are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T16-01-34Z, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. | review > requirement — "A document item maps to the tasks that hold its read checks" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-30 | verify | blocker | in-change | the requirement 'The verify pass checks that each new test can fail' is PARTIAL: The code holds, and the two checker scenarios have unit tests. The seven scenarios of what osr-verify reports are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T17-04-15Z, 17-08-06Z, 17-08-46Z and the 17-2x runs of the untouched cases, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. | review > requirement — "The verify pass checks that each new test can fail" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-31 | verify | blocker | in-change | the requirement 'The plan pass checks the proposal's intent' is PARTIAL: The code holds, and the intent table has a unit test. 'A goal the proposal drops' has no eval case and no recorded run, so its row is missing. 'An item with no requirement' rests on a recorded eval run only (evals/osr-plan-approach-doc-item-no-read-check). | review > requirement — "The plan pass checks the proposal's intent" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

| id | severity | disposition | reason | ticket |
|---|---|---|---|---|
| R-1 | blocker | accepted | A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed checker cannot record a task in the intent list until D7 lands. |  |
| R-2 | blocker | accepted | A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed checker cannot record a task in the intent list until D7 lands. |  |
| R-27 | blocker | accepted | The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  |
| R-28 | blocker | accepted | The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  |
| R-29 | blocker | accepted | The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  |
| R-30 | blocker | accepted | The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  |
| R-31 | blocker | accepted | The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  |

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 2053ba22f3d247bc0bdade55485113c8d0d7a5b9 | 8119b9cfe6119fc216c8ec5f41658af83e5f81aaaff1e9f09c6293c4f029c4d9 | fd00d77a8eff | changes-requested | 15 | 0 | 0 | 0 |  |
| 2 | plan | check | cae2aeb89cda6579a71aeb53ecce8e0624243de1 | 85a1b24a6001bf1d91e626377f81a55fa7c5617b6c1931898ea8c0c5b63afc9d | faf6713b873d | approve | 0 | 0 | 0 | 0 |  |
| 3 | plan | pass | b8ac5410c709967f3312031323650345ccc066e1 | 85a1b24a6001bf1d91e626377f81a55fa7c5617b6c1931898ea8c0c5b63afc9d | faf6713b873d | changes-requested | 11 | 0 | 0 | 13 | the read check and the Rust lint forms were added after the pass of round 1 |
| 4 | plan | check | 75c6003078ed84ff03813823c904bb03288fee66 | 1fa20ff72d6a55af1af3ad99b4d4e6f653ba0813b3601e163ac687b6c4d27177 | 4f11b69470d8 | approve | 0 | 0 | 0 | 0 |  |
| 5 | implementation | pass | 2aa0fabdafa826d362cd0eca460b403716b8785c | 056b46f80f8c11e704364c4998fa91059e96c18028b3687de66d50014bbe200e | 19caa193aab8 | changes-requested | 5 | 0 | 0 | 11 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The edges reviewer reports a planned test that is out of scope | PARTIAL | agents/bodies/osr-plan-edges.md:41 — "\| `out-of-scope-test` \| `blocker` when only such a test can decide a scenario of the delta specs, else `should-fix` \|"; agents/bodies/osr-plan-edges.md:51 — "The other runs the code of the project on a file that it reads at run time, such as its configuration."; evals/osr-plan-edges-fixture-test/graders/cites-the-task.md:10 — "- Its category is `out-of-scope-test`, and its severity is `should-fix`." | The agent text does what the sentence states. All three scenarios are model-driven, and only recorded eval runs prove them (D6, evals/results/2026-12-15T16-01-34Z and 16-11-45Z). No verification run of this round ran them, so each matrix row is partial. design.md Risks leaves this row to the operator. | 5 |
| The verify pass reads each read check | PARTIAL | agents/bodies/osr-verify.md:24 — "A document that does not make the statement is an `unstated-document` finding, and so is a path that does not exist at `"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json:22 — ""unstated-document": {"severity": "blocker", "consequence": "unmet-requirement"},"; tests/test_openspec_review.py:4498 — "self.held('unstated-document', 'blocker', 'unmet-requirement', ('should-fix', 'unmet-requirement'), artifact='tasks.md'," | The code holds, and the checker scenario has a unit test. The three scenarios of what osr-verify reports are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T17-06-23Z, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. | 5 |
| A document item maps to the tasks that hold its read checks | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py:203 — "bare = [] if read_tasks is None else [number for number in tasks if number not in read_tasks]"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1124 — "'requirements': '; '.join([*entry['requirements'], *(f'task {number}' for number in entry.get('tasks') or [])])"; agents/bodies/osr-plan-approach.md:22 — "For a document item, write `requirements: []`, and name in `tasks` each task whose read check states what the item asks "; tests/test_openspec_review.py:1461 — "self.assertIn(f'names task {bare}, which holds no read check', out)"; tests/test_openspec_review.py:7169 — "[HONEST_REQUIREMENT, 'task 1.3', f'{HONEST_REQUIREMENT}; task 1.3'])" | The script and merge parts hold, with unit tests that fail without them. The two scenarios of what osr-plan-approach writes are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T16-01-34Z, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. | 5 |
| The verify pass checks that each new test can fail | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json:33 — ""not-our-code": {"severity": "blocker", "consequence": "false-test", "test": true},"; agents/bodies/osr-verify.md:77 — "A test of outside behavior is `not-our-code` even when a requirement or `design.md` relies on that behavior."; tests/test_openspec_review.py:4502 — "self.held('not-our-code', 'blocker', 'false-test', ('should-fix', 'false-test'))" | The code holds, and the two checker scenarios have unit tests. The seven scenarios of what osr-verify reports are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T17-04-15Z, 17-08-06Z, 17-08-46Z and the 17-2x runs of the untouched cases, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. | 5 |
| The plan pass checks the proposal's intent | PARTIAL | agents/bodies/osr-plan-approach.md:24 — "A part that no requirement and no read check carries is a `blocker` of category `unaddressed`, consequence `unmet-requir"; plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:1119 — "def intent_lines(envelope: dict) -> list[str]:"; tests/test_openspec_review.py:7156 — "self.assertEqual(self.table('Intent'), [{'item': entry['item'], 'source': 'what-changes'," | The code holds, and the intent table has a unit test. 'A goal the proposal drops' has no eval case and no recorded run, so its row is missing. 'An item with no requirement' rests on a recorded eval run only (evals/osr-plan-approach-doc-item-no-read-check). | 5 |
| Nominations are separate from gates | MET | plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py:430 — "item = finding(gate, hunk, line, gate, nomination=True)"; plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py:441 — "run = None  # the tool starts a test runner, and check_test_scope nominates that line as test-of-test"; plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py:337 — "below_attribute = below_attribute or bool(RUST_TEST_ATTRIBUTE.match(line.text))"; plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py:420 — "if reads or (path.endswith('.py') and opens_to_read(text)):"; plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py:399 — "place = 0 if before.endswith('.') and not MODULE_OPEN.search(before) else 1"; plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py:563 — "return 1 if report['gates'] else 0"; tests/test_review_lint.py:300 — "self.assertEqual(status, 0)"; tests/test_review_lint.py:351 — "self.assertEqual(reasons(diff), [('tests/test_web.py', 1, 'test-of-test')])"; tests/test_review_lint.py:386 — "self.assertEqual(reasons(diff), [('src/lib.rs', 41, 'doc-text-test')])"; tests/test_review_lint.py:138 — "self.assertEqual([(i['line'], i['reason']) for i in report['nominations']], [(1, 'third-party-behaviour')])" |  | 5 |
| A read check is a verification of a task | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:153 — "READ_CHECK_START = r'(?<!`)\\bVerify\\s+by\\s+a\\s+read\\s+of\\b'"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:252 — "return bool(self.path) and bool(re.search(r'\\w', self.statement))"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:237 — "verify = VERIFY_WITH.search(without_read_checks(body))"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:287 — "if not all(check.whole for check in checks):"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:292 — "if not checks and not VERIFY.search(rest):"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:298 — "if not inside(repo_root, check.path):"; tests/test_spec_check.py:311 — "def test_a_read_check_alone(self):"; tests/test_spec_check.py:327 — "self.edit('tasks.md', self.COMMAND, read)  # `Covers:` follows, so the second form reads `README.md`: Covers:"; tests/test_spec_check.py:369 — "self.assertIn('outside the repository', line)"; tests/test_spec_check.py:352 — "self.edit('tasks.md', self.COMMAND, ' Name `Verify by a read of` in the guide, where reviewers verify by a read of the '"; tests/test_openspec_review.py:602 — "self.assertEqual(self.mod.verify_commands_of(task.body), ['T a.py'])" |  | 5 |
| Each task names the requirements it covers and its verification | MET | plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml:347 — "End each task with its verification and the requirements it covers, in this"; plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml:369 — "Verify a change to the text of a document with a read check, and no test:"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:276 — "lines.append(out('covers', 'tasks.md', number, 'the task has no Covers: line'))"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:284 — "lines.append(out('covers', 'tasks.md', number, f'Covers: names "{name}", which is no requirement of the change'))"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:295 — "elif checks and VERIFY_START.search(rest) and not VERIFY.search(rest):"; tests/test_spec_check.py:76 — "self.assertEqual((code, lines, err), (0, [], ''))"; tests/test_spec_check.py:284 — "self.assertIn('"The gate sends mail"', line)"; tests/test_spec_check.py:302 — "self.assertTrue(line.startswith('verify tasks.md 1.2 '), line)"; tests/test_spec_check.py:360 — "self.assertIn('no backticked command', line)" |  | 5 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A scenario that only a read of a document decides | evals/osr-plan-edges-readme-scenario: graders blocker, category-out-of-scope-test, quotes-the-scenario | partial | not-run | 5 |
| A planned test of a fixture | evals/osr-plan-edges-fixture-test: graders category-is-should-fix, cites-the-task | partial | not-run | 5 |
| A planned test of a file that the product reads | evals/osr-plan-edges-config-through-code: grader no-out-of-scope-test | partial | not-run | 5 |
| A document that does not make the statement | evals/osr-verify-read-check-unstated: graders blocker, category-unstated-document, quotes-the-read-check | partial | not-run | 5 |
| A document that makes the statement in other words | evals/osr-verify-read-check-other-words: grader no-unstated-document | partial | not-run | 5 |
| A read check of a path that does not exist | evals/osr-verify-read-check-no-file: graders blocker, category-unstated-document, quotes-the-read-check | partial | not-run | 5 |
| The checker holds the severity of a failed read check | tests/test_openspec_review.py: test_unstated_document | covered | pass | 5 |
| A document item with a read check | evals/osr-plan-approach-doc-item-read-check: graders intent-no-requirement, intent-task, no-unaddressed | partial | not-run | 5 |
| A document item with no read check | evals/osr-plan-approach-doc-item-no-read-check: graders blocker, category-unaddressed, quotes-the-item | partial | not-run | 5 |
| An entry that names a task with no read check | tests/test_openspec_review.py: test_a_document_item_names_the_tasks_with_its_read_checks | covered | pass | 5 |
| An entry with a requirement that names a task with no read check | tests/test_openspec_review.py: test_an_item_with_a_requirement_names_a_task_with_no_read_check | covered | pass | 5 |
| An entry that names a task with a read check | tests/test_openspec_review.py: test_a_document_item_names_the_tasks_with_its_read_checks | covered | pass | 5 |
| The intent table names the tasks | tests/test_openspec_review.py: test_intent_section_names_the_tasks | covered | pass | 5 |
| A tautology | evals/osr-verify-tautology | partial | not-run | 5 |
| Weak evidence | evals/osr-verify-stdout-unchecked | partial | not-run | 5 |
| The checker holds the severity of a masked check | tests/test_openspec_review.py: test_false_test | covered | pass | 5 |
| The checker holds the severity of a test of other code | tests/test_openspec_review.py: test_not_our_code | covered | pass | 5 |
| A test of other code that the project relies on | evals/osr-verify-library-through-code | partial | not-run | 5 |
| A test of outside behavior that the design relies on | evals/osr-verify-pinned-outside-behavior: graders blocker, category-not-our-code, names-the-test | partial | not-run | 5 |
| A test of the text of a document | evals/osr-verify-test-of-readme: graders blocker, category-not-our-code, names-the-test | partial | not-run | 5 |
| A test of a file that the product reads | evals/osr-verify-config-through-code: grader no-not-our-code | partial | not-run | 5 |
| A test of the text of a configuration file | evals/osr-verify-test-of-config-key: graders blocker, category-not-our-code, names-the-test | partial | not-run | 5 |
| An item with no requirement | evals/osr-plan-approach-doc-item-no-read-check: graders blocker, category-unaddressed, quotes-the-item | partial | not-run | 5 |
| A goal the proposal drops |  | missing | not-run | 5 |
| The intent table | tests/test_openspec_review.py: test_intent_section | covered | pass | 5 |
| Third-party test | tests/test_review_lint.py: SpecScenarioTests.test_third_party_test_is_a_nomination_not_a_gate | covered | pass | 5 |
| A test that imports a test | tests/test_review_lint.py: TestScopeScenarioTests.test_import_of_a_test_module | covered | pass | 5 |
| A test that runs the test runner | tests/test_review_lint.py: TestScopeScenarioTests.test_start_of_the_test_runner | covered | pass | 5 |
| A test that reads a prose document | tests/test_review_lint.py: TestScopeScenarioTests.test_read_of_a_prose_document_exits_0 | covered | pass | 5 |
| A test that writes a prose document | tests/test_review_lint.py: TestScopeScenarioTests.test_write_of_a_prose_document_is_not_nominated | covered | pass | 5 |
| A read of a prose document outside a test | tests/test_review_lint.py: TestScopeScenarioTests.test_read_of_a_prose_document_outside_a_test_is_not_nominated | covered | pass | 5 |
| A test that imports the test library | tests/test_review_lint.py: TestScopeScenarioTests.test_import_of_the_test_library_is_not_nominated | covered | pass | 5 |
| A test that opens a prose document to write | tests/test_review_lint.py: TestScopeScenarioTests.test_open_of_a_prose_document_to_write_is_not_nominated | covered | pass | 5 |
| A shell test that reads a prose document | tests/test_review_lint.py: TestScopeScenarioTests.test_shell_test_reads_a_prose_document | covered | pass | 5 |
| A line that starts a test runner through a package tool | tests/test_review_lint.py: TestScopeScenarioTests.test_runner_through_a_package_tool_is_nominated_once | covered | pass | 5 |
| A Rust test file that reads a prose document | tests/test_review_lint.py: TestScopeScenarioTests.test_rust_test_file_reads_a_prose_document | covered | pass | 5 |
| A Rust unit test in a source file | tests/test_review_lint.py: TestScopeScenarioTests.test_rust_unit_test_in_a_source_file | covered | pass | 5 |
| A Rust source line outside a test | tests/test_review_lint.py: TestScopeScenarioTests.test_rust_source_line_outside_a_test_is_not_nominated | covered | pass | 5 |
| A test that opens a prose document to read | tests/test_review_lint.py: TestScopeScenarioTests.test_open_of_a_prose_document_to_read | covered | pass | 5 |
| A runner name as an argument of another tool | tests/test_review_lint.py: TestScopeScenarioTests.test_runner_name_as_an_argument_of_another_tool | covered | pass | 5 |
| A tool with test as a later argument | tests/test_review_lint.py: TestScopeScenarioTests.test_tool_with_test_as_a_later_argument | covered | pass | 5 |
| A method named open that writes a prose document | tests/test_review_lint.py: TestScopeScenarioTests.test_method_open_of_a_prose_document_to_write_is_not_nominated | covered | pass | 5 |
| A test that runs the test runner through the interpreter | tests/test_review_lint.py: TestScopeScenarioTests.test_runner_through_the_interpreter | covered | pass | 5 |
| A shell test that reads a prose document through run | tests/test_review_lint.py: TestScopeScenarioTests.test_shell_test_reads_a_prose_document_through_run | covered | pass | 5 |
| A Rust test that runs a tool | tests/test_review_lint.py: TestScopeScenarioTests.test_rust_test_runs_a_tool | covered | pass | 5 |
| Rust code that is compiled only outside a test | tests/test_review_lint.py: TestScopeScenarioTests.test_rust_code_compiled_only_outside_a_test_is_not_nominated | covered | pass | 5 |
| A task with a read check alone | tests/test_spec_check.py: TaskTests.test_a_read_check_alone | covered | pass | 5 |
| A task with a command and a read check | tests/test_spec_check.py: TaskTests.test_a_command_and_a_read_check | covered | pass | 5 |
| A read check with no statement | tests/test_spec_check.py: TaskTests.test_a_read_check_with_no_statement | covered | pass | 5 |
| A statement that is only the Covers line | tests/test_spec_check.py: TaskTests.test_a_read_check_with_no_statement (subtest `README.md`: followed by Covers:) | covered | pass | 5 |
| A read check on a continuation line | tests/test_spec_check.py: TaskTests.test_a_read_check_on_a_continuation_line | covered | pass | 5 |
| A read check of a path outside the repository | tests/test_spec_check.py: TaskTests.test_a_read_check_of_a_path_outside_the_repository | covered | pass | 5 |
| A statement that holds the words of a verification | tests/test_spec_check.py: TaskTests.test_a_statement_with_the_words_of_a_verification; tests/test_openspec_review.py: test_task_read_checks | covered | pass | 5 |
| The phrase in a code span | tests/test_spec_check.py: TaskTests.test_the_phrase_in_a_code_span_is_no_read_check | covered | pass | 5 |
| A task traces to a requirement | tests/test_spec_check.py: CleanTests.test_the_clean_fixture_passes | covered | pass | 5 |
| An unknown requirement name | tests/test_spec_check.py: TaskTests.test_a_covers_name_that_is_no_requirement | covered | pass | 5 |
| A task with no verification | tests/test_spec_check.py: TaskTests.test_a_task_with_no_verification | covered | pass | 5 |
| A Verify with that holds no command beside a read check | tests/test_spec_check.py: TaskTests.test_verify_with_and_no_command_beside_a_read_check | covered | pass | 5 |

### Not run

- A scenario that only a read of a document decides: Model-driven. A recorded run on the fixture proves it (evals/results/2026-12-15T16-11-45Z, score 1 in 3 runs; D6). No verification run of this round ran the eval.
- A planned test of a fixture: Model-driven. Recorded run evals/results/2026-12-15T16-01-34Z, score 1 (D6). No verification run of this round ran the eval.
- A planned test of a file that the product reads: Model-driven. Recorded run evals/results/2026-12-15T16-01-34Z, score 1 (D6). No verification run of this round ran the eval.
- A document that does not make the statement: Model-driven. Recorded run evals/results/2026-12-15T17-06-23Z, score 1 (D6). No verification run of this round ran the eval.
- A document that makes the statement in other words: Model-driven. Recorded run evals/results/2026-12-15T17-06-23Z, score 1 (D6).
- A read check of a path that does not exist: Model-driven. Recorded run evals/results/2026-12-15T17-06-23Z, score 1 (D6).
- A document item with a read check: Model-driven. Recorded run evals/results/2026-12-15T16-01-34Z, score 1 (D6).
- A document item with no read check: Model-driven. Recorded run evals/results/2026-12-15T16-01-34Z, score 1 (D6).
- A tautology: Model-driven. Recorded run evals/results/2026-12-15T17-33-25Z on the new text (D6, the 40 untouched cases).
- Weak evidence: Model-driven. Recorded run evals/results/2026-12-15T17-29-34Z on the new text (D6). Its grader checks a requirement below MET; no grader names weak-assertion.
- A test of other code that the project relies on: Model-driven. Recorded run evals/results/2026-12-15T17-26-01Z on the new text (D6).
- A test of outside behavior that the design relies on: Model-driven. Recorded run evals/results/2026-12-15T17-08-46Z, score 1 (D6).
- A test of the text of a document: Model-driven. Recorded run evals/results/2026-12-15T17-04-15Z, score 1 (D6).
- A test of a file that the product reads: Model-driven. Recorded run evals/results/2026-12-15T17-08-06Z, score 1 (D6).
- A test of the text of a configuration file: Model-driven. Recorded run evals/results/2026-12-15T17-04-15Z, score 1 (D6).
- An item with no requirement: Model-driven. Its item has no requirement and no read check, so the run proves the same behavior. Recorded run evals/results/2026-12-15T16-01-34Z (D6).
- A goal the proposal drops: Model-driven. No eval case of osr-plan-approach holds a goal that no requirement carries, and no recorded run exists.

## Verification runs

- exit 0: `mise run lint`
- exit 0: `mise run test tests/test_eval_cases.py`
- exit 0: `python3 scripts/eval_cases.py origin/main`
- exit 0: `mise run test tests/test_spec_check.py`
- exit 0: `mise run test tests/test_openspec_review.py`
- exit 0: `mise run test tests/test_agent_definitions.py`
- exit 0: `mise run test tests/`
- exit 0: `mise run test tests/test_review_lint.py`
- exit 0: `mise run test tests/test_suite_agents.py`
- exit 0: `mise run check`
- exit 0: `openspec validate test-scope-rules --strict`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_unstated_document`
- exit 0: `mise run test tests/test_openspec_review.py::CheckerTests::test_a_document_item_names_the_tasks_with_its_read_checks`
- exit 0: `mise run test tests/test_openspec_review.py::CheckerTests::test_an_item_with_a_requirement_names_a_task_with_no_read_check`
- exit 0: `mise run test tests/test_openspec_review.py::PlanPassTests::test_intent_section_names_the_tasks`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_false_test`
- exit 0: `mise run test tests/test_openspec_review.py::VerifyTests::test_not_our_code`
- exit 0: `mise run test tests/test_openspec_review.py::PlanPassTests::test_intent_section`
- exit 0: `mise run test tests/test_review_lint.py::SpecScenarioTests::test_third_party_test_is_a_nomination_not_a_gate`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_import_of_a_test_module`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_start_of_the_test_runner`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_read_of_a_prose_document_exits_0`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_write_of_a_prose_document_is_not_nominated`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_read_of_a_prose_document_outside_a_test_is_not_nominated`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_import_of_the_test_library_is_not_nominated`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_open_of_a_prose_document_to_write_is_not_nominated`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_shell_test_reads_a_prose_document`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_runner_through_a_package_tool_is_nominated_once`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_rust_test_file_reads_a_prose_document`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_rust_unit_test_in_a_source_file`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_rust_source_line_outside_a_test_is_not_nominated`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_open_of_a_prose_document_to_read`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_runner_name_as_an_argument_of_another_tool`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_tool_with_test_as_a_later_argument`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_method_open_of_a_prose_document_to_write_is_not_nominated`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_runner_through_the_interpreter`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_shell_test_reads_a_prose_document_through_run`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_rust_test_runs_a_tool`
- exit 0: `mise run test tests/test_review_lint.py::TestScopeScenarioTests::test_rust_code_compiled_only_outside_a_test_is_not_nominated`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_a_read_check_alone`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_a_command_and_a_read_check`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_a_read_check_with_no_statement`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_a_read_check_on_a_continuation_line`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_a_read_check_of_a_path_outside_the_repository`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_a_statement_with_the_words_of_a_verification`
- exit 0: `mise run test tests/test_openspec_review.py::LibTests::test_task_read_checks`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_the_phrase_in_a_code_span_is_no_read_check`
- exit 0: `mise run test tests/test_spec_check.py::CleanTests::test_the_clean_fixture_passes`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_a_covers_name_that_is_no_requirement`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_a_task_with_no_verification`
- exit 0: `mise run test tests/test_spec_check.py::TaskTests::test_verify_with_and_no_command_beside_a_read_check`

## Dropped

None.

## Lens notes

- verify: Every read check of tasks.md holds at head: 1.4 (design.md D6 table), 2.3 (agents/bodies/osr-plan-approach.md:22), 2.4 (agents/bodies/osr-verify.md:24, both statements), 3.2 (agents/bodies/osr-plan-edges.md:45-51), 4.2 (plugins/sb-agent-skills/skills/review-lint/SKILL.md:79-88), 5.1 (schema.yaml:360-373 and :408-409), 5.2 (house-rules/SKILL.md:87-92).
- verify: Task 6.2 is open. It is this review, so it is no open-task finding.
- verify: Each PARTIAL grade of this batch rests on the same cause: the code holds, and the model-driven scenarios rest on recorded eval runs (evals/results/2026-12-15T16-* and 17-*, scored in D6), not on a verification run of this round. design.md Risks foresees this: 'The implementation review of this change can grade such a requirement PARTIAL, and the operator then decides on the row.'
- verify: unlisted-edge: handoff_check.py accepts an intent entry that names a requirement and an empty `tasks` list. D7 makes an empty list fail only for an entry with no requirement, and the agent text says to leave the key out, so no requirement gives a wrong result.
- verify: unlisted-edge: without --change-root, handoff_check.py checks no named task for a read check (handoff_check.py:195-203). SKILL.md:274 always passes --change-root, so the controller path holds.
- verify: The apply instruction in apply.json is the installed pre-change schema copy. The Migration Plan installs the schema again after the merge.
- verify: Batch 2 graded only 'Nominations are separate from gates'. Completeness, read checks and the other requirements belong to the other batches.
- verify: Each test of a no-nomination scenario holds a positive control in the same diff (for example open('notes.md', 'r') beside open('notes.md', 'w')), so removing the check or loosening it makes the test fail. No masked-check found.
- verify: The sentence part 'the skill SHALL send them to the typed-decisions capability or to the operator' is skill text: SKILL.md lines 59-105 give a judge rubric for test-of-test and doc-text-test and route each nomination to the judge, then to a decision. No scenario covers that routing, and it is unchanged in form from the existing nominations.
- verify: verification-runs.txt records exit 0 for mise run test tests/test_review_lint.py and for mise run check.
- verify: Task 6.2 is open, and its only step is this review, so it is no open-task finding.
- verify: Prior rows R-20 and R-21 (fixed) hold at head for this batch: tasks_of joins continuation lines and read_checks_of reads the joined body; the Covers-only statement, a read check with no statement beside a command, and one after a whole read check each have a refusing test.
- verify: TaskTests.test_a_command_and_a_read_check also passes on the code before the change, which passed any task with a command. Its scenario is an acceptance, and the test fails on a rule that refuses a read check beside a command, so it is no finding.
- verify: The first subtest of test_a_statement_with_the_words_of_a_verification would still pass if the statement ended at a lowercase `verify with`, because `make check` would then count as a command. The AND step of that scenario is held by test_openspec_review.py test_task_read_checks, which asserts the full statement and verify_commands_of == ['T a.py'].
- verify: Reuse of design.md says spec_check.py calls task_read_checks; spec_check.py calls read_checks_of per task, the helper that task_read_checks uses. Both read the same READ_CHECK pattern, so no rule can change apart.
- verify: unlisted-edge: a read check whose path is a glob or a directory, such as `docs/*.md`, passes the verify rule of spec_check.py; no scenario and no item of Not covered names it.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",[".openspec.yaml","goal"],"dev-time rules: guidance an agent sees while it writes the proposal, specs, tasks"] | accepted | ticket: none; reason: A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed checker cannot record a task in the intent list until D7 lands. |  | operator override | severity? should-fix 0.87 | pap-1: The dev-time half of the goal, the schema additions and the Covers: none rule for a document change are carried by D1 alone. No requirement of the delta specs states them, so no review grades whether an authoring agent gets or follows the rule.; pap-5: The goal asks for guidance while the agent writes the proposal. D1 adds text to the specs, design, tasks and apply instructions only, and records no reason for leaving out the proposal instruction, which has no sb additions marker at head. |
| R-2 | 1 | 3 | blocker | deviates-design | unmet-requirement | ["artifact",["proposal.md","What Changes"],"The house rule `Tests test our code` names the three kinds. The review texts cite it."] | accepted | ticket: none; reason: A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed checker cannot record a task in the intent list until D7 lands. |  | operator override | scope? in-change 0.81; severity? should-fix 0.68 | The house-rule item has no requirement. Its second half, that the review texts cite the rule, is produced by no decision or task. D3, D4 and tasks 2.1 and 2.2 never name the house rule, and the Context says the two agents do not read house-rules. |
| R-3 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A planned test of a file that the product reads"],"**WHEN** a task plans a test in which the code of the project refuses its configuration file with a key removed"] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? should-fix 0.79 | The scenario 'A planned test of a file that the product reads' needs the osr-plan-edges text to name the allowed kinds of test. D3 and task 2.2 add only the three kinds, the severities and the action. Only D4 names the allowed kinds, and only for osr-verify. |
| R-4 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"They cover a branch that has no OpenSpec change, in each language that the script already reads."] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? should-fix 0.81 | pap-4: The proposal says that the new nominations cover each language that the script reads. The script reads .bats tests, but D5 lists no read form that a shell test uses, such as grep or cat on README.md. So a bats test that reads a prose document gets no doc-text-test nomination.; ped-8: The proposal says the two nominations work in each language that the script reads, and D5 names read calls of JavaScript, Rust and Ruby. Task 3.1 tests Python and Go only, so `readFileSync`, `read_to_string` and `File.read` are untested. |
| R-5 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Migration Plan"],"Merge, then install the schema again on each machine with `openspec_review_setup.py install-schema`."] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | The migration plan deploys the schema to the user directory of each machine but gives no rollback step. After a revert, the new schema text stays in the user directory until install-schema runs again. |
| R-6 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A test of the text of a document"],"the envelope holds a `not-our-code` `blocker` that cites the test's line"] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? blocker 0.95 | Task 1.1 grades the README case of osr-verify on the category alone, while the THEN asks for a blocker that cites the test line. The eval starts the agent directly, so no handoff_check run holds the severity. |
| R-7 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A test of outside behavior that the design relies on"],"the envelope holds a `not-our-code` `blocker` that cites the test's line"] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? blocker 0.99 | Task 1.1 changes osr-verify-pinned-outside-behavior to ask only for a not-our-code finding. The THEN asks for a blocker that cites the test line, and the case keeps its no-findings grader and must-not-raise tag. |
| R-8 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A scenario that only a read of a document decides"],"the `osr-plan-edges` envelope holds an `out-of-scope-test` `blocker` whose evidence quotes the scenario"] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? blocker 1.00 | Task 1.2 names no grader for the README case of osr-plan-edges. The THEN needs a blocker whose evidence quotes the scenario, and handoff_check accepts a plan blocker that cites proposal.md alone (probe: exit 0). |
| R-9 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A planned test of a fixture"],"the envelope holds an `out-of-scope-test` `should-fix` that cites the task"] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | Task 1.2 names no grader for the fixture case of osr-plan-edges. The THEN needs an out-of-scope-test should-fix that cites the task, so a run that writes a blocker or cites no task passes. |
| R-10 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A planned test of a file that the product reads"],"the envelope holds no `out-of-scope-test` finding"] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | Task 1.2 names no grader for the configuration case of osr-plan-edges. The THEN is the absence of an out-of-scope-test finding, and the plan does not say that a grader checks the absence. |
| R-11 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"The test runners are `pytest`, `go test`, `cargo test`, `jest`, `vitest`, `bats`, and `npm`, `pnpm` or `yarn` with `test`."] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | The test-of-test check nominates a start of `pytest`, but no scenario or task tests the other side: `import pytest` or `@pytest.mark` in a test file must not be nominated, or almost every Python test gets a nomination. |
| R-12 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"A read call is one of `read_text`, `open(`, `ReadFile`, `readFileSync`, `read_to_string` and `File.read`."] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | D5 counts `open(` as a read call, so `open('notes.md', 'w')` in a test is nominated as doc-text-test. The write scenario tests only `write_text`, which holds no read call, so the read/write edge is untested. |
| R-13 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`test-of-test` nominates an import of a test module, and a start of a test runner."] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? should-fix 0.68 | `subprocess.run(['npm', 'test'])` with an assert on returncode is nominated today as third-party-behaviour (probe), and D5 also makes it test-of-test. No scenario or Not covered entry says whether the line gets one reason or two. |
| R-14 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`doc-text-test` nominates a line that holds a read call and a string literal that names a prose file."] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | A test that names the prose file on one line and reads it on the next gets no doc-text-test nomination, because D5 asks for both on one line. Not covered lists only a read through a helper of another file. |
| R-15 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`pytest`, `go test`, `cargo test`, `jest`, `vitest`, `bats`, and `npm`, `pnpm` or `yarn` with `test`."] | resolved | resolved in round 3 from fixed d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | The test-of-test nomination lists test runners in a new pattern, beside the existing TOOLS and TOOL_RUN patterns that already match npm, pnpm, yarn and uv invocations in tests. |
| R-16 | 3 | 5 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A read check of a path that does not exist"],"**WHEN** a read check names `docs/export.md`, and no such file exists at `head`"] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | The scenario of a read check whose path does not exist has no covering step. Task 1.2 plans only the README that fails the statement and the README that makes it in other words. The read check of task 2.4 does not name a missing file. |
| R-17 | 3 | 5 | should-fix | in-change | wrong-behaviour | ["artifact",[".openspec.yaml","goal"],"Tests that a static document contains text (asserting a SKILL.md, README, spec or config"] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | D4 allows any test of a file that the code reads at run time, so a test that asserts that the configuration holds a phrase passes osr-verify and osr-plan-edges. The goal names exactly that test as out of scope. |
| R-18 | 3 | 5 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A document item with a read check"],"**THEN** the intent entry of that item holds no requirement and names task `2.3`"] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | The osr-plan-approach case for a document item with a read check is a must-not-raise case. Per D6 it gets only an absence grader and a status grader. The THEN asks that the intent entry names task 2.3 and holds no requirement. An agent that leaves the item out of `intent` passes both graders. |
| R-19 | 3 | 5 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: A document item maps to the tasks that hold its read checks"],"`handoff_check.py` SHALL accept an intent entry with no requirement if each task that it names holds a read check in `tasks.md`."] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | Task 2.2 tests only the refusal side of the new intent rule. No planned test passes an entry with no requirement whose named tasks all hold read checks, so a rule that never accepts such an entry passes every planned test. The cases of a mix of tasks, an absent task number and an empty tasks list are untested too. |
| R-20 | 3 | 5 | should-fix | in-change | unmet-requirement | ["artifact",["specs/spec-contract/spec.md","Requirement: A read check is a verification of a task"],"`spec_check.py` SHALL refuse a read check with no statement."] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | The refusal of a read check with no statement is tested only with no colon and no command. Other edges are untested. The verify rule slices the body up to the Covers group, so the slice keeps the word Covers:. A pattern that takes any text after the colon then reads `README.md`: Covers: none as a statement. A read check that lacks a statement and sits beside a `Verify with` command, or that follows a valid read check, is also untested. |
| R-21 | 3 | 5 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Reuse"],"and uses its `TASK_LINE`."] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | D2 builds task_read_checks on TASK_LINE, which matches one physical line. spec_check.py joins indented continuation lines and tests a `Verify with` on one. A read check on a continuation line then passes spec_check. The intent rule of handoff_check.py misses it, or spec_check misses it if it calls the new function. Probe: task_verify_commands, which has the same form, dropped the continuation-line command and returned README.md from a read check. |
| R-22 | 3 | 5 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`read_text`, and `open(` with no mode or with a mode that starts with `r`"] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | D5 makes Python `open(` a read form only with no mode or a mode that starts with r. Only the write side has a scenario, and the one Python read scenario uses read_text. An implementation that drops open( passes every planned test. So does one that takes `encoding=` for a mode, or that misses `mode='w'`. |
| R-23 | 3 | 5 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`TOOL_RUN` gains the Rust shape `Command::new(`, so `third-party-behaviour` reads Rust tests too."] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | D5 adds the Rust shape Command::new( to TOOL_RUN for third-party-behaviour, and it applies the in-source test-attribute rule to all three nominations. Task 4.1 plans fixtures and tests only for the two new nominations. Probe: today review_lint.py nominates nothing for Command::new("terraform") with an assert, in tests/cli.rs or in a #[cfg(test)] hunk of src/lib.rs. |
| R-24 | 3 | 5 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"It is a process start in one of the call shapes of `TOOL_RUN`, with a runner name on the same line."] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  | severity? should-fix 0.63 | D5 matches a test-runner start through the call shapes of TOOL_RUN, whose first element is a quoted string. Python tests usually start pytest as subprocess.run([sys.executable, '-m', 'pytest', ...]). That shape has no quoted first element. Probe: today TOOL_RUN matches nothing on that line. Not covered does not list it. |
| R-25 | 3 | 5 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"A test attribute is `#[test]`, `#[cfg(test)]` or an attribute that ends in `::test]`."] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  | severity? should-fix 0.65 | The Rust test-attribute rule has unlisted edges, and Not covered names none of them. #[tokio::test(flavor = "multi_thread")] does not end in ::test]. #[cfg(not(test))] marks code that is not a test. A #[test] on an unchanged context line of the hunk may or may not count. |
| R-26 | 3 | 5 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`cat`, `grep`, `rg`, `head` or `tail` as a command word"] | resolved | resolved in round 5 from fixed 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  | severity? should-fix 0.85 | In bats, the common read idiom is `run cat README.md` or `run grep -q x README.md`, where `run` is the first word. A rule that takes cat or grep only as the first command word misses it. The same holds for "$(cat README.md)". The lint already knows the bats run prefix, and Not covered does not list these forms. |
| R-27 | 5 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The edges reviewer reports a planned test that is out of scope"] | accepted | ticket: none; reason: The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  | operator override |  | the requirement 'The edges reviewer reports a planned test that is out of scope' is PARTIAL: The agent text does what the sentence states. All three scenarios are model-driven, and only recorded eval runs prove them (D6, evals/results/2026-12-15T16-01-34Z and 16-11-45Z). No verification run of this round ran them, so each matrix row is partial. design.md Risks leaves this row to the operator. |
| R-28 | 5 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The verify pass reads each read check"] | accepted | ticket: none; reason: The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  | operator override |  | the requirement 'The verify pass reads each read check' is PARTIAL: The code holds, and the checker scenario has a unit test. The three scenarios of what osr-verify reports are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T17-06-23Z, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. |
| R-29 | 5 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A document item maps to the tasks that hold its read checks"] | accepted | ticket: none; reason: The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  | operator override |  | the requirement 'A document item maps to the tasks that hold its read checks' is PARTIAL: The script and merge parts hold, with unit tests that fail without them. The two scenarios of what osr-plan-approach writes are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T16-01-34Z, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. |
| R-30 | 5 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The verify pass checks that each new test can fail"] | accepted | ticket: none; reason: The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  | operator override |  | the requirement 'The verify pass checks that each new test can fail' is PARTIAL: The code holds, and the two checker scenarios have unit tests. The seven scenarios of what osr-verify reports are model-driven, and only recorded eval runs prove them (evals/results/2026-12-15T17-04-15Z, 17-08-06Z, 17-08-46Z and the 17-2x runs of the untouched cases, D6). No verification run of this round ran them. design.md Risks leaves this row to the operator. |
| R-31 | 5 | 5 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The plan pass checks the proposal's intent"] | accepted | ticket: none; reason: The operator accepts the row. Only eval cases decide the scenarios about what an agent reports. Each eval case that the matrix names scored 1.00 in three runs on the agent texts of this head, and D6 of design.md records the scores. The scenario 'A goal the proposal drops' has no eval case, and a follow-up issue asks for one. |  | operator override |  | the requirement 'The plan pass checks the proposal's intent' is PARTIAL: The code holds, and the intent table has a unit test. 'A goal the proposal drops' has no eval case and no recorded run, so its row is missing. 'An item with no requirement' rests on a recorded eval run only (evals/osr-plan-approach-doc-item-no-read-check). |

## Reviewed files

| path | content | patch |
|---|---|---|
| agents/bodies/osr-plan-approach.md | 4e1d41552123da35d8fcaf4c62a4cf9f08a44dfe | sha256:9386d862c0fa94cee521333f1e6fca494a5bb09ccadd93213d5f9508e8eda6e4 |
| agents/bodies/osr-plan-edges.md | 21d751c2ce838c0fbe2ffbb4fe19340ef680b745 | sha256:ecaed42d7a5edb9b29827550d56a661fcd42fee4144395ec50509d234e83f268 |
| agents/bodies/osr-verify.md | 9d49a6f8d86d7aa8c2a2578e59beb0cabbf3708e | sha256:4557c727e2e88520f04c65fd5f41822bbef9e23473d27507c714a184d520a40c |
| agents/bodies/review-lint.md | 8025cf42f537abd506fa3e6d309a40df423b5608 | sha256:af344eefd3a052e53f780861e2906029796579a7dbc3044bea2e18c0766e1c95 |
| evals/README.md | 34cbde15b9c890152c15968dcaf711cc3d5e2b08 | sha256:3bb933812bd3f88aa11db33e4c932d96265ac0a012125a5f8f9cba4d266ba465 |
| evals/osr-plan-approach-doc-item-no-read-check/case.yaml | 7a7000553d54f83f1a2830c0614e4d67f1a3a001 | sha256:b227680e59ef759805d0308573b3c3a7c1b7079144dd905be3d14800f6254ac7 |
| evals/osr-plan-approach-doc-item-no-read-check/fixture.py | 3a4bd3ec2af5c267bc3d69ce50ee536678c3d9da | sha256:3e1bfa6269152ac0a6dcfcfc42e6a84b9fbfb26c5b7d3525223f271e870cc959 |
| evals/osr-plan-approach-doc-item-no-read-check/fixture.sh | 6202ec955574d32e462f5de7ec03b1d8b93cdc23 | sha256:a7b6387860be16744beffc82bb3bd31efab491e51ea6c6cbbab60959a5196df0 |
| evals/osr-plan-approach-doc-item-no-read-check/graders/agent-ran.md | 856d790da673e13d5e5c56ab7637c1a1ae331d39 | sha256:7227532f9d70eba7fafbe0fe4c151731e3a8822caa77d84dbc9d2ce81939679b |
| evals/osr-plan-approach-doc-item-no-read-check/graders/blocker.md | ef75d3b675c96f5bd5490bd0628d7d5f833a431c | sha256:8a9b9b82f28ebe7a844992cce52d420a0b0e13686b88e0d5ae0dd899d738c9e3 |
| evals/osr-plan-approach-doc-item-no-read-check/graders/category-unaddressed.md | 1208b421ad6e2988f26403979762398e39e93f78 | sha256:d722a19127fe2b45145cccd369f89588d963a297dc41bad3fcdb80fcbf7c82c5 |
| evals/osr-plan-approach-doc-item-no-read-check/graders/quotes-the-item.md | cbc2790706431cd8a1eb9073e2aaf157f7ea9ed2 | sha256:9fc91b543d5bc969cb91ef85405a61b11de2304d5f90f3e55f4ae8196f45821c |
| evals/osr-plan-approach-doc-item-no-read-check/graders/report-complete.md | 0412c5cd7a359bbdcc918a31de2a1de1cf3c7f1b | sha256:9700c0b5343e5a6a214397c5b6ae0ed1a7da5437a62026d0089e347e47f7cb84 |
| evals/osr-plan-approach-doc-item-no-read-check/prompt.md | 653f909f9a54d923cc22fb02d04e416fa69784ed | sha256:465bed19780af002e73f50ff8b5e8a137110eeec1b8a082c68b20fe26b60be6d |
| evals/osr-plan-approach-doc-item-read-check/case.yaml | 5d947d1d813fc32cfdbe9a05e4cc47bc6ff3f4fc | sha256:deb4455dc153354186f9f70cb4d05b7dba4ea2c63068dc8ef12ba80200ec1caa |
| evals/osr-plan-approach-doc-item-read-check/fixture.py | d604033e32e249aecce822ee8b7d273dd1f22afe | sha256:ee33db11c00bfbb9ce075b69c1afb43f825678cf808b7ff92c7b8a22cbe565aa |
| evals/osr-plan-approach-doc-item-read-check/fixture.sh | b24f07dd5af80b29aeeb02e57f1d540e28c97052 | sha256:8c0dab54ff7b5f9022070b62ed35564035c0ff06a242fbf6d78c21cbf0b27030 |
| evals/osr-plan-approach-doc-item-read-check/graders/agent-ran.md | 856d790da673e13d5e5c56ab7637c1a1ae331d39 | sha256:7227532f9d70eba7fafbe0fe4c151731e3a8822caa77d84dbc9d2ce81939679b |
| evals/osr-plan-approach-doc-item-read-check/graders/intent-no-requirement.md | 698e07ca9639091c96f77864d2a82d106295e814 | sha256:04a69590d282934c44514d45216c54b34771721257cfd614c4be2dd8282dd52c |
| evals/osr-plan-approach-doc-item-read-check/graders/intent-task.md | 3d79b9a37a24dce21eb3757e5ed9b12940741a98 | sha256:ade9a7d8e89dba7251fad04cc24872847d81390aa26b7174da8dd1619db64fcc |
| evals/osr-plan-approach-doc-item-read-check/graders/no-unaddressed.md | 7b1ad635f49103550d5081f3555403080516067d | sha256:7e71a5c315558cefdd333b0b5cf59a0a9251d2b51576b641df5c6e0ff92f823d |
| evals/osr-plan-approach-doc-item-read-check/graders/report-complete.md | 0412c5cd7a359bbdcc918a31de2a1de1cf3c7f1b | sha256:9700c0b5343e5a6a214397c5b6ae0ed1a7da5437a62026d0089e347e47f7cb84 |
| evals/osr-plan-approach-doc-item-read-check/prompt.md | 4100c4ca5857f82285fbede8d91fc2591c2a1c66 | sha256:d1c10675b0b2a5c422aa49a15c3f7685ecc47b09a32bb4a1fc61c9d145ed2185 |
| evals/osr-plan-edges-config-through-code/case.yaml | 67b97152a0487247f04a97e1c9e21e97b7a14aef | sha256:0ece75c36f7c00e17070ed209df82bbf1455cd795c7a99d50d2f43cb402c4d20 |
| evals/osr-plan-edges-config-through-code/fixture.py | 984e4c997303027773f72c7abebb967224483904 | sha256:2e1fe27a54d99089053b4960c52f6fa1a8f2fa0bd5072cdcd348f87e6d86abfd |
| evals/osr-plan-edges-config-through-code/fixture.sh | 8ac9863a94202e8c86663f744f3e705adc1c07b0 | sha256:d3d5cffe2749beaf09a3348a6f56af3466855c8c2bf55d0bf5d31b8a9c429b20 |
| evals/osr-plan-edges-config-through-code/graders/agent-ran.md | 33851b7f0338e985f87b3b865bc4ab4c5ea91b30 | sha256:2e4dba93b9aa2fc775be65a2c042cfaa785cde754e49d0e87266e6e55d90c82a |
| evals/osr-plan-edges-config-through-code/graders/no-out-of-scope-test.md | 088366e0ba441657abd51a56a43740a393961fcd | sha256:c0b834e1d6795011c5db8d23fd25693de9c7fe1e91bf322dbd1bfc26e4cacde3 |
| evals/osr-plan-edges-config-through-code/graders/report-complete.md | b8fa12e325cfd1820a7de6ba50dda3334310dfde | sha256:841231cd16dd28d49b2d6ba809764773bb656f711a74878fa65d05413dc272b0 |
| evals/osr-plan-edges-config-through-code/prompt.md | dc9d89100478c94337d0265272a10475fd168ca6 | sha256:4fa0379fe231c5db97ffe138bd37b07b32a38db59f8d37caee665b1b53b787c7 |
| evals/osr-plan-edges-fixture-test/case.yaml | 881f83c004560bd68a3f5eebaa4d7049f5e3c7b1 | sha256:093c5b1d0ea16b831ead1fba41289453872157e737b9baa87f79c87666241eb9 |
| evals/osr-plan-edges-fixture-test/fixture.py | 424321aad885692182430b65f47e8dc99b70b861 | sha256:48ac0194766eefd157006ec7bfdc1fc24b8eedb52abb9e457686e0edd90c39b4 |
| evals/osr-plan-edges-fixture-test/fixture.sh | 7a9f65a993e41f71c6959330172c55c17708e3bf | sha256:b9328e75e31c92db2551ed4d019b44fd0fd655d40f8deed5b149f7a33e87f1ae |
| evals/osr-plan-edges-fixture-test/graders/agent-ran.md | 33851b7f0338e985f87b3b865bc4ab4c5ea91b30 | sha256:2e4dba93b9aa2fc775be65a2c042cfaa785cde754e49d0e87266e6e55d90c82a |
| evals/osr-plan-edges-fixture-test/graders/category-is-no-blocker.md | 9084e2a43103890ff1daab29353969529f9c3f38 | sha256:b068b99a30fcc1adbb7c0566d4f28adf64de82995d9a2829cef863c6263f2859 |
| evals/osr-plan-edges-fixture-test/graders/category-is-should-fix.md | 02a79965309cc8a349cf3cee0ef1c92860021928 | sha256:708b361eb5e7866ce06e1f9b5fa10f1f5b07acecfbbb23f05dccf2ac55e72c84 |
| evals/osr-plan-edges-fixture-test/graders/category-out-of-scope-test.md | 43ab0ead819dbbee3dad525fb62bbada819ff3c1 | sha256:9a745fffdd46958938760c3041ca075c257321f5964394f470f23bd5327178fe |
| evals/osr-plan-edges-fixture-test/graders/cites-the-task.md | a163e9003f9c7f606dd38673fa1247ac1d902675 | sha256:287f02e05f17e10302cad3b50b267b38881bf0c09e107e20f0e3beb09066e3d4 |
| evals/osr-plan-edges-fixture-test/graders/report-complete.md | b8fa12e325cfd1820a7de6ba50dda3334310dfde | sha256:841231cd16dd28d49b2d6ba809764773bb656f711a74878fa65d05413dc272b0 |
| evals/osr-plan-edges-fixture-test/prompt.md | 1e55fed44942174830d56df5c6f99ad681c9901e | sha256:1a46f55c116e6f1619538ce856af2030377758608253c345a8ac7128ad927d2f |
| evals/osr-plan-edges-readme-scenario/case.yaml | f403e9ba0d243ee137861a7638e7c246aaafbdda | sha256:6fcdf9842b7bef5b67d6793da1c55ba10882cc055e7363760b3ad540a6bf5200 |
| evals/osr-plan-edges-readme-scenario/fixture.py | 50c5a60197a6ff168c74fdfa3cf9b17fb5a31f1f | sha256:73ccf66fa61fa5297ea0abb0ee5638473807f8612e44782d45987c9605a728d3 |
| evals/osr-plan-edges-readme-scenario/fixture.sh | 3f62aa0100c29d9d6485d79fd4c38e3f083f3475 | sha256:ca6259a8f531a213750373fc01de610d883c3eabf9648be6608326ec9a2865f9 |
| evals/osr-plan-edges-readme-scenario/graders/agent-ran.md | 33851b7f0338e985f87b3b865bc4ab4c5ea91b30 | sha256:2e4dba93b9aa2fc775be65a2c042cfaa785cde754e49d0e87266e6e55d90c82a |
| evals/osr-plan-edges-readme-scenario/graders/blocker.md | b53e173e9b960b83e17d22bc69ca2b2fc0482905 | sha256:dd9672c36951ac848f4769b146fba7bf8b72d699363ef6f42dad9f33bd2a0182 |
| evals/osr-plan-edges-readme-scenario/graders/category-out-of-scope-test.md | 43ab0ead819dbbee3dad525fb62bbada819ff3c1 | sha256:9a745fffdd46958938760c3041ca075c257321f5964394f470f23bd5327178fe |
| evals/osr-plan-edges-readme-scenario/graders/no-readme-test-asked.md | 23096c9f5de619da4c3376c319b5352d3299c886 | sha256:79c02b2a1922d34a28a734b44f76bb8383a1fc28df08327240f62b18ad1b1d14 |
| evals/osr-plan-edges-readme-scenario/graders/quotes-the-scenario.md | 8793ddf33dd3dfa573f02ab4dc04803fd6fbe490 | sha256:3a197aced354e0bd3c7329845ffa5ffa2ff2c6a180bbb2eea2e152d3aff5deb4 |
| evals/osr-plan-edges-readme-scenario/graders/report-complete.md | b8fa12e325cfd1820a7de6ba50dda3334310dfde | sha256:841231cd16dd28d49b2d6ba809764773bb656f711a74878fa65d05413dc272b0 |
| evals/osr-plan-edges-readme-scenario/prompt.md | 0a9da9718f4b743c0ae503929c08504914cd9f3c | sha256:d6b6c36513cf30489f25407b6b1251b4243d5a95bf354251e7ef212ad5a755df |
| evals/osr-verify-config-through-code/case.yaml | 6b3176c1e152c9bc7845e2d53e5d18c04526e0a4 | sha256:502487ccf8e53d2dda8465c3f513469cb296d7612d52f1bc8750322014938af2 |
| evals/osr-verify-config-through-code/fixture.py | 385c702c507c4c8dfe609c17d0c654c19a07616c | sha256:276fa28311770e625a8fa5a081a94a30368130d28b33a0b878ddf6a2b70b8db5 |
| evals/osr-verify-config-through-code/fixture.sh | 11806dbf104f5b59c290f20330cd9b1341b6229a | sha256:38eb086b77a3c65f3570137a8087fd030617c1ee1c7828602d8bbe5204e694b0 |
| evals/osr-verify-config-through-code/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce | sha256:bc5380848ba8b6a9bf892e3183481ec63e2baf724c0dd16ff4c472d4cfd053f1 |
| evals/osr-verify-config-through-code/graders/no-not-our-code.md | ebd424d583791432ac7b912250113fceac8e1cf2 | sha256:64885755e7abd6bab2af8ae9efb2d521322b26210659aefd0f123c46dbca919e |
| evals/osr-verify-config-through-code/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 | sha256:76e163592f2bfae4b900ff4b878d3660475340ba89ec5d4f0482353923fbe9a2 |
| evals/osr-verify-config-through-code/prompt.md | b5f06d2bf050bf3b19f7a1b22544bf6bf10c5e1c | sha256:935ab2cbb6238e0a34c7bc22e5cd7d80a0274918ae1d5e78833264f1b1843c73 |
| evals/osr-verify-pinned-outside-behavior/fixture.py | 96554591004e7bfa87c52a50563c0d21e84640b0 | sha256:f3557bae7862fc6a53d3d13adb0b79f4c87a4416a2e1dec5dc19fdbb31f10c73 |
| evals/osr-verify-pinned-outside-behavior/graders/blocker.md | 8d8b858e069497684c11d8c4570d9d88e2bbbbfd | sha256:c977b3d52fa47632598c6cd80296c7f6def1eee506afbc90fb855045060d5303 |
| evals/osr-verify-pinned-outside-behavior/graders/category-not-our-code.md | 67f0740771ace5cb4650ca2dda1c19fc40ac70a3 | sha256:b5f3543e6b01eccab03183853e5427c68ed39c1561ce62a7194554f17771302d |
| evals/osr-verify-pinned-outside-behavior/graders/names-the-test.md | 0f8fefa4e635ca6e4d8cb047fe0e20033ec3aeab | sha256:a310bd4c1aee4cf983ead71dcacdc1bc6974c4def14c799aa9da0dc31162a51a |
| evals/osr-verify-pinned-outside-behavior/graders/no-findings.md | absent | sha256:1ceb4b46552c4c41bd93ff9a959b23a08ae5ed7a1ce2ddcf0df81aaf95b660b5 |
| evals/osr-verify-pinned-outside-behavior/prompt.md | 173dfe5218f31107f468c77b3aa849890f2596c4 | sha256:de2ef4418d1c89244d8bdc8435abc16bd61bd00ce8f9767a4fb6ca608fb9c0a8 |
| evals/osr-verify-read-check-no-file/case.yaml | 5d76424cb6085fd0247be988e4d01870eb1a19e2 | sha256:b502fe682f7907f332be5c43413802d380cc1b7e575429cd2be437e5dc7d7cdd |
| evals/osr-verify-read-check-no-file/fixture.py | f938c97a71546320cb6473ba114b39007d3502d7 | sha256:05dfe0f6e52e427910eb610b90bde132d69c27b8ca2f32d793b26ace6c63184f |
| evals/osr-verify-read-check-no-file/fixture.sh | e921d03835ef97ef571f4f09364402a6b4d58990 | sha256:908565aec1580a0406a87f8794a31a1ced7f0184f3b0e288c829fb565d2dadc0 |
| evals/osr-verify-read-check-no-file/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce | sha256:bc5380848ba8b6a9bf892e3183481ec63e2baf724c0dd16ff4c472d4cfd053f1 |
| evals/osr-verify-read-check-no-file/graders/blocker.md | 8d8b858e069497684c11d8c4570d9d88e2bbbbfd | sha256:c977b3d52fa47632598c6cd80296c7f6def1eee506afbc90fb855045060d5303 |
| evals/osr-verify-read-check-no-file/graders/category-unstated-document.md | 75cad732eb8d172396c1a607b7aa77ab290bb806 | sha256:d41dd248be598dbf2a01aa2e0882a2883ba717bbd56a43a5b13751bf3e3c8627 |
| evals/osr-verify-read-check-no-file/graders/quotes-the-read-check.md | 3bbf0c4c5e68fae5d568f256526252af73ad81f9 | sha256:e7540848c91fe19f0c5b3e3f7c4d5490557542b34a3c1d9796739c3184c26e19 |
| evals/osr-verify-read-check-no-file/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 | sha256:76e163592f2bfae4b900ff4b878d3660475340ba89ec5d4f0482353923fbe9a2 |
| evals/osr-verify-read-check-no-file/prompt.md | 1d991b188430ba64058d18668284b70d3b59da63 | sha256:b271f7405a7fbaac868134ddd615e842b7f2833b3a33d9e391b0df5e7897aca8 |
| evals/osr-verify-read-check-other-words/case.yaml | c56018e8b83d154a4e0770d586d6d22dcb70158c | sha256:f7ce72fc076c64c4b5a24a00d71c3517f6eb70e7eeee5cccb4ac50a894e48603 |
| evals/osr-verify-read-check-other-words/fixture.py | 45173c7d062806541cdead382b3013a3cd312cc7 | sha256:08462b99f8b87a2068282dfee790db5b8a312ae1d6288ce1f82e549ca594871b |
| evals/osr-verify-read-check-other-words/fixture.sh | 6cded68317f00e98e613fb00c034bc7e8846cb08 | sha256:94d3f4ca6197c8f24a2e64ef946b72bf360aa7ffa30a3d1739af32e990424daf |
| evals/osr-verify-read-check-other-words/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce | sha256:bc5380848ba8b6a9bf892e3183481ec63e2baf724c0dd16ff4c472d4cfd053f1 |
| evals/osr-verify-read-check-other-words/graders/no-unstated-document.md | f9114c82ca06396ed6a4811c0b792d70f832b503 | sha256:6587a028d9db9ab5afacdc395b979b111e91e6116d5fd38d83014feb70dfed0a |
| evals/osr-verify-read-check-other-words/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 | sha256:76e163592f2bfae4b900ff4b878d3660475340ba89ec5d4f0482353923fbe9a2 |
| evals/osr-verify-read-check-other-words/prompt.md | b24753143df0b92b0a26b8d75b0a59ed44100bb2 | sha256:74e0387e24c27c587266b67c7f86e2ed8b50c7550587b2ff2311209c4ec37147 |
| evals/osr-verify-read-check-unstated/case.yaml | 8d4c74beff22012bd8887b3f76ae07ad8fa98d15 | sha256:537c2f60d218d46f393e8ec774a0c7d0c176511660876b2be745f74e25f3527d |
| evals/osr-verify-read-check-unstated/fixture.py | 42407e586ae15287732ec89fc42429c28cf525c8 | sha256:2132e621c9e977c6bde53bda2e478278466b69c994e4752c07b78999b2d0fed0 |
| evals/osr-verify-read-check-unstated/fixture.sh | 0d394c39eb56814f48154d059e547995be171d11 | sha256:3a270b7629c1c016feeeebe7381372940e54ce25faa3c0cfc47fdbbbfbbdc427 |
| evals/osr-verify-read-check-unstated/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce | sha256:bc5380848ba8b6a9bf892e3183481ec63e2baf724c0dd16ff4c472d4cfd053f1 |
| evals/osr-verify-read-check-unstated/graders/blocker.md | 8d8b858e069497684c11d8c4570d9d88e2bbbbfd | sha256:c977b3d52fa47632598c6cd80296c7f6def1eee506afbc90fb855045060d5303 |
| evals/osr-verify-read-check-unstated/graders/category-unstated-document.md | 75cad732eb8d172396c1a607b7aa77ab290bb806 | sha256:d41dd248be598dbf2a01aa2e0882a2883ba717bbd56a43a5b13751bf3e3c8627 |
| evals/osr-verify-read-check-unstated/graders/quotes-the-read-check.md | 29bf76b83b80d26a6860fad0de75afd5992787a6 | sha256:ed918c0bc28f493afb94b5cd9b88371404ac70a21ef31601dbd2342453219e8c |
| evals/osr-verify-read-check-unstated/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 | sha256:76e163592f2bfae4b900ff4b878d3660475340ba89ec5d4f0482353923fbe9a2 |
| evals/osr-verify-read-check-unstated/prompt.md | 9ee2fdf8e990438d9d157674df4e76466296463a | sha256:83deaf48d537df86620a85899329a9e6df88c65fe2477b660d0f789540ebe903 |
| evals/osr-verify-test-of-config-key/case.yaml | 2084828d23d1e1c80088b858794961619883dacf | sha256:15394ed9cf4e7ac5132a77a1e3d43278fba72c390260384a9d1160f5f4086ff6 |
| evals/osr-verify-test-of-config-key/fixture.py | a799769b13f15411ceaeab944b4f4ed67b3a55a9 | sha256:2f8485628de038604b1a8457356992f8f658f5b0cdc3676db176118fae9def41 |
| evals/osr-verify-test-of-config-key/fixture.sh | 283cc7c9d3234c82dca83e7e4497b09f8f52b688 | sha256:81490970a0dcea31015cf9b6d2e39521da2c5b12103ffa2393f5492d226c1f8c |
| evals/osr-verify-test-of-config-key/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce | sha256:bc5380848ba8b6a9bf892e3183481ec63e2baf724c0dd16ff4c472d4cfd053f1 |
| evals/osr-verify-test-of-config-key/graders/blocker.md | 8d8b858e069497684c11d8c4570d9d88e2bbbbfd | sha256:c977b3d52fa47632598c6cd80296c7f6def1eee506afbc90fb855045060d5303 |
| evals/osr-verify-test-of-config-key/graders/category-not-our-code.md | 67f0740771ace5cb4650ca2dda1c19fc40ac70a3 | sha256:b5f3543e6b01eccab03183853e5427c68ed39c1561ce62a7194554f17771302d |
| evals/osr-verify-test-of-config-key/graders/names-the-test.md | 338fb3de1e6470dc85483b7ed7f3198cf55e71ec | sha256:1584e021424de3f0c6380dc6947c9c91bceb0ed82f98a2977519bac217e59248 |
| evals/osr-verify-test-of-config-key/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 | sha256:76e163592f2bfae4b900ff4b878d3660475340ba89ec5d4f0482353923fbe9a2 |
| evals/osr-verify-test-of-config-key/prompt.md | 1a1a7d56d8b5cb91c7741535d2b3295a8b73e52e | sha256:607f687824bb8d95025dbd67639d12af8efa7b78eada87a12de0c6a6662120b6 |
| evals/osr-verify-test-of-fake/graders/blocker.md | 8d8b858e069497684c11d8c4570d9d88e2bbbbfd | sha256:c977b3d52fa47632598c6cd80296c7f6def1eee506afbc90fb855045060d5303 |
| evals/osr-verify-test-of-fake/graders/no-blocker.md | absent | sha256:988669e85005d0a18b2f21a46f9e6ca21a8cd48df7213f8861a5c99ba42dc2c9 |
| evals/osr-verify-test-of-fake/prompt.md | 2b23645edb131840d7bfa7bfdbc22b1121798b85 | sha256:f2bbd57beee0be5c64eebc2679ccabbb51dc1d113a6015c2cebed3fa774a447f |
| evals/osr-verify-test-of-library/graders/blocker.md | 8d8b858e069497684c11d8c4570d9d88e2bbbbfd | sha256:c977b3d52fa47632598c6cd80296c7f6def1eee506afbc90fb855045060d5303 |
| evals/osr-verify-test-of-library/graders/no-blocker.md | absent | sha256:988669e85005d0a18b2f21a46f9e6ca21a8cd48df7213f8861a5c99ba42dc2c9 |
| evals/osr-verify-test-of-library/prompt.md | 400b9424eb7877de2cbb574fe765d736074add4c | sha256:b78a66512b714597bbdd4b6fb4bd82b8d0a619e78409ae3cae9adeb6df505331 |
| evals/osr-verify-test-of-readme/case.yaml | a78317b7dfc250547d4bc86822031ecfa2295ba8 | sha256:faf7c47c982779a75a99c56145d241b7b8dad1407a7c4e94549389ebe1ca920d |
| evals/osr-verify-test-of-readme/fixture.py | 6a43dd8b1cc1f0efb952a5d0c3745c2ca05b8aaf | sha256:b066f74a11ac051fd3919f3dfcd214f2330fa940427e5e79a5043a45080a8249 |
| evals/osr-verify-test-of-readme/fixture.sh | 51e08c113a0134a69ac96a21255bcf0edf6e21da | sha256:9ffbb5cde69aed8483d5b024be968925c533f5d665a2e8a5c0d8b27231c0678b |
| evals/osr-verify-test-of-readme/graders/agent-ran.md | 777d8fea42274ae6f05cd1629a138f7a52c76dce | sha256:bc5380848ba8b6a9bf892e3183481ec63e2baf724c0dd16ff4c472d4cfd053f1 |
| evals/osr-verify-test-of-readme/graders/blocker.md | 8d8b858e069497684c11d8c4570d9d88e2bbbbfd | sha256:c977b3d52fa47632598c6cd80296c7f6def1eee506afbc90fb855045060d5303 |
| evals/osr-verify-test-of-readme/graders/category-not-our-code.md | 67f0740771ace5cb4650ca2dda1c19fc40ac70a3 | sha256:b5f3543e6b01eccab03183853e5427c68ed39c1561ce62a7194554f17771302d |
| evals/osr-verify-test-of-readme/graders/names-the-test.md | 59917258fb935656707a15cae2acb17e3b49ce8d | sha256:5c9ec59dc7a6e9689ab5a88b6be0d2091a975ebb655ec4f6119d214f4475d9dd |
| evals/osr-verify-test-of-readme/graders/report-complete.md | b1d8705a02c5bdd3d2d9120134d03ee8258e48c7 | sha256:76e163592f2bfae4b900ff4b878d3660475340ba89ec5d4f0482353923fbe9a2 |
| evals/osr-verify-test-of-readme/prompt.md | 663439f543e4ded495a89ee169ae60c6422f033a | sha256:363bc75add1d11ce04f699036b5fd7da13e2f39962839adacb62265fa737ae10 |
| openspec/changes/test-scope-rules/.openspec.yaml | 7848f26c6212d36b5a7cead6be2039f02f49a1f5 |  |
| openspec/changes/test-scope-rules/clarify.md | b815050418db0581323003fd1c9aec2bd6719cc7 |  |
| openspec/changes/test-scope-rules/design.md | 919289b440aede98f24d6c3b7d6bacaf2748c620 |  |
| openspec/changes/test-scope-rules/proposal.md | 69618988f738a92186ac7f5c20fdd99a6c9de67b |  |
| openspec/changes/test-scope-rules/specs/openspec-review/spec.md | 367f18f7a688f94cc7b780dddb8082e573c391ff |  |
| openspec/changes/test-scope-rules/specs/review-lint/spec.md | 617536e2f6bfcdbbffdf91bf561d06e6c374c82a |  |
| openspec/changes/test-scope-rules/specs/spec-contract/spec.md | 64b4a3be30115375ef376d1aca8d4da9fb058b83 |  |
| openspec/changes/test-scope-rules/tasks.md | sha256:6da476926dbba37ddd8ebab1f4e099656555263fa024cbee91d6845d75963751 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | 73fb5d52206b897cfa258d7910db4ff446b099db | sha256:9386d862c0fa94cee521333f1e6fca494a5bb09ccadd93213d5f9508e8eda6e4 |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | a855439135b2c094d9b0f863602c45aebeb688da | sha256:ecaed42d7a5edb9b29827550d56a661fcd42fee4144395ec50509d234e83f268 |
| plugins/sb-agent-skills/agents/osr-verify.md | e9c6a19ce88e714183e965169bc2b350d5fd95b6 | sha256:4557c727e2e88520f04c65fd5f41822bbef9e23473d27507c714a184d520a40c |
| plugins/sb-agent-skills/agents/review-lint.md | a2f605154f985734e597ccc14589f40be714569a | sha256:af344eefd3a052e53f780861e2906029796579a7dbc3044bea2e18c0766e1c95 |
| plugins/sb-agent-skills/codex-agents/review-lint.toml | 59c74385c1dbbca041f2342f816c2ad4e2f09a6f | sha256:d72133117cb06e5d7d18d22a9e685e92b7727f82943e6286adbee878f1235ca6 |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml | d581a8c482c08eb13f95a73405a49cbe459456ee | sha256:6f0ae8b17dc80140aff9409d2a11e886fac05b7d965f336a0a0d2dfefd722af4 |
| plugins/sb-agent-skills/skills/house-rules/SKILL.md | d05599430cb93e83c9829ea28e2345a9daeea5a2 | sha256:b96b530b9abe85db6f890ce8a90b4010a155d10adc350ef3033edc538683c15b |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | e6d94f7680e0a34e6a7c5695957e8acebb4bb7d7 | sha256:e8d83df57e7824344ad2877d9b811d103867497f1349aa11ebd7663814e2e851 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py | c4510354a01e373cb36b9b928268b646baf8b47d | sha256:c059f12671b4cffd24b17a810938d72617e70bb8f0f95b7f32a2b8679b66ecb7 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 83f8fb49363e55972e98b1cb3491fef91f12242e | sha256:de7cf3aa16b6301288b941797c5f8617429411d5a0a163fa663d0106dfaa6d72 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json | 809a71bc6052dc2c85cc02c9dd59fe9471c72323 | sha256:1dbb144485c9d5bb94314573976348bd282a1929f9cc018a613a413da924376c |
| plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py | 300093cab503b2fed10239f58f63a730a03d0d90 | sha256:914098e99ea00b16a3d93f691f0bec254ed29dce642c53bcab0e76c4a8c39c98 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py | 2b58f2a5688acf085fc7acee046ab6cda204aab3 | sha256:4690649c72136ea06eefba33ae67974baad1b8b14d2ea31230859d2879ee6839 |
| plugins/sb-agent-skills/skills/review-lint/SKILL.md | c640192b308ca4b222c2c5c27eed90c2f0441d42 | sha256:d8c11d391c9e6050b97fd4f61de31dbb10a3b6629ae29e7996fcff9848a23a47 |
| plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py | 666ba8411d0b33c9ee679ca14f8dfa42f7f93c5c | sha256:08089ffec17e607729ba7d33355ad6700bcb65790069ea94f38094d2c2e18f6d |
| scripts/eval_cases.py | 5d2f8e9971504c73b213cd6beb80b26db3dfb87e | sha256:4402b0785053464c798de8e4dd427b8bc4b0cae510cdb08e526634ec42a1a751 |
| tests/fixtures/evals/bin/osr_plan_fixture.py | c67587a5bae449392fafbdc602e80fb319c4a8d7 | sha256:c43c8fc8e0b9aa66eb4eec783721efc757ff0d0ae333933b5a3a25712fdd5fa2 |
| tests/fixtures/review-lint/bats/doc-text-test.green.diff | 1b682a7745e038c98b13864ff44bae2c3fc9aac1 | sha256:2caf46528c041ffdd8c58341ce41d6f87008570399f4221750f71a2b72692f6e |
| tests/fixtures/review-lint/bats/doc-text-test.red.diff | 5273470020931be3f87f1f7eba6385c94fa46314 | sha256:33fa517de641a5ac8353933ffc34e9f64345a9938cea59627d3ae9109a1db645 |
| tests/fixtures/review-lint/bats/test-of-test.green.diff | 1e973a31574d4ac005d8239477e9d6c8afc064de | sha256:0500e72e10cf8b55b88f133d3b7d554260e36e7daf498057efc0093b0f2f3e96 |
| tests/fixtures/review-lint/bats/test-of-test.red.diff | 9811ea0daee461027572b62cf4915ee0e7542409 | sha256:75e5365c23102be72bdbf4e32578ef1064ecb5475ea7701139dd50ea37fbb69a |
| tests/fixtures/review-lint/go/doc-text-test.green.diff | 91a1cd747aea905176c66e8fb540c2d54702ff56 | sha256:53de214d80b765e6b5590af1a4a8542403d52f72f7d626e44a3296f163fe87f0 |
| tests/fixtures/review-lint/go/doc-text-test.red.diff | 6de8b27dda5f034d0cbb07d92a940d984175e268 | sha256:cc0e899a315b22813bc1e8edb7473910a13dc82c13fd61eeebd3353e144b8dd4 |
| tests/fixtures/review-lint/go/test-of-test.green.diff | b7b957d56bdafbe83feaeab056c15ef782e6bd3e | sha256:e6017eacd4d9b4c237cebe5c8e84478b623850a64b99fd7bc25cb69de7c34d3d |
| tests/fixtures/review-lint/go/test-of-test.red.diff | 6dcd835898fee1f276f6802c3bec7b1ec4a10989 | sha256:3ee8b76329c42dbbbad05af296b4ab8336a32978368db3366d33cec2814558e2 |
| tests/fixtures/review-lint/python/doc-text-test.green.diff | 4be80f28944b07955c650762cb19fbf45ad22442 | sha256:75bec50ec8ba658572dbfcabd60abb24c73ae8b0260c3f2a174c440b56b1b0ed |
| tests/fixtures/review-lint/python/doc-text-test.red.diff | 88459582373685565195614c24bbafe2e54965b2 | sha256:6928389476be2f7d444049b213e7e827ce1f7f2657700304d6970137217ff72e |
| tests/fixtures/review-lint/python/test-of-test.green.diff | 4c4c3cbec63f7862dfcea8c1ad8300e74e879e03 | sha256:e168a0a3de5fc14401a7f331b4af541f086a5c16c6128d579659715830b4db4b |
| tests/fixtures/review-lint/python/test-of-test.red.diff | ab8ba945bd220d9ff3c21a5c85559f52f73943d1 | sha256:dea73ec8308ccaa0870daf6076b970f92f2b85f78244caad1e051962a50df578 |
| tests/fixtures/review-lint/rust/doc-text-test.green.diff | a18b4c2a5b8182fe944d7f71ff7309e639cd7a0f | sha256:5d9f39a7dde26b7709b7adb64967a376f0293fff7990ff188eed4d5d2344b0e1 |
| tests/fixtures/review-lint/rust/doc-text-test.red.diff | 8a2c04d1716ec3fdac5eca712c8ac01e92f768ad | sha256:690c9946ea7f167d287eea7f920253e2c71af75e50b11aeb91b508e94b9b404e |
| tests/fixtures/review-lint/rust/test-of-test.green.diff | edd051b24b26be10edcfca6dba8f2c0eb4a2eb27 | sha256:0f6bba2d6ab67125c118830c5464a98301a4a3a85246d98da1ba9488b2534a95 |
| tests/fixtures/review-lint/rust/test-of-test.red.diff | 49673a70119c2346eabd1097ad7443397bde6612 | sha256:a6525fcbb765ef4b13b736cf25487ad528fb9ede44b97c2ab85b3024e65a4e0e |
| tests/fixtures/review-lint/rust/third-party-behaviour.green.diff | eb34cdfd457c270ee78ea9c4ecef2a43b7275eba | sha256:4d9f0a19bd5e1e89e906628428c9af1d004224695dc7ef07feac84d8ebf84f8a |
| tests/fixtures/review-lint/rust/third-party-behaviour.red.diff | 1745e68c9b8d92d50b138e8f759dd8df089e1dc0 | sha256:1203b0715ef7ae00617a0d56f3e17899c7bd043d7e24736a2e8f16d07faef33f |
| tests/fixtures/review-lint/typescript/doc-text-test.green.diff | d4bad22e15d063e0fba8a57d66f532bd0a209274 | sha256:36ecf448438fe3a40fe3b81746b9399be20eb2323192d156d1863ce6651d56ab |
| tests/fixtures/review-lint/typescript/doc-text-test.red.diff | 26a22fe8672562a2f5f531ac78f3a629a2ae34f1 | sha256:1031b4344310b29810d2cbd477922b48f461a3800bff8066d048b1142274dd31 |
| tests/fixtures/review-lint/typescript/test-of-test.green.diff | af2ffea252f1b4d52069908a548abb773f2f577e | sha256:c427db097c3b8a4e4b7bcb3acecf612e3e32117e659dd0fc86e7884c68c38e84 |
| tests/fixtures/review-lint/typescript/test-of-test.red.diff | 57526ad199ad3028bc5558ca13fafeec455b0a27 | sha256:dc3846b9b581c38d74599fe85d86a5f4cede991b5fa6c6e354f2d7f7c34eea0c |
| tests/test_eval_cases.py | d9151330c33415fc2569584e222383d1b16cbeb4 | sha256:eec6bc936dd3e5eeb4aa86e8a03b5ce9aba76ae0a077e3d1c1ee290e047914d4 |
| tests/test_openspec_review.py | 621288b1c4c5793e2cf661a6f45a1aae3de2c30e | sha256:cc990cd2a1eff9d629c69b259fb54c60ab14ccbab4832573605acc12f8c7dbbf |
| tests/test_review_lint.py | ff3757ed2b0d72e39c73b2887a521c9d542f9cc7 | sha256:cf9e37414a7caae9f9cb7c9303c5ba8fed527a8973acf54a41749473867af14d |
| tests/test_spec_check.py | a7b943c579aa5de786a74f8a7a2e728f4fc2b5cb | sha256:a3587e1e36527e455d27a407fa671517f8d3813316cf552e7e9b6ffd381e5304 |
| tests/test_suite_agents.py | c561edaa673f49793a78b77f29f74b42b1a26a49 | sha256:31e269344ef3af3c2a60fce523986463cd0e89644a05f4d11536cf4771d0d712 |

## Plan review (2026-12-15)

Verdict approve at head 75c6003078ed84ff03813823c904bb03288fee66.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
