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
WHEN a verify retry replaces a verify retry, the merge SHALL drop each run that the replaced retry recorded. The requirement "A verify retry carries only live failed runs" SHALL apply only to the runs of earlier rounds. A run that names the test of a dropped matrix row is live too, if the rerun gives that scenario no row. IF a dropped run failed, and that run is live, and `--runs` holds no run of its command, THEN the merge SHALL exit 2, name the command and leave `review.md` as it was.

#### Scenario: A passed run that the rerun leaves out
- **WHEN** a retry recorded a passed run of the test of a matrix row of round 1, and a rerun at the same head records no run of that test
- **THEN** `## Verification runs` holds no run of that test, and the matrix row is `not-run`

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

#### Scenario: A failed run of a test that the rerun replaced
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun at the same head gives that scenario a row with another test
- **AND** `tasks.md` and the matrix of the rerun do not name the first test
- **THEN** the merge does not refuse, and `## Verification runs` holds no run of the first test

#### Scenario: The runs of an earlier round
- **WHEN** round 1 recorded a passed run of A and a failed run of B, a `Verify with` command of `tasks.md`
- **AND** the retry in round 2 and a rerun of round 2 record neither command
- **THEN** the merge exits 0, and `## Verification runs` holds both runs with the round 1

#### Scenario: A failed run that the rerun repeats
- **WHEN** a retry recorded a failed run of a `Verify with` command, and a rerun at the same head records a passed run of it
- **THEN** `## Verification runs` holds one run of that command, with exit 0 and the round of the rerun
