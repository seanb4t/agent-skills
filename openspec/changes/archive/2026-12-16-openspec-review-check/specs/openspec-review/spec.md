# Spec Delta

## ADDED Requirements

### Requirement: A command reports whether a review record is current
WHEN `openspec_review_check.py` gets the name of a change, it SHALL exit 0 if the review record of that change is current. In every other case it SHALL exit 1 and print one reason line that names the change. A current record passes the record rules of the archive gate for its own phase. No covered file of a current record differs from its reviewed content. A change whose schema is not `spec-driven-reviewed` SHALL need no record. An error inside the command SHALL exit 1.

#### Scenario: A current plan record
- **WHEN** the change has a `review.md` with `phase: plan` and `verdict: approve`, and no file of the change directory changed after the review
- **THEN** the command exits 0

#### Scenario: A current implementation record
- **WHEN** the change has a `review.md` with `phase: implementation` and `verdict: approve-with-notes`, and no file of the change directory changed after the review
- **THEN** the command exits 0

#### Scenario: A change with no record
- **WHEN** the change uses the schema `spec-driven-reviewed` and has no `review.md`
- **THEN** the command exits 1
- **AND** the reason line names the change and the command `/sb-agent-skills:openspec-review <change> plan`, with the name of the change in it

#### Scenario: A record that asks for changes
- **WHEN** the `review.md` of the change says `verdict: changes-requested`
- **THEN** the command exits 1

#### Scenario: An approval over an open blocker row
- **WHEN** the `review.md` of the change says `verdict: approve`, and its `## Findings` table holds an open row of severity `blocker`
- **THEN** the command exits 1, and the reason line names the computed verdict `changes-requested`

#### Scenario: A record of a skipped plan pass
- **WHEN** the plan record lists each lens of the plan phase as `not-applicable`, and no file of the change directory changed after the review
- **THEN** the command exits 0

#### Scenario: A plan record that lacks a plan lens
- **WHEN** the `lenses` map of the plan record does not hold the lens `plan-edges`
- **THEN** the command exits 1

#### Scenario: A change of another schema
- **WHEN** the `.openspec.yaml` of the change says `schema: spec-driven`, and the change has no `review.md`
- **THEN** the command exits 0

#### Scenario: A change that names no schema
- **WHEN** the `.openspec.yaml` of the change holds no `schema:` key, `openspec/config.yaml` says `schema: spec-driven-reviewed`, and the change has no `review.md`
- **THEN** the command exits 1

#### Scenario: A change with no metadata file
- **WHEN** the change has no `.openspec.yaml`, `openspec/config.yaml` says `schema: spec-driven-reviewed`, and the change has no `review.md`
- **THEN** the command exits 1

#### Scenario: A name that is no change
- **WHEN** the name is no directory under `openspec/changes/`
- **THEN** the command exits 1, and the reason line holds the name

#### Scenario: A record that does not parse
- **WHEN** the `## Ledger` table of the `review.md` has a header that the merge does not write
- **THEN** the command exits 1

### Requirement: The command covers each file of the change directory
For a record of either phase, the command SHALL compare each file under the change root at the current commit with its reviewed content. The reviewed content of a file SHALL be its row in `## Reviewed files`, else its content at the recorded head. The command SHALL leave out the `review.md` of the change, SHALL ignore the checkbox marks of its `tasks.md`, and SHALL apply no exempt path. It SHALL cover no file outside the change root.

#### Scenario: A design edit after a plan review
- **WHEN** a commit after the plan review changes one sentence of the change's `design.md`
- **THEN** the command exits 1, and the reason line names `design.md`

#### Scenario: A design edit after an implementation review
- **WHEN** a commit after the implementation review changes one sentence of the change's `design.md`
- **THEN** the command exits 1, and the reason line names `design.md`

#### Scenario: Task marks after the review
- **WHEN** a commit after the review changes only checkbox marks of the change's `tasks.md`
- **THEN** the command exits 0

#### Scenario: A new task line after the review
- **WHEN** a commit after the review adds one task line to the change's `tasks.md`
- **THEN** the command exits 1, and the reason line names `tasks.md`

#### Scenario: A new file in the change directory
- **WHEN** a commit after the review adds a delta spec under the change's `specs/`
- **THEN** the command exits 1, and the reason line names the new file

#### Scenario: A file that leaves the change directory
- **WHEN** a commit after the review deletes the change's `clarify.md`
- **THEN** the command exits 1, and the reason line names `clarify.md`

#### Scenario: An exempt path that holds the change
- **WHEN** `openspec/review.json` lists `openspec/**` as exempt, and a commit after the review changes the change's `proposal.md`
- **THEN** the command exits 1

#### Scenario: A code edit after an implementation review
- **WHEN** a commit after the implementation review changes only a file outside the change root that `## Reviewed files` lists
- **THEN** the command exits 0

#### Scenario: A record with no table and a head that is gone
- **WHEN** the `review.md` holds no `## Reviewed files`, and its `head` is no commit of the repository
- **THEN** the command exits 1

### Requirement: The plan merge records the files of the change
A merge of the plan phase SHALL write `## Reviewed files` in `review.md`. The table SHALL hold each file under the change root at the reviewed head, with a hash of its content. The record SHALL leave out the `review.md` of the change. For the `tasks.md` of the change, the hash SHALL ignore the checkbox marks. IF a file of the change is not committed, or the head is no commit, THEN the merge SHALL write no record.

#### Scenario: The record of a plan merge
- **WHEN** the plan merge runs at a head that holds each file of the change
- **THEN** `review.md` lists the change's `proposal.md`, `design.md`, `tasks.md` and delta spec under `## Reviewed files`, each with its content hash
- **AND** the table holds no row for `review.md`

#### Scenario: A plan merge over a file that is not committed
- **WHEN** the plan merge runs, and the change's `design.md` differs on disk from the head
- **THEN** the merge exits 0, and `review.md` holds no `## Reviewed files`

#### Scenario: A plan merge at a head that is no commit
- **WHEN** the plan merge runs with a `--head` that names no commit
- **THEN** the merge exits 0, and `review.md` holds no `## Reviewed files`

#### Scenario: A rebase with no edit
- **WHEN** the plan merge wrote the table, and the recorded head is then no commit of the repository
- **AND** each file of the change directory has the same content at the current commit
- **THEN** `openspec_review_check.py` exits 0 for the change

#### Scenario: A rebase that edits the proposal
- **WHEN** the plan merge wrote the table, and a later commit changes the change's `proposal.md`
- **THEN** `openspec_review_check.py` exits 1 for the change, and the reason line names `proposal.md`
