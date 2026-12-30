# Spec Delta

## MODIFIED Requirements

### Requirement: One line per event until a deadline
The pr-watch script SHALL poll one pull request at a fixed interval until a `--deadline` passes or the pull request is closed or merged, and SHALL print one line per event: `merged`, `closed`, `deadline`, `check-failed <id>`, `check-cancelled <id>`, `checks-passed <head>`, `checks-unfinished <id>...`, `review-requested-changes`, `review-approved <id>`, `comment <id>`, `thread-resolved <id>`, and the `existing-` lines of the first poll.

#### Scenario: Merge
- **WHEN** the pull request merges while the script runs and no check is pending
- **THEN** the script prints `merged` and exits 0

#### Scenario: Deadline
- **WHEN** the deadline passes with the pull request still open
- **THEN** the script prints `deadline` and exits 3

### Requirement: An event line holds an id and no text of another party
The id of a `check-failed`, `check-cancelled` or `checks-unfinished` line SHALL be the Actions job URL, or an opaque hash, and never the check name, which the workflow author controls. A `checks-passed` line SHALL hold the SHA of the head commit. A `comment` line SHALL stand for an issue comment, an inline review comment, or the body of a commented or approved review.

#### Scenario: Inline review comment
- **WHEN** a reviewer leaves an inline comment on a file in the pull request
- **THEN** within one interval the script prints `comment <id>` with the comment's id, and never prints that id again

## ADDED Requirements

### Requirement: A passed head commit is reported once
WHEN two polls in a row read the same checks of a head commit, at least one check exists, and every check passed or is a replaced cancelled run, the pr-watch script SHALL print `checks-passed <head>` once for that head. WHILE any check failed, is pending or is in an unknown state, or the script cannot read the head commit or its checks, it SHALL NOT print the line.

#### Scenario: All checks pass
- **WHEN** two polls in a row show every check of the head commit concluded `SUCCESS`, `NEUTRAL` or `SKIPPED`
- **THEN** the second poll prints `checks-passed <head>`, and no later poll prints it again for that head

#### Scenario: A new head commit
- **WHEN** a new commit is pushed after `checks-passed` printed, and two polls then show its checks passed
- **THEN** the script prints `checks-passed` with the new head

#### Scenario: A check failed
- **WHEN** one check of the head commit failed and every other check passed, for any number of polls
- **THEN** no poll prints `checks-passed`

#### Scenario: A failed run beside a later passing run
- **WHEN** the checks of the head hold a failed run and a later passing run of the same check
- **THEN** no poll prints `checks-passed`

#### Scenario: A check is pending
- **WHEN** one check is queued, in progress or expected, and every other check passed
- **THEN** no poll prints `checks-passed`

#### Scenario: A state the script does not know
- **WHEN** a check concluded `STALE`, or a status has a state the script does not know
- **THEN** no poll prints `checks-passed`

#### Scenario: No checks
- **WHEN** the head commit has no check
- **THEN** no poll prints `checks-passed`

#### Scenario: A check that registers late
- **WHEN** one poll shows the only check passed and the next shows a second check in progress
- **THEN** neither poll prints `checks-passed`

#### Scenario: GitHub cannot be read
- **WHEN** every poll fails with a `gh` error
- **THEN** the script prints no `checks-passed`

### Requirement: A cancelled run is not a failure
The pr-watch script SHALL NOT print `check-failed` for a cancelled check run. WHEN no check is pending on two polls in a row, it SHALL print `check-cancelled <id>` once for each cancelled run that no run of the same workflow and check name replaced. Only a run that started no earlier and concluded `SUCCESS` or `NEUTRAL` replaces it.

#### Scenario: Replaced by a later pass
- **WHEN** a run was cancelled and a later run of the same check concluded `SUCCESS`
- **THEN** the script prints no line for the cancelled run, and `checks-passed` once every other check passed

#### Scenario: No later pass
- **WHEN** a run was cancelled, no later run of the same check passed, and two polls in a row show nothing pending
- **THEN** the script prints `check-cancelled <id>` once, and neither `check-failed` nor `checks-passed`

#### Scenario: Only an earlier pass
- **WHEN** a run was cancelled and the only passing run of the same check started before it
- **THEN** the script prints `check-cancelled <id>`

#### Scenario: A later run is still pending
- **WHEN** a run was cancelled and a later run of the same check is in progress
- **THEN** the script prints no `check-cancelled` line

### Requirement: A merge does not end the watch of pending checks
WHEN the pull request is merged and a check of its head commit is pending, the pr-watch script SHALL print `merged` at once and go on polling the checks until none is pending on two polls in a row or the deadline passes. It SHALL print each check line as before the merge, and no other line. IF a check is still pending when the watch ends, THEN it SHALL print `checks-unfinished` with the id of each. The exit status SHALL be 0, or 2 after repeated `gh` errors.

#### Scenario: A late failure
- **WHEN** the pull request merges with a check pending, and that check later fails
- **THEN** the script prints `merged`, then `check-failed <id>`, and exits 0

#### Scenario: A late pass
- **WHEN** the pull request merges with a check pending, and every check then passes
- **THEN** the script prints `merged`, then `checks-passed <head>`, and exits 0

#### Scenario: Pending at the deadline
- **WHEN** the pull request merged and a check is still pending at the deadline
- **THEN** the script prints `merged`, then `checks-unfinished <id>`, no `deadline` line, and exits 0

#### Scenario: GitHub fails after the merge
- **WHEN** the pull request merged with a check pending and the next three polls fail
- **THEN** the script prints `checks-unfinished <id>` and exits 2

#### Scenario: Comments after the merge
- **WHEN** a comment lands while the script follows the checks of a merged pull request
- **THEN** the script prints no `comment` line

### Requirement: The session reports a check result
In Claude Code (CLI and desktop) and in Codex (CLI and desktop), the pr-watch skill SHALL report `checks-passed` with the merge state, `check-cancelled` as a run that did not finish, a `check-failed` after a merge as a failure on the merged commit, and `checks-unfinished` as checks that nobody watches now. It SHALL NOT run the work after a merge a second time for a second `merged` line.

#### Scenario: Checks pass on an open pull request
- **WHEN** the script prints `checks-passed <head>`
- **THEN** in its next turn the session reports the review decision and the merge state

#### Scenario: Failure after the merge
- **WHEN** a `check-failed` line follows `merged`
- **THEN** the session reports the failed check and that the base branch may be broken, without the operator asking
