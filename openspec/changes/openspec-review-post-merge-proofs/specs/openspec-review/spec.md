# Spec Delta

## ADDED Requirements

### Requirement: A post-merge group holds the proof tasks
A task under a `##` heading of `tasks.md` whose title begins `Post-merge`, after an optional group number, is a proof task. `spec_check.py` SHALL fail a proof task that does not hold exactly one `Verify with` command, or that covers no requirement. It SHALL also fail a list item of a post-merge group that is not read as a task, a group with no task, and a proof task whose number another task has.

#### Scenario: A complete proof group
- **WHEN** each task under `## 3. Post-merge` holds one command and names a requirement in `Covers:`
- **THEN** `spec_check.py` reports no line for that group

#### Scenario: A heading with no number
- **WHEN** a task with `Covers: none` is under `## Post-merge`
- **THEN** `spec_check.py` fails and names the task

#### Scenario: Other headings
- **WHEN** a task with two commands is under `## 3. Checks before Post-merge`, or under `## 4. Docs` after a post-merge group
- **THEN** `spec_check.py` does not treat it as a proof task

#### Scenario: Two commands in one proof task
- **WHEN** a proof task holds two backticked commands after `Verify with`
- **THEN** `spec_check.py` fails and names the task

#### Scenario: A proof task that covers nothing
- **WHEN** a proof task says `Covers: none`
- **THEN** `spec_check.py` fails and names the task

### Requirement: The verify pass leaves a proof task open
`osr-verify` SHALL raise no `open-task` finding for a proof task. For a scenario whose only missing part is a test that a proof task supplies, it SHALL write a `post-merge` matrix row that names the task. It SHALL grade a requirement `MET` when its code holds and each untested scenario has such a row, with the task as test evidence. `osr-plan-edges` SHALL count a proof task as a planned proof.

#### Scenario: The verify agent text holds the rule
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** it names the `post-merge` status, excepts proof tasks from `open-task`, and keeps the code question for them
- **AND** its grade rule gives `MET` when the code holds and each untested scenario has a `post-merge` row
- **AND** its list of matrix statuses holds `post-merge`

#### Scenario: The edges agent text holds the rule
- **WHEN** the tests read the rendered `osr-plan-edges.md`
- **THEN** it says that a proof task is a proof of the scenarios that it covers

#### Scenario: The controller runs no proof before the merge
- **WHEN** the tests read `SKILL.md` of `openspec-review`
- **THEN** it tells the controller to run no command of a proof task in the implementation phase

### Requirement: The merge accepts a post-merge row only for its proof task
IF a matrix row has status `post-merge`, and `covered_by` does not name a proof task that covers each requirement with that scenario, THEN the merge SHALL add a `blocker` row. A retry SHALL keep the status of a row that it does not grade again.

#### Scenario: A retry keeps a post-merge row
- **WHEN** a retry grades another requirement than the one of a `post-merge` row
- **THEN** the row keeps its status, does not count as `not-run`, and the merge adds no row for it

#### Scenario: A row for its proof task
- **WHEN** a row with status `post-merge` names a proof task whose `Covers:` holds the requirement of the scenario
- **THEN** the merge adds no row for it, and the row does not count as `not-run`

#### Scenario: A row for an ordinary task
- **WHEN** a row with status `post-merge` names a task outside the post-merge group
- **THEN** the verdict is `changes-requested`, and a finding names the scenario

#### Scenario: A row for another requirement
- **WHEN** the named proof task covers no requirement that holds the scenario
- **THEN** the verdict is `changes-requested`, and a finding names the scenario

### Requirement: The merge lists the proofs that the change owes
The implementation merge SHALL write `## Post-merge proofs` in `review.md` with one row for each proof task: the task number, the requirements, the reviewed command, and empty cells for the command that ran, the exit code and the commit.

#### Scenario: Two proof tasks
- **WHEN** the implementation merge runs for a change with two proof tasks
- **THEN** the table holds two rows with their commands and no result

#### Scenario: No proof task
- **WHEN** `tasks.md` has no post-merge group
- **THEN** `review.md` has no `## Post-merge proofs` section

