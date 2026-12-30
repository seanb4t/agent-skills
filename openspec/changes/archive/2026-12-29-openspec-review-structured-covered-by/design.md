# Design

## Context

`review_merge.py` reads `covered_by` in `verify_rows`, `live_runs`, `retry_matrix`, `narrow_scope` and `unproven_rows`. `handoff_check.py` checks the envelope. `review.md` keeps the cell and later rounds read it again. See proposal.md - Why.

## Goals / Non-Goals

Goals: one structured form, and no case where the new form reads a failed or absent run as a pass.

Non-goals: a change to how text cells of an older `review.md` are read, the gate, the record command, and the collection of real test ids.

## Decisions

### D1: A list of items in the envelope
`covered_by` is a list. An item is `{"file": ...}` with an optional `test`, `{"run": n}` with `n` of 1 or more, or `{"task": "n.m"}`. The schema states the four keys, and `handoff_check.py` states which keys go together and what a name can hold, because the checker must say what to write. Its secret rule reads `file`, `test` and `task` of each item. A string with a stricter grammar was the other option. It still needs a splitter. The envelope keeps `schema_version` 2, because the checker names the new form in its line.

A word is an identifier when it holds `_`, `::` or an inner `.`, or starts with `test` or `Test` and then a capital, a digit or `_`. The checker refuses a `test` in these cases, and no other, so a test title of another runner stays legal:

- it holds `;`
- it splits, outside brackets, at `,`, `|`, `+`, `&`, ` and ` or ` or ` into parts that each start with an identifier
- it starts with an identifier with brackets that hold `,` or `|`
- it starts with an identifier and then ` (`
- it starts with `run <n>` or `runs <n>`
- it starts with a source file name, alone or followed by `::` or `: `

It refuses a `file` that holds `::`, `: `, `;`, `,` or two source files.

### D2: The cell is compact JSON
The merge turns each envelope list into one ASCII JSON text with sorted keys at once, before any reader of rows runs, so a row keeps one string. An empty list is an empty cell. `cell()` and `split_row()` already escape the pipe and the backslash. A text that is no JSON list of known items is a text cell of an older review. Each reader that looks inside a cell decodes it first: `verify_rows`, `live_runs`, `unproven_rows` and `narrow_scope`. The narrow round compares a changed path with the decoded `file` and `command` of each item, so a path with a letter outside ASCII still matches.

### D3: A run number is resolved in the merge
The number is the line number of `verification-runs.txt`, counted from 1. One reader in `openspec_review_lib.py` gives each run with its line number, and the checker and `read_runs` both use it. The number stays right only while the controller adds lines at the end, so `SKILL.md` tells it never to change, move or remove a line once an agent started. The checker reads the file beside the envelope, so an agent repairs a wrong number, and the merge of a handoff with one refuses. With `--runs` at another place, the number stays `{"run": n}`, which no run proves. The merge resolves only the rows of an envelope, never a carried row.

### D4: Matching by item
A run names a test item when the command holds its name as a whole word. The `.` and `::` spellings apply only to the part before the first `[`, and so does the check that a `.py` or `.rb` file defines the name.

A passed run proves a bare name or a case only where it ends at the end of the command, a space, a quote or a `)`, each also after the `$` of a pattern, and only outside an open `[`. The list names what may follow, because each runner has its own character for a part of a test (`/`, `[`, `#`, `::`, `.`). An unusual command reads `not-run`, the safe side. It proves a case by the case itself or by the bare function. When the command holds the name in a `<file>::` id of a test file, that file has to be the file of the item, and the name has to be the whole part after it. A command that names no file matches by name alone. A failed run that names the function or the class in any form, `Class.method` also, fails the item, whatever the file. A file name such as `test_a.py` does not name `test_a`.

A file item is proved by a command that names the file with no `::` after it, and failed by any command that names the file. A run item compares the whole command.

A failed run wins over a missing run, so the row is `fail` even when another item has no run. A row with no item is `not-run`.

### D5: A command that the secret filter changes proves nothing
The filter turns each secret-looking command into one fixed marker, so two such commands read the same. A run item with the marker is never proved. A failed run with the marker fails the row, so a failure is not lost. A hash of the command was the other option, and a hash of a secret does not belong in a public repository.

### D6: Both harnesses read one agent source
`agents/bodies/` gets the new form, and `mise run render` writes the Claude Code and the Codex files. `SKILL.md` says how the controller runs each item.

## Degraded behavior

The change reads and writes local files only. An unreachable engram, codegraph or GitHub changes nothing in it.

## Requirement map

| Requirement | Decision |
|---|---|
| A matrix row lists one test or run in each item | D1, D6 |
| The review record keeps the items of a row | D2, D3 |
| A test item is proved by a run of its test | D4 |
| A run item is proved by the identical command | D4, D5 |
| Verification runs match the matrix rows | D4 |
| The merge accepts a post-merge row only for its proof task | D1, D2 |

## Reuse

- The item reader and matcher follow `run_matches` and `verify_rows` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The cell escaping is `cell` and `split_row` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The test-file and test-name patterns move from `review_merge.py` to `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`, and the checker and the merge both import them.
- The numbered reader of the runs file goes into the same `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The item rules follow `verify_problems` of `plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py`.

## Invariants

- I1: A row with a failed run of one of its tests or commands is never `pass`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass`.
- I2: A row with an item that no run proves is never `pass`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass`.
- I3: A run number names the line that the agent read. Enforced: `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`. Test: none: the controller is a model.

## Not covered

- A `test` with a legal comma in the brackets, such as `test_a[a,b]`, is refused. The agent cites the bare function.
- A runner that selects by line, such as `tests/a.py:12`, counts as a run of the file.
- A run that names a whole function or a file but selects a part of it, such as `-k`, counts as a run of the whole, as today. The command text does not show what the runner selected.
- A made-up case id passes when a run of the whole function passed. Only the runner knows the real ids.
- A test of another file with the same name proves a test item when the command names no file, as `-k` does.
- A title of another runner that packs two tests without a test identifier is not refused. It matches no run, so the row is `not-run`.
- A retry after the upgrade can keep a text row beside its new row, or raise a failed row under a new `R-` id. Both block more.
- No test shows that the model writes the new form. An eval run needs the operator.
