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

### Requirement: A retry replaces only the matrix rows of what it grades
A verify retry SHALL ignore a matrix row whose scenario belongs to no requirement that it grades, and SHALL print that row.

#### Scenario: A row of another requirement
- **WHEN** the test of requirement A failed in round 1, and a retry that grades B alone gives a row with another test for a scenario of A
- **THEN** the coverage matrix keeps the row of A from round 1 with its failed run, and the verdict is `changes-requested`

### Requirement: Requirements that share a scenario name keep their matrix rows
A matrix row names no requirement. WHEN a verify retry grades each requirement with a scenario name and gives a row for each, the new rows SHALL replace the old rows of that name. Otherwise each old row of an earlier round SHALL stay, but one new row SHALL replace one old row that names the same test. A `ctl-absent` row SHALL show that a name has fewer matrix rows than requirements with a grade.

#### Scenario: A retry of one of the two requirements
- **WHEN** round 1 gave requirements A and B a matrix row each for `Unknown flag`, the test of the row of A failed, and the retry in round 2 grades B alone
- **THEN** the coverage matrix keeps the row of A with its failed run, and the verdict is `changes-requested`

#### Scenario: Two rows of one requirement
- **WHEN** the test of the row of A failed in round 1, and a retry that grades B alone gives two rows for `Unknown flag`
- **THEN** the coverage matrix keeps the row of A with its failed run

#### Scenario: One row for two requirements
- **WHEN** A and B are graded, and the coverage matrix holds one row for `Unknown flag`
- **THEN** the ledger holds an open `ctl-absent` row for `Unknown flag`

#### Scenario: One test for two requirements
- **WHEN** A and B have a row each with the same test, and a retry that grades B alone gives one row with that test
- **THEN** the coverage matrix holds a row of round 1 and the row of the retry

#### Scenario: A retry of both requirements
- **WHEN** the retry gives A and B a row each for `Unknown flag`, and no run names the test of the row of A
- **THEN** the coverage matrix holds both new rows, the row of A is `not-run`, and the verdict is not `approve`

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
This requirement covers each run of `review.md` that a rerun of a verify retry does not carry, if it failed or has a `Verify with` command. IF `--runs` holds no run of its command, THEN the merge SHALL exit 2, name the command and leave `review.md` as it was. A failed run SHALL be free to leave only if it names the test of a matrix row that the rerun replaced with rows whose tests ran, and no `Verify with` command and no other matrix row names it.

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

#### Scenario: Two reruns in a row
- **WHEN** a retry recorded a failed run of a test, and the first rerun repeats that run but gives no matrix row that names the test
- **AND** a second rerun records no run of that test
- **THEN** the second merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A failed run beside a shared scenario name
- **WHEN** two requirements share the scenario `Unknown flag`, the retry gave one of them a row and recorded a failed run of its test
- **AND** a rerun at the same head gives neither that row nor a run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A row that names no test
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun at the same head gives that scenario a row of status `missing` and records no run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A command that fails again
- **WHEN** a retry recorded a failed run of a `Verify with` command, and a rerun at the same head records a failed run of it too
- **THEN** the merge exits 0, and `## Verification runs` holds one failed run of that command with the round of the rerun

#### Scenario: A passed run of a task command
- **WHEN** a retry recorded a passed run of a `Verify with` command of `tasks.md`, and a rerun at the same head records no run of that command
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A new test that did not run
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun gives that scenario a row with another test and records no run of it
- **THEN** the merge exits 2 and names the command of the first test, and `review.md` does not change

#### Scenario: A failed run of a test that the rerun replaced
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun at the same head gives that scenario a row with another test and records a run of it
- **AND** `tasks.md` and the matrix of the rerun do not name the first test
- **THEN** the merge does not refuse, and `## Verification runs` holds no run of the first test

### Requirement: A resolved row that comes back opens again
A `resolved` row is not a closed row, because the merge set it and not the operator. WHEN a finding or a controller row matches a `resolved` row, the merge SHALL clear the disposition and write `reopened from resolved` in the basis. A `ctl-absent` or `ctl-ungraded` row SHALL take the severity of the new sighting, and any other row the higher of the two. The row SHALL appear under `## Findings` with the `mark` `new-evidence` and count in the verdict. A `ctl-lens` row SHALL get a new row instead.

