# Spec Delta

## MODIFIED Requirements

### Requirement: The archive gate runs from the plugin hooks and allows outside its scope
A `PreToolUse` hook on `Bash` in the plugin's Claude Code hooks and in its Codex hooks SHALL run `openspec_review_gate.py`. The hook SHALL allow a command with no archive stage. It SHALL allow a repository with no `openspec/` root, if it can read the directory of the archive. It SHALL allow a change whose schema is not `spec-driven-reviewed`, read from its `.openspec.yaml`, else from `config.yaml`. `OPENSPEC_REVIEW_GATE=off` SHALL disable it.

#### Scenario: Other repositories
- **WHEN** the gate can read the directory of the archive, and the session's working directory has no `openspec/` root or the change uses `spec-driven`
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
IF the directory of an archive stage holds a shell expansion that the gate cannot read, THEN the gate SHALL deny, whatever the session directory holds. The reason SHALL hold the word as the command has it, call it the directory and ask for the literal path. It SHALL NOT say that a review is missing. The gate SHALL expand no variable.

An expansion is a `$` form, a backquoted command, an unquoted glob or brace list, a `~` form that the gate does not resolve, or the `cd` operand `-`.

#### Scenario: A directory in a variable
- **WHEN** the command is `cd "$W"; openspec archive <change>`, and the session checkout holds an approved `<change>`
- **THEN** the gate denies, and the reason holds `$W` and calls it the directory

#### Scenario: No openspec root in the session directory
- **WHEN** the session directory has no `openspec/` root and the command is `cd "$W" && openspec archive <change>`
- **THEN** the gate denies with the same kind of reason

#### Scenario: Every form of expansion
- **WHEN** the operand of `cd` is `$W`, `${W}`, `$(pwd)`, `$(git rev-parse --show-toplevel)` with or without quotes, `$(ls | head -1)`, a backquoted command, an unquoted glob or brace list, `~+`, `~-`, the home of an unknown user or `-`
- **THEN** the gate denies an `openspec archive` stage that runs there, and the reason holds the word as the command has it

#### Scenario: Going up from an unreadable directory
- **WHEN** the command is `cd "$W/.."; openspec archive <change>` or `cd "$W"; cd ..; openspec archive <change>`
- **THEN** the gate denies

#### Scenario: A wrapper that moves the directory
- **WHEN** the directory comes from `env -C "$W"`, `env -C $(pwd)`, `sudo -D "$W"`, `git -C "$W"` or a `cd` before `bash -c`
- **THEN** the gate denies the archive stage

#### Scenario: A script that another shell reads
- **WHEN** the command is `bash -c 'cd "$W" && openspec archive <change>'`, a `bash <<'EOF'` body with that line, or `x=$(cd "$W"; openspec archive <change>)`
- **THEN** the gate denies

#### Scenario: A heredoc script after the cd
- **WHEN** `cd "$W"` comes before a `bash <<'EOF'` body that archives a change
- **THEN** the gate denies

#### Scenario: A heredoc of data before the cd
- **WHEN** a heredoc body that feeds `cat` holds one apostrophe, and `cd "$W" && openspec archive <change>` follows it
- **THEN** the gate denies

#### Scenario: A group in braces
- **WHEN** the command is `{ cd "$W"; openspec archive <change>; }`
- **THEN** the gate denies

#### Scenario: A later literal absolute cd
- **WHEN** the command is `cd "$W"; cd <literal absolute path> && openspec archive <change>`
- **THEN** the gate decides as it does for `cd <literal absolute path> && openspec archive <change>`

#### Scenario: Words that are literal
- **WHEN** a variable stands elsewhere, as in `echo "$X"; openspec archive <change>`, or the directory is in single quotes, or it is `~` or `~/<path>`
- **THEN** the gate decides as it did before this requirement

#### Scenario: Commands that are no archive
- **WHEN** the command is `cd "$X"; mv "$a" "$b"`, `cd "$X"; mv a b` or `cd "$X" && openspec list`
- **THEN** the gate allows it

