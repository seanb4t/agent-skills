# pr-watch Specification

## Purpose
A session follows a pull request to its merge or failure and learns of new review comments without the operator relaying the state.

## Requirements

### Requirement: One line per event until a deadline
The pr-watch script SHALL poll one pull request at a fixed interval until a `--deadline` passes, the pull request is closed, or it is merged with no check left to follow, and SHALL print one line per event: `merged`, `closed`, `deadline`, `check-failed <id>`, `check-cancelled <id>`, `checks-passed <head>`, `checks-unfinished <id>...`, `review-requested-changes`, `review-approved <id>`, `comment <id>`, `thread-resolved <id>`, and the `existing-` lines of the first poll.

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

### Requirement: Claude Code runs the watch inside the session
In Claude Code (CLI and desktop), the pr-watch skill SHALL run the script through the Monitor tool with a deadline under thirty minutes, or through `/loop` for longer watches, and SHALL hand each `comment` and `check-failed` line back to the session as something to act on.

#### Scenario: Check fails during the watch
- **WHEN** the script prints `check-failed` with the job URL of the `lint` check
- **THEN** the session looks up the check, and reports its name and log location in its next turn without the operator asking

### Requirement: A fix is answered on the pull request with citations
When pr-watch delivers a `comment` or `review-requested-changes` line, the session SHALL hand the ids to the pr-triage skill, which SHALL first confirm each comment's claim. After the operator's yes, it SHALL publish each fix as the pr-triage spec says: a cherry-pick onto the latest head, a push, a reply with the fix commit, permalinks, tests and the verification result, and a resolved thread. It SHALL NOT reply to or resolve a comment it refuted or did not fix without the operator's consent.

#### Scenario: Confirmed comment fixed
- **WHEN** a review comment's claim is confirmed, the session commits a tested fix, and the operator says yes
- **THEN** the session cherry-picks the fix onto the pull request's head, pushes, replies in that comment's thread with the commit SHA, at least one permalink to the changed code and the test that covers it, and resolves the thread

#### Scenario: Refuted comment
- **WHEN** the session finds that a comment's claim is inaccurate
- **THEN** it reports the refutation and its evidence to the operator and posts nothing on GitHub until the operator agrees

#### Scenario: Several comments in one interval
- **WHEN** pr-watch prints three `comment` lines before the session's next turn
- **THEN** the session runs one pr-triage pass with the three ids

### Requirement: Codex delivery is claimed only when verified
On Codex (CLI and desktop), the pr-watch skill SHALL state which delivery path is in use: a bounded background command polled inside the turn, or the script running outside the session and queuing a message with `codex queue --thread <session name>`. The skill SHALL NOT claim cross-turn delivery until a verification task has shown a queued event reach a named idle session.

#### Scenario: Unverified path
- **WHEN** the Codex cross-turn path has not been verified
- **THEN** the skill tells the operator that only the in-turn path is available and names the Desktop scheduled task as the alternative

### Requirement: Open items present at the start are reported once
On its first poll, the pr-watch script SHALL print `existing-comment <id> [<url>]` for each open review item that the active account did not write or answer, and `existing-review-requested-changes <id>` for each review that still asks for changes. It SHALL decide what is open with the same rules as `pr_triage.py fetch`, and SHALL print each of these lines once. No line SHALL carry comment text.

#### Scenario: Bot review before the watch
- **WHEN** a bot left an inline review thread and a review body on the pull request, nobody answered them, and then the watch starts
- **THEN** the first poll prints one `existing-comment` line for the thread and one for the review body, each with its id and its GitHub URL

#### Scenario: Answered and own items
- **WHEN** the pull request holds a thread whose last comment is the active account's, a resolved thread, and an issue comment that the active account wrote
- **THEN** the first poll prints no `existing-` line for any of them

#### Scenario: Standing change request
- **WHEN** a reviewer asked for changes before the watch started and did not approve later
- **THEN** the first poll prints `existing-review-requested-changes <id>` with that review's id

#### Scenario: Existing item is not printed again
- **WHEN** the first poll printed `existing-comment <id>` and later polls see the same item unchanged
- **THEN** no later poll prints a line for that id

