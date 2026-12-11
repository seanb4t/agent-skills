# review-lint Specification

## Purpose
A diff passes the mechanical house rules before any model reads it, and the findings carry enough evidence to fix or refute each one.

## Requirements

### Requirement: Four deterministic gates
The review-lint script SHALL read a unified diff and report, with file and line, every added line that trips one of four gates: a narrating comment, a sleep or wall-clock wait in a test, a version literal in a document under `docs/`, or a pin Renovate cannot see. Each gate SHALL have a fixture that proves it RED and one that proves it GREEN.

#### Scenario: Narrating comment
- **WHEN** the diff adds the line `# added 2026-10-17 to fix the flaky test, see PR 42`
- **THEN** the report names the file and line under the gate `narrating-comment`

#### Scenario: Clean diff
- **WHEN** the diff adds only code and a comment that states a constraint
- **THEN** the report is empty and the script exits 0

#### Scenario: Sleep in a test
- **WHEN** the diff adds `time.sleep(2)` to a file whose name matches the repository's test pattern
- **THEN** the report names it under the gate `time-based-test`

### Requirement: Nominations are separate from gates
The script SHALL list, apart from the gates, lines it nominates for judgement: tests that appear to exercise third-party behaviour and prose that appears not to follow the simple-english rules. Nominations SHALL carry no verdict; the skill SHALL send them to the typed-decisions capability or to the operator.

#### Scenario: Third-party test
- **WHEN** the diff adds a test that asserts the exit code of `terraform plan`
- **THEN** the line appears under `nominations` with the reason `third-party-behaviour`, not under a gate

### Requirement: Finding format
Every gate finding and nomination SHALL be printed as JSON with `gate`, `path`, `line`, `excerpt` and, for gates, `rule` naming the house rule, so that a skill or a reviewer can cite and refute it.

#### Scenario: JSON output
- **WHEN** the script runs with `--json`
- **THEN** stdout is one JSON object with `gates` and `nominations` arrays and nothing else

### Requirement: Tier C agent form
A `review-lint` agent SHALL run the review-lint script against the base the brief names and return one evidence-contract report. Each gate finding SHALL be a `LINT-<n>` finding with confidence `CONFIRMED` and the excerpt as evidence. Nominations SHALL be listed apart from the findings, with any score of the judge attached, and SHALL carry no verdict.

#### Scenario: One gate fires
- **WHEN** the agent runs on a diff that adds `time.sleep(2)` to a test file
- **THEN** its report holds one `LINT-<n>` finding for the gate `time-based-test` with the excerpt as evidence, and status `DONE_WITH_CONCERNS`

#### Scenario: Script fails
- **WHEN** `git diff` fails and the script exits 2
- **THEN** the agent returns `BLOCKED` with the script's stderr as the partial result

### Requirement: The lint agent runs on the cheapest tier in both harnesses
The `review-lint` agent SHALL exist for Claude Code (CLI and desktop) and for Codex (CLI and desktop), from one shared body. It SHALL run on Claude `haiku` at `low` effort and on Codex `gpt-6-luna` at `low` reasoning effort. In Claude Code its tools SHALL be limited to running the script and reading files, with no `Agent` tool.

#### Scenario: Rendered agent files
- **WHEN** `scripts/render_agents.py` runs
- **THEN** `plugins/sb-agent-skills/agents/review-lint.md` names `model: haiku` and its tools list holds no `Agent`, `Edit` or `Write`. `plugins/sb-agent-skills/codex-agents/review-lint.toml` names `gpt-6-luna`
