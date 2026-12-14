# Spec Delta

## ADDED Requirements

### Requirement: A local base that is behind gives way to its remote branch
WHEN `--base` names a local branch that is behind, `review_merge.py` SHALL compare with `origin/<name>`. This rule covers `phase`, `files` and `merge`. Each one SHALL name both branches on stderr. If `origin/<name>` holds each commit of the local branch and more, the branch is behind.

#### Scenario: A record after the change merged the newer remote branch
- **WHEN** local `main` is behind `origin/main`, the reviewed head merged `origin/main`, and the merge runs with `--base main`
- **THEN** `## Reviewed files` lists no file that only that merge brought in

#### Scenario: The file list with a base that is behind
- **WHEN** local `main` is behind `origin/main`, the head merged `origin/main`, and `files` runs with `--base main`
- **THEN** the list holds no file that only that merge brought in

#### Scenario: A local base that is ahead or has diverged
- **WHEN** local `main` holds a commit that `origin/main` lacks
- **THEN** the command compares with local `main`

#### Scenario: A base with no remote branch
- **WHEN** `--base` names a local branch, and `origin` has no branch of that name
- **THEN** the command compares with the local branch

## MODIFIED Requirements

### Requirement: The merge records the reviewed content
An implementation merge SHALL record each reviewed file and a hash of its content in `review.md`. The reviewed files SHALL be the files that differ between the reviewed head and its merge base with the base. The base is `--base`, else the default branch. A moved file SHALL count as one removed file and one new file. It SHALL write no record for an empty list. The record SHALL leave out the `review.md` of the change. The hash of its `tasks.md` SHALL ignore checkbox marks.

#### Scenario: The record of an implementation merge
- **WHEN** the implementation merge runs with `--base main`, and the reviewed head changes two files against its merge base with `main`
- **THEN** `review.md` lists those two files under `## Reviewed files`, each with its content hash

#### Scenario: A file that the change removes
- **WHEN** the reviewed head removes a file that its merge base holds
- **THEN** `## Reviewed files` lists that file with the word `absent`

#### Scenario: A file that the change moves
- **WHEN** the reviewed head moves a file of its merge base to a new path
- **THEN** `## Reviewed files` lists the old path with the word `absent` and the new path with its content hash

#### Scenario: A merge with no base
- **WHEN** the implementation merge runs with no `--base`, and the repository has a default branch
- **THEN** `## Reviewed files` lists the files that differ from the merge base with that branch

#### Scenario: A merge with no default branch
- **WHEN** the implementation merge runs with no `--base`, and no default branch names a commit
- **THEN** the merge exits 0, and `review.md` holds no reviewed-content record
