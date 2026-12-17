# Proposal

This is a stub. It comes from #56 and #52. The next artifact is `clarify.md`, and the delta spec is a first draft that covers only the settled points.

## Why

Each pass of `pr-triage` starts with no record of the passes before it. An item that got a verdict but no reply comes back in the next pass. The agent judges it again, the second verdict can differ, and the operator gets the same question twice.

## What Changes

- Each pass writes a record for its pull request, outside the repository. For each item, the record holds the id, the head commit, the verdict and what the session did.
- `fetch` marks an item that the record holds, and says whether the item or the code changed since that verdict.
- An item that did not change is not judged again. An item that changed gets a new verdict.
- The agent gets the earlier verdict of an item as data. If its new verdict differs, it names the reason.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `pr-triage`: the record of a pass, and the marks of `fetch`.

## To decide

- What counts as changed code: any new head, or only a change to the file that the item names. An issue comment names no file.
- Whether a `PLAUSIBLE` or `QUESTION` item that did not change goes to the operator again.
- Which command writes the record, and when: after the verdicts, or after the operator's answer.
- How long a record stays. `prune` deletes only old `items-*` files.

## Out of scope

- The verdict rules. `pr-triage-rubric` made them stable.
- A record that two machines share.

## Impact

- `plugins/sb-agent-skills/skills/pr-triage/SKILL.md` and `scripts/pr_triage.py`.
- `agents/`, for the rule about an earlier verdict, and the files that `mise run render` writes.
- `tests/test_pr_triage.py`, with the fake `gh` of `tests/fixtures/pr-triage/bin/`.
- No change must merge first, and no external action is needed.
