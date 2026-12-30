# Spec Delta

## MODIFIED Requirements

### Requirement: The archive gate runs from the plugin hooks and allows outside its scope
A `PreToolUse` hook on `Bash` in the plugin's Claude Code hooks and in its Codex hooks SHALL run `openspec_review_gate.py`. The hook SHALL allow a command with no archive stage. It SHALL allow a repository with no `openspec/` root, if it can read the directory of the archive. It SHALL allow a change whose schema is not `spec-driven-reviewed`, read from its `.openspec.yaml`, else from `config.yaml`. `OPENSPEC_REVIEW_GATE=off` SHALL disable it.

#### Scenario: Other repositories
- **WHEN** the session's working directory has no `openspec/` root, or the change uses `spec-driven`
- **THEN** the hook allows the command and prints nothing

#### Scenario: Escape variable
- **WHEN** `OPENSPEC_REVIEW_GATE=off` is set and the command archives a change with no `review.md`
- **THEN** the hook allows the command

#### Scenario: The Codex hooks
- **WHEN** the Codex hook file of the plugin is read
- **THEN** it has one `PreToolUse` group, and the matcher of that group matches the tool name `Bash` and no other tool name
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

### Requirement: The gate denies an archive in a directory that it cannot read
IF the directory of an archive stage holds a shell expansion that the gate cannot read, THEN the gate SHALL deny, whatever the session directory holds. The reason SHALL name the word, call it the directory and ask for the literal path. It SHALL NOT say that a review is missing. The gate SHALL expand no variable.

#### Scenario: A directory in a variable
- **WHEN** the command is `cd "$W"; openspec archive <change>`, and the session checkout holds an approved `<change>`
- **THEN** the gate denies, and the reason names `$W` as the directory

#### Scenario: No openspec root in the session directory
- **WHEN** the session directory has no `openspec/` root and the command is `cd "$W" && openspec archive <change>`
- **THEN** the gate denies with the same kind of reason

#### Scenario: Every form of expansion
- **WHEN** the operand of `cd` is `$W`, `${W}`, `$(pwd)`, a backquoted command, an unquoted glob or brace list, `~+` or `-`
- **THEN** the gate denies an `openspec archive` stage that runs there

#### Scenario: A wrapper that moves the directory
- **WHEN** the directory comes from `env -C "$W"`, `sudo -D "$W"`, `git -C "$W"` or a `cd` before `bash -c`
- **THEN** the gate denies the archive stage

#### Scenario: A later literal absolute cd
- **WHEN** the command is `cd "$W"; cd <literal absolute path> && openspec archive <change>`
- **THEN** the gate decides as it does for `cd <literal absolute path> && openspec archive <change>`

#### Scenario: Words that are literal
- **WHEN** a variable stands elsewhere, as in `echo "$X"; openspec archive <change>`, or the directory is in single quotes, or it is `~` or `~/<path>`
- **THEN** the gate decides as it did before this requirement

#### Scenario: Commands that are no archive
- **WHEN** the command is `cd "$X"; mv "$a" "$b"`, `cd "$X"; mv a b` or `cd "$X" && openspec list`
- **THEN** the gate allows it

### Requirement: The gate denies a change name that it cannot read
IF the change name of an archive stage holds a shell expansion that the gate cannot read, in a repository where the reviewed schema applies, THEN the gate SHALL deny. The reason SHALL name the word, call it the change name and ask for the literal name. It SHALL NOT say that a review is missing.

The reviewed schema applies when the schema of `openspec/config.yaml` or of an active change is `spec-driven-reviewed`.

#### Scenario: A name in a variable
- **WHEN** the command is `N=<change>; openspec archive "$N" --yes`
- **THEN** the gate denies, and the reason names `$N` as the change name

#### Scenario: Other forms
- **WHEN** the name is `${N}`, `$(cat name)`, a backquoted command, a glob or a brace list
- **THEN** the gate denies and calls the word the change name

#### Scenario: A repository on another schema
- **WHEN** neither the configuration nor an active change uses `spec-driven-reviewed`
- **THEN** the gate allows the command

#### Scenario: A literal name with a variable elsewhere
- **WHEN** the command is `openspec archive <change> $FLAGS` and `<change>` is approved
- **THEN** the gate allows the command

### Requirement: The gate denies a move that may be an archive
IF one side of `mv` names a change directory or a path under `openspec/changes/archive/`, and the gate cannot read the other side, THEN the gate SHALL deny. A change directory or a directory above it that the gate cannot read SHALL also deny.

#### Scenario: An unreadable source
- **WHEN** the command is `mv "$S" openspec/changes/archive/x`
- **THEN** the gate denies and names `$S`

#### Scenario: An unreadable destination
- **WHEN** the command is `mv openspec/changes/<change> "$D"`
- **THEN** the gate denies and names `$D`

#### Scenario: An unreadable directory
- **WHEN** the command is `cd "$W"; mv openspec/changes/<change> openspec/changes/archive/x`
- **THEN** the gate denies and names `$W` as the directory

#### Scenario: Both sides unreadable
- **WHEN** the command is `mv "$S" "$D"`
- **THEN** the gate allows it
