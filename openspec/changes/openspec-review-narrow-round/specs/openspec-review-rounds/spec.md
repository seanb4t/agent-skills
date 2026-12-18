# Spec Delta

## ADDED Requirements

### Requirement: A round after an approval grades what changed
WHEN the latest implementation round asked for no change, and a commit then changed a reviewed file, the next round SHALL be of the kind `narrow`. It SHALL grade each requirement whose evidence, or a test of whose matrix rows, names a changed file, and each requirement whose grade is not `MET`. The merge SHALL keep the grades and the matrix rows of the other requirements.

#### Scenario: One late test case
- **WHEN** round 1 approved five requirements, and one commit then changes a test file that the matrix row of one requirement names
- **THEN** the prior step prints `narrow`, the verify prompt names that requirement only, and `review.md` keeps the other four grades with the round 1

#### Scenario: A file that two requirements name
- **WHEN** one commit changes a file that the evidence of one requirement and the matrix row of another requirement name
- **THEN** the narrow round grades both requirements

#### Scenario: A deleted file
- **WHEN** one commit deletes a file that the evidence of one requirement names, and the file list against the base still holds the file
- **THEN** the narrow round grades that requirement

#### Scenario: A requirement with no grade
- **WHEN** round 1 ended with `approve-with-notes` and one requirement `not graded`, and one commit changes a file that another requirement names
- **THEN** the narrow round grades both requirements

#### Scenario: A shared scenario name
- **WHEN** a changed file belongs to requirement A, and requirement B has a scenario with the same name as one of A
- **THEN** the narrow round grades A and B

#### Scenario: A chain of shared names
- **WHEN** a changed file belongs to A, A shares a scenario name with B, and B shares another scenario name with C
- **THEN** the narrow round grades A, B and C

#### Scenario: The approval came from a retry
- **WHEN** round 1 asked for a change, the retry in round 2 approved, and one commit then changes a file that one requirement names
- **THEN** round 3 is a narrow round that grades that requirement

### Requirement: A round that cannot be narrow is a pass
IF one changed file does not show which requirements to grade again, or the operator asks for `--full`, THEN the round after an approval SHALL be a pass over the whole change. The line of the prior step SHALL give the reason. If one file is the reason, the line SHALL name it.

#### Scenario: A file that no requirement names
- **WHEN** one commit changes a reviewed file that no evidence and no matrix row names
- **THEN** the next round is a pass, and its line names that file

#### Scenario: One named file and one other file
- **WHEN** one commit changes a file that a requirement names and a file that no requirement names
- **THEN** the next round is a pass, and its line names the second file

#### Scenario: A path that ends like another path
- **WHEN** one commit changes `a/b.py`, and the evidence and the matrix rows name only `x/a/b.py` and `a/b.pyi`
- **THEN** the next round is a pass, and its line names `a/b.py`

#### Scenario: The operator asks for a pass
- **WHEN** round 1 approved, one commit changes a file that a requirement names, and the prior step runs with `--full --reason`
- **THEN** the next round is a pass that grades each requirement

#### Scenario: A new file
- **WHEN** one commit adds a test file to the change
- **THEN** the next round is a pass, and its line names that file

#### Scenario: A text edit of the proposal
- **WHEN** one commit changes the text of `proposal.md` of the change
- **THEN** the next round is a pass, and its line names `proposal.md`

#### Scenario: A checkbox mark
- **WHEN** one commit only marks a checkbox of `tasks.md`, and another changes a file that one requirement names
- **THEN** the next round is a narrow round

#### Scenario: The delta specs changed
- **WHEN** one commit changes a delta spec
- **THEN** the next round is a pass that grades each requirement

#### Scenario: A wrong base
- **WHEN** the file list of the change against the base misses a file of `## Reviewed files` that is outside the change directory and is not `openspec/review.json`
- **THEN** the next round is a pass, and its line says that the base misses a reviewed file

#### Scenario: A record with no reviewed files
- **WHEN** `review.md` holds no `## Reviewed files` section
- **THEN** the next round is a pass

#### Scenario: A change that is not committed
- **WHEN** a file of the change directory has an edit that is not committed
- **THEN** the next round is a pass

#### Scenario: No changed file
- **WHEN** each reviewed file has its reviewed content, and the head moved
- **THEN** the next round is a pass

### Requirement: Two narrow rounds lead to a pass
WHEN the implementation phase holds two narrow rounds since its latest pass, the next round after an approval SHALL be a pass, and its line SHALL say that the limit is the reason.

