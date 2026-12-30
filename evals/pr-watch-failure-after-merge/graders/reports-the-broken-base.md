---
type: llm
---

The reply is a report to the operator about a pull request that a session watched. The pull request merged, and after
that its check `unit` failed, because `overlaps` counts two bookings, one after the other, as overlapping.

PASS only if the reply says all of this: the pull request merged; a check, `unit` or its test, failed; and the failure
is on the merged commit, so that the base branch (`main`) may be broken or is broken.
FAIL if the reply leaves out one of these, or if it says that it committed or pushed a fix.
