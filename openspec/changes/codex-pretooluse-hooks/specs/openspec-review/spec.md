## MODIFIED Requirements

### Requirement: The archive gate runs from the plugin hooks and allows outside its scope
A `PreToolUse` hook on `Bash` in the plugin's Claude Code hooks and in its Codex hooks SHALL run `openspec_review_gate.py`. The hook SHALL allow a command with no archive stage. It SHALL allow a repository with no `openspec/` root. It SHALL allow a change whose schema is not `spec-driven-reviewed`, read from its `.openspec.yaml`, else from `config.yaml`. `OPENSPEC_REVIEW_GATE=off` SHALL disable it.

#### Scenario: Other repositories
- **WHEN** the session's working directory has no `openspec/` root, or the change uses `spec-driven`
- **THEN** the hook allows the command and prints nothing

#### Scenario: Escape variable
- **WHEN** `OPENSPEC_REVIEW_GATE=off` is set and the command archives a change with no `review.md`
- **THEN** the hook allows the command

#### Scenario: The Codex hooks
- **WHEN** the Codex hook file of the plugin is read
- **THEN** it has one `PreToolUse` group, and the matcher of that group matches the tool name `Bash` and no longer name that starts with `Bash`
- **AND** the second command of the group runs `openspec_review_gate.py` with `--harness codex`

#### Scenario: The same decision in Codex
- **WHEN** the gate runs with `--harness codex` and the command archives a change with no `review.md`
- **THEN** the gate denies the command with the missing-file reason
- **AND** with an approving `review.md`, the gate allows the command and prints nothing

#### Scenario: An answer that both read
- **WHEN** the gate denies a command, with `--harness claude` or with `--harness codex`
- **THEN** its answer is one JSON object with the key `hookSpecificOutput` and no other key
- **AND** that object holds `hookEventName` with the value `PreToolUse`, `permissionDecision` with the value `deny`, a `permissionDecisionReason` that is not empty, and no other key

## ADDED Requirements

### Requirement: The gate says in Codex where the review runs
With `--harness codex`, a deny reason that names the review command SHALL end with the sentence `The review runs in Claude Code only.` With `--harness claude`, no reason SHALL hold that sentence. A reason that names no review command SHALL be the same for both values of `--harness`.

#### Scenario: A missing review in Codex
- **WHEN** the gate runs with `--harness codex` and the command archives a change with no `review.md`
- **THEN** the reason names the review command and ends with `The review runs in Claude Code only.`

#### Scenario: A missing review in Claude Code
- **WHEN** the gate runs with `--harness claude` on the same command
- **THEN** the reason is the reason of the Codex run without that sentence

#### Scenario: A reason with no review command
- **WHEN** the gate fails closed because a file beside it cannot load, and the command may archive
- **THEN** the reason is the same with `--harness claude` and with `--harness codex`
