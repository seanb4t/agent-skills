# Spec Delta

## ADDED Requirements

### Requirement: A kept intent table shows its old rows
WHEN a check round of the plan phase keeps the `## Intent` table, the merge SHALL mark each `what-changes` row whose item text is not in `proposal.md`. The section SHALL name the round that wrote the table. A plan pass SHALL write the table with no mark.

#### Scenario: A reworded item
- **WHEN** round 1 wrote a row for a `what-changes` item, the author then reworded that item in `proposal.md`, and round 2 is a check
- **THEN** `## Intent` marks that row and names round 1

#### Scenario: An item that did not change
- **WHEN** round 2 is a check, and `proposal.md` still holds the item of a row
- **THEN** that row has no mark

#### Scenario: A new plan pass
- **WHEN** round 2 marked a row, and round 3 is a pass
- **THEN** `## Intent` holds the rows of round 3 and no mark
