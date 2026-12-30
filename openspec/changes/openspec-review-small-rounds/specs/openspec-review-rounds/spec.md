# Spec Delta

## ADDED Requirements

### Requirement: The prior step and the gate keep a file current by one rule
WHEN the prior step looks for the changed files after an approval, it SHALL drop each file that the archive gate keeps current by its recorded patch. Both SHALL use the same function, before the change lands on the default branch and after it.

#### Scenario: A base edit and no edit of the branch
- **WHEN** a round approved, a merge of the default branch edits another line of a reviewed file that the change edits, and no commit of the branch edits a reviewed file
- **THEN** the prior step names no changed file, and the archive gate accepts the record

#### Scenario: After the change landed
- **WHEN** the change landed on the default branch, a later commit of that branch edits a reviewed file, and the prior step runs with `--base` of the commit before the landing
- **THEN** that file does not count as changed

#### Scenario: Git cannot compare the patches
- **WHEN** the comparison of the recorded patches fails
- **THEN** the next round is a pass, and its line gives the reason

#### Scenario: A file with no recorded patch
- **WHEN** a commit edits `openspec/review.json` or a binary file that the change edits
- **THEN** the file counts as changed, whatever the base holds

#### Scenario: The branch takes back its edit of a file that the base edited
- **WHEN** a merge of the default branch edits a reviewed file, and a commit then removes one line that the change had added to it
- **THEN** the file counts as changed

### Requirement: A narrow round reads an unnamed document
WHEN a changed file of the change ends in `.md`, `.mdx`, `.rst` or `.adoc`, the head holds it, and no requirement names it, the round SHALL stay narrow. The file SHALL add no requirement. Each verify prompt SHALL hold an `unnamed files:` line with each such file, and `verify` SHALL read each such file, also when the round grades no requirement. These rounds SHALL count toward the two narrow rounds.

#### Scenario: One late documentation fix
- **WHEN** a pass approved five requirements, and one commit changes a documentation page of the change that no requirement names
- **THEN** the prior step prints `narrow` with `grades 0 of 5 requirements`, writes `prompts/osr-verify.txt` with `unnamed files:` naming the page, and the merge keeps the five grades and can end with `approve`

#### Scenario: A documentation fix and a test fix
- **WHEN** one commit changes such a page and a test file that the matrix row of one requirement names
- **THEN** the narrow round grades that requirement, and the `unnamed files:` line names the page only

#### Scenario: The suffix in capitals
- **WHEN** the unnamed page ends in `.MD`
- **THEN** the round is narrow

#### Scenario: A deleted page
- **WHEN** one commit deletes a page of the change that no requirement names
- **THEN** the next round is a pass, and its line names the page

#### Scenario: A document of the change directory
- **WHEN** one commit changes the text of `design.md` of the change
- **THEN** the next round is a pass

#### Scenario: A third late documentation fix
- **WHEN** two narrow rounds followed the latest pass, and one commit changes an unnamed page
- **THEN** the next round is a pass, and its line names the limit

### Requirement: An unread document is a blocker
IF a round whose prompts hold an `unnamed files:` line has `verify` report `partial` or `blocked`, THEN the merge SHALL make the `ctl-lens` row of `verify` a `blocker`.

#### Scenario: A partial small round
- **WHEN** a narrow round reads one unnamed page, grades no requirement, and the envelope is `partial`
- **THEN** the verdict is `changes-requested`

#### Scenario: A rerun that reads it
- **WHEN** that round runs again at the same head and `verify` reports `ok`
- **THEN** no `ctl-lens` row is open, and the verdict is `approve`

### Requirement: A rerun and a retry after a narrow round read its documents again
WHEN a round is a rerun of a narrow round, or a retry of a run that a narrow round began, each verify prompt SHALL hold an `unnamed files:` line with each document of the change, outside the change directory, that differs between the head of the round before that narrow round and the head, or the head of a round of that run.

#### Scenario: A retry after a partial narrow round
- **WHEN** a narrow round with one graded requirement and one unnamed page got a `partial` envelope, a commit follows, and the retry reports `ok`
- **THEN** the retry prompt names the page

#### Scenario: A retry that is partial again
- **WHEN** that retry gets a `partial` envelope
- **THEN** the verdict is `changes-requested`

### Requirement: No round is needed when nothing changed
IF the latest implementation round asked for no change, the head moved, no file of the change changed, each requirement has a grade, `verify` reported `ok` and no run of `--runs` failed, THEN the prior step SHALL exit 2 without `--full`, say that no round is needed, and name `--full --reason`.

#### Scenario: Only the record was committed
- **WHEN** a pass approved, and the only commit after it adds `review.md`
- **THEN** the prior step exits 2, says that no round is needed, and leaves `review.md` unchanged

#### Scenario: A partial verify
- **WHEN** each requirement has a grade, `verify` was `partial`, and only `review.md` was committed after the round
- **THEN** the round is a pass

#### Scenario: A failed run
- **WHEN** no reviewed file changed, and `--runs` holds a failed run
- **THEN** the round is a pass

#### Scenario: A rerun at the same head
- **WHEN** the prior step runs again at the head of an approved round
- **THEN** it plans a rerun of that round

#### Scenario: After two narrow rounds
- **WHEN** two narrow rounds followed the latest pass, the second approved, and no reviewed file changed
- **THEN** the prior step says that no round is needed

#### Scenario: The operator asks for a pass anyway
- **WHEN** no reviewed file changed, and the prior step runs with `--full --reason`
- **THEN** the round is a pass

### Requirement: A small fix after a narrow round is a retry
IF a retry has nothing to grade, a narrow round began its run, and the files that changed since the latest round are unnamed documents only, THEN the round SHALL stay a `retry` that grades no requirement, and not a pass. The limit of two retries SHALL apply to it.

