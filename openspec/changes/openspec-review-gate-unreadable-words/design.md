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

A small scanner follows the quotes and replaces the character that starts each active expansion (`$`, a backquote, `*`, `?`, `[`, `{`, `~`) with one private-use character. The word count and the literal text do not change, so the same stage and word readers work on the marked text. A word with a mark is unreadable, and a path with a mark is an unreadable directory. Both `resolve_dir` functions leave a marked path unnormalized, so `$W/..` keeps its mark. An absolute literal path holds no mark, so a later `cd` makes the directory readable again. Reading quotes back from the output of `shlex` was the alternative: it cannot be done.

### D3: When a name denies

A directory that is unreadable always denies (clarify Q1). A name that is unreadable denies only where the reviewed schema applies, because the gate knows the repository then.

### D4: The move form

A marked pass looks at an `mv` only when the source is a change directory or the destination is under `openspec/changes/archive/`. So `mv` with variables elsewhere stays free.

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

## Reuse

- The scanner and the unreadable check go into `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`, on the readers of `plugins/sb-agent-skills/skills/grepping/hooks/rg_hooklib.py`. Its quote states follow `shell_stages` there.
- The tests follow `GateTests` of `tests/test_openspec_review.py`.

## Invariants

- I1: A command that the gate denies without the second reading stays denied. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `test_a_denied_command_stays_denied`.
- I2: A command with no archive stage is allowed. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `test_variables_in_ordinary_commands_are_allowed`.

## Not covered

- `"$OS" archive` and `openspec $SUB`: the gate finds an archive by its command words.
- `mv "$S" "$D"`: nothing readable says that it is an archive.
- `\$` in a double-quoted `-c` script: the gate reads it as literal text, and the inner shell expands it.
- `popd`: the gate does not follow the directory stack, today and after the change.
- A variable that holds a whole command, such as `eval "$C"`: the gate does not read it.
