# session-handoff Specification

## Purpose
A session closes with its durable facts proposed to engram and a handoff written, and the next session in the same repository resumes from that handoff without the operator pasting context.

## Requirements

### Requirement: Wrap proposes, never writes without consent
When the operator runs the wrap skill, the skill SHALL list the decisions, gotchas and conventions it found in the session as proposals, each with the engram verb it would use (store, supersede with the target named, or schedule), and SHALL write nothing to engram until the operator says yes to that proposal. Rule proposals SHALL follow the inline rule of the `curating-memory` skill.

#### Scenario: A decision was made in the session
- **WHEN** the session contains a decision the operator stated and no engram record covers it
- **THEN** wrap shows one proposal naming the content, the scope and the verb `store_memory`, and waits for a yes before writing

#### Scenario: A fact contradicts an existing record
- **WHEN** a fact from the session contradicts a live engram record in the repository spine
- **THEN** wrap shows a `supersede_memory` proposal that names the existing record's short id, and never an `update_memory` or a second `store_memory`

### Requirement: The handoff is a scheduled record
Wrap SHALL write the handoff as an engram `schedule_memory` record in the repository spine with `not_after` fourteen days ahead, tagged `handoff`, plus a tag naming the workspace overlay when one exists, and SHALL name the open pull requests, the open items and the next command in its content.

#### Scenario: Handoff written
- **WHEN** the operator accepts the handoff proposal
- **THEN** engram holds one new record tagged `handoff` with a `not_after` fourteen days after now, and wrap prints its short id

#### Scenario: Handoff expired
- **WHEN** fifteen days have passed since the handoff was written
- **THEN** `list_memory` with tag `handoff` in that spine no longer returns it, and `get_memory` by its id still does

### Requirement: Pickup selects the handoff and prints the resume line
Pickup SHALL select the handoff by an explicit short id when the operator gives one, otherwise the newest live record tagged `handoff` in the repository spine that also carries the current workspace tag when the session runs in a linked worktree. When more than one candidate remains, pickup SHALL list them and ask. It SHALL then print one resume line with the handoff summary, the open pull requests from `gh`, the rules index from `list_rules` and the next command.

#### Scenario: One handoff
- **WHEN** one live handoff exists for the repository
- **THEN** pickup prints the resume line without asking

#### Scenario: Two worktrees, two handoffs
- **WHEN** two live handoffs exist with different workspace tags and the session is not inside either worktree
- **THEN** pickup lists both with their short ids and asks which one to resume

### Requirement: Follow-ups leave as issues, not memory
Wrap SHALL offer every unfinished item as a GitHub issue on the repository (or a bead when the repository uses beads) and SHALL NOT store work items in engram.

#### Scenario: An unfinished task at close
- **WHEN** the session leaves a task undone
- **THEN** wrap offers `gh issue create` with a problem-shaped title and body, and no engram proposal for that task

### Requirement: The resume line appears at session start
When a session starts or is cleared in a git checkout with a live handoff, a `SessionStart` hook SHALL show the resume line to the operator and add it to the session's context. It SHALL select the handoff as pickup does, and read engram through the CLI with the cached `engram login`. With no live handoff, the hook SHALL print nothing.

#### Scenario: One live handoff
- **WHEN** a Claude Code CLI session starts in a checkout whose spine holds one live handoff
- **THEN** the operator sees one `RESUME <short_id> (<date>): ...` line before the first prompt, with the open pull requests, the rules index and the next command

#### Scenario: No handoff
- **WHEN** a session starts in a checkout with no live handoff
- **THEN** the hook prints nothing and adds nothing to the context

#### Scenario: Two handoffs
- **WHEN** two live handoffs remain after selection
- **THEN** the line lists both short ids and says to run `/pickup` to choose, and the hook asks nothing