### Requirement: The proof command records a run after the change lands
`review_merge.py proof` SHALL read `<exit code> <command>` lines from `--runs`, and match them before any secret filter. For each proof task whose command has a line, it SHALL record that command, the exit code of the last such line and the current commit. It SHALL refuse, and write nothing, unless the current commit descends from the landing commit on the default branch, the default branch holds the current commit, `tasks.md` is committed, and `--runs` holds a line.

#### Scenario: Before the merge
- **WHEN** `proof` runs on the branch of the change, and the default branch holds no landing commit
- **THEN** it exits 2, and `review.md` is unchanged

#### Scenario: On the change branch after the merge
- **WHEN** the change landed, and `proof` runs on a commit of the old change branch
- **THEN** it exits 2, and `review.md` is unchanged

#### Scenario: A command that looks like a secret
- **WHEN** a proof command passes a token option, and `--runs` holds that command
- **THEN** the row of its task records the run

#### Scenario: A later run of one command
- **WHEN** a command has exit code 1 in an earlier line or call, and exit code 0 in a later one
- **THEN** its row holds exit code 0

#### Scenario: After a squash merge
- **WHEN** the change landed as one squash commit, and `proof` runs on the default branch with a run of each command
- **THEN** each row holds the command, the exit code and the current commit

#### Scenario: A corrected command
- **WHEN** the command of a proof task in `tasks.md` differs from the reviewed one, and the run names the new command
- **THEN** the row keeps the reviewed command, and holds the new command as the one that ran

#### Scenario: A task with no run
- **WHEN** `--runs` has a line for one of two proof tasks
- **THEN** the other row is unchanged, and the command names that task

#### Scenario: A run of no proof task
- **WHEN** a line of `--runs` holds a command that no proof task holds
- **THEN** it exits 2 and names the command, and `review.md` is unchanged

#### Scenario: A failed run
- **WHEN** the run of a proof task has exit code 1
- **THEN** its row holds exit code 1

### Requirement: The gate asks for each proof
The gate SHALL deny an archive unless each proof task of `tasks.md` has a row with exit code 0, the command that the task holds now with white space joined, and a commit that descends from the landing commit and that the current commit descends from. It SHALL also deny while `review.md` lists a proof task that `tasks.md` at the current commit does not hold, or a post-merge group holds a list item that is not read as a task.

#### Scenario: No proof yet
- **WHEN** the change landed, and no row holds a result
- **THEN** the gate denies the archive and names each proof task

#### Scenario: A failed proof
- **WHEN** a row holds exit code 1
- **THEN** the gate denies the archive and names that task

#### Scenario: Each proof passed
- **WHEN** `proof` recorded exit code 0 for each task after a squash merge
- **THEN** the gate does not deny the archive

#### Scenario: A proof of a commit outside this history
- **WHEN** the commit of a row is no ancestor of the current commit
- **THEN** the gate denies the archive and names that task

