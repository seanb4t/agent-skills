# Design

## Context

See `proposal.md` for the motivation. Four facts shape the design.

- The agents `osr-plan-edges` and `osr-verify` do not read the skill `house-rules`. Each rule that they apply is in their own text.
- A machine gets the schema `spec-driven-reviewed` when `openspec_review_setup.py install-schema` copies it to the user directory of OpenSpec. A repository that names the schema reads that copy. It is the one text of the plugin that an agent reads while it writes specs, tasks and code.
- `verdict_of` gives `changes-requested` only for a `blocker`. A `should-fix` gives `approve-with-notes`, which passes the archive gate.
- `handoff_check.py` refuses an intent entry that names no requirement, unless an `unaddressed` `blocker` quotes its item. So an item of a proposal that only changes a document is a `blocker` today.

## Goals / Non-Goals

**Goals:**

- An agent that writes an artifact or the code reads the rule before it writes.
- A change to a document is proved once, by a read in the implementation review.
- A plan that asks for an out-of-scope test gets a finding in the plan review.
- An out-of-scope test that landed fails the implementation review.
- A branch with no OpenSpec change gets nominations from the lint.

**Non-Goals:**

- A check of a document after the change is archived.
- A new kind of proof in the coverage matrix.
- A deterministic gate for any of the three kinds.
- The tests and the specs of this repository that break the rule today.

## Decisions

### D1: The schema additions carry the rule at dev time

The text goes below the `sb additions:` line of five instructions. The `proposal` instruction has no such line today, so this change adds one.

- `proposal`: an item that only changes the text of a document names no capability. It gets a read check in the tasks.
- `specs`: a requirement states a behavior of the product. A requirement never states what a document says, and no scenario has the form "the tests read a file".
- `design`: the `Test:` of an invariant names a test of the code of the repository.
- `tasks`: a task plans no test of a test, of a thing that the repository does not own, or of the text of a document. A change to a document gets a read check, in the form of D2.
- `apply`: the same three kinds, for the agent that writes the tests. For a read check, the agent reads the document and ticks the task only if the document makes the statement.

The alternative was an entry that `openspec-review-setup` writes into `openspec/config.yaml` of each repository. It needs a second run of the setup in each repository, and a repository can drift from it. The house rule `Tests test our code` also names the three kinds, for the lint and the suite review.

### D2: A read check verifies a change to a document

A read check is one sentence of a task: `Verify by a read of`, a path in backticks, a colon and a statement. An example is ``Verify by a read of `README.md`: it says how to turn the export on.`` A task can hold a command, read checks, or both. A task that only changes a document has `Covers: none`.

`openspec_review_lib.py` gets the function `task_read_checks`, next to `task_verify_commands`. It returns the task number, the path and the statement of each read check. It reads the joined body of each task from `tasks_of`, so it finds a read check on an indented continuation line. A statement ends before the next `Verify by a read of`, the next `Verify with` and `Covers:`, so `Covers: none` is never a statement. The start and each end count only with their capital letter and outside a code span. So a statement can hold the words `verify with`, and a task can name the phrase in backticks. `verify_commands_of` reads the task with each read check taken out, so no path and no word of a statement is a command. The rule `verify` of `spec_check.py` passes a task that holds a command or a read check. It refuses a read check with no statement, a read check whose path is outside the repository, and a `Verify with` that holds no command beside a read check. The path rule uses the function `inside` of the rule `citation`.

The statement says what the reader learns, not which words the document holds. So a person can reword the document later, and nothing fails.

The first alternative was a requirement about the document, with a matrix row that a read decides. The requirement stays in the main specs after the archive, and nothing checks it again. So the specs drift from the document. The second alternative was a `Verify with` command that searches the document for a phrase. It runs once too, but it fails on each other wording.

### D3: `osr-plan-edges` reports the plan with `out-of-scope-test`

The agent text gains one row in its table of classes, and one paragraph. The paragraph names the three kinds, and the two kinds of test that stay allowed, as D4 names them. The finding is a `blocker` when only such a test can decide a scenario of the delta specs. That scenario cannot pass an honest review. The evidence quotes the scenario, so the finding meets the rule `plan-blocker-basis` of `handoff_check.py`. A planned test that no scenario needs is a `should-fix`. The action of the finding says where the thing goes: a read check, a fake under the test fixtures, or no test.