#### Scenario: The escape variable
- **WHEN** `OPENSPEC_REVIEW_GATE=off` is set and the command is `cd "$W" && openspec archive <change>`
- **THEN** the gate allows it

### Requirement: The gate denies a change name that it cannot read
IF the change name of an archive stage holds a shell expansion that the gate cannot read, in a repository where the reviewed schema applies, THEN the gate SHALL deny. The reason SHALL hold the word as the command has it, call it the change name and ask for the literal name. It SHALL NOT say that a review is missing.

The reviewed schema applies when `openspec/config.yaml` or an active change uses `spec-driven-reviewed`.

#### Scenario: A name in a variable
- **WHEN** the command is `N=<change>; openspec archive "$N" --yes`
- **THEN** the gate denies, and the reason holds `$N` and calls it the change name

#### Scenario: Other forms
- **WHEN** the name is `${N}`, `"$(cat name)"`, `$(cat name)`, a backquoted command, a glob or a brace list
- **THEN** the gate denies, and the reason holds that word and calls it the change name

#### Scenario: A script that another shell reads
- **WHEN** the command is `bash -c 'openspec archive "$N"'`
- **THEN** the gate denies and calls `$N` the change name

#### Scenario: A repository on another schema
- **WHEN** neither the configuration nor an active change uses `spec-driven-reviewed`
- **THEN** the gate allows the command

#### Scenario: A literal name with a variable elsewhere
- **WHEN** the command is `openspec archive <change> $FLAGS` and `<change>` is approved
- **THEN** the gate allows the command

### Requirement: The gate denies a move that may be an archive
IF the source of `mv` is a change directory and the gate cannot read the destination, or the destination is the archive directory or a path in it and the gate cannot read the source, in a repository where the reviewed schema applies, THEN the gate SHALL deny. For a change directory as the source, the schema of that change counts.

#### Scenario: An unreadable source
- **WHEN** the command is `mv "$S" openspec/changes/archive/x`, `mv "$S" openspec/changes/archive/` or `mv -t openspec/changes/archive "$S"`
- **THEN** the gate denies, and the reason holds `$S`

#### Scenario: An unreadable destination
- **WHEN** the command is `mv openspec/changes/<change> "$D"` or `mv openspec/changes/<change> openspec/changes/archive/$(date +%F)-<change>`
- **THEN** the gate denies, and the reason holds the unreadable word

#### Scenario: A change on another schema
- **WHEN** the change uses `spec-driven`, the repository does not apply the reviewed schema and the command is `mv openspec/changes/<change> "$D"` or `mv "$S" openspec/changes/archive/x`
- **THEN** the gate allows it

#### Scenario: Moves that are no archive
- **WHEN** the command is `mv "$S" openspec/changes/<change>`, `mv openspec/changes/archive/old "$D"`, `mv "$S" openspec/changes/archive-notes/x` or `mv "$S" "$D"`
- **THEN** the gate allows it

### Requirement: The gate denies a move of a change that it cannot locate
IF a source of `mv` is a change directory with an unreadable directory above it, and the destination is in an archive, THEN the gate SHALL deny. IF the name of that change directory is unreadable, THEN the change name requirement applies.

#### Scenario: A variable before the openspec directory
- **WHEN** the command is `mv "$W/openspec/changes/<change>" "$W/openspec/changes/archive/x"`, `mv "$PWD/openspec/changes/<change>" openspec/changes/archive/x` or `cd "$W"; mv openspec/changes/<change> openspec/changes/archive/x`
- **THEN** the gate denies, and the reason holds `$W` and calls it the directory

#### Scenario: One word that holds both sides
- **WHEN** the command is `mv openspec/changes/{<change>,archive/<change>}` and the reviewed schema applies
- **THEN** the gate denies and calls the brace list the change name

#### Scenario: A change name in a move
- **WHEN** the command is `mv openspec/changes/"$N" openspec/changes/archive/"$N"` and the reviewed schema applies
- **THEN** the gate denies and calls `$N` the change name
