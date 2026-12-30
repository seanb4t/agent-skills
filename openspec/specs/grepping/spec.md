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

### Requirement: The rg guard denies a search that would wait on standard input
The guard SHALL deny a top-level `rg` command that nothing pipes or redirects into when it reads standard
input: with the path `-` or `-f -`, or with no path while the command text holds an input redirect or a
here-document mark. The reason SHALL give a command with a path, or ask for the patterns in another form.
When the guard cannot tell, it SHALL allow.

#### Scenario: A search with no path after a here-document
- **WHEN** a command writes a file with a here-document and then runs `rg foo`
- **THEN** the guard denies it, and the reason holds `rg foo .`

#### Scenario: A search with no path and nothing that leaves the input open
- **WHEN** the command is `rg foo`, with no input redirect and no here-document mark
- **THEN** the guard does not deny it

#### Scenario: A dash as the path
- **WHEN** the command is `rg foo -`
- **THEN** the guard denies it, and the reason holds `rg foo .`

#### Scenario: A search that has its input
- **WHEN** a pipe or an input redirect feeds the `rg` call, or the call has a path, or `xargs` runs it
- **THEN** the guard does not deny it

#### Scenario: A search that the guard does not read
- **WHEN** the `rg` call stands in a group, a loop, a function, a substitution or a `-c` script, runs in
  the background, or holds a flag that the guard does not know or a word that the shell splits
- **THEN** the guard does not deny it

### Requirement: The grepping skill states how to keep rg from waiting
The skill SHALL tell an agent to give `rg` a path unless a pipe or a redirect feeds it. Its ripgrep
reference SHALL state the behavior of the shell tool that the guard rests on, the version in which it was
observed, and two commands that show whether it still holds.

#### Scenario: The skill text
- **WHEN** `SKILL.md` and `references/ripgrep.md` of the skill are read
- **THEN** `SKILL.md` tells the agent to give `rg` a path
- **AND** the reference names the observed version and holds the two probe commands
