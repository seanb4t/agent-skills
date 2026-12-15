# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words.

## Questions

### Q1: Before the merge, how much must the review agent pass for a requirement that a post-merge task proves?

**Answer:** The code yes, the test later. The agent still grades the code at the reviewed head. The post-merge proof stands in only for the missing test. Broken code still blocks the merge.

### Q2: Can a proof command that is wrong after the merge be corrected without a new review?

**Answer:** Yes. The record keeps the reviewed command and the command that ran, and the gate does not go stale for it.

### Q3: Can a post-merge proof be something that a person observes, with no command?

**Answer:** No. Each proof is a command with an exit code.
