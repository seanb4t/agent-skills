# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words.

## Questions

### Q1: Does `osr-verify` keep the exception for a test that pins outside behavior which a requirement or `design.md` relies on?

**Answer:** No. The exception goes away.

### Q2: Which of the three kinds of test is a `blocker` in `osr-verify`?

**Answer:** All three. A `should-fix` gives `approve-with-notes`, so it does not fail a review. The operator can accept a row for a test that the operator wants to keep.

### Q3: Does `openspec-review-setup` record what a repository owns, for the reviewer?

**Answer:** No. The reviewer infers it from the code.

### Q4: Does the plugin give the rule to an agent that writes code with no OpenSpec change, such as through the session hook?

**Answer:** No.

### Q5: How does a review prove that a document says what the change asked for?

**Answer:** A reviewing agent reads the document once, in the implementation review. A test that does the same is refused. So the proof belongs to one pull request, and no test stays in the repository.
