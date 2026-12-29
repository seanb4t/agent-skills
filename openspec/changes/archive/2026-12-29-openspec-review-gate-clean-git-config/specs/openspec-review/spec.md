## ADDED Requirements

### Requirement: The archive gate runs no program that the repository configures

Each git call of the archive gate SHALL read no configuration of the repository that it reads, and SHALL take over only the repository format and the allowlisted content values, each with a value of its pattern. The configuration of the user and of the system still applies. If the gate cannot read the repository that way, it SHALL deny, and it SHALL NOT fall back to a call that reads the repository's configuration.

#### Scenario: A setting names a program

- **WHEN** the repository's own configuration, an included file, `config.worktree`, its hook directory or a nested repository names a program
- **THEN** the gate runs no such program

#### Scenario: An ordinary repository

- **WHEN** the repository is a plain one, a linked worktree, a reftable or SHA-256 repository, or a submodule checkout, or it holds a submodule outside the change
- **THEN** an approved and committed change is allowed
- **AND** an edit of a delta spec that is not committed is denied

#### Scenario: The gate cannot read the repository

- **WHEN** the repository has an unknown extension, an unknown value of an allowlisted key, a `core.worktree` that is not its work tree, or a committed file that git cannot read
- **THEN** the gate denies, and the reason says what it cannot read

#### Scenario: An edit that git status does not show

- **WHEN** a delta spec differs from the current commit, and an index flag, an ignore rule or an equal size and time hides that from git
- **THEN** the gate denies, and the reason names the file

#### Scenario: A replace ref or a graft that changes the merge base

- **WHEN** the merge base with the default branch differs with the replace refs and grafts of the repository, and the recorded head is not the current commit
- **THEN** the gate denies

#### Scenario: Git calls that take too long

- **WHEN** the git calls of one decision do not end inside their shared time limit
- **THEN** the gate denies before the time limit of its hook

#### Scenario: A shallow clone with no merge base

- **WHEN** the clone is shallow and has no merge base with the default branch, and the recorded head is not the current commit
- **THEN** the gate denies, and the reason says to run `git fetch --unshallow`

#### Scenario: Two names of one Unicode form

- **WHEN** the delta specs hold two names that differ only in their Unicode form
- **THEN** the gate denies, and the reason names them

#### Scenario: A link in the delta specs

- **WHEN** the delta specs hold a link
- **THEN** the gate denies, and the reason names it

#### Scenario: A submodule in the delta specs

- **WHEN** the delta specs of the change hold a submodule or a nested repository that git tracks, or are inside a submodule or another repository
- **THEN** the gate denies, and the reason names it

## MODIFIED Requirements

### Requirement: The gate finds the files of the change from the default branch
The files of the change SHALL be the files that differ between the current commit and its merge base with the default branch. `default_branch` in `openspec_review_lib.py` SHALL name that branch: `origin/HEAD`, else `origin/main`, else `main`. With no merge base, the files of the change SHALL be empty, and the gate SHALL compare the recorded files and those under the change root, but SHALL deny a shallow clone after a later commit.

#### Scenario: No default branch
- **WHEN** the repository has no `origin/HEAD`, no `origin/main` and no `main`, and each recorded file and each file under the change root has its reviewed content
- **THEN** the gate does not deny the archive as stale, and it raises no merge-base error

#### Scenario: The origin fallback
- **WHEN** the repository has no `origin/HEAD` and has `origin/main`
- **THEN** `default_branch` returns `origin/main`

#### Scenario: A shallow clone after a later commit
- **WHEN** a shallow clone has no merge base with the default branch, and the recorded head is not the current commit
- **THEN** the gate denies the archive
