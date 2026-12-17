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
`spec_check.py` SHALL refuse a change with no `explore.md`, and the message SHALL name the command that adopts a record and the command that skips the exploration. It SHALL apply the rules of a ready record to an `explore.md` with the mode `full` or `short`, and SHALL print each defect under the rule `explore`. With the mode `skipped` it SHALL only ask for a reason. Each other mode SHALL be a defect.

#### Scenario: No record
- **WHEN** `spec_check.py` reads a change that has `proposal.md` and no `explore.md`
- **THEN** it exits 1, and the line of the rule `explore` names `adopt` and `skip`

#### Scenario: An adopted record
- **WHEN** the change holds a ready record with `status: adopted`
- **THEN** `spec_check.py` passes the rule `explore`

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