### Requirement: The resume hook never blocks or hides a failure
The resume hook SHALL finish within its time limit and SHALL NOT block the session. When engram or `gh` fails or times out, it SHALL show `RESUME unavailable (<reason>); run /pickup` and nothing else. The resume hook SHALL NOT run when a session resumes or after compaction.

#### Scenario: engram CLI not logged in
- **WHEN** a session starts on a machine where the engram CLI has no cached login
- **THEN** the operator sees `RESUME unavailable (engram: unauthenticated); run /pickup` and the session starts normally

#### Scenario: Resumed session
- **WHEN** the operator resumes an earlier session with `--resume`
- **THEN** the resume hook does not run

### Requirement: Headless suite runs get no resume line
The resume hook SHALL print nothing in a session that a suite wrapper starts headless, such as the second reader's `claude -p` lane, so that no handoff reaches a reviewer's context.

#### Scenario: Second reader on Claude
- **WHEN** `second_reader.py` starts the Claude reader in a checkout with a live handoff
- **THEN** the reader's context holds no `RESUME` line

### Requirement: The resume hook runs in both harnesses
The plugin's hooks SHALL register the resume hook in Claude Code (CLI and desktop) and in Codex (CLI and desktop). Each registration SHALL use one script and a fixed command line. A change to the script SHALL NOT change that command line. In Codex the hook runs only after the operator trusts it once in `/hooks`.

#### Scenario: Script edited after trust
- **WHEN** the resume script changes in a new version of the plugin
- **THEN** the hook command in the plugin's Codex hooks is unchanged and Codex still runs the hook without asking for trust again

### Requirement: The resume hook reads its server from the environment
The resume hook SHALL read the engram server from `ENGRAM_SERVER_URL`. IF the variable is unset, THEN the hook SHALL print one line that holds `ENGRAM_UNAVAILABLE`, start no engram command and exit 0.

#### Scenario: No engram server
- **WHEN** the resume hook runs in a checkout with `ENGRAM_SERVER_URL` unset
- **THEN** it prints one line that holds `ENGRAM_UNAVAILABLE` and exits 0, and no engram command starts

#### Scenario: A server in the variable
- **WHEN** the resume hook runs with `ENGRAM_SERVER_URL` set
- **THEN** each engram command that it starts names that server

### Requirement: Wrap shows only durable proposals
The wrap skill SHALL hold back every memory or rule proposal whose `noul` probability for "is this a durable fact that outlives the session" is below 0.85. It SHALL NOT show a held-back proposal or offer it in the question that asks which proposals to write. A fact that the operator asked the session to remember, and a reminder with an operator time bound, SHALL skip the threshold.

#### Scenario: Proposal below the threshold
- **WHEN** the judge answers 0.7 for a proposal
- **THEN** the wrap skill leaves the proposal out of the list and the question, and prints a line with the number of held-back proposals

#### Scenario: Proposal at the threshold
- **WHEN** the judge answers 0.85 for a proposal
- **THEN** the wrap skill shows the proposal and offers it in the question

#### Scenario: The operator asked to remember it
- **WHEN** the operator asked the session to remember a fact, and the judge answers 0.4 for its proposal
- **THEN** the wrap skill shows the proposal and offers it in the question

#### Scenario: The operator asks for the held-back proposals
- **WHEN** the operator asks to see the held-back proposals
- **THEN** the wrap skill shows them with their probabilities, and writes only the ones the operator accepts

### Requirement: Wrap shows every proposal without a judge
The wrap skill SHALL ask the judge that `SB_AGENT_SKILLS_JUDGE` names. When no judge is configured or the judge is unavailable, the wrap skill SHALL say so once and show every proposal.

#### Scenario: Judge unavailable
- **WHEN** the judge prints a line of the form `<NAME>_UNAVAILABLE (<reason>)`
- **THEN** the wrap skill says so once and shows every proposal

#### Scenario: No judge
- **WHEN** `SB_AGENT_SKILLS_JUDGE` is unset
- **THEN** the wrap skill asks no judge, says so once and shows every proposal
