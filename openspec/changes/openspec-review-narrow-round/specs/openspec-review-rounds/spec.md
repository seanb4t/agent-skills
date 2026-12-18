# Spec Delta

## ADDED Requirements

### Requirement: A round after an approval grades what changed
WHEN the latest implementation round asked for no change, and a commit then changed a reviewed file, the next round SHALL be of the kind `narrow`. It SHALL grade each requirement whose evidence, or a test of whose matrix rows, names a changed file, and each requirement whose grade is not `MET`. A quoted line of the evidence SHALL not name a file. The merge SHALL keep the grades and the matrix rows of the other requirements.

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

#### Scenario: A new file mode
- **WHEN** one commit changes only the file mode of a file that a requirement names, and the text of another file that a second requirement names
- **THEN** the narrow round grades both requirements

#### Scenario: A cited file that the change never edited
- **WHEN** the evidence of one requirement names a file that the change did not edit, a merge of the default branch changes that file, and one commit changes a file that a second requirement names
- **THEN** the narrow round grades both requirements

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

#### Scenario: A quote that mentions a file
- **WHEN** one commit changes `a/b.py`, and only the quoted line of one evidence item holds that path
- **THEN** the next round is a pass, and its line names `a/b.py`

#### Scenario: A file name with a line break
- **WHEN** one commit adds a file whose name holds a line break
- **THEN** the next round is a pass, and its line shows the name on one line

#### Scenario: The head of the round before is gone
- **WHEN** the repository holds no commit for the head of the latest round
- **THEN** the next round is a pass, and its line says so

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

#### Scenario: Two commands that the secret filter hides
- **WHEN** `tasks.md` names two commands that the secret filter hides, and `--runs` of a narrow round holds a run of the first only
- **THEN** the merge exits 2, and its message shows no secret

#### Scenario: A task that names the phrase
- **WHEN** the text of a task holds `Verify with` in backticks before its own `Verify with` command, and `--runs` of a narrow round holds that command
- **THEN** the merge does not refuse

#### Scenario: The command of a proof task
- **WHEN** `--runs` of a narrow round holds each `Verify with` command but the one of a proof task
- **THEN** the merge does not refuse

### Requirement: A narrow round keeps the gap of an earlier agent open
WHEN a `ctl-lens` row of `verify` is open and older than a narrow round, the merge of that round and of its retries SHALL keep the row open and list it in `## Findings`. A pass whose `verify` reports `ok` SHALL close it.

#### Scenario: A partial pass before the narrow round
- **WHEN** round 1 ended with `approve-with-notes` because `verify` was `partial`, and the narrow round 2 reports `ok`
- **THEN** the `ctl-lens` row is open with the round 2 as its `last` round, and the verdict is `approve-with-notes`

#### Scenario: A partial narrow round
- **WHEN** `verify` was `partial` in a narrow round only, and a rerun of that round reports `ok`
- **THEN** no `ctl-lens` row is open, and the verdict is `approve`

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

## MODIFIED Requirements

### Requirement: A third failed verify escalates
The implementation phase SHALL allow at most two retries after a verify pass or a narrow round. If the second retry still fails an entry, the merge SHALL write `verdict: changes-requested` and an `## Escalation` section under `# Review`. It SHALL name each failed entry and say that the operator picks whether the spec, the code or the test is wrong. No further pass SHALL start until the delta specs change or `--full --reason` is given. A change to the delta specs SHALL start the count again.

#### Scenario: Escalation
- **WHEN** the second retry grades `The gate names the file` as `NOT MET`
- **THEN** `review.md` says `verdict: changes-requested` and holds `## Escalation` that names that requirement

#### Scenario: A fourth pass is refused
- **WHEN** the operator starts a third retry with no change to the delta specs and no `--full`
- **THEN** the prior step exits 2 and names the escalation

