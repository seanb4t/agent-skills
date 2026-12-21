# second-reader Specification

## Purpose

One harness asks the other for an independent, adversarial review of a diff or of documents. The read-only limit is enforced on the command line and checked before and after the run, not just requested in the prompt.

## Requirements

### Requirement: Claude Code asks Codex for a second reading
In Claude Code (CLI and desktop), `/second-opinion` SHALL run the review through the Codex lane of the wrapper, as a background command, and SHALL show the report to the operator when the command exits.

#### Scenario: Diff review from Claude Code
- **WHEN** the operator runs `/second-opinion` on a branch with commits ahead of `origin/main`
- **THEN** the wrapper runs `codex exec` against the diff from the merge base, and the session shows the report's status word, verdict and findings with their ids

#### Scenario: Document review from Claude Code
- **WHEN** the operator runs `/second-opinion docs/plans/x.md`
- **THEN** the brief names that document as the review target, and the diff is left out

#### Scenario: A document named from a subdirectory
- **WHEN** the operator names `plan.md` while working in `docs/`
- **THEN** the brief names `docs/plan.md`, the path from the repository root where the reader runs, and a name that is not a file inside the repository stops the run

### Requirement: Codex asks Claude for a second reading
In Codex (CLI and desktop), `$second-opinion` SHALL run the review through the Claude lane of the wrapper. It SHALL tell the operator that the command needs approval to run outside the Codex sandbox, because it needs the network and Claude's own state directory.

#### Scenario: Diff review from Codex
- **WHEN** the operator runs `$second-opinion` in a Codex session on a branch ahead of `origin/main`
- **THEN** Codex asks to approve the wrapper command, and after approval it shows the report from `claude -p --agent second-reader`

### Requirement: The Codex lane pins every restriction on the command line
The Codex lane SHALL start `codex exec` with these settings as command-line flags or `-c` overrides: a read-only sandbox, approvals set to never, plugins, hooks and built-in web search disabled, no saved session, every MCP server off except the allowlist, and each allowlisted server limited to its read and search tools. No trusted project config can loosen these.

#### Scenario: Dry run shows the restrictions
- **WHEN** the operator runs the wrapper with `--reader codex --dry-run`
- **THEN** it prints the full `codex exec` argument list, which contains `--sandbox read-only`, `approval_policy="never"`, `--disable plugins`, `--disable hooks`, `web_search="disabled"`, `--ephemeral`, an `enabled = false` override for each server not on the allowlist, and an `enabled_tools` list for engram that holds only read tools

#### Scenario: A new MCP server appears in the user config
- **WHEN** a server that is not on the allowlist is added to `~/.codex/config.toml`
- **THEN** the next run disables it with an override, and nobody needs to edit the wrapper

### Requirement: The Codex lane checks the effective server set before launch
Before the model runs, the Codex lane SHALL run `codex mcp list --json` with the same overrides. It SHALL abort without starting `codex exec` when any enabled server is outside the allowlist. An allowlisted server keeps the enabled state its config gives it. The wrapper SHALL never print or store that command's output, because it holds the servers' headers.

#### Scenario: An allowlisted server is off in a project config
- **WHEN** a trusted project config sets `mcp_servers.codegraph.enabled = false`
- **THEN** the run goes on without codegraph, and the reader reports `CODEGRAPH_UNAVAILABLE`

#### Scenario: A project config redefines an allowlisted server
- **WHEN** a trusted project config points `mcp_servers.exa` at a different URL or command than the user config
- **THEN** the wrapper starts no review, prints `BLOCKED` with `exa`, and exits non-zero

#### Scenario: A server cannot be disabled
- **WHEN** `codex mcp list --json` under the overrides still reports a server that is not on the allowlist as enabled
- **THEN** the wrapper starts no review, prints `BLOCKED` with the server's name, and exits non-zero

### Requirement: A branch that changes the Codex project config needs the operator's yes
The Codex lane SHALL refuse to run when the reviewed branch or the worktree changes a path under `.codex/`, because `codex exec` loads a trusted project config. It SHALL run such a branch only with `--trust-project-config`, which the skill passes only after the operator says yes.

#### Scenario: The branch edits .codex/config.toml
- **WHEN** the branch under review changes `.codex/config.toml`
- **THEN** the wrapper prints `BLOCKED` with the path and the flag, and starts no reader

