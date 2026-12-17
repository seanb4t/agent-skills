# Spec Delta

## ADDED Requirements

### Requirement: The proposal waits for the exploration
The `spec-driven-reviewed` schema SHALL hold an `explore` artifact that generates `explore.md` and requires nothing, and the `proposal` artifact SHALL require it. No other artifact and not the apply phase SHALL require `explore`.

#### Scenario: The order of the artifacts
- **WHEN** `schema.yaml` is read
- **THEN** `explore` requires nothing, `proposal` requires `explore`, and no other `requires` list names `explore`

#### Scenario: One template
- **WHEN** `explore_record.py new` writes a full record
- **THEN** the record has the headings of `templates/explore.md` of the schema except `## Triggers`, in the same order

### Requirement: A plan holds its exploration record
`spec_check.py` SHALL refuse a change with no `explore.md`, and the message SHALL name the command that adopts a record and the command that skips the exploration. It SHALL apply the rules of a ready record to an `explore.md` with the mode `full` or `short`, SHALL refuse one whose status is not `adopted`, and SHALL print each defect under the rule `explore`. With the mode `skipped` it SHALL only ask for a reason. Each other mode SHALL be a defect.

#### Scenario: No record
- **WHEN** `spec_check.py` reads a change that has `proposal.md` and no `explore.md`
- **THEN** it exits 1, and the line of the rule `explore` names `adopt` and `skip`

#### Scenario: An adopted record
- **WHEN** the change holds a ready record with `status: adopted`
- **THEN** `spec_check.py` passes the rule `explore`

#### Scenario: A record that no command adopted
- **WHEN** the change holds a ready record with `status: not-building` or `status: open`
- **THEN** `spec_check.py` exits 1 and names the status and the rule `explore`

#### Scenario: A row that was opened again
- **WHEN** the author sets an assumption of the adopted record back to `open`
- **THEN** `spec_check.py` exits 1 and names the assumption and the rule `explore`

#### Scenario: A skipped exploration
- **WHEN** `explore.md` has `mode: skipped` and a reason
- **THEN** `spec_check.py` passes the rule `explore`

#### Scenario: A skipped exploration with no reason
- **WHEN** `explore.md` has `mode: skipped`, and `## Reason` is empty, holds only an HTML comment or is missing
- **THEN** `spec_check.py` exits 1 and names `explore.md` and the rule `explore`

#### Scenario: An unknown mode
- **WHEN** `explore.md` has `mode: light` or no mode
- **THEN** `spec_check.py` exits 1 and names the rule `explore`

#### Scenario: A file with no frontmatter
- **WHEN** `explore.md` is empty or has no frontmatter block
- **THEN** `spec_check.py` exits 1 and names `explore.md` and the rule `explore`, with no traceback

## MODIFIED Requirements

### Requirement: The spec check is a script, not an agent
`spec_check.py <change-root>` SHALL use no model and SHALL read requirements only from OpenSpec's JSON output. It SHALL print one `<rule> <file> <location> <message>` line per failure, and exit 0 with none, 1 with any, 2 on an unreadable change.

#### Scenario: An issue OpenSpec finds
- **WHEN** `openspec validate --strict --json` reports an issue for the change
- **THEN** `spec_check.py` prints it as a `validate` line and exits 1, and reads the requirements from `openspec show --type change --json --deltas-only`

#### Scenario: A failure of its own rules
- **WHEN** the change breaks a rule that OpenSpec does not check
- **THEN** the line names one of `explore`, `clarify`, `design-sections`, `unmapped`, `invariant`, `citation`, `covers`, `untasked`, `verify`, `breaking` and `capability`

#### Scenario: A clean change
- **WHEN** `spec_check.py` runs on the fixture change `tests/fixtures/spec_check/clean`
- **THEN** it exits 0 and prints nothing

#### Scenario: A removed requirement with no BREAKING item
- **WHEN** a delta spec holds `## REMOVED Requirements` and `proposal.md` holds no `BREAKING`
- **THEN** `spec_check.py` exits 1 and names the rule `breaking`

#### Scenario: OpenSpec cannot run
- **WHEN** `openspec` is not on `PATH`
- **THEN** `spec_check.py` prints one `validate` line that says OpenSpec did not run, runs no rule that needs the deltas, and exits 1

#### Scenario: An unknown capability
- **WHEN** the change holds `specs/review-gates/spec.md` with `## MODIFIED Requirements`, and `openspec/specs/review-gates/` does not exist
- **THEN** `spec_check.py` exits 1 and names the rule `capability`

#### Scenario: A missing change
- **WHEN** `spec_check.py` runs on a path that holds no `proposal.md`
- **THEN** it exits 2 and names the path
