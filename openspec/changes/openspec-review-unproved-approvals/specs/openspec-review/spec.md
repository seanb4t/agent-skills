# Spec Delta

## ADDED Requirements

### Requirement: A failed run blocks in a row of any status
WHEN the `verified` cell of a coverage matrix row is `fail`, the merge SHALL add one `ctl-verify` `blocker` for that row, whatever its status.

#### Scenario: A missing row whose test fails
- **WHEN** the requirement is graded `MET`, a matrix row has the status `missing` and names a test in `covered_by`, and the run of that test exits 1
- **THEN** `## Findings` holds one `ctl-verify` `blocker` that names the row, and the verdict is `changes-requested`

#### Scenario: A missing row whose test passes
- **WHEN** the same row names a test whose run exits 0
- **THEN** `## Findings` holds no `ctl-verify` row

### Requirement: The archive gate refuses an ungraded requirement
IF the `## Requirements` table of an implementation record holds a row whose grade is not `MET`, `PARTIAL` or `NOT MET`, as `not graded` is, THEN the archive gate and `openspec_review_check.py` SHALL refuse the record and name each such requirement. No disposition of a ledger row SHALL change that.

#### Scenario: A pass that stopped early
- **WHEN** an implementation `review.md` says `verdict: approve-with-notes`, lists `verify: partial`, and its `## Requirements` table shows `The tool prints help` as `not graded`
- **THEN** the hook denies the archive, and the reason names `The tool prints help`

#### Scenario: The operator accepted the row
- **WHEN** the same record shows the `ctl-ungraded` row of that requirement as `accepted`
- **THEN** the hook denies the archive

#### Scenario: Every requirement has a grade
- **WHEN** an approving implementation `review.md` holds only graded rows in `## Requirements`
- **THEN** the hook allows the command

#### Scenario: A record with no table
- **WHEN** an approving implementation `review.md` of an earlier version has no `## Requirements` section
- **THEN** the hook allows the command

#### Scenario: The record command
- **WHEN** `openspec_review_check.py` reads an implementation record with a `not graded` row and no other fault
- **THEN** it exits 1, and the reason line names the requirement