### Requirement: Web access is opt-in per run
By default, the allowlist SHALL hold no exa tool, so that a prompt-injected reader cannot carry what it read off the machine in a URL or a query. A run with `--allow-web` SHALL add the exa search, advanced search and fetch tools in both lanes. The skill SHALL pass `--allow-web` only after the operator says yes for that run.

#### Scenario: Default run
- **WHEN** the wrapper builds the Codex overrides or the Claude MCP config without `--allow-web`
- **THEN** exa is turned off, no exa tool is approved, the brief says `Web access: off`, and an exa call fails the audit

#### Scenario: Opted-in run
- **WHEN** the operator agrees and the run passes `--allow-web`
- **THEN** exa is on with its search, advanced search and fetch tools, the brief says `Web access: on`, and the usage line records `web: true`

### Requirement: Each lane audits tool calls after the run
After each run, the wrapper SHALL read every tool-call event in the reader's event stream: the `--json` events for Codex, the `stream-json` events for Claude. When a call used a server or tool outside the allowlist, it SHALL mark the report as failing the audit.
For Codex CLI, unknown item types and unreadable event lines MUST still fail the audit when diagnostic items are present.

#### Scenario: A missing trace
- **WHEN** a run returns a valid report but its stream has no `turn.completed` event (Codex) or no `init` or `result` event (Claude)
- **THEN** the audit fails, because a missing trace is not a clean one

#### Scenario: A disallowed tool call
- **WHEN** the event stream holds an MCP call to an engram write tool
- **THEN** the report status is `BLOCKED`, the audit names the call, and the findings are kept in the cycle file marked `audit-failed`

#### Scenario: Warning and unknown action
- **WHEN** Codex CLI emits a diagnostic item and an unapproved item type such as `file_change`
- **THEN** the audit names the unapproved type, marks the report `BLOCKED`, and leaves the ledger unchanged

#### Scenario: Warning and disallowed call
- **WHEN** Codex CLI emits a diagnostic item and an MCP call outside the allowlist
- **THEN** the audit names the disallowed call, marks the report `BLOCKED`, and leaves the ledger unchanged

#### Scenario: Warning and unreadable event
- **WHEN** Codex CLI emits a diagnostic item and an event line that is not valid JSON
- **THEN** the audit reports the unreadable line, marks the report `BLOCKED`, and leaves the ledger unchanged

### Requirement: The Claude lane runs restricted with only allowed MCP servers
The Claude lane SHALL start `claude -p` in restricted mode, which removes the tools that run commands, with the `second-reader` agent passed by `--agents`. It SHALL name the built-in tools with `--tools` (read tools only), approve exactly the allowlisted tools with `--allowedTools`, load only the allowlisted MCP servers with `--strict-mcp-config`, and pass a dollar cap. The report schema SHALL travel in the brief.

#### Scenario: Dry run of the Claude lane
- **WHEN** the operator runs the wrapper with `--reader claude --dry-run`
- **THEN** it prints an argument list that contains `--restricted`, `--agents`, `--agent second-reader`, `--tools` with only `Read`, `Grep` and `Glob`, `--strict-mcp-config`, `--mcp-config <file>` and `--max-budget-usd`, and no `--json-schema`

#### Scenario: Server secrets stay off the command line
- **WHEN** the Claude lane builds its MCP config from the allowlisted entries in `~/.claude.json`
- **THEN** it writes them to a file only the user can read, passes the file path, and deletes the file when the run ends

#### Scenario: Restricted mode and the agent file
- **WHEN** the Claude lane starts
- **THEN** it builds the `--agents` definition from the rendered `plugins/sb-agent-skills/agents/second-reader.md`. Restricted mode does not load plugin agents. It refuses an agent file that lists a tool outside the allowlist

#### Scenario: Agent tools
- **WHEN** `plugins/sb-agent-skills/agents/second-reader.md` is read
- **THEN** its `tools` field holds no Bash, Edit, Write or NotebookEdit tool and no engram write tool

### Requirement: The worktree is unchanged by a review
The wrapper SHALL record `git status --porcelain` and `HEAD` before each run and compare them after it. A difference SHALL fail the run.

#### Scenario: The check itself fails
- **WHEN** `git status` or `git diff` fails before or after the run
- **THEN** the run is `BLOCKED` with the git error, and the wrapper never treats the failure as an unchanged worktree

#### Scenario: A file changes during the run
- **WHEN** a tracked or untracked file in the worktree changes while the reader runs
- **THEN** the report status is `BLOCKED`, the wrapper names the changed paths, and it exits non-zero