#### Scenario: The spec changed
- **WHEN** the author changes the requirement in its delta spec after the escalation
- **THEN** the next verify pass runs, and it counts as the first pass

### Requirement: A lens row does not block the rerun of its lens
WHEN the planned round starts a lens again, the prior step SHALL let the open `ctl-lens` row of that lens through with no disposition. A `--full` pass starts every lens of its phase. A verify retry and a narrow round start `verify`. The prior step SHALL list the row in `prior.json` with an empty disposition.

#### Scenario: The row reaches the lens
- **WHEN** the prior step plans a verify retry over the open `ctl-lens` row `R-158` of `verify`
- **THEN** `prior.json` holds `R-158` with an empty disposition

### Requirement: A rerun lens row closes after the lens returns ok
This requirement covers a lens whose open `ctl-lens` row the prior step let through, but not a row that is older than a narrow round of the present run. WHEN the merge reads an `ok` envelope from that lens, it SHALL set the row's disposition to `resolved`. Its basis SHALL name the round. WHEN that lens is still `partial` or `blocked`, the row SHALL stay open, and its `last` round SHALL be the new round. The merge SHALL match the row by its lens, whatever the status.

#### Scenario: The lens returns ok
- **WHEN** the `ctl-lens` row `R-158` of `verify` is open, and every verify batch of the retry reports `ok`
- **THEN** the ledger row `R-158` has the disposition `resolved`, and its basis names the retry round

#### Scenario: The lens is partial again
- **WHEN** the `ctl-lens` row `R-158` of `verify` is open, and one verify batch of the retry reports `partial`
- **THEN** `R-158` stays open with the retry as its `last` round, and the ledger gets no second `ctl-lens` row for `verify`

#### Scenario: Partial, then blocked
- **WHEN** the open `ctl-lens` row `R-158` says `verify partial`, and one verify batch of the retry reports `blocked`
- **THEN** `R-158` stays open, its claim names `blocked`, and the ledger gets no second `ctl-lens` row for `verify`

### Requirement: The gap rows of a partial verify do not block a verify rerun
WHEN the planned round starts `verify`, the prior step SHALL let the open `ctl-absent` and `ctl-ungraded` rows of the latest round through with no disposition, as it does the `ctl-lens` row of `verify`. A verify pass, a verify retry and a narrow round start `verify`. The prior step SHALL list each such row in `prior.json` with an empty disposition.

#### Scenario: A retry over the gap rows
- **WHEN** the untriaged rows of the latest round are the `ctl-lens` row of `verify`, the `ctl-absent` row `R-31` and the `ctl-ungraded` row `R-40`, and the prior step plans a verify retry
- **THEN** the command exits 0, and `prior.json` holds `R-31` and `R-40` with an empty disposition

#### Scenario: A gap row beside a real row
- **WHEN** the untriaged rows of the latest round are the `ctl-absent` row `R-31` and the `should-fix` row `R-7` of `verify`, and the prior step plans a verify retry
- **THEN** the command exits 2 and names `R-7`, not `R-31`

### Requirement: A verify batch of a retry reads only its own fixed rows
The `osr-verify` body of Claude Code SHALL name the fixed rows that a batch of a retry or a narrow round reads. These are the rows of `retry rows:` that belong to the requirements of its `verify requirements:` line. Batch 1 SHALL also read each row that belongs to no requirement of any batch of the round. The prior step SHALL keep one shared `retry rows:` line in each batch prompt.

#### Scenario: The rows a batch reads
- **WHEN** the rendered `osr-verify` body of Claude Code is read
- **THEN** its batch section says that a batch reads only the rows of `retry rows:` that belong to its `verify requirements`
- **AND** it says that batch 1 also reads each row that belongs to no requirement of any batch

#### Scenario: Batch prompts keep the shared line
- **WHEN** the prior step plans a retry with two verify batches and two fixed rows
- **THEN** each batch prompt holds the same `retry rows:` line, which names both rows