#### Scenario: A command with a pipe and two spaces
- **WHEN** a proof command holds `|`, `\` and two spaces in a row, and `proof` recorded exit code 0 for it
- **THEN** the gate does not deny the archive

#### Scenario: A command changed after its proof
- **WHEN** the command of a proof task changes after its row got exit code 0
- **THEN** the gate denies the archive and names that task

### Requirement: The guidance places the review before the merge
The `apply` instruction of the `spec-driven-reviewed` schema, and the guidance that `openspec-review-setup` writes, SHALL place the implementation review after the last task outside the post-merge group.

#### Scenario: The schema and the setup text
- **WHEN** the tests read `schema.yaml` and the setup `SKILL.md`
- **THEN** both name the last task outside the post-merge group, and neither names the final task group

## MODIFIED Requirements

### Requirement: The gate compares reviewed content, not paths
The covered files SHALL be the recorded files, the files of the change and the files under the change root. Exempt paths and the change's `review.md` SHALL not count. A file's reviewed content SHALL be its recorded content, else its content at the reviewed head. A difference at the current commit, task marks and proof commands of `tasks.md` cleared, SHALL make the review stale, unless a recorded patch still matches. A delta spec with an edit that is not committed SHALL stop the archive.

#### Scenario: A squash merge with the same content
- **WHEN** the reviewed head is no ancestor of the current commit, and each recorded file has the same content at the current commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A delta spec edit that is not committed
- **WHEN** the review approves the current commit, and a delta spec of the change differs on disk from that commit
- **THEN** the gate denies the archive and names the file

#### Scenario: A reviewed head that is no commit
- **WHEN** the reviewed head is no commit of the repository, and each recorded file has the same content at the current commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A removed file stays removed
- **WHEN** the reviewed head is no ancestor of the current commit, and the record lists a file as `absent`
- **AND** the current commit holds no such file
- **THEN** the gate does not deny the archive as stale

#### Scenario: A removed file is back
- **WHEN** the reviewed head is no ancestor of the current commit, and the record lists a file as `absent`
- **AND** the current commit holds that file
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: A recorded file changed
- **WHEN** one recorded file has other content at the current commit, and no recorded patch matches it
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: Task marks only
- **WHEN** the `tasks.md` of the change differs from its reviewed content only in its checkbox marks
- **THEN** the gate does not deny the archive as stale

#### Scenario: The default branch merged into the change
- **WHEN** the reviewed head is an ancestor of the current commit
- **AND** a merge of the default branch brings a file that the change does not touch
- **THEN** the gate does not deny the archive as stale

#### Scenario: A new file of the change
- **WHEN** the reviewed head is an ancestor of the current commit
- **AND** a later commit adds a file to the change that the record does not list
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: The review committed after its round
- **WHEN** the merge wrote `review.md` at the reviewed head `A`, and commit `B` adds only that `review.md`
- **THEN** the gate does not deny the archive at `B` as stale

#### Scenario: A change file after a merge to the default branch
- **WHEN** the change merged into the default branch with its history
- **AND** `review.md` is an implementation review, and a later commit on that branch rewrote a spec delta of the change
- **THEN** the gate denies the archive, and the reason names that spec delta

#### Scenario: A record from the old merge
- **WHEN** `review.md` holds a `## Reviewed files` record that the current merge wrote, and the reviewed head is no ancestor
- **AND** each recorded file has its recorded content at the current commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A record with no patch hash
- **WHEN** `## Reviewed files` holds no patch hash, and the base branch changed another line of a recorded file
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: No record and no ancestor
- **WHEN** `review.md` holds no reviewed-content record, and the reviewed head is no commit of the repository
- **THEN** the gate denies the archive and asks for a new review

#### Scenario: A corrected proof command
- **WHEN** the `tasks.md` of the change differs from its reviewed content only in the command of a proof task
- **THEN** the gate does not deny the archive as stale

#### Scenario: A changed proof task
- **WHEN** a commit changes the `Covers:` line of a proof task, or removes the task
- **THEN** the gate denies the archive, and the reason names `tasks.md`

#### Scenario: A changed command of an ordinary task
- **WHEN** a commit changes the command of a task outside the post-merge group
- **THEN** the gate denies the archive, and the reason names `tasks.md`

### Requirement: The verify pass checks tasks, decisions and invariants
`osr-verify` SHALL check the completeness and coherence of OpenSpec's verify step. A task that `apply.json` lists as not done, and that is no proof task, SHALL be a `blocker` with consequence `unmet-requirement`. A decision of `design.md` that the code does not follow SHALL be a `should-fix` with consequence `drift`. An `I<n>` of `## Invariants` not enforced at its `Enforced:` path, or whose test does not exist, SHALL be a `blocker` with consequence `wrong-behaviour`.

#### Scenario: An open task
- **WHEN** `apply.json` lists task 2.3 as not done
- **THEN** the envelope holds a `blocker` that names task 2.3

#### Scenario: An invariant enforced elsewhere
- **WHEN** `I1` names `scripts/openspec_review_gate.py`, and the check lives only in `scripts/review_merge.py`
- **THEN** the envelope holds a `blocker` that names `I1` and both paths
