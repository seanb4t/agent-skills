# Proposal

This is a stub. It comes from #56. The next artifact is `clarify.md`, and the delta spec is a first draft that covers only the settled points.

## Why

`suite_review.py plan` has one mode. A second run on a branch plans each lane again over the whole diff, so a check of the fixes costs about as much as the first review. Nothing links the second report to the findings of the first one.

## What Changes

- A run on a branch that has an earlier merged report is a re-review. The plan takes the head of that report as its start, and it picks the lanes from the files that changed since then.
- A lane with no changed input does not run. The merged report carries its earlier result and names the head that the result came from.
- The merged report gives each earlier finding a state. A finding that is still there keeps its id, and a new finding takes the next free number of its lane.
- `--full` plans the whole branch, as today.
- A small commit during a review does not start each lane again. Today a moved `HEAD` makes the merge `BLOCKED`.
- `SKILL.md` holds the text of the re-review brief, so the session does not write it by hand.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `suite-review`: the re-review plan, the states of earlier findings and the carried lanes.

## To decide

- How a moved `HEAD` fits the requirement "A review that changes the worktree fails". That requirement must change, and the draft spec does not hold the new text yet.
- If the newest report or one of its lanes is `BLOCKED`, which report is the start.
- Which inputs a lane has. The scope lane also reads the change or the issue, and the impact lane reads callers outside the diff.
- Whether the security trigger looks at the new diff only, or also at the whole branch.

## Out of scope

- The size of a first review: which lanes and reviewers a small or mechanical diff gets. #32 keeps that.
- The rule of another repository about which report lets a pull request merge.

## Impact

- `plugins/sb-agent-skills/skills/suite-review/SKILL.md` and `scripts/suite_review.py`.
- `tests/test_suite_review.py`.
- Tools outside this repository can read the merged JSON report, so its present keys must stay.
- No change must merge first, and no external action is needed.
