# Spec Delta

## MODIFIED Requirements

### Requirement: The gate compares reviewed content, not paths
The covered files SHALL be the recorded files, the files of the change and the files under the change root. Exempt paths and the change's `review.md` SHALL not count. A file's reviewed content SHALL be its recorded content, else its content at the reviewed head. A difference at the current commit, task marks of `tasks.md` cleared, SHALL make the review stale, unless a recorded patch still matches. A delta spec with an edit that is not committed SHALL stop the archive.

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

## ADDED Requirements

### Requirement: The merge records the patch of each reviewed file
With `--base`, a merge of the implementation phase SHALL record a patch hash for each file that the change edits, outside the change root and other than `openspec/review.json`. The patch is the added lines, the removed lines and the file mode lines from the merge base to the reviewed head. A diff setting of the user or of the repository SHALL not change the hash. A binary file SHALL get no patch hash.

#### Scenario: The record of an edited file
- **WHEN** the implementation merge runs with `--base main`, and the reviewed head edits a file outside the change root
- **THEN** the row of that file in `## Reviewed files` holds a patch hash

#### Scenario: A file that the change does not edit
- **WHEN** the record lists `openspec/review.json`, and the change does not edit it
- **THEN** its row holds no patch hash

#### Scenario: A base edit in the same file
- **WHEN** the base branch adds a line far from the edit of the change, the change takes it in, and the merge runs again
- **THEN** the patch hash of the file is the same as before

#### Scenario: A diff setting of the user
- **WHEN** the git configuration names another diff algorithm and no path prefix
- **THEN** the merge records the same patch hash as with no setting

#### Scenario: A binary file and a file of the change
- **WHEN** the reviewed head edits a binary file and the change's `proposal.md`
- **THEN** neither row holds a patch hash

### Requirement: A patch keeps a file current before the change lands
A change lands with the commit that brings the `head:` line of its record to the default branch. WHILE no such commit is there, the gate SHALL accept a covered file outside the change root by its recorded patch hash. To match, the patch from the merge base with the default branch to the current commit has that hash.

#### Scenario: A base edit in a file of the change
- **WHEN** the change takes in a base commit that edits another line of a recorded file
- **THEN** the gate does not deny the archive as stale

#### Scenario: A rebased change
- **WHEN** the change is rebased over such a base commit, and the reviewed head is no commit of the repository
- **THEN** the gate does not deny the archive as stale

#### Scenario: A new edit after the review
- **WHEN** a commit after the review changes one more line of a recorded file
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: An exempt list that the base edits too
- **WHEN** the change edits `openspec/review.json`, and the change takes in a base commit that edits another line of it
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: A reverted edit
- **WHEN** a commit after the review puts a recorded file back to its content at the merge base
- **THEN** the gate denies the archive, and the reason names that file

### Requirement: A patch keeps a file current after the change lands
WHILE the default branch holds the landing commit, the gate SHALL accept a covered file outside the change root by patch in one case only. The current commit descends from the landing commit and adds no patch to the file against its merge base. The landing commit holds the reviewed content or the recorded patch. The landing commit is the newest first-parent commit of the default branch that added the `head:` line. Its patch is against its first parent.

#### Scenario: A squash merge after the base moved
- **WHEN** the default branch edits another line of a recorded file, and the change then lands as one squash commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A merge commit after the base moved
- **WHEN** the same change lands as a merge commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A later commit on the default branch
- **WHEN** a commit on the default branch after the landing commit edits a recorded file
- **THEN** the gate does not deny the archive as stale

#### Scenario: Code that changed after the review
- **WHEN** a commit after the review edits a recorded file, and the change then lands as one squash commit
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: An edit on the archive branch
- **WHEN** a branch off the default branch edits a recorded file after the landing commit
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: A checkout older than the landing commit
- **WHEN** the default branch holds the landing commit, and the current commit is the commit before it
- **THEN** the gate denies the archive, and the reason names a recorded file
