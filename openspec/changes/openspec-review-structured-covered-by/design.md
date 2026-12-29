# Design

## Context

`review_merge.py` reads `covered_by` in `verify_rows`, `live_runs`, `retry_matrix`, `narrow_scope` and `unproven_rows`. `handoff_check.py` checks the envelope. `review.md` keeps the cell and later rounds read it again. See proposal.md - Why.

## Goals / Non-Goals

Goals: one structured form, and no case where the new form reads a failed or absent run as a pass.

Non-goals: a change to how text cells of an older `review.md` are read, the gate, the record command, and the collection of real test ids.

## Decisions

### D1: A list of items in the envelope
`covered_by` is a list. An item is `{"file": ...}` with an optional `test`, `{"run": n}` or `{"task": "n.m"}`. The schema states the four keys, and `handoff_check.py` states which keys go together and what a name can hold, because the checker must say what to write. A string with a stricter grammar was the other option. It still needs a splitter. The envelope keeps `schema_version` 2, because the checker names the new form in its line.

The checker refuses a name only when it is clear that it packs more than one thing. It refuses `;` in any name. It splits at `,`, `|`, `+`, `&`, ` and ` and ` or ` outside brackets, and refuses the name only if each part starts like a test identifier, so a test title of another runner stays legal.

### D2: The cell is compact JSON
The merge turns each envelope list into one ASCII JSON text at once, before any reader of rows runs, so the other code keeps one string per row. An empty list is an empty cell. `cell()` and `split_row()` already escape the pipe and the backslash. A text that is no JSON list of known items is a text cell of an older review.

### D3: A run number is resolved in the merge
The number is the line number of `verification-runs.txt`, counted as `read_runs` counts it. The controller only appends lines, so the number that the agent read stays right until the merge. A number with no line stays `{"run": n}`, which no run proves.

### D4: Matching by item
A test item uses the whole-word rule of today on its name, in the `.` and the `::` spelling. The file of a test item does not have to stand in the command, as today, because some runners name no file. A bare name is proved only where no `[` follows it, and failed by any run that names it. A case is proved by itself or by the bare function, and failed by any run that names the function. A file item is proved by a command that names the file with no `::` after it, and failed by any command that names the file. A run item compares the whole command.

A failed run wins over a missing run, so the row is `fail` even when another item has no run.

### D5: A command that the secret filter changes proves nothing
The filter turns each secret-looking command into one fixed marker, so two such commands read the same. A run item with the marker is never proved. A failed run with the marker fails the row, so a failure is not lost. A hash of the command was the other option, and a hash of a secret does not belong in a public repository.

### D6: Both harnesses read one agent source
`agents/bodies/` gets the new form, and `mise run render` writes the Claude Code and the Codex files. `SKILL.md` says how the controller runs each item.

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
- The item rules follow `verify_problems` of `plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py`.

## Invariants

- I1: A row with a failed run of one of its tests or commands is never `pass`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py::CoveredByTests::test_a_failed_run_is_never_a_pass`.
- I2: A row with an item that no run proves is never `pass`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py::CoveredByTests::test_an_unproved_item_is_never_a_pass`.

## Not covered

- A run that names a whole function or a file but selects a part of it, such as `-k`, counts as a run of the whole, as today. The command text does not show what the runner selected.
- A made-up case id passes when a run of the whole function passed. Only the runner knows the real ids.
- A test of another file with the same name proves a test item, as today.
- A title of another runner that packs two tests without a test identifier is not refused. It matches no run, so the row is `not-run`.
- A retry after the upgrade can keep a text row beside its new row, or raise a failed row under a new `R-` id. Both block more.
- No test shows that the model writes the new form. An eval run needs the operator.
