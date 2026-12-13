# Proposal

## Why

Issue #36 shows that `osr-verify` gives different grades for the same kind of defect. In four eval cases, the code breaks the `SHALL` sentence of a requirement but meets its scenarios. Two of them got `MET` and two got `PARTIAL`, because the grade table speaks only of scenarios. The grade has a consequence: a retry grades only the requirements below `MET`, so a `MET` requirement with a `blocker` keeps its old grade and its old evidence after the fix.

The agent also has no category for two kinds of test that prove nothing: a test that passes because other code gives the same result, and a test that never depends on the code of the project.

## What Changes

- `osr-verify` gets a rubric of two questions, one about the code and one about the tests. The answers give the grade.
- A requirement is `PARTIAL` at most when the code breaks its `SHALL` sentence. To lower a grade for that reason, the agent quotes the sentence and names one input with its wrong result.
- The category `defect` gets a rule for its severity: a `blocker` when it breaks something that the change states, else a `should-fix`.
- The new category `masked-check`, a `blocker`, names a test that passes without the code it is for, because other code gives the same result.
- The new category `not-our-code`, a `should-fix`, names a test that no change to the code of the project can make fail. A test of a test helper and a test of a library are the two common kinds.
- The eval cases of the four defects ask for the lower grade, and seven new cases cover the new rules.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: two new requirements, about the grade and about the severity of a defect. The requirement about tests that can fail gets the two new categories.

## Out of scope

- A change of the three grade words, of the merge or of the retry rules.
- A points score.
- The plan reviewers, `review-impact` and `review-lint`.

No other change must merge first. The external action is two paid runs of the eval cases on a real model, about $11 and $28. Each run needs the approval of the operator.

## Impact

- Changed: `agents/bodies/osr-verify.md`, the generated agent files, and `review_handoff_schema.json`.
- Tests: `tests/test_openspec_review.py` and `tests/test_suite_agents.py`.
- Eval cases: `evals/osr-verify-*`.

```bash
mise run check
```
