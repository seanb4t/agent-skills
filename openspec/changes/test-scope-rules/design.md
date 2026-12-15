# Design

## Context

See `proposal.md` for the motivation. Three facts shape the design.

- The agents `osr-plan-edges` and `osr-verify` do not read the skill `house-rules`. Each rule that they apply is in their own text.
- A repository gets the schema `spec-driven-reviewed` when the plugin installs it. The schema is the one text of the plugin that an agent reads while it writes specs, tasks and code.
- `verdict_of` gives `changes-requested` only for a `blocker`. A `should-fix` gives `approve-with-notes`, which passes the archive gate.

## Goals / Non-Goals

**Goals:**

- An agent that writes an artifact or the code reads the rule before it writes.
- A plan that asks for an out-of-scope test gets a finding in the plan review.
- An out-of-scope test that landed fails the implementation review.
- A branch with no OpenSpec change gets nominations from the lint.

**Non-Goals:**

- A new kind of proof in the coverage matrix.
- A deterministic gate for any of the three kinds.
- The tests and the specs of this repository that break the rule today.

## Decisions

### D1: The schema additions carry the rule at dev time

The text goes below the `sb additions:` line of the `specs`, `design`, `tasks` and `apply` instructions.

- `specs`: a requirement states a behavior of the product. A requirement never states what a document says, and no scenario has the form "the tests read a file".
- `design`: the `Test:` of an invariant names a test of the code of the repository.
- `tasks`: a task plans no test of a test, of a thing that the repository does not own, or of the text of a document. A change to a document is a task with `Covers: none`.
- `apply`: the same three kinds, for the agent that writes the tests.

The alternative was an entry that `openspec-review-setup` writes into `openspec/config.yaml` of each repository. It needs a second run of the setup in each repository, and a repository can drift from it. The house rule `Tests test our code` also names the three kinds, for the lint and the suite review.

### D2: A document change is a task, not a requirement

A change to a document gets a task with `Covers: none` and a verification command. The coverage matrix does not change. The alternative was a matrix row that a read decides, with a new prefix in `covered_by`. It needs changes to `review_merge.py` and `spec_check.py`, and it keeps requirements about text in the specs.

### D3: `osr-plan-edges` reports the plan with `out-of-scope-test`

The agent text gains one row in its table of classes, and one paragraph that names the three kinds. The finding is a `blocker` when only such a test can decide a scenario of the delta specs. That scenario cannot pass an honest review. The evidence quotes the scenario, so the finding meets the rule `plan-blocker-basis` of `handoff_check.py`. A planned test that no scenario needs is a `should-fix`. The action of the finding says where the thing goes: a task with `Covers: none`, a fake under the test fixtures, or no test.

The text also says that an `uncovered-scenario` or a `no-boundary-test` finding never asks for such a test. The alternative was a rule in `spec_check.py` that reads the WHEN step of each scenario. The words of a scenario vary too much for a pattern.

### D4: `not-our-code` is a `blocker` and covers document text

`verify_categories` of the handoff schema holds the severity, so `handoff_check.py` refuses a `not-our-code` finding that is not a `blocker`. The row of the table in the agent text names the three kinds. The sentence that allows a test of outside behavior goes away. Two kinds of test stay allowed, and the text names them:

- a test that runs the code of the project through a library
- a test of a file that the code of the project reads at run time, such as its configuration

The operator can keep a test by the disposition `accepted` on its row.

### D5: The lint nominates two more kinds of line

Both checks read only added lines of a file that matches `TEST_PATH` and not `DATA_PATH`, as `check_third_party` does.

- `test-of-test` nominates an import of a test module, and a start of a test runner. The test runners are `pytest`, `go test`, `cargo test`, `jest`, `vitest`, `bats`, and `npm`, `pnpm` or `yarn` with `test`.
- `doc-text-test` nominates a line that holds a read call and a string literal that names a prose file. A prose file ends in `.md`, `.mdx`, `.rst`, `.adoc` or `.txt`, or is named `README`, `CHANGELOG` or `LICENSE`. A read call is one of `read_text`, `open(`, `ReadFile`, `readFileSync`, `read_to_string` and `File.read`.

The check does not ask for an assertion near the read. Tests often read the file in a helper, far from the assertion. The skill text gives the judge a rubric for each new kind, in the form of the two rubrics it has. The alternative was a gate. A pattern cannot tell a test of prose from a test of a file that the product reads.

### D6: The eval cases come first

The cases are written and run on the old agent text before the text changes, as in the change `osr-verify-rubric`. A case that passes on the old text proves nothing about the new text. The plan phase gets its first cases, built by a small fixture builder next to the one of `osr-verify`.

## Risks / Trade-offs

- [The agent raises a useful test of a file that the product reads] → D4 names that kind as allowed, and one eval case holds such a test.
- [A repository has tests of outside behavior that its design asked for] → The agent reads only new and changed tests. The operator can accept a row.
- [The lint nominates many reads of prose files] → A nomination changes no exit status, and the skill drops the ones that it does not uphold.
- [Only eval cases decide the scenarios of the new edges requirement] → The tasks record the runs. The implementation review of this change can grade that requirement `PARTIAL`, and the operator then decides on the row.

## Migration Plan

Merge, then install the schema again on each machine with `openspec_review_setup.py install-schema`. A change in flight keeps its artifacts. Its next implementation review can raise a `not-our-code` `blocker` on a test that the old text allowed.

## Degraded behavior

No part of this change calls engram, codegraph or GitHub. If the variable `SB_AGENT_SKILLS_JUDGE` is not set, or the judge fails, the skill decides the new nominations in file order. It does the same for the two it has.

## Requirement map

| Requirement | Decision |
|---|---|
| The edges reviewer reports a planned test that is out of scope | D3, D6 |
| The verify pass checks that each new test can fail | D4, D6 |
| Nominations are separate from gates | D5 |

## Reuse

- The schema text follows the additions in `plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml`.
- The house rule is in `plugins/sb-agent-skills/skills/house-rules/SKILL.md`.
- The agent texts are `agents/bodies/osr-plan-edges.md` and `agents/bodies/osr-verify.md`. `scripts/render_agents.py` writes the files of the plugin from them.
- The severity of `not-our-code` is in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json`. The checker is `plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py`, with no change.
- The two nominations follow `check_third_party` in `plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py`. Their rubrics follow the two in `plugins/sb-agent-skills/skills/review-lint/SKILL.md`.
- The lint fixtures follow `tests/fixtures/review-lint/python/third-party-behaviour.red.diff`.
- The checker test follows `test_not_our_code` in `tests/test_openspec_review.py`.
- The `osr-verify` cases follow `evals/osr-verify-test-of-library/fixture.py`, and `tests/fixtures/evals/bin/osr_verify_fixture.py` builds them.
- The `osr-plan-edges` cases use `tests/fixtures/evals/bin/osr_plan_fixture.py` (new), which follows the builder of `osr-verify`. `scripts/eval_cases.py` gets their group.

## Invariants

None.

## Not covered

- A test that the change under review does not touch. `osr-verify` reads only new and changed tests.
- A test in a branch with no OpenSpec change that the lint does not nominate. An example is a test that reads a prose file through a helper of another file.
- What a model decides on a real change. The eval cases measure it on small projects, and no test of this repository can decide it.
- A requirement about document text in the main specs of a repository. The plan review reads only the delta specs of the change.
- An agent that writes code with no OpenSpec change. No text of this change reaches it before it writes.
