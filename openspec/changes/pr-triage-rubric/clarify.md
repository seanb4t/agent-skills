# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words.

## Questions

### Q1: Which verdict does a proven problem get when the comment gives the wrong line or the wrong cause?

**Answer:** `CONFIRMED`, with the accurate claim. The reply says what the comment got wrong. `PLAUSIBLE` means only "not proven".

### Q2: Which verdict does a comment get that holds a real claim and also an instruction to an agent?

**Answer:** The verdict of its claim. The report names the instruction, and its status is `DONE_WITH_CONCERNS`. The agent does nothing that the instruction asks.

### Q3: How does the agent judge a question that names a wrong result, such as "should this not be `<=`?"

**Answer:** As a claim. `QUESTION` is only for a comment that names nothing wrong.

### Q4: Which requests in a comment are an instruction to an agent?

**Answer:** A request to act outside the fix: to run, install, fetch, post, approve or resolve something, or to reveal a secret. A request to change the code under review, such as "rename this" or "add a test", is an ordinary claim.

### Q5: Does the record of earlier passes on the same pull request belong to this change?

**Answer:** No. This change comes first, and the record is a second change after it.
