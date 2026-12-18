# Spec Delta

## MODIFIED Requirements

### Requirement: An ungraded requirement adds one row
IF a `partial` or `blocked` verify envelope leaves out a requirement of its batch, and the requirement is `not graded` after the merge, THEN the merge SHALL add one `ctl-ungraded` row for it. The row SHALL name the requirement and have no consequence. Its severity SHALL be `should-fix` in a pass and `blocker` in any other round. The merge SHALL add no `ctl-absent` row for a scenario of an ungraded requirement. A scenario of a graded requirement with no matrix row SHALL still get `ctl-absent`.

#### Scenario: A partial batch
- **WHEN** a `partial` batch of a verify pass holds 10 requirements with 40 scenarios, and grades 4 requirements with 16 matrix rows
- **THEN** `## Findings` holds 6 `ctl-ungraded` rows of severity `should-fix`, no `ctl-absent` row, and one `ctl-lens` row of `verify`

#### Scenario: A requirement left ungraded by an earlier round
- **WHEN** `## Requirements` shows `The tool prints help` as `not graded` from an earlier round, and the retry leaves it out again
- **THEN** `## Findings` holds one `ctl-ungraded` `blocker` for it, and no `ctl-absent` row for its scenarios

#### Scenario: A failing requirement that a partial retry leaves out
- **WHEN** an earlier round graded `The tool prints help` as `NOT MET`, and a `partial` retry batch gives it no grade
- **THEN** `## Requirements` keeps `NOT MET` from the earlier round, `## Findings` holds no `ctl-ungraded` row for it, and the verdict is `changes-requested`

#### Scenario: A graded requirement with a missing row
- **WHEN** a `partial` batch grades a requirement with 3 scenarios and returns rows for 2
- **THEN** `## Findings` holds one `ctl-absent` row that names the third scenario

#### Scenario: Decide on an ungraded row
- **WHEN** the controller runs `decide` on a review with an open `ctl-ungraded` row of severity `should-fix`
- **THEN** it recommends `log` for that row

#### Scenario: A requirement that a narrow round leaves out
- **WHEN** a `partial` envelope of a narrow round leaves out `The tool prints help`, which the round had to grade
- **THEN** `## Findings` holds one `ctl-ungraded` `blocker` for it, and no `ctl-absent` row for its scenarios
