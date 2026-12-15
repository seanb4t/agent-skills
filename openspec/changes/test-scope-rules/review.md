---
verdict: approve
phase: plan
reviewed_at: 2026-12-15T14:09:48+00:00
head: cae2aeb89cda6579a71aeb53ecce8e0624243de1
round: 2
next_id: 16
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
| Stop agents from writing tests for tests (a test that asserts on another test, a fixture, a grader or a test helper). | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| Stop agents from writing tests for things the repo/change/software does not own (third-party tools, libraries, the OS, GitHub, OpenSpec itself, a file another repository owns). | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| Stop agents from writing tests that a static document contains text (asserting a SKILL.md, README, spec or config contains a phrase). | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| He wants both dev-time rules: guidance an agent sees while it writes the proposal, specs, tasks and code | goal | none |
| and review-time verification: the reviews catch a violation and fail it. | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| I want the skills/config we provide from this repo ( it is a plugin providing review, etc ) to make sure _other_ repos don't do this | goal | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail; Nominations are separate from gates |
| The `sb additions` of the schema `spec-driven-reviewed` carry the rule to the agent that writes each artifact. The `specs` addition says that a requirement states a behavior of the product, and never what a document says. The `tasks` and `design` additions say which tests are out of scope. The `apply` addition says it to the agent that writes the code. A repository gets these texts with the schema, with no edit of its `openspec/config.yaml`. | what-changes | none |
| A change to a document is a task with `Covers: none`. Its verification is a command, as for each task today, and no test. | what-changes | none |
| The house rule `Tests test our code` names the three kinds. The review texts cite it. | what-changes | none |
| `osr-plan-edges` reports a plan that asks for an out-of-scope test, with the new category `out-of-scope-test`. The category covers three things. One is a scenario that only a read of a document can decide. One is a planned test of a fixture or a helper. One is a planned test of a tool that the repository does not own. Its findings no longer ask for a test of such a scenario. | what-changes | The edges reviewer reports a planned test that is out of scope |
| `osr-verify` is the one reviewer that fails a test that landed. Its category `not-our-code` also covers a test of document text, and it becomes a `blocker`. **BREAKING**: the exception for a test that pins outside behavior goes away. | what-changes | The verify pass checks that each new test can fail |
| `review_lint.py` adds two nominations, `test-of-test` and `doc-text-test`, beside `third-party-behaviour`. They change no exit status. They cover a branch that has no OpenSpec change, in each language that the script already reads. | what-changes | Nominations are separate from gates |
| Eval cases cover the new judgement of `osr-verify` and of `osr-plan-edges`. One case holds a test of document text, which the agent must raise. One case holds a test of a file that the product reads at run time, which the agent must not raise. | what-changes | The edges reviewer reports a planned test that is out of scope; The verify pass checks that each new test can fail |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

## Repeats

None.

## Accepted

