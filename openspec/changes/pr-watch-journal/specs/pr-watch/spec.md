## ADDED Requirements

### Requirement: Every watch writes a journal
The pr-watch script SHALL keep one journal per pull request, under `~/.local/state/agent-suite/watch/<owner>/<name>/<n>.jsonl`, with mode 0600 in a directory with mode 0700. It SHALL hold `start`, `baseline` and `line` entries, and no comment text and no check name. A poll that finds no `baseline` entry SHALL write one with the ids that it absorbs without printing, before it prints or journals any line. It SHALL exit 2 for a `--repo` whose owner or name is only dots. It SHALL exit 2 for a `--pr` outside 1 to 2147483647. The exit comes before the script builds any path.

#### Scenario: Journal entry
- **WHEN** the script prints `comment 123`
- **THEN** the journal's last entry holds the line `comment 123`, the time and the id `123`, and holds no comment text

#### Scenario: Check key
- **WHEN** the script prints `check-failed` for a check
- **THEN** the journal's entry holds a key that hashes the check name, its URL and its `startedAt`
- **AND** the entry holds no check name

#### Scenario: Baseline of the first watch
- **WHEN** a watch starts with no journal, and the pull request already has comment 55, an approval and a resolved review thread
- **THEN** the watch prints no comment line, no approval line and no `thread-resolved` line
- **AND** the journal holds a `baseline` entry with the ids of comment 55, of the approval and of the thread

#### Scenario: Journal with no baseline
- **WHEN** a watch died before it wrote its `baseline` entry, so the journal holds only a `start` entry, and comment 55 and an approval already exist
- **THEN** the next watch prints neither of them
- **AND** it writes a `baseline` entry with their ids

#### Scenario: Death inside the first poll
- **WHEN** a first watch wrote its `baseline` entry and a `check-failed` line for check C, and died before it ended
- **THEN** the next watch prints no `check-failed` for check C and no old comment
- **AND** if the first watch died before it journaled the `check-failed` line, the next watch prints it once

#### Scenario: Failed check before the first watch
- **WHEN** a check failed before the first watch started
- **THEN** the first watch prints `check-failed` for it, and the `baseline` entry holds no check key

#### Scenario: Private journal
- **WHEN** a watch writes its journal
- **THEN** the file has mode 0600 and its directory has mode 0700

#### Scenario: Repository of only dots
- **WHEN** the script runs with `--repo ../..`
- **THEN** it exits 2 and creates no file outside the watch directory

#### Scenario: Pull request number out of range
- **WHEN** the watch runs with `--pr 0`, `--pr -5` or `--pr 2147483648`
- **THEN** it exits 2 before it builds a path, and it creates no file
- **AND** `--pr 2147483647` is accepted

### Requirement: A re-armed watch prints only new events
A watch that finds a `baseline` entry SHALL load every id and check key of the journal's `baseline` and `line` entries before its first poll. It SHALL print each item of that poll that the journal does not hold, and skip each item that it holds. This covers comments, reviews, approvals, resolved threads and failed checks, under `/loop` and after a restart. A reader SHALL take only complete lines that parse as a JSON object with a `kind`. A writer SHALL cut the journal back to its last newline, under its lock, before it appends. `--fresh` SHALL neither read nor write the journal.

#### Scenario: Re-armed under /loop
- **WHEN** a watch printed `existing-comment 55` and `/loop` starts the next watch for the same pull request
- **THEN** the next watch does not print `existing-comment 55`

#### Scenario: Event during the gap
- **WHEN** a comment and an approval land between the end of one watch and the start of the next
- **THEN** the next watch prints each of them once

#### Scenario: Approval before the first watch
- **WHEN** an approval existed before the first watch, and a second watch starts after the first one ended
- **THEN** the second watch does not print that approval

#### Scenario: Thread resolved before the first watch
- **WHEN** a review thread was already resolved before the first watch, and a second watch starts later
- **THEN** the second watch does not print `thread-resolved` for that thread

#### Scenario: Thread resolved during the gap
- **WHEN** a review thread is resolved between the end of one watch and the start of the next
- **THEN** the next watch prints `thread-resolved` for it once, and a third watch does not print it again

#### Scenario: Open thread resolved during the gap
- **WHEN** the first watch printed `existing-comment` for an open review thread, and the thread is resolved before the next watch starts
- **THEN** the next watch prints `thread-resolved` for it once

#### Scenario: Check re-run
- **WHEN** a failed check printed `check-failed`, a watch re-arms, and the same check fails again with a new `startedAt` and the same URL
- **THEN** the re-armed watch prints `check-failed` again, with a new key

#### Scenario: Torn last line
- **WHEN** the journal's last line has no newline, because a watch stopped while it wrote
- **THEN** the next watch cuts the journal back to its last newline
- **AND** its next entry starts on a new line, and it prints each other new event once

#### Scenario: Complete line that does not parse
- **WHEN** an older writer left a fragment, and a new entry follows it on the same line
- **THEN** the journal holds a complete line that does not parse as a JSON object with a `kind`
- **AND** a third watch skips that line and print each other new event once

#### Scenario: Fresh watch
- **WHEN** a watch with `--fresh` prints a line, and then a watch without `--fresh` starts
- **THEN** the journal holds no entry from the `--fresh` watch, and the second watch absorbs or compares as if the `--fresh` watch never ran

### Requirement: One watch of a pull request runs at a time
Every watch SHALL take an exclusive lock on a lock file in the watch directory of its pull request before its first journal write. It SHALL hold the lock for its life. A second watch of the same pull request SHALL exit 5, write nothing and say that a watch of that pull request already runs. A watch with `--fresh` takes no lock.

#### Scenario: Two watches of one pull request
- **WHEN** a watch runs for #182 and a second watch for #182 starts in a session
- **THEN** the second watch prints no event line, exits 5 and says that a watch already runs
- **AND** the journal holds each event once
