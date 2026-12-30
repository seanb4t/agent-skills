# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words.

## Questions

### Q1: Does the guard deny each search with no path that nothing feeds, or only one whose standard input the shell tool leaves open?

**Answer:** Only one that stays open (the controller session that coordinates this work, after the counts
on real commands). A search with no path alone is allowed, because Claude Code gives it `/dev/null`.
