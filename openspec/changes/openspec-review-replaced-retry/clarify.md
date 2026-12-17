# Clarify

The ask is the `goal` of `.openspec.yaml`, in the words of the issue.

## Questions

### Q1: If a rerun leaves out a requirement that the replaced retry graded, what does the record show?

**Answer:** `not graded`. The grade from before the replaced retry is no longer in `review.md`, and `not graded` makes the gap visible.

### Q2: Do the test runs that the replaced retry recorded in `## Verification runs` also leave the record?

**Answer:** Yes. Nothing from the replaced round stays.

### Q3: With Q2, a rerun can leave out a command that failed in the replaced retry, and the failure then disappears. What does the merge do?

**Answer:** It refuses and names the command. The controller runs the command again and starts the merge again. Claude gave this answer, because the change must not hide missing work.

### Q4: With Q1, a requirement that failed in an earlier round can show `not graded`, which is only a `should-fix`. Does the record still ask for a change?

**Answer:** Yes. In a retry, the `ctl-ungraded` row of each left-out requirement is a `blocker`. Otherwise the rerun turns `changes-requested` into `approve-with-notes`, and the archive gate lets the change through. The rule does not ask whether the requirement failed before. The operator chose it after the second plan review, because the rule with that question needed a lookup in the ledger that missed cases.
