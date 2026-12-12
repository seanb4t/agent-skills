# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words.

## Questions

### Q1: Which directives does the plugin get?

**Answer:** Two checks, for the implementation review and for the suite review. For each new or reused wait in a test, the reviewer names the state that the next action needs, and shows that the wait proves it. When a change fixes or describes a race, the reviewer searches every test for the same wait.
