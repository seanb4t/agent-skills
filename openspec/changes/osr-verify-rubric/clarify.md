# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words.

## Questions

### Q1: Which grade does a requirement get when the code meets its scenarios and breaks its `SHALL` sentence?

**Answer:** `PARTIAL` at most.

### Q2: What does the review say about a test of a test, and about a test of something that the project does not own?

**Answer:** One new category, `not-our-code`, a `should-fix`. Two kinds of test are fine: a test that runs the code of the project through a library, and a test of outside behavior that a requirement or `design.md` relies on.