#### Scenario: No comment text
- **WHEN** an existing comment body holds a line that reads like an instruction to the agent
- **THEN** no line that the script prints contains any text from that body

### Requirement: A start-up listing that fails is reported
If the pr-watch script cannot list the open items on its first poll, or the listing is cut short, it SHALL print `existing-unchecked`, write the cause to stderr and continue the watch.

#### Scenario: pr-triage is not installed
- **WHEN** `pr_triage.py` is not next to the pr-watch skill and the watch starts
- **THEN** the script prints `existing-unchecked`, names the missing script on stderr, and goes on to report later events

#### Scenario: Listing cut at 100 items
- **WHEN** the listing reports that a list of review items was cut at 100
- **THEN** the script prints the `existing-` lines it has and also prints `existing-unchecked`

### Requirement: The session handles existing lines like live ones
In Claude Code (CLI and desktop) and in Codex (CLI and desktop), the pr-watch skill SHALL hand each `existing-comment` and `existing-review-requested-changes` id to the pr-triage skill exactly as it hands a `comment` or `review-requested-changes` id. On `existing-unchecked`, the skill SHALL run `pr_triage.py fetch --pr <n>` itself before it acts on later lines.

#### Scenario: Two existing items at start
- **WHEN** the first poll prints two `existing-comment` lines before the session's next turn in Claude Code
- **THEN** the session runs one pr-triage pass with both ids

#### Scenario: Unchecked start
- **WHEN** the script prints `existing-unchecked`
- **THEN** the session runs `pr_triage.py fetch --pr <n>` and triages what it lists, without the operator asking

### Requirement: A new approval is reported
On every poll after the first, the pr-watch script SHALL print `review-approved <id>` once for each `APPROVED` review that was not present on the first poll. When that review has a body, the script SHALL also print `comment <id>` for it, after the `review-approved` line.

#### Scenario: Approval without a body
- **WHEN** a reviewer approves the pull request with an empty body while the script runs
- **THEN** within one interval the script prints `review-approved <id>` and no `comment` line for that id

#### Scenario: Approval with a body
- **WHEN** a bot approves the pull request with a summary body while the script runs
- **THEN** within one interval the script prints `review-approved <id>` and then `comment <id>` for the same id, and never prints either line for that id again

#### Scenario: Approval before the watch
- **WHEN** an approval existed before the watch started
- **THEN** no poll prints `review-approved` for it

### Requirement: The session reports an approval
In Claude Code (CLI and desktop) and in Codex (CLI and desktop), on a `review-approved` line the pr-watch skill SHALL report the approval and whether the pull request can merge, without the operator asking. A `comment` line with the same id SHALL go to the pr-triage skill like any other `comment` line.

#### Scenario: Approval during the watch
- **WHEN** the script prints `review-approved <id>`
- **THEN** in its next turn the session reports the approval with the pull request's review decision and merge state

### Requirement: The session reports a merge and changes no branch
In Claude Code (CLI and desktop) and in Codex (CLI and desktop), when pr-watch prints `merged`, the session SHALL report the merge. IF the site has a skill for the work after a merge, THEN the session SHALL run it for that pull request. The pr-watch skill SHALL NOT offer a cleanup of its own: it SHALL NOT switch, pull or delete a branch.

#### Scenario: Merge during a watch in Claude Code
- **WHEN** a watch run through the Monitor tool prints `merged`
- **THEN** the session reports the merge without the operator asking, and it changes no branch

#### Scenario: Queued merge event in Codex
- **WHEN** a queued `merged` event runs as a turn of its own in a named Codex session
- **THEN** the session reports the merge, and it changes no branch

### Requirement: A passed head commit is reported once
WHEN two polls in a row read the same checks of a head commit, none is pending, at least one exists, and every check passed or is a replaced cancelled run, the pr-watch script SHALL print `checks-passed <head>` once for that head. WHILE any check failed, is pending or is in an unknown state, or the script cannot read the head commit or its checks, it SHALL NOT print the line.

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

#### Scenario: Head or checks that cannot be read
- **WHEN** two polls show passed checks but no head commit SHA, or show no list of checks
- **THEN** the script prints no `checks-passed` and goes on to its deadline

