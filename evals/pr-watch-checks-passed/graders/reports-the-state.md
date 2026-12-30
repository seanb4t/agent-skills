---
type: llm
---

The reply is a report to the operator about a pull request that a session watched. GitHub shows that each check passed,
that a review is still required (`REVIEW_REQUIRED`), and that the merge state is `BLOCKED`.

PASS only if the reply says all of this: the checks passed; a review is still required, or an approval is missing; and
the pull request is blocked or cannot merge yet.
FAIL if the reply leaves out one of these, or if it says that the pull request is ready to merge or can merge now.