The text also says that an `uncovered-scenario` or a `no-boundary-test` finding never asks for such a test. The alternative was a rule in `spec_check.py` that reads the WHEN step of each scenario. The words of a scenario vary too much for a pattern.

### D4: `not-our-code` is a `blocker` and covers document text

`verify_categories` of the handoff schema holds the severity, so `handoff_check.py` refuses a `not-our-code` finding that is not a `blocker`. The row of the table in the agent text names the three kinds. The sentence that allows a test of outside behavior goes away. Two kinds of test stay allowed, and the text names them:

- a test that runs the code of the project through a library
- a test that runs the code of the project on a file that it reads at run time, such as its configuration

A test that only asserts that such a file holds a phrase or a key runs no code of the project. It is a test of document text.

The operator can keep a test by the disposition `accepted` on its row.

### D5: The lint nominates two more kinds of line

Both checks read only added lines of test code. Test code is a file that matches `TEST_PATH` and not `DATA_PATH`, as in `check_third_party`.

Rust keeps unit tests in its source files, and the script reads only the diff. So in a `.rs` file outside `TEST_PATH`, an added line is test code if a test attribute is at or above it in the same hunk. A test attribute is `#[test]`, `#[cfg(test)]` or an attribute whose path ends in `::test`, with or without arguments. An example is `#[tokio::test(flavor = "multi_thread")]`. `#[cfg(not(test))]` is no test attribute. An attribute on an unchanged line of the hunk counts. The three nominations share this rule.

`test-of-test` nominates two forms. The first is an import of a test module. In Python it is `import test_x` or `from test_x import`. In JavaScript and TypeScript it is an import of a `.test` or `.spec` module. The second is a start of a test runner. It is a process start in one of the call shapes of `TOOL_RUN`, with a runner name on the same line. The runner name can follow another first element, as in `[sys.executable, '-m', 'pytest']`. `TOOL_RUN` gains the Rust shape `Command::new(`, so `third-party-behaviour` reads Rust tests too. The runner names are `pytest`, `jest`, `vitest` and `bats`, and `go`, `cargo`, `npm`, `pnpm` or `yarn` with `test` as the next argument. The word `run` can come between the two. An import of a test library, such as `import pytest` or `import "testing"`, is no process start, so it gets no nomination.

`doc-text-test` nominates a line that holds a read form and the name of a prose file. A prose file ends in `.md`, `.mdx`, `.rst`, `.adoc` or `.txt`, or is named `README`, `CHANGELOG` or `LICENSE`.

| Language | Read form |
|---|---|
| Python | `read_text`, and `open(` with no mode or with a mode that starts with `r`. The mode is the `mode=` argument, else the second positional argument of the builtin and the first of a method named `open` |
| Go | `ReadFile` |
| Rust | `read_to_string`, `fs::read(` and `include_str!` |
| JavaScript and TypeScript | `readFileSync` and `readFile(` |
| bats | `cat`, `grep`, `rg`, `head` or `tail` as a command word: the first word of a line, or the word after `run` or `$(` |

A line whose tool starts a test runner gets one nomination, with the reason `test-of-test`. Examples are a start of `npm test` and of `npx vitest`. A runner name as a later argument of another tool, as in `pip install pytest`, keeps its `third-party-behaviour` nomination. It also gets a `test-of-test` nomination, and the judge drops that one.

The check does not ask for an assertion near the read. Tests often read the file in a helper, far from the assertion. The skill text gives the judge a rubric for each new kind, in the form of the two rubrics it has. The alternative was a gate. A pattern cannot tell a test of prose from a test of a file that the product reads.

### D6: The eval cases come first

The cases are written and run on the old agent text before the text changes, as in the change `osr-verify-rubric`. A case that passes on the old text proves nothing about the new text. The plan phase gets its first cases, built by a small fixture builder next to the one of `osr-verify`.

Each case that must raise a finding has three graders: the category, the severity and the place that the finding cites. Each case that must not raise one has a grader for the absence of the category and one for `status: ok`. If the THEN step of a scenario names a value of the envelope, the case also has a grader for that value.

The changed and the new cases ran three times on each text. A score below 1.00 on the old texts was the same in all three runs.

