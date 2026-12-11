# review-gates Specification

## Purpose

The gate that stops an archive while the review is stale.

## Requirements

### Requirement: The gate refuses a stale review
The gate SHALL refuse to archive a change whose review head is older than the change.

#### Scenario: A stale review
- **WHEN** the review head is older than the last commit of the change
- **THEN** the gate exits 1 and names the review
