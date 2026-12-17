# Spec Delta

## ADDED Requirements

### Requirement: A rerun of a retry drops what the replaced retry wrote
WHEN a merge replaces a verify retry, it SHALL drop each grade and each matrix row that the replaced retry wrote, before it reads the new envelopes. A requirement that the replaced retry graded and the rerun leaves out SHALL show `not graded`. The merge SHALL raise a gap row for what the rerun leaves out, as it does in a round that replaces nothing.

#### Scenario: A requirement that the rerun leaves out
- **WHEN** a retry graded `The tool prints help` as `MET`, and a rerun at the same head ends `partial` with no grade for it
- **THEN** `## Requirements` shows `The tool prints help` as `not graded`, the ledger holds an open `ctl-ungraded` `blocker` for it, and the verdict is `changes-requested`

#### Scenario: A scenario that the rerun leaves out
- **WHEN** a retry added a matrix row for `Unknown flag`, and a rerun at the same head grades its requirement but gives no row for it
- **THEN** the coverage matrix holds no row for `Unknown flag`, and the ledger holds an open `ctl-absent` row for it

#### Scenario: What an earlier round wrote
- **WHEN** round 1 graded a requirement `MET` and gave its scenario a matrix row, and the retry in round 2 did not grade it
- **AND** a rerun of round 2 runs
- **THEN** `## Requirements` keeps that grade with the round `1`, and the coverage matrix keeps that row

### Requirement: A verification run names its round
Each run of `## Verification runs` SHALL name the round that recorded it. A run that a retry carries from an earlier round SHALL keep the number of that round. The merge SHALL read a run with no round, from a record of an earlier version, as a run of an earlier round.

#### Scenario: A carried run and a new run
- **WHEN** round 1 recorded a passed run of command A, and the retry in round 2 recorded only a run of command B
- **THEN** `## Verification runs` holds the run of A with the round 1 and the run of B with the round 2

#### Scenario: A record with no rounds
- **WHEN** a merge replaces a retry, and `## Verification runs` holds a passed run of command A that names no round
- **THEN** `## Verification runs` still holds the run of A

### Requirement: A rerun of a retry drops the runs of the replaced retry
WHEN a verify retry replaces a verify retry, the merge SHALL drop each run that the replaced retry recorded. The requirement "A verify retry carries only live failed runs" SHALL apply only to the runs of earlier rounds.

#### Scenario: A passed run that the rerun leaves out
- **WHEN** a retry recorded a passed run of the test of a matrix row of round 1, and a rerun at the same head records no run of that test
- **THEN** `## Verification runs` holds no run of that test, and the matrix row is `not-run`

#### Scenario: The runs of an earlier round
- **WHEN** round 1 recorded a passed run of A and a failed run of B, a `Verify with` command of `tasks.md`
- **AND** the retry in round 2 and a rerun of round 2 record neither command
- **THEN** the merge exits 0, and `## Verification runs` holds both runs with the round 1

#### Scenario: A failed run that the rerun repeats
- **WHEN** a retry recorded a failed run of a `Verify with` command, and a rerun at the same head records a passed run of it
- **THEN** `## Verification runs` holds one run of that command, with exit 0 and the round of the rerun

### Requirement: A rerun of a retry refuses to lose a live failure
This requirement covers each failed run of `review.md` that a rerun of a verify retry does not carry, whatever round recorded it. Such a run is live as in a retry. A run that names the test of an old matrix row is live too, unless the rerun gives that scenario a row that names a test. IF such a run is live and `--runs` holds no run of its command, THEN the merge SHALL exit 2, name each such command and leave `review.md` as it was.

#### Scenario: A failed run that the rerun leaves out
- **WHEN** a retry recorded a failed run of a `Verify with` command of `tasks.md`, and a rerun at the same head records no run of that command
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A failed run whose matrix row the rerun leaves out
- **WHEN** round 1 left a requirement `not graded`, and the retry gave its scenario a matrix row and recorded a failed run of the test of that row
- **AND** a rerun at the same head ends `partial` with neither the row nor a run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A failed run of a matrix row of an earlier round
- **WHEN** round 1 gave a scenario a matrix row, and the retry in round 2 kept that row and recorded a failed run of its test, which `tasks.md` does not name
- **AND** a rerun of round 2 records no run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A failed run of an earlier round whose matrix row the rerun leaves out
- **WHEN** round 1 recorded a failed run of a test, and only the matrix row that the retry in round 2 added names that test
- **AND** a rerun of round 2 gives neither the row nor a run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A row that names no test
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun at the same head gives that scenario a row of status `missing` and records no run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A command that fails again
- **WHEN** a retry recorded a failed run of a `Verify with` command, and a rerun at the same head records a failed run of it too
- **THEN** the merge exits 0, and `## Verification runs` holds one failed run of that command with the round of the rerun

#### Scenario: A failed run of a test that the rerun replaced
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun at the same head gives that scenario a row with another test
- **AND** `tasks.md` and the matrix of the rerun do not name the first test
- **THEN** the merge does not refuse, and `## Verification runs` holds no run of the first test

### Requirement: A resolved row that comes back opens again
A `resolved` row is not a closed row, because the merge set it and not the operator. WHEN a finding or a controller row matches a `resolved` row, the merge SHALL clear the disposition, give the row the severity of the new sighting and write `reopened from resolved` in the basis. The row SHALL appear under `## Findings` with the `mark` `new-evidence` and count in the verdict. A `ctl-lens` row SHALL get a new row instead.

#### Scenario: A gap that an earlier round resolved
- **WHEN** round 2 resolved the `ctl-absent` row `R-1` of `Unknown flag`, and a rerun of the retry in round 3 grades its requirement but gives no row for that scenario
- **THEN** `R-1` is open under `## Findings`, `## Repeats` does not list it, and the verdict is `approve-with-notes`

#### Scenario: An ungraded requirement that an earlier round resolved
- **WHEN** round 2 resolved the `ctl-ungraded` row `R-1`, and a rerun of the retry in round 3 leaves that requirement out
- **THEN** `R-1` is an open `blocker`, and the verdict is `changes-requested`

#### Scenario: A requirement that fails again
- **WHEN** round 2 resolved the `ctl-requirement` row `R-1`, and the verify pass in round 3 grades that requirement `NOT MET`
- **THEN** `R-1` is an open `blocker`, and the verdict is `changes-requested`

### Requirement: An ungraded requirement alone does not escalate
IF each open `blocker` of the second retry is a `ctl-ungraded` row, THEN the merge SHALL write no `## Escalation` section and no escalation in `## Rounds`. `## Escalation` SHALL name no requirement that is `not graded`. WHEN a merge replaces an escalated round, the decision of the round SHALL name an escalation only if the new merge escalates.

#### Scenario: The last retry leaves out a requirement
- **WHEN** the second retry grades each failed requirement `MET` and leaves out `The tool prints help`, which is `not graded`
- **THEN** the verdict is `changes-requested`, and `review.md` holds no `## Escalation`

#### Scenario: A failed requirement beside an ungraded one
- **WHEN** the second retry grades one requirement `NOT MET` and leaves out `The tool prints help`, which is `not graded`
- **THEN** `## Escalation` names the first requirement and not `The tool prints help`

#### Scenario: A complete rerun of an escalated round
- **WHEN** a rerun of the escalated second retry grades each requirement `MET`
- **THEN** `review.md` holds no `## Escalation`, and the decision of that round names no escalation
