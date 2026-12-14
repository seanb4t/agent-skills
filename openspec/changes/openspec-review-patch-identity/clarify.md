# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words. A patch is the added and removed lines of a change.

## Questions

### Q1: After a change is merged, does a later commit on the default branch that edits a reviewed file make the review stale?

**Answer:** No. The later commit is a separate change with its own review. Claude recommended this answer, and the requester accepted it.

### Q2: Is it acceptable that the review does not notice a block that moved to another place in the same file?

**Answer:** Yes. A comparison of exact content needs commits that a squash merge can remove. Claude recommended this answer, and the requester accepted it.
