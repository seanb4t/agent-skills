# pr-watch Specification

## Purpose
A session follows a pull request to its merge or failure and learns of new review comments without the operator relaying the state.

## Requirements

### Requirement: One line per event until a deadline
The pr-watch script SHALL poll one pull request at a fixed interval until a `--deadline` passes or the pull request is merged or closed, and SHALL print exactly one line per event: `merged`, `closed`, `check-failed <id>`, `review-requested-changes`, `review-approved <id>`, `comment <id>`, `thread-resolved <id>`, and the `existing-` lines of the first poll.

#### Scenario: Merge
- **WHEN** the pull request merges while the script runs
- **THEN** the script prints `merged` and exits 0

#### Scenario: Deadline
- **WHEN** the deadline passes with the pull request still open
- **THEN** the script prints `deadline` and exits 3

### Requirement: An event line holds an id and no text of another party
The id of a `check-failed` line SHALL be the Actions job URL, or an opaque hash. It SHALL never be the check name, which the workflow author controls. A `comment` line SHALL stand for an issue comment, an inline review comment, or the body of a commented or approved review.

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
