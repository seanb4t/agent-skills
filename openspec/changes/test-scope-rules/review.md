---
verdict: approve
phase: plan
reviewed_at: 2026-12-15T15:15:27+00:00
head: 75c6003078ed84ff03813823c904bb03288fee66
round: 4
next_id: 27
lenses:
  spec-lint: ok
  plan-approach: ok
  plan-fit: ok
  plan-edges: ok
  verify: not-applicable
  second-opinion: not-applicable
---
# Review

## Questions

None.

## Intent

| item | source | requirements |
|---|---|---|
| stop agents from writing Tests for tests (a test that asserts on another test, a fixture, a grader or a test helper) | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| stop agents from writing Tests for things the repo/change/software does not own (third-party tools, libraries, the OS, GitHub, OpenSpec itself, a file another repository owns) | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| stop agents from writing Tests that a static document contains text (asserting a SKILL.md, README, spec or config contains a phrase) | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| dev-time rules: guidance an agent sees while it writes the proposal, specs, tasks and code | goal | none |
| review-time verification: the reviews catch a violation and fail it | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| the skills/config we provide from this repo make sure other repos don't do this | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| require that an agent verify the presence of static file content as part of a review/validation, but reject tests that do the same | goal | A read check is a verification of a task; Each task names the requirements it covers and its verification; The verify pass reads each read check; A document item maps to the tasks that hold its read checks; The plan pass checks the proposal's intent; The verify pass checks that each new test can fail; The edges reviewer reports a planned test that is out of scope |
| A change to the text of a document gets a read check, and no test. A read check is a line of a task: `Verify by a read of`, the path of the document, and the statement that the document must make. `spec_check.py` accepts a read check as the verification of a task. | what-changes | A read check is a verification of a task; Each task names the requirements it covers and its verification |
| `osr-verify` reads the document of each read check once, in the implementation review. If the document does not make the statement, it reports the new category `unstated-document`, a `blocker`. The check is a judgement of meaning, not a search for a phrase. | what-changes | The verify pass reads each read check |
| `osr-plan-approach` maps an item of the proposal that only changes a document to the tasks that hold its read checks. Such an item no longer needs a requirement. | what-changes | A document item maps to the tasks that hold its read checks; The plan pass checks the proposal's intent |
| The `sb additions` of the schema `spec-driven-reviewed` carry the rule to the agent that writes each artifact. The `proposal` and `specs` additions say that a requirement states a behavior of the product, and never what a document says. The `tasks` and `design` additions say which tests are out of scope, and the `tasks` addition gives the form of a read check. The `apply` addition says both to the agent that writes the code. A repository gets these texts with the schema, with no edit of its `openspec/config.yaml`. | what-changes | none |
| The house rule `Tests test our code` names the three kinds. | what-changes | none |
| `osr-plan-edges` reports a plan that asks for an out-of-scope test, with the new category `out-of-scope-test`. The category covers three things. One is a scenario that only a read of a document can decide. One is a planned test of a fixture or a helper. One is a planned test of a tool that the repository does not own. Its findings no longer ask for a test of such a scenario. | what-changes | The edges reviewer reports a planned test that is out of scope |
| `osr-verify` is the one reviewer that fails a test that landed. Its category `not-our-code` also covers a test of document text, and it becomes a `blocker`. **BREAKING**: the exception for a test that pins outside behavior goes away. | what-changes | The verify pass checks that each new test can fail |
| `review_lint.py` adds two nominations, `test-of-test` and `doc-text-test`, beside `third-party-behaviour`. They change no exit status. They cover a branch that has no OpenSpec change, for tests in Python, Go, Rust, JavaScript, TypeScript and bats. | what-changes | Nominations are separate from gates |
| Eval cases cover the new judgement of `osr-verify`, of `osr-plan-edges` and of `osr-plan-approach`. For each new category, one case holds a thing that the agent must raise, and one holds a thing that it must not raise. | what-changes | The verify pass reads each read check; The edges reviewer reports a planned test that is out of scope; A document item maps to the tasks that hold its read checks; The verify pass checks that each new test can fail |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

## Repeats

None.

## Accepted