#### Scenario: A finding in an unnamed page
- **WHEN** a narrow round with no requirement ends with a `blocker`, the row is recorded `fixed`, and a commit changes the page
- **THEN** the prior step prints `retry`, and `unnamed files:` names the page

#### Scenario: The fix edits code
- **WHEN** the fix commit changes a code file that no requirement names
- **THEN** the next round is a pass

#### Scenario: The finding was refuted
- **WHEN** the operator refuted the finding, and no reviewed file changed
- **THEN** the next round is a pass

## MODIFIED Requirements

### Requirement: A round after an approval grades what changed
WHEN the latest implementation round asked for no change, and a commit then changed a reviewed file that no recorded patch keeps current, the next round SHALL be of the kind `narrow`. It SHALL grade each requirement whose evidence, or a test of whose matrix rows, names a changed file, and each requirement whose grade is not `MET`. A quoted line of the evidence SHALL not name a file. The merge SHALL keep the grades and the matrix rows of the other requirements.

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

#### Scenario: The base edited a reviewed file
- **WHEN** a merge of the default branch edits another line of a reviewed file that the change edits, and one commit changes a file that one requirement names
- **THEN** the narrow round grades that requirement only, and its `changed files:` line does not name the file of the merge

#### Scenario: The branch edited a file that the base edited too
- **WHEN** a merge of the default branch edits a reviewed file, and a commit of the branch then edits that file
- **THEN** the `changed files:` line names the file

### Requirement: A round that cannot be narrow is a pass
IF a changed file that is no unnamed document does not show which requirements to grade again, or the operator asks for `--full`, THEN the round after an approval SHALL be a pass over the whole change. The line of the prior step SHALL give the reason. If one file is the reason and it is no delta spec, the line SHALL name it.

#### Scenario: A file that no requirement names
- **WHEN** one commit changes a reviewed `.py` file that no evidence and no matrix row names
- **THEN** the next round is a pass, and its line names that file

#### Scenario: One named file and one other file
- **WHEN** one commit changes a file that a requirement names and a `.yaml` file that no requirement names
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
- **WHEN** one commit adds a test file or a documentation page to the change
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
- **WHEN** each reviewed file has its reviewed content, one requirement is `not graded`, and the head moved
- **THEN** the next round is a pass

### Requirement: A rerun of a narrow round grades the same requirements
WHEN a merge replaces a narrow round, the round SHALL stay of the kind `narrow`, or be a pass if the head of the round before it is no commit. It SHALL grade each requirement that the replaced round graded and each requirement whose grade is not `MET`.

#### Scenario: A second merge at the same head
- **WHEN** a narrow round graded one of five requirements, and the prior step runs again at the same head
- **THEN** the prior step prints `narrow`, the verify prompt names that requirement only and holds no `changed files:` line, and the other four grades stay

#### Scenario: A rerun after a partial envelope
- **WHEN** a narrow round left a requirement `not graded`, and the rerun grades it `MET` with its matrix rows
- **THEN** the ledger holds no open `ctl-ungraded` row for that requirement, and the verdict is `approve`

#### Scenario: The head before the narrow round is gone
- **WHEN** a narrow round runs again, and the repository holds no commit for the head of the round before it
- **THEN** the round is a pass, and its line says so

#### Scenario: A rerun of a round that reads a document
- **WHEN** a narrow round read an unnamed document, and the prior step runs again at the same head
- **THEN** each verify prompt holds an `unnamed files:` line that names the document

### Requirement: Two narrow rounds lead to a pass
WHEN the implementation phase holds two narrow rounds since its latest pass, the next round after an approval SHALL be a pass, unless no round is needed, and its line SHALL say that the limit is the reason.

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

### Requirement: A retry with nothing to grade is a pass
IF the round would be a verify retry and no row of `## Requirements` in `review.md` is below `MET`, THEN the round SHALL be a pass, except the retry of "A small fix after a narrow round is a retry". The refusals of a retry SHALL apply first. This SHALL hold for a rerun of a retry too. That pass SHALL carry the live failed runs of the earlier rounds, a rerun those of the replaced run too, and no passed one, and its merge SHALL need a run of each `Verify with` command.

#### Scenario: The only blocker was refuted
- **WHEN** a verify pass graded each requirement `MET` with one `blocker` finding, the operator refuted it, and a commit follows
- **THEN** the prior step plans a pass, and says that a retry has nothing to grade

#### Scenario: A plan check before the retry
- **WHEN** a verify pass asked for a change, a plan check then wrote `review.md` with no `## Requirements` table, and a commit follows
- **THEN** the next implementation round is a pass

#### Scenario: A rerun of a retry that graded nothing
- **WHEN** an older retry kept every requirement `MET` from an earlier round, and the prior step runs at its head again
- **THEN** the round is a pass

#### Scenario: A failed command that the pass does not run
- **WHEN** a verify pass with each requirement `MET` recorded a failed run of a `Verify with` command, its row was recorded `fixed`, and `--runs` of the next pass holds no run of that command
- **THEN** the merge exits 2 and names the command

#### Scenario: A failed test that the new matrix no longer names
- **WHEN** a verify pass recorded a failed run of the test of a matrix row, and the next pass names another test for that row and holds no run of the failed one
- **THEN** `## Verification runs` still holds the failed run, and the verdict is `changes-requested`

#### Scenario: A requirement below MET
- **WHEN** one row of `## Requirements` is `NOT MET`
- **THEN** the round is a retry

#### Scenario: A file of the change is not committed
- **WHEN** a pass with each requirement `MET` asked for a change, and the prior step runs while a file of the change is not committed
- **THEN** the prior step exits 2, as for any retry
