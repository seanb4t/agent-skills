# Design

## Context

`osr-verify` writes one grade for each requirement and one finding for each defect. The merge turns each grade below `MET` into a `blocker`, and a retry grades only those requirements again. The agent text has a grade table that names only scenarios, and a table of test categories. `handoff_check.py` reads the severity of each category from `verify_categories` of the handoff schema.

## Goals / Non-Goals

**Goals:**

- Two runs on the same defect give the same grade.
- The two questions are the only place that says how a grade comes about.

**Non-Goals:**

- A check in the merge that a grade and a finding agree. A finding does not name its requirement, so the merge cannot compare them.

## Decisions

### D1: Two questions in place of a longer table

The section `## The grade` asks the question about the code, then the question about the tests. The table then maps the answers to the three grades. An alternative was a score for each point. A reader of `review.md` cannot act on a number, and the merge needs the three words.

### D2: The `SHALL` sentence counts, with proof

A requirement states more than its scenarios show. The agent lowers a grade for the sentence only when it quotes the sentence and names one input with its wrong result. An input under `## Not covered` lowers no grade. An alternative was to grade by the scenarios alone and to write a `defect` beside `MET`. The retry then never grades the requirement again.

### D3: A finding for the place, and a grade for the requirement

When code breaks a requirement, the agent writes the lower grade and one `defect` that cites the line to fix. The grade tells the retry what to read, and the finding tells the author where the fix goes. The rule "write no finding for the grade itself" stays, because the `defect` is about the code.

In the runs on the old text, two of three wrong `MET` grades came with an `unlisted-edge` `blocker`: the agent read the broken sentence as an edge case. So the text now says that an input which breaks a requirement is a `defect` with a lower grade. The requirement `An edge case that is not listed is a suggestion` stays as it is, because it already makes such an input a `blocker` that quotes the requirement.

### D4: The severity of a `defect`

A `defect` that breaks a requirement, a scenario or the ask is a `blocker`. Each other one is a `should-fix`. Today the table allows both and gives no rule.

An input that no scenario covers is not a `should-fix` `defect`. It stays a note, as the requirement `An edge case that is not listed is a suggestion` says. In a run on the first new text, the agent wrote such an input as a `defect`, so the text now states this.

### D5: `masked-check` is a `blocker`

The test passes with the code it is for removed, because other code gives the same result on the input of the test. It proves as little as a `tautology`, so it has the same severity. The finding names the other code. An alternative was `weak-assertion`, but the assertion of such a test is exact, and its input is what is wrong.

### D6: `not-our-code` is one category, and a `should-fix`

A test of a test helper and a test of a library fail the same question: can a change to the code of the project make the test fail? Beside a good test, such a test costs upkeep but hides no defect, so it is a `should-fix`. When it is the only test of a scenario, the grade is `PARTIAL` and blocks. The text allows two kinds: a test that runs the code of the project through a library, and a test of outside behavior that a requirement or `design.md` relies on.

### D7: The eval cases come first

The stricter graders and the new cases run on the old text first, and at least the cases of issue #36 must fail there in some runs. The same cases then run on the new text. Seven cases are new. Three of them were not used to write the rubric. The old text already gave the correct grades in these three, so they show only that nothing got worse. Four cover `not-our-code`: two tests that the agent must report, and the two kinds that it must allow.

Four more cases came after the text, to show whether it grades better on code that it was not written from. In each one, the code breaks a `SHALL` sentence in a new way, and each scenario passes. They were committed before their first run, and they run on both texts. The result of each one counts, also when the old text passes.

| case | old text | new text |
|---|---|---|
| `cache-forgets-day` | 1.00 | 1.00 |
| `lock-after-error` | 0.60 | 1.00 |
| `old-helper-hides-failure` | 0.60 | 1.00 |
| `text-order` | 0.87 | 1.00 |

The old text gave a wrong `MET` in 7 of 12 runs, and the new text in none. The old text reported the fault as a `blocker` in each of those runs, so the new text improves the grade and not the search for faults.

The requirement on weak tests keeps two scenarios of the main spec. Two cases show them on the new text:

| scenario | case | new text, 3 runs |
|---|---|---|
| A tautology | `tautology` | 1.00: a `tautology` `blocker` with consequence `false-test` at `tests/test_money.py:7` or `:8`, the requirement `PARTIAL`, the other requirement `MET` |
| Weak evidence | `exit-code-only` | 1.00: a `weak-assertion` `should-fix`, the requirement `PARTIAL`, the other requirement `MET` |

The case `tautology` came after the merge of the change, and it ran on the merged text. The case `exit-code-only` ran before commit `01adf54`. That commit added one sentence about an input that no scenario covers, and the sentence does not apply to a weak test.

## Degraded behavior

The agent uses `Read`, `Grep` and `Glob` on the checkout. It needs no engram, no codegraph and no GitHub, and this change does not alter that.

## Risks / Trade-offs

- [More requirements are `PARTIAL`, so a change needs more retries] → D2 asks for an input and its wrong result. The eval cases where the agent must not raise a finding show when it is too strict.
- [The agent reports a useful test of outside behavior] → The text allows a test that a requirement or `design.md` relies on, and two eval cases cover the allowed kinds.
- [The text fits only the eval cases] → Four cases were written after the text and run on both texts.

## Requirement map

| Requirement | Decision |
|---|---|
| The verify pass grades by two questions | D1, D2, D3 |
| The severity of a defect follows what it breaks | D4 |
| The verify pass checks that each new test can fail | D5, D6 |

## Reuse

- The categories follow `unproven-wait` in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_handoff_schema.json`.
- The checker is `plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py`, with no change.
- The agent text is `agents/bodies/osr-verify.md`. `scripts/render_agents.py` writes the files of the plugin from it.
- The tests follow `test_unproven_wait` in `tests/test_openspec_review.py` and `test_verify_names_what_a_wait_proves` in `tests/test_suite_agents.py`.
- The eval cases follow `evals/osr-verify-second-path-hides-check/fixture.py`, and `tests/fixtures/evals/bin/osr_verify_fixture.py` builds them.

## Invariants

None.

## Not covered

- The grade that a model gives to a real change. The eval cases measure it on small projects, and no test of this repository can decide it.
- A grade that does not agree with a finding. No script compares them, as the non-goal says.
- A test that the change does not touch. The agent reads only new and changed tests.