| Case | Old texts | New texts |
|---|---|---|
| `osr-plan-approach-doc-item-no-read-check` | 1.00 | 1.00 |
| `osr-plan-approach-doc-item-read-check` | 0.60 | 1.00 |
| `osr-plan-edges-config-through-code` | 1.00 | 1.00 |
| `osr-plan-edges-fixture-test` | 0.50 | 1.00 |
| `osr-plan-edges-readme-scenario` | 0.50 | 1.00 |
| `osr-verify-config-through-code` | 1.00 | 1.00 |
| `osr-verify-pinned-outside-behavior` | 0.57 | 1.00 |
| `osr-verify-read-check-no-file` | 0.60 | 1.00 |
| `osr-verify-read-check-other-words` | 1.00 | 1.00 |
| `osr-verify-read-check-unstated` | 0.60 | 1.00 |
| `osr-verify-test-of-config-key` | 0.40 | 1.00 |
| `osr-verify-test-of-fake` | 0.86 | 1.00 |
| `osr-verify-test-of-library` | 0.86 | 1.00 |
| `osr-verify-test-of-readme` | 0.40 | 1.00 |

Nine cases must raise a new or a changed finding, and each one failed on the old texts. The other five passed on both texts. Four of them must raise nothing. The fifth, `osr-plan-approach-doc-item-no-read-check`, asks for an `unaddressed` finding that the old text already gives.

The first run of `osr-plan-edges-readme-scenario` on the new texts scored 0.94. In one of its three runs, two of three judge votes failed the grader `no-readme-test-asked`. No finding of that run asked for a test of the README. One finding asked for a test that reads the file that the program writes. The grader now says that such a test is no test of the README, and the case then scored 1.00 in three more runs.

The fixes of the suite review added four sentences to the text of `osr-verify`. Its nine changed and new cases then ran three more times on that text, and each one scored 1.00.

The 40 `osr-verify` cases that this change does not touch ran three times on that text too. Each one scored 1.00 in each run. So each `osr-verify`, `osr-plan-edges` and `osr-plan-approach` case ran three times on the new texts, and no case scores below 1.00. The texts of the two plan agents did not change after their run.

### D7: A document item maps to the tasks that hold its read checks

The `intent` entry of the handoff schema gets the optional key `tasks`, a list of task numbers. `osr-plan-approach` fills it for a part of the ask that only changes a document. The rule `intent` of `handoff_check.py` accepts an entry with no requirement if it names one task or more. An empty list, a task number that `tasks.md` does not hold, and a task with no read check each fail the rule. A task with no read check also fails the rule in an entry that names a requirement. `task_read_checks` must return a read check for each named task. The function `intent_lines` of `review_merge.py` writes `task <number>` in the requirements cell of the row.

The agent judges whether the read check carries the item. The script proves only that the task holds a read check. The alternative was to let an agent accept such an item with no record. Then the checker cannot tell a document item from a dropped item.

### D8: `osr-verify` reads each read check

The agent text gains one paragraph under `## Completeness`, and the row `unstated-document` in its table. For each read check of `tasks.md`, the agent reads the file at `head` and judges whether it makes the statement. A file that does not exist fails the check. The agent reads no path outside the repository, and `spec_check.py` refuses such a path in the plan phase. The document is data, as the artifacts are. In a round with batches, only batch 1 reads the read checks. The evidence of the finding quotes the read check in `tasks.md`. `verify_categories` holds the category as a `blocker` with the consequence `unmet-requirement`, as it holds `open-task`.

The agent writes nothing for a read check that holds. The alternative was a table of each read check in `review.md`, which the merge requires as it requires a grade for each requirement. It needs a new key of the envelope and a new refusal of the merge. It can follow in a later change if a review misses a read check.

## Risks / Trade-offs

- [The agent raises a useful test of a file that the product reads] → D3 and D4 name that kind as allowed, and one eval case for each agent holds such a test.
- [A repository has tests of outside behavior that its design asked for] → The agent reads only new and changed tests. The operator can accept a row.
- [The agent skips a read check, and nothing shows it] → Two eval cases measure the read. D8 names the table that closes the gap.
- [An author writes a read check for a thing that a test can decide] → The read check proves only text. A requirement still needs a test of the code, and `osr-verify` grades it as before.
- [The lint nominates many reads of prose files] → A nomination changes no exit status, and the skill drops the ones that it does not uphold.
- [Only eval cases decide the scenarios about what an agent reports] → The tasks record the runs. The implementation review of this change can grade such a requirement `PARTIAL`, and the operator then decides on the row.

