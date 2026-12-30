# Design

## Context

The gate finds archive stages in the text of a command with the readers of `rg_hooklib.py`. `shlex` removes the quotes, so after that step the gate cannot tell `'$N'` from `"$N"`. See proposal.md for the motivation.

## Goals / Non-Goals

**Goals:**
- Every change only adds denials or changes the text of one.

**Non-Goals:**
- A shell parser.

## Decisions

### D1: A second reading, and the old decision stays

`decide` reads the command a second time for unreadable words. If that reading finds one, the gate denies with its reason. Otherwise the old decision runs on the unchanged command. So no command that is denied today can pass. Changing the one existing reading was the alternative: it needs a proof for each path that nothing gets looser.

### D2: Mark the expansions before the words are split

One quote walk, `quote_states`, moves out of `shell_stages` into a function of `rg_hooklib.py`, and `shell_stages` and the new marker both use it. The marker gives each character of an active expansion its own private-use code point (`MARK` plus the code of the character). `unmark` gets the text back exactly, so the reason holds the word as the command has it. `unreadable(text)` says if a text holds a mark. All three live in `rg_hooklib.py`.

The marker treats these as follows:

- `$name`, `$?` and the like: the `$` and the name.
- `${...}`, `$(...)` and a backquoted command: every character, spaces and separators included, so the whole is one word. Each body is also read as a command of its own.
- `*`, `?`, `[` with its `]`, and `{` of a brace list: unquoted only. `{` alone and `{}` get no mark.
- `~`: only where the gate does not resolve it, such as `~+`, `~-` and an unknown user. `~` and `~/<path>` get no mark.

The second reading takes the operand `-` of `cd` and `pushd` as an unreadable directory. It runs the marker after `strip_heredocs`, and again on each `-c` script, runner call and heredoc body that feeds a shell. `resolve_dir` of the library, `resolve_dir` of the gate and `command_tokens` leave a marked path unresolved, so `$W/..` keeps its mark. An absolute literal path holds no mark, so a later `cd` makes the directory readable again. Reading quotes back from the output of `shlex` was the alternative: it cannot be done.

### D3: When a name denies

A directory that is unreadable always denies (clarify Q1). A name that is unreadable denies only where the reviewed schema applies, because the gate knows the repository then.

### D4: The move form

One function, `is_change_dir`, says if a path is a change directory. The old decision and the second reading both call it. The second reading looks at an `mv` in two directions: a change directory as the source, or the archive directory or a path in it as the destination. A readable side gives the repository: without its `openspec/config.yaml`, or without the reviewed schema, the move is allowed. A marked directory above the change denies.

## Risks / Trade-offs

- [An apostrophe in a shell comment confuses the scanner] → the old decision still runs, so nothing gets looser.
- [A `cd` inside a subshell moves the directory for later stages, as today] → one more denial, and a literal path passes.
- [A repository on another schema gets a denial for `cd "$X"; openspec archive`] → accepted by the operator.

## Degraded behavior

The gate calls no engram, codegraph or GitHub, so nothing changes when one is unreachable.

## Requirement map

| Requirement | Decision |
|---|---|
| The archive gate runs from the plugin hooks and allows outside its scope | D3 |
| The gate denies an archive in a directory that it cannot read | D1, D2, D3 |
| The gate denies a change name that it cannot read | D1, D2, D3 |
| The gate denies a move that may be an archive | D2, D4 |
| The gate denies a move of a change that it cannot locate | D2, D4 |

## Reuse

- `quote_states`, `MARK`, `unmark` and `unreadable` go into `plugins/sb-agent-skills/skills/grepping/hooks/rg_hooklib.py`, the home of shell command reading. `quote_states` is the walk that `shell_stages` has now.
- The marker, `is_change_dir` and the denial go into `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`.
- The tests follow `GateTests` of `tests/test_openspec_review.py`. The tests of `shell_stages` stay in `tests/test_grepping_rg_guard.py`.

## Invariants

- I1: A command that the gate denies without the second reading stays denied. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `test_a_denied_command_stays_denied`.
- I2: A command with no archive stage is allowed. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `test_variables_in_ordinary_commands_are_allowed`.

## Not covered

- `"$OS" archive` and `openspec $SUB`: the gate finds an archive by its command words.
- `mv "$S" "$D"` and other moves whose readable side is neither a change directory nor the archive: nothing readable says that it is an archive.
- `\$` in a double-quoted `-c` script: the gate reads it as literal text, and the inner shell expands it.
- A brace list that starts above `changes/`, such as `openspec/{changes/a,changes/archive/a}`: the word names no change directory.
- A heredoc script after a literal `cd`: the gate reads it in the session directory, as before this change.
- `mv -vt <dir>` and `mv -t<dir>` with literal words only: the old decision has never read these forms. The second reading reads them.
- A heredoc that the gate does not take as a script: inside `$(...)` on the line that opens it, or after a here-string on the same line. The gate passes both today with no variable at all.
- `popd`: the gate does not follow the directory stack, today and after the change.
- A variable that holds a whole command, such as `eval "$C"`: the gate does not read it.
