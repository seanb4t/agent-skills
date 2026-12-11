## MODIFIED Requirements

### Requirement: The gate refuses a stale review
WHEN the review head is older than the last commit of the change, the gate SHALL refuse to archive it and SHALL name each file that changed since the review head.

#### Scenario: A stale review
- **WHEN** the review head is older than the last commit of the change
- **THEN** the gate exits 1 and names the review

#### Scenario: Two changed files
- **WHEN** two files of the change differ from the review head
- **THEN** the gate prints both paths, one per line

## ADDED Requirements

### Requirement: The gate refuses a review with no head
IF the review holds no head, THEN the gate SHALL refuse to archive the change.

#### Scenario: No head
- **WHEN** `review.md` has no `head` key
- **THEN** the gate exits 1 and says that the review has no head