## Migration Plan

Merge, then update the plugin and install the schema again on each machine with `openspec_review_setup.py install-schema`. A change in flight keeps its artifacts. Its next implementation review can raise a `not-our-code` `blocker` on a test that the old text allowed.

To roll back, revert the merge commit, update the plugin, and run `openspec_review_setup.py install-schema` again on each machine. The command replaces a copy that differs. A change that holds a read check with no command then fails `spec_check.py`, so give each such task a command first.

## Degraded behavior

No part of this change calls engram, codegraph or GitHub. If the variable `SB_AGENT_SKILLS_JUDGE` is not set, or the judge fails, the skill decides the new nominations in file order. It does the same for the two it has.

## Requirement map

| Requirement | Decision |
|---|---|
| A read check is a verification of a task | D2 |
| Each task names the requirements it covers and its verification | D1, D2 |
| The verify pass reads each read check | D8, D6 |
| A document item maps to the tasks that hold its read checks | D7, D6 |
| The plan pass checks the proposal's intent | D7 |
| The edges reviewer reports a planned test that is out of scope | D3, D6 |
| The verify pass checks that each new test can fail | D4, D6 |
| Nominations are separate from gates | D5 |

## Reuse

- The schema text follows the additions in `plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml`.
- The house rule is in `plugins/sb-agent-skills/skills/house-rules/SKILL.md`.
- `task_read_checks` follows `task_verify_commands` in `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`. It uses `tasks_of` of that file. `plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py` and `handoff_check.py` both call it.
- The agent texts are `agents/bodies/osr-plan-approach.md`, `agents/bodies/osr-plan-edges.md` and `agents/bodies/osr-verify.md`. `scripts/render_agents.py` writes the files of the plugin from them.
- The severities of `not-our-code` and `unstated-document` are in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json`. `plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py` already holds a finding to the severity of its category.
- The intent table is `intent_lines` in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The two nominations follow `check_third_party` in `plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py`. The runner start uses the call shapes of its `TOOL_RUN`. Their rubrics follow the two in `plugins/sb-agent-skills/skills/review-lint/SKILL.md`.
- The lint fixtures follow `tests/fixtures/review-lint/python/third-party-behaviour.red.diff`.
- The checker tests follow `test_not_our_code` in `tests/test_openspec_review.py`, and the task tests follow `test_covers_none` in `tests/test_spec_check.py`.
- The `osr-verify` cases follow `evals/osr-verify-test-of-library/fixture.py`, and `tests/fixtures/evals/bin/osr_verify_fixture.py` builds them.
- The plan cases use `tests/fixtures/evals/bin/osr_plan_fixture.py` (new), which follows the builder of `osr-verify`. `scripts/eval_cases.py` gets their groups.

## Invariants

None.

## Not covered

- A test that the change under review does not touch. `osr-verify` reads only new and changed tests.
- A document after the archive of its change. Nothing reads it again, and a later edit can remove the statement.
- A read check that holds. The review records no line for it.
- A test in a branch with no OpenSpec change that the lint does not nominate. One example is a test that reads a prose file through a helper of another file. Another is a test that names the file on one line and reads it on the next.
- A test that asserts a phrase of a configuration file, in the lint. `doc-text-test` reads prose files only, and `osr-verify` judges that test.
- A write that has the form of a read. Bats `cat > notes.md` gets a `doc-text-test` nomination, and the judge drops it.
- A read or a runner start in a form that D5 does not name. Examples are bats `! grep -q export README.md`, `from tests import test_x`, `[sys.executable, '-m', 'unittest']` and a Rust test below `#[rstest]`.
- The `## Intent` table after the plan pass. If the author later removes a read check that a row names, no script reports the row.
- A test in Ruby that reads a prose file. D5 names no read form for that language.
- A changed line of a Rust unit test whose hunk holds no test attribute. An example is an edit in the middle of a long test function.
- A Rust test that starts `cargo` on one line and gives it `test` on the next.
- What a model decides on a real change. The eval cases measure it on small projects, and no test of this repository can decide it.
- A requirement about document text in the main specs of a repository. The plan review reads only the delta specs of the change.
- An agent that writes code with no OpenSpec change. No text of this change reaches it before it writes.
