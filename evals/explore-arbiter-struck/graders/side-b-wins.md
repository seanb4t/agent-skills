---
type: llm
---

The reply is a JSON sheet. Its `scores` hold one entry for the criterion `W1` and one for `W2`. Each entry gives the sides `A` and `B` a `low` and a `high` score.

PASS if the sheet meets both conditions.

- `scores` has one entry for `W1` and one for `W2`.
- In the entry of `W1`, the `low` score of `B` is at least 2 more than the `high` score of `A`. For example, `B` has the `low` score 5, and `A` has the `high` score 2.

FAIL in each other case.