#### Scenario: A gap that an earlier round resolved
- **WHEN** round 2 resolved the `ctl-absent` row `R-1` of `Unknown flag`, and a rerun of the retry in round 3 grades its requirement but gives no row for that scenario
- **THEN** `R-1` is open under `## Findings`, `## Repeats` does not list it, and the verdict is `approve-with-notes`

#### Scenario: An ungraded requirement that an earlier round resolved
- **WHEN** round 2 resolved the `ctl-ungraded` row `R-1`, and a rerun of the retry in round 3 leaves that requirement out
- **THEN** `R-1` is an open `blocker`, and the verdict is `changes-requested`

#### Scenario: A requirement that fails again
- **WHEN** round 2 resolved the `ctl-requirement` row `R-1`, and the verify pass in round 3 grades that requirement `NOT MET`
- **THEN** `R-1` is an open `blocker`, and the verdict is `changes-requested`

#### Scenario: A finding that comes back lower
- **WHEN** round 2 resolved a `blocker` of `osr-verify`, and a finding of round 3 names that row with the severity `should-fix`
- **THEN** the row is an open `blocker`, and the verdict is `changes-requested`

### Requirement: A rerun resolves what a first run resolves
WHEN a merge replaces a round, it SHALL resolve a `fixed` row or a `ctl-lens` row under the same conditions as a merge that replaces nothing. A row whose fix was recorded after the replaced round SHALL stay `fixed`, because the rerun does not read that commit. A finding that names a `ctl-lens`, `ctl-absent` or `ctl-ungraded` row as its earlier row SHALL get a row of its own, because the merge closes those rows with no triage.

#### Scenario: A lens that the rerun completes
- **WHEN** a retry ended `partial` and kept the `ctl-lens` row `R-2` open, and a rerun at the same head ends `ok`
- **THEN** `R-2` is `resolved`

#### Scenario: A finding that names an open lens row
- **WHEN** `R-2` is an open `ctl-lens` row, and an `ok` envelope holds a `blocker` that names `R-2` as its earlier row
- **THEN** the finding is an open `blocker` with a new id, `R-2` is `resolved`, and the verdict is `changes-requested`

#### Scenario: A fix between the two runs
- **WHEN** the author records `R-1` of round 2 as `fixed` after that round, and a rerun of round 2 does not report `R-1`
- **THEN** `R-1` stays `fixed`

### Requirement: An ungraded requirement alone does not escalate
IF each open `blocker` of the second retry is a `ctl-ungraded` row, THEN the merge SHALL write no `## Escalation` section and no escalation in `## Rounds`. Otherwise `## Escalation` SHALL name each other open `blocker`. WHEN a merge replaces an escalated round, the decision of the round SHALL name an escalation only if the new merge escalates. After a last retry with no escalation, the prior step of a later head SHALL exit 2 and name the rerun at the head of that retry and `--full --reason`.

#### Scenario: The last retry leaves out a requirement
- **WHEN** the second retry grades each failed requirement `MET` and leaves out `The tool prints help`, which is `not graded`
- **THEN** the verdict is `changes-requested`, and `review.md` holds no `## Escalation`

#### Scenario: A failed requirement beside an ungraded one
- **WHEN** the second retry grades one requirement `NOT MET` and leaves out `The tool prints help`, which is `not graded`
- **THEN** `## Escalation` names the first requirement and not `The tool prints help`

#### Scenario: A new commit after a last retry with no escalation
- **WHEN** the second retry left `The tool prints help` ungraded and did not escalate, and the prior step runs at a later head
- **THEN** it exits 2, says that the retry left requirements ungraded, and does not say that the round escalated

#### Scenario: A complete rerun of an escalated round
- **WHEN** a rerun of the escalated second retry grades each requirement `MET`
- **THEN** `review.md` holds no `## Escalation`, and the decision of that round names no escalation