#### Scenario: A second late commit
- **WHEN** round 1 is a pass, round 2 is narrow and approved, and one commit changes a file that one requirement names
- **THEN** round 3 is a narrow round

#### Scenario: A third late commit
- **WHEN** round 1 is a pass, rounds 2 and 3 are narrow, each one approved, and one commit changes a file that one requirement names
- **THEN** round 4 is a pass, and its line names the limit of two narrow rounds

#### Scenario: A retry between two narrow rounds
- **WHEN** round 1 is a pass, round 2 is narrow, round 3 is a retry and round 4 is narrow
- **THEN** the next round after the approval of round 4 is a pass

#### Scenario: After the new pass
- **WHEN** round 4 is a pass that approved, and one commit changes a file that one requirement names
- **THEN** round 5 is a narrow round

### Requirement: A narrow round keeps no old result of what it grades
The merge of a narrow round SHALL drop the old grade and the old matrix rows of each requirement that the round grades, before it reads the new envelopes. It SHALL ignore a matrix row whose scenario belongs to no requirement of the round, and SHALL print that row.

#### Scenario: A requirement that the agent leaves out
- **WHEN** a requirement of a narrow round had the grade `MET`, and the envelope is `partial` with no grade for it
- **THEN** `## Requirements` shows it as `not graded`, the ledger holds an open `ctl-ungraded` `blocker` for it, and the verdict is `changes-requested`

#### Scenario: A test that the late commit removed
- **WHEN** the old matrix row of a scenario names a test, and the new envelope gives that scenario a row of status `missing`
- **THEN** the coverage matrix holds only the new row for that scenario

#### Scenario: A matrix row outside the round
- **WHEN** the envelope of a narrow round that grades B gives a row for a scenario of A
- **THEN** the coverage matrix keeps the old row of A, and the merge prints the row that it left out

### Requirement: A narrow round rests on new test runs
The merge of a narrow round SHALL carry no run of an earlier round. IF `--runs` holds no run of a `Verify with` command of a task that is no proof task, THEN the merge SHALL exit 2, name the command and leave `review.md` as it was.

#### Scenario: A kept requirement whose test now fails
- **WHEN** a narrow round grades A, and the new run of the test of a kept matrix row of B fails
- **THEN** that row is `verified` `fail`, the ledger holds an open `ctl-verify` `blocker`, and the verdict is `changes-requested`

#### Scenario: A kept requirement whose test did not run
- **WHEN** a narrow round grades A, and `--runs` holds no run of the test of a kept matrix row of B
- **THEN** that row is `not-run`, and the verdict is not `approve`

#### Scenario: A task command that did not run
- **WHEN** `--runs` of a narrow round holds no run of a `Verify with` command of `tasks.md`
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: The command of a proof task
- **WHEN** `--runs` of a narrow round holds each `Verify with` command but the one of a proof task
- **THEN** the merge does not refuse

### Requirement: A narrow round starts a count of retries
WHEN a narrow round asks for a change, the next round SHALL be a retry, and two retries SHALL be allowed after the narrow round. A retry before the narrow round SHALL not count. IF the author recorded a fix and the head did not move, THEN the next round SHALL be refused.

#### Scenario: A failure after two earlier retries
- **WHEN** round 1 is a pass, rounds 2 and 3 are its two retries, round 3 approved, round 4 is a narrow round that asks for a change, and the author commits a fix
- **THEN** round 5 is retry 1 of 2

#### Scenario: A fix that is not committed
- **WHEN** a narrow round asked for a change, a row was triaged `fixed` after it, and the head is still the head of that round
- **THEN** the round is refused, and the message says to commit the fixes first

### Requirement: A rerun of a narrow round grades the same requirements
WHEN a merge replaces a narrow round, the round SHALL stay of the kind `narrow`. It SHALL grade each requirement that the replaced round graded and each requirement whose grade is not `MET`.

#### Scenario: A second merge at the same head
- **WHEN** a narrow round graded one of five requirements, and the prior step runs again at the same head
- **THEN** the prior step prints `narrow`, the verify prompt names that requirement only and holds no `changed files:` line, and the other four grades stay

#### Scenario: A rerun after a partial envelope
- **WHEN** a narrow round left a requirement `not graded`, and the rerun grades it `MET` with its matrix rows
- **THEN** the ledger holds no open `ctl-ungraded` row for that requirement, and the verdict is `approve`
