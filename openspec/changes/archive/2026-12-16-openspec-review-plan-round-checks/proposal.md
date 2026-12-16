# Proposal

## Why

The plan review maps each part of the ask to what carries it, in the table `## Intent` of `review.md`. A part that only changes a document is carried by a task with a read check. The review proves that mapping once, in the plan pass, and two gaps make the proof weak:

- The author fixes the plan after the pass. If a fix removes a read check, the table still says that the task carries the item, and no script reports it. The item then has no proof in the implementation review.
- Two tasks can have the same number. If one of them holds a read check, a row that names the number passes, although the number does not say which task carries the item.

## What Changes

- In a later plan round, `spec_check.py` also checks the rows of `## Intent` in `review.md`. If a row names a task that holds no read check, the round fails with a `ctl-spec` `blocker`. A row whose item is no longer in `proposal.md` is skipped.
- `spec_check.py` refuses a task number that two tasks of `tasks.md` share. Today it refuses one only when a proof task has it.
- The `openspec-review` skill text says that a later plan round checks the rows of `## Intent` too.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: a later plan round checks the task mapping of `## Intent`.
- `spec-contract`: each task of `tasks.md` has its own number.

## Out of scope

- A judgement of the new text of a read check. If the author changes the statement of a read check so that it no longer carries the item, only a new plan pass can tell.
- The requirements that a row of `## Intent` names. This change checks only the tasks.
- A check of `## Intent` in the implementation phase or in the archive gate.
- The other three items of the issue. They need no change to a spec, and they have their own pull requests.

## Dependencies

No change must merge first. No external action is needed.

## Impact

- Changed scripts: `spec_check.py` and `review_merge.py` of the skill `openspec-review`.
- Changed skill text: `SKILL.md` of the skill `openspec-review`.
- Tests: `tests/test_spec_check.py` and `tests/test_openspec_review.py`.
- A change in flight whose `tasks.md` repeats a number fails the next plan round until the author gives each task its own number.
