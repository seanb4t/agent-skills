# grepping Specification

## Purpose

The `grepping` skill steers a session to `rg` and `ast-grep`. Its hooks stop an `rg` call that is always wrong before it runs, and they give the corrected command.

## Requirements

### Requirement: The rg guard runs before each shell command in Claude Code and in Codex
The plugin's Claude Code hooks and its Codex hooks SHALL each run `rg-guard` as a `PreToolUse` hook on `Bash`, before the archive gate and with the same command line. The guard SHALL write one answer format that both read. In Codex the hook runs only while the operator trusts the hooks of the plugin, and it does not run for text that Codex sends to a shell that already runs.

#### Scenario: The Codex hooks
- **WHEN** the Codex hook file of the plugin is read
- **THEN** the first command of its `PreToolUse` group runs `rg-guard`
- **AND** that command is the same text as the command that runs `rg-guard` in the Claude Code hook file

#### Scenario: A denied call
- **WHEN** the guard gets a shell command with an `rg` call that is always wrong
- **THEN** its answer is one JSON object with the key `hookSpecificOutput` and no other key
- **AND** that object holds `hookEventName` with the value `PreToolUse`, `permissionDecision` with the value `deny`, a `permissionDecisionReason` that is not empty, and no other key

#### Scenario: An advice
- **WHEN** the guard gets a shell command that a grep-family tool leads
- **THEN** its answer is one JSON object with the key `hookSpecificOutput` and no other key
- **AND** that object holds `hookEventName` with the value `PreToolUse`, an `additionalContext` that is not empty, and no other key

#### Scenario: A command with nothing to say
- **WHEN** the guard gets a shell command with a correct `rg` call, or with no `rg` call and no grep-family tool
- **THEN** it prints nothing and exits 0
