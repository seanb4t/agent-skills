# Clarify

## Questions

### Q1: Does `triage` refuse a duplicate of a target that no longer counts, such as a resolved row?

**Answer:** Yes. Triage names the target, and the row can be accepted, deferred or refuted instead.

### Q2: A retry that becomes a pass restarts the retry count, so fixes of findings alone cost a full pass each with no escalation. Is that acceptable?

**Answer:** Yes.

### Q3: Can an accepted `ctl-ungraded` row let the archive gate pass?

**Answer:** No. Another verify run grades the requirement, or `OPENSPEC_REVIEW_GATE=off` disables the gate.

### Q4: A `missing` row with a failed run blocks, and an older ledger row of a long command does not match its new key, so that failure is raised once more. Is that acceptable?

**Answer:** Yes to both.
