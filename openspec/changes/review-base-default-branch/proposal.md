# Proposal

## Why

A review can compare with a local default branch that is behind its remote branch. If the change already merged the newer remote branch, the files of that merge count as files of the change. The review records them, and a later update of one of them makes the archive gate deny as stale (#55).

## What Changes

- When `--base` names a local branch that is behind `origin/<name>`, `review_merge.py` compares with `origin/<name>` and says so on stderr.
- The spec of a merge with no `--base` states what the script does today: it uses the default branch.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: which commit the review scripts compare with.

## Impact

`plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py` and `review_merge.py`, with their tests. No change merges first, and there is no external action.

Out of scope:

- The `--base` of `suite-review` and of `second-opinion`, which have the same hazard and record nothing that a gate compares.
- A review identity that does not depend on whole files. It is the next design of #55.
- A record that an earlier run wrote with a stale base. A new review replaces it.
