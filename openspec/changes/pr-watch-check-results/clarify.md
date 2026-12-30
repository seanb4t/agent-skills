# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words.

## Questions

### Q1: A check run was cancelled and no later run of the same check passed. What does the watch print?

**Answer:** `check-cancelled <id>`, once nothing is pending.

### Q2: A check failed, and a later run of the same check passed on the same head commit. Does the watch print `checks-passed`?

**Answer:** No. Any failed run blocks `checks-passed` for that head commit.

### Q3: How soon does `checks-passed` print, since a fast check can pass before the other workflows register?

**Answer:** After two polls in a row agree.

### Q4: The pull request merged with checks pending, and all of them then passed. Does the watch print anything?

**Answer:** `checks-passed`.
