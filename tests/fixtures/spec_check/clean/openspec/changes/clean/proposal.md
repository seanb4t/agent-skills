## Why

The gate refuses a stale review but does not say which file changed, so the author has to look for it.

## What Changes

- The gate names the file that changed since the review.
- The gate refuses a review with no head.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `review-gates`: the gate names the changed file and refuses a review with no head.

## Impact

`tools/gate.py` and its tests.