| id | severity | disposition | reason | ticket |
|---|---|---|---|---|
| R-1 | blocker | accepted | A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed checker cannot record a task in the intent list until D7 lands. |  |
| R-2 | blocker | accepted | A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed checker cannot record a task in the intent list until D7 lands. |  |

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 2053ba22f3d247bc0bdade55485113c8d0d7a5b9 | 8119b9cfe6119fc216c8ec5f41658af83e5f81aaaff1e9f09c6293c4f029c4d9 | fd00d77a8eff | changes-requested | 15 | 0 | 0 | 0 |  |
| 2 | plan | check | cae2aeb89cda6579a71aeb53ecce8e0624243de1 | 85a1b24a6001bf1d91e626377f81a55fa7c5617b6c1931898ea8c0c5b63afc9d | faf6713b873d | approve | 0 | 0 | 0 | 0 |  |
| 3 | plan | pass | b8ac5410c709967f3312031323650345ccc066e1 | 85a1b24a6001bf1d91e626377f81a55fa7c5617b6c1931898ea8c0c5b63afc9d | faf6713b873d | changes-requested | 11 | 0 | 0 | 13 | the read check and the Rust lint forms were added after the pass of round 1 |
| 4 | plan | check | 75c6003078ed84ff03813823c904bb03288fee66 | 1fa20ff72d6a55af1af3ad99b4d4e6f653ba0813b3601e163ac687b6c4d27177 | 4f11b69470d8 | approve | 0 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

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
| R-16 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A read check of a path that does not exist"],"**WHEN** a read check names `docs/export.md`, and no such file exists at `head`"] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | The scenario of a read check whose path does not exist has no covering step. Task 1.2 plans only the README that fails the statement and the README that makes it in other words. The read check of task 2.4 does not name a missing file. |
| R-17 | 3 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",[".openspec.yaml","goal"],"Tests that a static document contains text (asserting a SKILL.md, README, spec or config"] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | D4 allows any test of a file that the code reads at run time, so a test that asserts that the configuration holds a phrase passes osr-verify and osr-plan-edges. The goal names exactly that test as out of scope. |
| R-18 | 3 | 3 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A document item with a read check"],"**THEN** the intent entry of that item holds no requirement and names task `2.3`"] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | The osr-plan-approach case for a document item with a read check is a must-not-raise case. Per D6 it gets only an absence grader and a status grader. The THEN asks that the intent entry names task 2.3 and holds no requirement. An agent that leaves the item out of `intent` passes both graders. |
| R-19 | 3 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: A document item maps to the tasks that hold its read checks"],"`handoff_check.py` SHALL accept an intent entry with no requirement if each task that it names holds a read check in `tasks.md`."] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | Task 2.2 tests only the refusal side of the new intent rule. No planned test passes an entry with no requirement whose named tasks all hold read checks, so a rule that never accepts such an entry passes every planned test. The cases of a mix of tasks, an absent task number and an empty tasks list are untested too. |
| R-20 | 3 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/spec-contract/spec.md","Requirement: A read check is a verification of a task"],"`spec_check.py` SHALL refuse a read check with no statement."] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | The refusal of a read check with no statement is tested only with no colon and no command. Other edges are untested. The verify rule slices the body up to the Covers group, so the slice keeps the word Covers:. A pattern that takes any text after the colon then reads `README.md`: Covers: none as a statement. A read check that lacks a statement and sits beside a `Verify with` command, or that follows a valid read check, is also untested. |
| R-21 | 3 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Reuse"],"and uses its `TASK_LINE`."] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | D2 builds task_read_checks on TASK_LINE, which matches one physical line. spec_check.py joins indented continuation lines and tests a `Verify with` on one. A read check on a continuation line then passes spec_check. The intent rule of handoff_check.py misses it, or spec_check misses it if it calls the new function. Probe: task_verify_commands, which has the same form, dropped the continuation-line command and returned README.md from a read check. |
| R-22 | 3 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`read_text`, and `open(` with no mode or with a mode that starts with `r`"] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | D5 makes Python `open(` a read form only with no mode or a mode that starts with r. Only the write side has a scenario, and the one Python read scenario uses read_text. An implementation that drops open( passes every planned test. So does one that takes `encoding=` for a mode, or that misses `mode='w'`. |
| R-23 | 3 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`TOOL_RUN` gains the Rust shape `Command::new(`, so `third-party-behaviour` reads Rust tests too."] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  |  | D5 adds the Rust shape Command::new( to TOOL_RUN for third-party-behaviour, and it applies the in-source test-attribute rule to all three nominations. Task 4.1 plans fixtures and tests only for the two new nominations. Probe: today review_lint.py nominates nothing for Command::new("terraform") with an assert, in tests/cli.rs or in a #[cfg(test)] hunk of src/lib.rs. |
| R-24 | 3 | 3 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"It is a process start in one of the call shapes of `TOOL_RUN`, with a runner name on the same line."] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  | severity? should-fix 0.63 | D5 matches a test-runner start through the call shapes of TOOL_RUN, whose first element is a quoted string. Python tests usually start pytest as subprocess.run([sys.executable, '-m', 'pytest', ...]). That shape has no quoted first element. Probe: today TOOL_RUN matches nothing on that line. Not covered does not list it. |
| R-25 | 3 | 3 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"A test attribute is `#[test]`, `#[cfg(test)]` or an attribute that ends in `::test]`."] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  | severity? should-fix 0.65 | The Rust test-attribute rule has unlisted edges, and Not covered names none of them. #[tokio::test(flavor = "multi_thread")] does not end in ::test]. #[cfg(not(test))] marks code that is not a test. A #[test] on an unchanged context line of the hunk may or may not count. |
| R-26 | 3 | 3 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`cat`, `grep`, `rg`, `head` or `tail` as a command word"] | fixed | 428381b6fbeac687b9079a4c5f070b5e4442d1be | 3 |  | severity? should-fix 0.85 | In bats, the common read idiom is `run cat README.md` or `run grep -q x README.md`, where `run` is the first word. A rule that takes cat or grep only as the first command word misses it. The same holds for "$(cat README.md)". The lint already knows the bats run prefix, and Not covered does not list these forms. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/test-scope-rules/.openspec.yaml | 7848f26c6212d36b5a7cead6be2039f02f49a1f5 |  |
| openspec/changes/test-scope-rules/clarify.md | b815050418db0581323003fd1c9aec2bd6719cc7 |  |
| openspec/changes/test-scope-rules/design.md | 1f4dfe567dd88b8ae3017d0c9e5bced93b6e376a |  |
| openspec/changes/test-scope-rules/proposal.md | 69618988f738a92186ac7f5c20fdd99a6c9de67b |  |
| openspec/changes/test-scope-rules/specs/openspec-review/spec.md | 1cbdd0874566b75a3be786a5b87c0fa22aad19de |  |
| openspec/changes/test-scope-rules/specs/review-lint/spec.md | cc16cae6e0bc461bf84187b05fa5b85b66156eee |  |
| openspec/changes/test-scope-rules/specs/spec-contract/spec.md | 9e2f725e9a43894b434910637ccfe3e7ba4c6f2a |  |
| openspec/changes/test-scope-rules/tasks.md | sha256:41ab3a35f6c53790f4c46a29c2b8ecbaf8e99c6ed760ac63cfe5e29a35e07952 |  |
