# review-cycles Specification

## Purpose

A review runs in cycles with stable finding ids. The author's triage carries from one cycle to the next, and the review ends with an explicit ratification round instead of an open-ended loop.

## Requirements

### Requirement: One ledger per repository and branch, outside the repository
The wrapper SHALL keep each review's cycle files and ledger under `~/.local/state/agent-suite/reviews/<repo-id>/<branch>/`, and SHALL write nothing inside the repository under review. Each cycle SHALL leave a JSON report and a Markdown rendering of it.

#### Scenario: First cycle
- **WHEN** `/second-opinion` runs for the first time on branch `feat/x` of `github.com/o/r`
- **THEN** `~/.local/state/agent-suite/reviews/github.com/o/r/feat%2Fx/` holds `ledger.json`, `cycle-1.json` and `cycle-1.md`, and `git status --porcelain` in the repository is unchanged

#### Scenario: Branch names that differ only in separators
- **WHEN** branches `feat/x` and `feat__x` are both reviewed
- **THEN** each has its own ledger directory, and neither can load the other's ledger

### Requirement: Finding ids are stable and never restart
The wrapper SHALL give each new finding the next unused id in the ledger (`SR-1`, `SR-2`, and so on) and SHALL never reuse an id within one ledger. A finding the reader re-raises under a prior id SHALL keep that id.

#### Scenario: An invented or repeated id
- **WHEN** a report holds a stable id that is not in the ledger, or the same id twice
- **THEN** the report fails validation, and the ledger is unchanged

#### Scenario: New finding in cycle 2
- **WHEN** cycle 1 produced `SR-1` to `SR-6` and cycle 2 finds one new problem
- **THEN** the new finding is `SR-7`

### Requirement: The author's triage is recorded per finding
The skill SHALL record a disposition for each finding with its evidence: `fixed` (with the commit), `refuted`, `deferred` (with the issue link) or `accepted`. It SHALL record the disposition through the wrapper's `triage` command, never by editing the ledger file by hand.

#### Scenario: Fixed finding
- **WHEN** the author fixes `SR-3` in commit `abc1234`
- **THEN** `second_reader.py triage SR-3 fixed --evidence abc1234` records it, and `second_reader.py show` lists `SR-3` as fixed with that commit

### Requirement: A cycle does not start over untriaged findings
The wrapper SHALL refuse to start a new cycle while any finding from an earlier cycle has no disposition. It SHALL name the untriaged ids.

#### Scenario: Open finding left over
- **WHEN** `SR-2` has no disposition and the operator starts cycle 2
- **THEN** the wrapper starts no reader, prints `NEEDS_CONTEXT` with `SR-2`, and exits non-zero

### Requirement: Fixed findings are re-checked with a state word
In cycles after the first, the brief SHALL list every finding marked `fixed` that is not yet resolved, with its fix evidence. The report SHALL give each one a state of `RESOLVED`, `PARTIAL`, `UNRESOLVED` or `REGRESSED`, with evidence, in any mode. A report that leaves one out, repeats one, or states one the brief did not list SHALL fail validation.

#### Scenario: Prior state reported
- **WHEN** cycle 2 runs after `SR-3` was marked fixed
- **THEN** the report's prior table holds `SR-3` with one of the four state words and the evidence for it

#### Scenario: Missing prior state
- **WHEN** the cycle 2 report leaves out `SR-3`
- **THEN** the wrapper sets the status to `BLOCKED` and names `SR-3` as missing

### Requirement: Refuted, accepted, deferred and locked items are not re-reported
The brief SHALL carry a DO-NOT-RE-REPORT list: findings marked `refuted`, `accepted` or `deferred`, plus the locked decisions and intentional divergences the operator supplies. A finding raised again under one of those ids SHALL reach the author only when it carries new evidence. Otherwise the ledger SHALL record it as a repeat.

#### Scenario: Refuted finding raised again without new evidence
- **WHEN** the reader reports `SR-4`, which the author refuted, and its evidence matches the refuted evidence
- **THEN** the session does not show it as a finding, and the ledger counts one repeat for `SR-4`

### Requirement: The fourth cycle is a ratification round
In cycle 4, the wrapper SHALL ask the reader to answer `AGREE` or `OBJECT` for each disposition in the ledger, with a reason for each `OBJECT`, and to raise new findings only at severity `blocker`. The operator can also ask for this round earlier.

#### Scenario: Ratification
- **WHEN** cycle 4 runs
- **THEN** the report holds exactly one `AGREE` or `OBJECT` entry per ledger finding with a disposition, each `OBJECT` has a reason, and any new finding has severity `blocker`

#### Scenario: The reader reports that it did not finish
- **WHEN** the reader returns a valid report with status `BLOCKED` or `NEEDS_CONTEXT`
- **THEN** the cycle is not recorded as done, the raw output is kept, and the same cycle can run again

### Requirement: No cycle after the last one
The wrapper SHALL refuse a fifth cycle on one ledger, and any cycle after a completed ratify cycle. It SHALL print `BLOCKED` and the ledger path, and SHALL start no reader.

#### Scenario: Fifth run
- **WHEN** the ledger holds four cycles and the operator runs `/second-opinion` again
- **THEN** the wrapper exits non-zero with `BLOCKED`, and no model runs

#### Scenario: Run after an early ratify cycle
- **WHEN** cycle 2 ran with `--ratify` and the operator runs `/second-opinion` again
- **THEN** the wrapper exits non-zero with `BLOCKED`, and no model runs

### Requirement: One run or triage per ledger at a time
The wrapper SHALL hold a lock on the ledger from the moment a run loads it until the report is saved, and while a triage is recorded. A second run or triage on the same ledger SHALL be refused, not queued.

#### Scenario: Overlapping runs
- **WHEN** a review of a branch is running and a second run or a triage starts on the same branch
- **THEN** the second command prints `BLOCKED` naming the held ledger, and the first run's report is saved intact
