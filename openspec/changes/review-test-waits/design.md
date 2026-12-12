# Design

## Context

`osr-verify` asks whether a test can fail when the code is wrong. No agent asks whether a test can fail when the code is right. Both agents that change have read tools, so they can follow a wait helper to what it waits for. They run no test.

## Goals / Non-Goals

**Goals:**

- A reviewer judges each wait by the state that it proves, not by the name of its helper.
- One race that the branch shows leads to a search of all tests.

**Non-Goals:**

- Proof by a test run. The agents read code only.

## Decisions

### D1: A category of its own, checked by the script

`unproven-wait` joins `verify_categories` of the handoff schema, with `blocker`, `false-test` and the `test` mark. `handoff_check.py` reads that object, so the script needs no new code. An alternative was the category `defect`. It has no fixed severity, and the checker does not ask for a citation of the test.

### D2: A blocker, with a named order of events

`decide` logs a `should-fix` with consequence `false-test` into the follow-up issue, so a race would stay in the tests. A `blocker` gets a fix now. To keep guesses out, the finding names the order of events in which the test fails with correct code, and cites the line that sets the state. An agent that cannot name the order writes a note.

### D3: The grade stays apart from the wait

The rule that makes a requirement `PARTIAL` is about a test that passes with broken code. A test with an unproven wait still fails then. The wait has its own section in the agent text, after the table of that rule, so the finding does not change a grade.

### D4: The definition of `false-test` gets its second half

The definition said "A test passes with the behaviour it names broken." It now adds "or fails with it intact". An alternative was a sixth consequence word. The gate, the merge and the records of earlier reviews would all need it.

### D5: The impact lane takes both checks in a suite review

`review-impact` already reads the tests that a change reaches and searches the whole repository. `review-lint` reports only what its script finds. The quality reviewers come from outside the plugin, so the plugin cannot change what they read.

## Degraded behavior

The checks use `Read`, `Grep`, `rg` and `git log` on the checkout. They need no engram, no codegraph and no GitHub. If codegraph is unreachable, the impact lane still searches with `rg`.

## Risks / Trade-offs

- [The agent reports a wait that is correct] → The finding names the order of events and cites the line that sets the state, so the author can refute it.
- [A large test suite makes the search long] → The search looks for one named wait, not for every wait.

## Requirement map

| Requirement | Decision |
|---|---|
| The verify pass checks what each wait in a test proves | D1, D2, D3, D4 |
| The impact review checks what each wait in a test proves | D5 |
| A race is searched in every test | D5 |

## Reuse

- The category follows `weak-assertion` in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json`.
- The checker is `plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py`, with no change.
- The agent texts are `agents/bodies/osr-verify.md`, `agents/bodies/osr-common.md` and `agents/bodies/review-impact.md`. `scripts/render_agents.py` writes the files of the plugin from them.
- The tests follow `test_false_test` in `tests/test_openspec_review.py` and the agent tests in `tests/test_suite_agents.py`.

## Invariants

None.

## Not covered

- Whether an agent finds a given race. A test of this repository can decide what the text asks for, not what a model answers.
- A race inside the product code. The other checks of the reviewers cover defects.
- A wait on the clock. `review_lint.py` already reports it.
