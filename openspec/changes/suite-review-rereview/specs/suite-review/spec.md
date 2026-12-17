# Spec Delta

## ADDED Requirements

### Requirement: A second run plans from the last report
WHEN a merged report of the same repository and branch exists, and its head is an ancestor of `HEAD`, the plan SHALL take the changed files from the diff between that head and `HEAD`. The plan SHALL name that head. IF the head of the report is no ancestor of `HEAD`, THEN the plan SHALL cover the whole branch and give the reason. WHERE the operator passes `--full`, the plan SHALL cover the whole branch.

#### Scenario: A run after the fixes
- **WHEN** a report exists for head `A`, and commit `B` after it changes one document
- **THEN** the plan names `A` as its start, lists only that document, and skips the impact lane

#### Scenario: A rebased branch
- **WHEN** the head of the last report is no ancestor of `HEAD`
- **THEN** the plan covers the whole branch, and its reason says that the history no longer holds the earlier head

#### Scenario: A full run on request
- **WHEN** a report exists for an ancestor of `HEAD`, and the operator passes `--full`
- **THEN** the plan lists each file that the branch changes

### Requirement: A re-review gives each earlier finding a state
The merged report of a re-review SHALL list each open finding of the report that it starts from, with the same id and a state of `RESOLVED`, `PARTIAL`, `UNRESOLVED` or `REGRESSED`. A new finding SHALL take the next number of its lane that no earlier report of the branch used.

#### Scenario: A finding that is still there
- **WHEN** the earlier report holds `QUAL-2`, and the quality lane of the re-review reports it as not fixed
- **THEN** the merged report holds `QUAL-2` with the state `UNRESOLVED`

#### Scenario: A new finding
- **WHEN** the earlier report ends at `QUAL-4`, and the re-review finds one new issue in the quality lane
- **THEN** the merged report gives that issue the id `QUAL-5`

### Requirement: A lane that did not run again keeps its result
WHEN a re-review does not run a lane that the earlier report holds, the merged report SHALL carry the status of that lane and its open findings. It SHALL name the head that they came from.

#### Scenario: A carried security lane
- **WHEN** the earlier report holds a security lane at head `A`, and the re-review does not run that lane
- **THEN** the merged report shows the earlier status of the security lane and names `A`
