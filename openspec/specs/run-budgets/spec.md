# run-budgets Specification

## Purpose

Every headless agent run has a limit, records the usage its harness reported, and ends with a partial report and `BLOCKED` when a limit stops it, so the cost of the suite stays visible and bounded.

## Requirements

### Requirement: Every run is recorded in the usage ledger
Each headless run SHALL append one JSON line to `~/.local/state/agent-suite/usage.jsonl`, whether it succeeds, fails or is stopped. The line holds the time, lane, agent, repository, model, duration, status, and the usage the harness reported.

#### Scenario: Codex run
- **WHEN** a Codex lane run finishes
- **THEN** the new line holds the input, cached input and output token counts from the `turn.completed` events, and no dollar amount

#### Scenario: Claude run
- **WHEN** a Claude lane run finishes
- **THEN** the new line holds `total_cost_usd` from the Claude JSON result

### Requirement: Reported usage only
The wrapper SHALL print the usage the harness reported after each run, and SHALL never estimate or invent a cost the harness did not report.

#### Scenario: Codex cost
- **WHEN** a Codex lane run finishes
- **THEN** the wrapper prints its token counts and prints no dollar figure

### Requirement: A daily budget per lane gates each launch
Before it starts a reader, the wrapper SHALL add up today's usage for that lane from the ledger: tokens for Codex, dollars for Claude. It SHALL start no reader when the total has reached the lane's daily budget.

#### Scenario: Budget spent
- **WHEN** today's Codex lane token total is at or over the daily budget
- **THEN** the wrapper prints `BLOCKED` with the budget and today's total, starts no reader, and exits non-zero

### Requirement: The operator alone raises a limit
The wrapper SHALL take each limit from a command-line flag with a default. The skill SHALL pass a value above the default only after the operator says yes in the conversation.

#### Scenario: Agent wants a bigger budget
- **WHEN** a run stops on its limit and the session wants to retry with a higher one
- **THEN** the session asks the operator first and does not retry until the operator says yes

### Requirement: A Codex run has a wall-clock timeout
The Codex lane SHALL stop a run that passes its timeout. It SHALL keep the last agent message and the events it has received, and SHALL record the usage reported until then.

#### Scenario: Timeout
- **WHEN** a Codex run passes the timeout
- **THEN** the wrapper ends the reader's whole process group, writes the partial output beside the cycle file, sets the status to `BLOCKED` with the reason `timeout`, and appends a usage line with the usage the partial output reports, even when the output does not close in time

### Requirement: An interrupted run stops its reader
When the wrapper is interrupted or terminated during a run, it SHALL stop the reader's whole process group, keep the partial output, and record the run as `BLOCKED` with the reason `interrupted`.

#### Scenario: Ctrl-C during a review
- **WHEN** the operator interrupts the wrapper while the reader runs
- **THEN** no reader process stays alive, `cycle-<n>.raw` holds the partial output, and `usage.jsonl` gets a line with the reason `interrupted`

### Requirement: A Claude run has a dollar cap and a turn cap
The Claude lane SHALL pass `--max-budget-usd` on every run, and the `second-reader` Claude agent SHALL set `maxTurns`. A run stopped by either limit SHALL end `BLOCKED` with the partial result.

#### Scenario: Dollar cap reached
- **WHEN** a Claude lane run reaches its dollar cap
- **THEN** the report status is `BLOCKED` with the reason `budget`, and the partial result is kept beside the cycle file