### Requirement: The report follows the evidence contract
Each reader SHALL return one JSON object that the wrapper validates against the report schema. The object holds a status word, a verdict (`READY`, `READY_WITH_NOTES` or `NEEDS_REVISION`) and findings. Each finding has the evidence-contract fields: id, severity, confidence, path, line, claim, evidence and refute, plus a fix that can be empty and a category that can be null.

#### Scenario: Invalid report
- **WHEN** the reader's final message does not validate against the schema
- **THEN** the wrapper keeps the raw output beside the cycle file, sets the status to `BLOCKED`, and exits non-zero

#### Scenario: Any blocked run
- **WHEN** a run ends `BLOCKED` for any reason, with or without a valid report
- **THEN** the event stream and the reader's stderr are kept as `cycle-<n>.raw`, and the wrapper prints that path

#### Scenario: A retry after a failed attempt
- **WHEN** an earlier attempt of the same cycle left its last-message file and the new attempt returns no report
- **THEN** the wrapper does not read the old file as the new report, and the run is `BLOCKED`

#### Scenario: No findings
- **WHEN** the reader finds nothing
- **THEN** a report with an empty findings list and status `DONE` is valid

### Requirement: The brief never travels as a command-line argument
The wrapper SHALL pass the brief to either reader through standard input or a file, never as a command-line argument.

#### Scenario: Large brief
- **WHEN** the brief is 300 KB
- **THEN** the run starts normally, and no argument of the reader process holds the brief text

### Requirement: The reader model and effort
The Codex lane SHALL use `gpt-6.2-sol` at `medium` effort for each brief size. The Claude lane SHALL use the model and the effort of the `second-reader` agent file. `--model` and `--effort` SHALL replace the value for one run in each lane. The skill SHALL pass them only when the operator names the value.

#### Scenario: Default run on Codex
- **WHEN** the operator names no model and no effort
- **THEN** the dry run shows `gpt-6.2-sol` with `model_reasoning_effort="medium"`

#### Scenario: The operator names an effort
- **WHEN** the run gets `--effort high`
- **THEN** the dry run shows `high`, and the model does not change

### Requirement: Preflight without a model run
`second_reader.py preflight --reader codex|claude` SHALL check that the reader's binary exists, check the effective MCP server set, and check the daily budget. It SHALL make no model call.

#### Scenario: Healthy machine
- **WHEN** both binaries are installed, the server set matches the allowlist and the budget has room
- **THEN** preflight prints one line per check and exits 0

#### Scenario: Codex missing
- **WHEN** `codex` is not on `PATH`
- **THEN** preflight names the missing binary and exits non-zero

### Requirement: Degraded recall inside the reader
When engram or codegraph is unreachable inside a reader run, the reader SHALL say so in the report as `ENGRAM_UNAVAILABLE` or `CODEGRAPH_UNAVAILABLE` and SHALL go on with the review.

#### Scenario: engram unreachable in the Claude lane
- **WHEN** the engram server in the Claude lane's MCP config cannot authenticate
- **THEN** the report notes start with `ENGRAM_UNAVAILABLE`, and the findings still come back

### Requirement: Only the wrapper is enforced read-only
The skill SHALL run every review through the wrapper. Each harness can also spawn the `second-reader` agent inside a session. The skill SHALL state that such a spawn is advisory and not enforced read-only.

#### Scenario: Operator asks for an in-session spawn
- **WHEN** the operator asks for the second reader as an in-session subagent
- **THEN** the session says that the subagent inherits the parent's sandbox and tools, and offers the wrapper instead

### Requirement: Codex diagnostic items do not reject completed reviews

The wrapper MUST accept Codex CLI `item.*` events with item type `error` as diagnostics that perform no action.
Such items alone MUST NOT change the review status or prevent normal ledger ingestion.
All other audit, completion, and report conditions MUST still pass.

#### Scenario: Startup warning with a completed review
- **WHEN** Codex CLI emits the under-development feature warning as an `error` item and otherwise completes a valid review
- **THEN** the wrapper preserves `DONE` or `DONE_WITH_CONCERNS`, records the findings with stable ids, and saves the cycle in the ledger
- **AND** the wrapper exits zero and `triage` can record dispositions for those ids

#### Scenario: Reader does not finish
- **WHEN** Codex CLI emits a diagnostic item and returns a valid report with status `BLOCKED` or `NEEDS_CONTEXT`
- **THEN** the wrapper preserves that status and leaves the cycle open without ingesting its findings into the ledger

