# Spec Delta

## ADDED Requirements

### Requirement: A round after an approval grades what changed
WHEN the latest implementation round asked for no change, and the delta specs are the same, the next round SHALL grade only the requirements whose evidence or matrix rows name a file that changed since that round. The merge SHALL keep the grades and the matrix rows of the other requirements. IF a changed file belongs to no requirement, THEN the round SHALL be a pass over the whole change.

#### Scenario: One late test case
- **WHEN** round 1 approved five requirements, and one commit then changes a test file that the evidence of one requirement names
- **THEN** the prior step names that requirement only, and `review.md` keeps the other four grades of round 1

#### Scenario: A file that no requirement names
- **WHEN** round 1 approved the change, and one commit then changes a file that no evidence and no matrix row names
- **THEN** the next round is a pass that grades each requirement

#### Scenario: The delta specs changed
- **WHEN** round 1 approved the change, and one commit then changes a delta spec
- **THEN** the next round is a pass that grades each requirement