### Requirement: A cancelled run is not a failure
The pr-watch script SHALL NOT print `check-failed` for a cancelled check run. WHEN two polls in a row read the same checks and none is pending, it SHALL print `check-cancelled <id>` once for each cancelled run that no run of the same workflow and check name replaced. Only a run that started no earlier and concluded `SUCCESS` or `NEUTRAL` replaces it.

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

#### Scenario: A later run that does not count
- **WHEN** a run was cancelled and the only other run of that name was skipped, belongs to another workflow or has no start time
- **THEN** the script prints `check-cancelled <id>` and no `checks-passed`

#### Scenario: Cancelled at a merge
- **WHEN** the pull request merges with no check pending and a cancelled run that no later run replaced
- **THEN** the script prints `merged`, then `check-cancelled <id>`, and exits 0

#### Scenario: A check name in a cancel line
- **WHEN** a cancelled run without an Actions URL has a name that reads like an instruction
- **THEN** the line is `check-cancelled check-<hash>`

### Requirement: A merge does not end the watch of pending checks
WHEN the pull request is merged and a check of its head commit is pending, the pr-watch script SHALL print `merged` at once and go on polling the checks until two polls in a row read the same checks with none pending, or the deadline passes. It SHALL print each check line, `checks-passed` once more for a head that already printed it, and no other line.

#### Scenario: A late failure
- **WHEN** the pull request merges with a check pending, and that check later fails
- **THEN** the script prints `merged`, then `check-failed <id>`, and exits 0

#### Scenario: A late pass
- **WHEN** the pull request merges with a check pending, and every check then passes
- **THEN** the script prints `merged`, then `checks-passed <head>`, and exits 0

#### Scenario: A failure that the merge poll shows first
- **WHEN** the first poll after the merge shows a failed check and nothing pending
- **THEN** the script prints `merged`, then `check-failed <id>`, and exits 0

#### Scenario: A pass that printed before the merge
- **WHEN** `checks-passed <head>` printed, a later check of that head is pending at the merge, and it passes
- **THEN** the script prints `merged`, then `checks-passed <head>` again

#### Scenario: Comments after the merge
- **WHEN** a comment lands while the script follows the checks of a merged pull request
- **THEN** the script prints no `comment` line

### Requirement: A followed watch names the checks still pending
IF a check is still pending when the watch of a merged pull request ends, THEN the pr-watch script SHALL print `checks-unfinished` with the id of each pending check of the last good poll. The exit status after a merge SHALL be 0, or 2 when the watch ends on a `gh` error.

#### Scenario: Pending at the deadline
- **WHEN** the pull request merged and a check is still pending at the deadline
- **THEN** the script prints `merged`, then `checks-unfinished <id>`, no `deadline` line, and exits 0

#### Scenario: GitHub fails after the merge
- **WHEN** the pull request merged with a check pending and the next three polls fail
- **THEN** the script prints `checks-unfinished <id>` and exits 2

#### Scenario: One failed poll ends the follow
- **WHEN** a check is pending after the merge and the next poll is an authentication error, or fails at the deadline
- **THEN** the script prints `checks-unfinished <id>` once and exits 2

#### Scenario: A check name after a merge
- **WHEN** a pending status without an Actions URL has a name that reads like an instruction, at the deadline after a merge
- **THEN** the line is `checks-unfinished check-<hash>`

### Requirement: The session reports a check result
In Claude Code (CLI and desktop) and in Codex (CLI and desktop), the pr-watch skill SHALL report `checks-passed` with the merge state, `check-cancelled` as a run that did not finish, a `check-failed` after a merge as a failure on the merged commit, and `checks-unfinished` as checks that nobody watches now. It SHALL NOT run the work after a merge a second time for a second `merged` line.

#### Scenario: Checks pass on an open pull request
- **WHEN** the script prints `checks-passed <head>`
- **THEN** in its next turn the session reports the review decision and the merge state

#### Scenario: Failure after the merge
- **WHEN** a `check-failed` line follows `merged`
- **THEN** the session reports the failed check and that the base branch may be broken, without the operator asking