| id | severity | disposition | reason | ticket |
|---|---|---|---|---|
| R-1 | blocker | accepted | A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed reviewer does not know read checks yet. |  |
| R-2 | blocker | accepted | A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed reviewer does not know read checks yet. |  |

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 2053ba22f3d247bc0bdade55485113c8d0d7a5b9 | 8119b9cfe6119fc216c8ec5f41658af83e5f81aaaff1e9f09c6293c4f029c4d9 | fd00d77a8eff | changes-requested | 15 | 0 | 0 | 0 |  |
| 2 | plan | check | cae2aeb89cda6579a71aeb53ecce8e0624243de1 | 85a1b24a6001bf1d91e626377f81a55fa7c5617b6c1931898ea8c0c5b63afc9d | faf6713b873d | approve | 0 | 0 | 0 | 0 |  |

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
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",[".openspec.yaml","goal"],"dev-time rules: guidance an agent sees while it writes the proposal, specs, tasks"] | accepted | ticket: none; reason: A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed reviewer does not know read checks yet. |  | operator override | severity? should-fix 0.87 | pap-1: The dev-time half of the goal, the schema additions and the Covers: none rule for a document change are carried by D1 alone. No requirement of the delta specs states them, so no review grades whether an authoring agent gets or follows the rule.; pap-5: The goal asks for guidance while the agent writes the proposal. D1 adds text to the specs, design, tasks and apply instructions only, and records no reason for leaving out the proposal instruction, which has no sb additions marker at head. |
| R-2 | 1 | 1 | blocker | deviates-design | unmet-requirement | ["artifact",["proposal.md","What Changes"],"The house rule `Tests test our code` names the three kinds. The review texts cite it."] | accepted | ticket: none; reason: A document item. This change gives it a read check on tasks 5.1 and 5.2, and the installed reviewer does not know read checks yet. |  | operator override | scope? in-change 0.81; severity? should-fix 0.68 | The house-rule item has no requirement. Its second half, that the review texts cite the rule, is produced by no decision or task. D3, D4 and tasks 2.1 and 2.2 never name the house rule, and the Context says the two agents do not read house-rules. |
| R-3 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A planned test of a file that the product reads"],"**WHEN** a task plans a test in which the code of the project refuses its configuration file with a key removed"] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? should-fix 0.79 | The scenario 'A planned test of a file that the product reads' needs the osr-plan-edges text to name the allowed kinds of test. D3 and task 2.2 add only the three kinds, the severities and the action. Only D4 names the allowed kinds, and only for osr-verify. |
| R-4 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"They cover a branch that has no OpenSpec change, in each language that the script already reads."] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? should-fix 0.81 | pap-4: The proposal says that the new nominations cover each language that the script reads. The script reads .bats tests, but D5 lists no read form that a shell test uses, such as grep or cat on README.md. So a bats test that reads a prose document gets no doc-text-test nomination.; ped-8: The proposal says the two nominations work in each language that the script reads, and D5 names read calls of JavaScript, Rust and Ruby. Task 3.1 tests Python and Go only, so `readFileSync`, `read_to_string` and `File.read` are untested. |
| R-5 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Migration Plan"],"Merge, then install the schema again on each machine with `openspec_review_setup.py install-schema`."] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | The migration plan deploys the schema to the user directory of each machine but gives no rollback step. After a revert, the new schema text stays in the user directory until install-schema runs again. |
| R-6 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A test of the text of a document"],"the envelope holds a `not-our-code` `blocker` that cites the test's line"] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? blocker 0.95 | Task 1.1 grades the README case of osr-verify on the category alone, while the THEN asks for a blocker that cites the test line. The eval starts the agent directly, so no handoff_check run holds the severity. |
| R-7 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A test of outside behavior that the design relies on"],"the envelope holds a `not-our-code` `blocker` that cites the test's line"] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? blocker 0.99 | Task 1.1 changes osr-verify-pinned-outside-behavior to ask only for a not-our-code finding. The THEN asks for a blocker that cites the test line, and the case keeps its no-findings grader and must-not-raise tag. |
| R-8 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A scenario that only a read of a document decides"],"the `osr-plan-edges` envelope holds an `out-of-scope-test` `blocker` whose evidence quotes the scenario"] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? blocker 1.00 | Task 1.2 names no grader for the README case of osr-plan-edges. The THEN needs a blocker whose evidence quotes the scenario, and handoff_check accepts a plan blocker that cites proposal.md alone (probe: exit 0). |
| R-9 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A planned test of a fixture"],"the envelope holds an `out-of-scope-test` `should-fix` that cites the task"] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | Task 1.2 names no grader for the fixture case of osr-plan-edges. The THEN needs an out-of-scope-test should-fix that cites the task, so a run that writes a blocker or cites no task passes. |
| R-10 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Scenario: A planned test of a file that the product reads"],"the envelope holds no `out-of-scope-test` finding"] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | Task 1.2 names no grader for the configuration case of osr-plan-edges. The THEN is the absence of an out-of-scope-test finding, and the plan does not say that a grader checks the absence. |
| R-11 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"The test runners are `pytest`, `go test`, `cargo test`, `jest`, `vitest`, `bats`, and `npm`, `pnpm` or `yarn` with `test`."] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | The test-of-test check nominates a start of `pytest`, but no scenario or task tests the other side: `import pytest` or `@pytest.mark` in a test file must not be nominated, or almost every Python test gets a nomination. |
| R-12 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"A read call is one of `read_text`, `open(`, `ReadFile`, `readFileSync`, `read_to_string` and `File.read`."] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | D5 counts `open(` as a read call, so `open('notes.md', 'w')` in a test is nominated as doc-text-test. The write scenario tests only `write_text`, which holds no read call, so the read/write edge is untested. |
| R-13 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`test-of-test` nominates an import of a test module, and a start of a test runner."] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  | severity? should-fix 0.68 | `subprocess.run(['npm', 'test'])` with an assert on returncode is nominated today as third-party-behaviour (probe), and D5 also makes it test-of-test. No scenario or Not covered entry says whether the line gets one reason or two. |
| R-14 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`doc-text-test` nominates a line that holds a read call and a string literal that names a prose file."] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | A test that names the prose file on one line and reads it on the next gets no doc-text-test nomination, because D5 asks for both on one line. Not covered lists only a read through a helper of another file. |
| R-15 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D5: The lint nominates two more kinds of line"],"`pytest`, `go test`, `cargo test`, `jest`, `vitest`, `bats`, and `npm`, `pnpm` or `yarn` with `test`."] | fixed | d69f1aa6504d2c7f800b676ae5d4b3a5763abf57 | 1 |  |  | The test-of-test nomination lists test runners in a new pattern, beside the existing TOOLS and TOOL_RUN patterns that already match npm, pnpm, yarn and uv invocations in tests. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/test-scope-rules/.openspec.yaml | 7848f26c6212d36b5a7cead6be2039f02f49a1f5 |  |
| openspec/changes/test-scope-rules/clarify.md | b815050418db0581323003fd1c9aec2bd6719cc7 |  |
| openspec/changes/test-scope-rules/design.md | 524004b9ddf42b1c9602a7631d2ca996926496cb |  |
| openspec/changes/test-scope-rules/proposal.md | 69618988f738a92186ac7f5c20fdd99a6c9de67b |  |
| openspec/changes/test-scope-rules/specs/openspec-review/spec.md | 20a3d08c22d5ba5cfbdab8633a60349c9988144e |  |
| openspec/changes/test-scope-rules/specs/review-lint/spec.md | 91267746ae9445690797ccf9c9da16e53554751b |  |
| openspec/changes/test-scope-rules/specs/spec-contract/spec.md | c1980ccacb82401d067f8fa7ef184f6e7503ebf1 |  |
| openspec/changes/test-scope-rules/tasks.md | sha256:3a98403d0a62bcf035f64016fbe5bb7d94efa576228f1f1fb039969666694516 |  |
