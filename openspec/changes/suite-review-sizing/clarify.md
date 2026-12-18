# Clarify

The ask is the `goal` of `.openspec.yaml`, in the words of the issue. `explore.md` holds the choices that the operator made before the proposal.

## Questions

### Q1: What goes into one piece of text for the judge?

**Answer:** One file. In a test with several files in one piece, the judge missed a removed access check more often. The operator chose this and accepted that the judge can still miss a removed check between many edits of the same file.

### Q2: How many pieces can one review send to the judge?

**Answer:** 100. With more, the security lane starts and the judge gets nothing. The largest of 62 replayed reviews had 54. The operator agreed.

### Q3: Which reviewer reads a small change of tests only?

**Answer:** The test analyzer. The operator agreed.

### Q4: Where does the estimate come from?

**Answer:** From fixed medians of earlier runs. The operator agreed.

### Q5: What does Codex show?

**Answer:** No estimate and no tokens for a lane, because Codex does not report them to the session. The operator agreed.
