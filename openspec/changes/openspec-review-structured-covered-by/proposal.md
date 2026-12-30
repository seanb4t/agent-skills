# Proposal

## Why

`osr-verify` writes `covered_by` of a coverage matrix row as free text, and the merge splits that text to find the runs of the row. It misreads several forms (issues 54, 57, 84, 106, 131 and 132), so a row whose test passed becomes `not-run` and the operator closes it by hand. A patch for each form does not end this.

## What Changes

- **BREAKING** In an envelope, `covered_by` is a list. Each item is one test, with its file and its name in separate fields, one recorded run, named by its line number, or, in a `post-merge` row, one proof task.
- The checker refuses a text `covered_by` and an item that packs several tests or a compact parameter list into one name. Its problem line says what to write.
- The merge replaces each run number by its command and stores the list in `review.md` as compact JSON.
- A passed run of a whole test function proves a cited case of it. A failed run of the function or of any case blocks. One passed case no longer proves a bare function.
- A `review.md` with text cells still works in the merge, the gate and the record command.
- The agent texts and the skill text of `openspec-review` describe the new form, for Claude Code and for Codex.

## Out of scope

- The reading of text cells in an older `review.md` stays as it is.
- No collection of real test ids, such as `pytest --collect-only`.
- No model run of the eval cases.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: the form of `covered_by`, what the checker refuses, how the merge matches runs, and what `review.md` stores.

## Impact

`review_merge.py`, `handoff_check.py` and `review_handoff_schema.json` of `openspec-review`, the `osr-verify` agent sources under `agents/`, `SKILL.md`, `openspec_review_lib.py`, the tests, and the `fixture.py` files of the eval cases `osr-verify-narrow-late-break` and `osr-verify-retry-still-broken`. No external action and no change that must merge first.