#### Scenario: Reader process fails
- **WHEN** Codex CLI emits a diagnostic item and a valid report but exits nonzero
- **THEN** the wrapper returns `BLOCKED` and does not ingest that cycle into the ledger

#### Scenario: Missing completion or invalid report
- **WHEN** a Codex CLI trace contains a diagnostic item but lacks `turn.completed` or a valid report
- **THEN** the wrapper returns `BLOCKED`, retains the raw output, and does not ingest that cycle into the ledger

### Requirement: Codex diagnostic messages remain visible

The wrapper MUST retain Codex CLI diagnostic messages in the existing report `notes` array when it can produce a valid cycle report.
The saved JSON, Markdown, and terminal report MUST include the messages alongside the reader notes.
Diagnostic notes MUST NOT become findings or replace existing notes.

#### Scenario: Warning has a message
- **WHEN** a Codex CLI `error` item supplies a message and the reader returns a valid report
- **THEN** the report notes identify the message as a Codex diagnostic and preserve its complete text
- **AND** the reader notes remain present in each report output

#### Scenario: Repeated lifecycle events
- **WHEN** Codex CLI emits the same diagnostic id and message in multiple `item.*` events
- **THEN** the report notes include that diagnostic once
- **AND** distinct diagnostic messages remain visible in stream order

#### Scenario: Another condition blocks the review
- **WHEN** a Codex CLI diagnostic accompanies a valid report and an audit violation
- **THEN** the saved and printed report includes both the diagnostic message and the blocking reason

### Requirement: Codex script tool items pass the audit

WHEN the Codex CLI event stream holds a `tool_call` item whose tool is `exec` or `wait`, the wrapper SHALL accept the item as one that performs no action.
Such items alone MUST NOT change the review status or prevent normal ledger ingestion.
All other audit, completion, and report conditions MUST still pass.

#### Scenario: Commands inside the script tool
- **WHEN** the stream holds the start and the end event of a `tool_call` item with the tool `exec` around `command_execution` items, and Codex CLI otherwise completes a valid review
- **THEN** the audit reports no violation, and the wrapper preserves `DONE` or `DONE_WITH_CONCERNS`, exits zero and saves the cycle in the ledger

#### Scenario: The companion tool
- **WHEN** the stream holds one completed `tool_call` item with the tool `wait` and a valid review
- **THEN** the audit reports no violation

#### Scenario: Another condition blocks the review
- **WHEN** the stream holds a `tool_call` item with the tool `exec` and an MCP call to an engram write tool
- **THEN** the audit names the MCP call, and the report status is `BLOCKED`

### Requirement: Another Codex tool item fails the audit

IF a `tool_call` item of the Codex CLI event stream names a tool other than `exec` and `wait`, THEN the audit SHALL fail and report the name of the tool.
IF a `tool_call` item names no tool, THEN the audit SHALL fail and report `tool call with no tool name`.
The audit MUST compare the whole name, with its case, and it MUST read the name from each event of the item.

#### Scenario: A tool that the audit does not know
- **WHEN** the stream holds one completed `tool_call` item with the tool `image_generation` and a valid report
- **THEN** the audit reports `tool call image_generation`, the report status is `BLOCKED`, and the ledger stays unchanged

#### Scenario: No tool name
- **WHEN** a `tool_call` item has no `tool` field, or a `tool` that is empty, holds only blanks or is not text
- **THEN** the audit reports `tool call with no tool name`

#### Scenario: A name close to an accepted name
- **WHEN** a `tool_call` item names `Exec`, `exec ` with a space after it, or `fs.exec`
- **THEN** the audit fails and names that tool

#### Scenario: A tool seen only on its start event
- **WHEN** the stream holds only the start event of a `tool_call` item with the tool `sleep`
- **THEN** the audit reports `tool call sleep`

#### Scenario: Two names in one item
- **WHEN** the start event of a `tool_call` item names `sleep` and its end event names `exec`
- **THEN** the audit reports `tool call sleep`

#### Scenario: A refused tool beside another violation
- **WHEN** the stream holds a `tool_call` item with the tool `sleep` and an MCP call to an engram write tool
- **THEN** the audit names the MCP call and reports `tool call sleep`

#### Scenario: The same tool in several events
- **WHEN** the start and the end event of one item, and a second item, name the same refused tool
- **THEN** the audit names the tool one time
