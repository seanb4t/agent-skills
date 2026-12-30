# Spec Delta

## ADDED Requirements

### Requirement: A matrix row lists one test or run in each item
The envelope checker SHALL require `covered_by` to be a list whose items each have one form: a test with `file` and an optional `test`, a run with the line number `run`, or a proof task with `task`. A task item SHALL be the one item of a `post-merge` row. The secret rule SHALL read each field. Each problem line SHALL say what to write.

#### Scenario: A list of items
- **WHEN** an envelope row holds a test item, a file item and a run item
- **THEN** the checker prints no line for the row

#### Scenario: A text cell
- **WHEN** an envelope row holds `covered_by` as one string
- **THEN** the checker prints a line that shows the item forms

#### Scenario: Two names in one item
- **WHEN** the `test` of an item is `test_a and test_b`, `test_a, test_b` or `test_a; test_b`
- **THEN** the checker prints a line that asks for one item for each test

#### Scenario: A compact parameter list
- **WHEN** the `test` of an item is `test_a[failed,missing]` or `test_a[failed|missing]`
- **THEN** the checker prints a line that asks for one item for each case, or the bare function

#### Scenario: A note or a run number in a name
- **WHEN** the `test` of an item is `game_a (A.b via c())` or `run 20`
- **THEN** the checker prints a line that names `reason` for the note, or the run item for the number

#### Scenario: A path in the wrong field
- **WHEN** the `file` of an item holds two files, `::` or `: `, or the `test` holds a file path
- **THEN** the checker prints a line that names the two fields

#### Scenario: A run number with no line
- **WHEN** `verification-runs.txt` of 2 lines lies beside the envelope, and a run item names 0, -1, 3 or a blank line
- **THEN** the checker prints a line that names the number, and a merge of that handoff writes no review

#### Scenario: Names that stay legal
- **WHEN** the `test` of an item is `login and logout`, `parse (empty input)`, `test_a[dir/f.py]` or `TestParse/empty`
- **THEN** the checker prints no line for the name

#### Scenario: A secret in an item
- **WHEN** the `file` or the `test` of an item holds a secret-looking string
- **THEN** the checker prints a `secret:` line for the row

#### Scenario: A task item outside a post-merge row
- **WHEN** a `covered` row holds a task item, or a `post-merge` row holds another item
- **THEN** the checker prints a line for the row

### Requirement: The review record keeps the items of a row
The merge SHALL write the `covered by` cell of a new row as the JSON list of its items, with each run number replaced by the command of that line. The cell SHALL read back unchanged. IF a run number names no line of a `--runs` file that does not lie beside the envelope, THEN the row SHALL be `not-run`.

#### Scenario: A run number becomes its command
- **WHEN** a row names run 2, and line 2 of the runs file is `0 jq -e .ok out.json`
- **THEN** the cell holds the command `jq -e .ok out.json` and no run number

#### Scenario: A command with a pipe and a backslash
- **WHEN** the command of a named run holds a `|`, a backslash, a quote and a backtick
- **THEN** the cell of `review.md` reads back as that same command

#### Scenario: A run number with no line
- **WHEN** a row names run 3, `--runs` has 2 lines and lies outside the handoff directory
- **THEN** the row is `not-run` with a reason that names run 3

#### Scenario: A text cell of an older review
- **WHEN** a later round keeps a row whose cell is the text `tests/t.py: ATests.test_a`
- **THEN** the merge reads the row as before, and the cell stays as it is

### Requirement: A test item is proved by a run of its test
A row SHALL be `fail` if a failed run names one of its items, else `not-run` if it has no item or an item has no passed run that proves it, and else `pass`. A passed run of a whole function or class proves it and each case of it, and a run of a part proves only that part. A failed run of any part fails an item of the whole or of that part.

#### Scenario: A case and a run of the whole function
- **WHEN** an item names `test_a[missing]`, and the only run is a passed run of `tests/t.py::test_a`
- **THEN** the row is `pass`

#### Scenario: A case with a failed run of another case
- **WHEN** an item names `test_a[missing]`, a run of it passed and a run of `test_a[failed]` failed
- **THEN** the row is `fail`

#### Scenario: A bare function and one case
- **WHEN** an item names `test_a`, and the only run is a passed run of `test_a[missing]`
- **THEN** the row is `not-run`

#### Scenario: Two full ids
- **WHEN** two items name two tests of one file, and each has a passed run
- **THEN** the row is `pass`

#### Scenario: One test of two has no run
- **WHEN** two items name two tests, and one has no run
- **THEN** the row is `not-run` with a reason that names it

#### Scenario: A covered row with an empty list
- **WHEN** a `covered` row holds an empty `covered_by` list
- **THEN** the row is `not-run`

#### Scenario: A part of a class or of a Go test
- **WHEN** an item names `ToolTests` or `TestParse`, and the only run is a passed run of `ToolTests::test_version` or of `TestParse/empty`
- **THEN** the row is `not-run`

#### Scenario: A failed part
- **WHEN** an item names `TestParse`, a run of it passed and a run of `TestParse/empty` failed
- **THEN** the row is `fail`

#### Scenario: A failed run beside a missing run
- **WHEN** a row has two items, a run of one failed and the other has no run
- **THEN** the row is `fail`

#### Scenario: A case id with dots and slashes
- **WHEN** an item names `ToolTests.test_a[1.5]` or `test_a[a/b]`, and a run of that case passed
- **THEN** the row is `pass`

#### Scenario: A node id of another file
- **WHEN** an item names `test_a` of `tests/t.py`, and the only run is a passed run of `tests/other.py::test_a`
- **THEN** the row is `not-run`

#### Scenario: A file item
- **WHEN** an item names only the file `tests/smoke.sh`, and the only run is a passed run of `tests/smoke.sh::one`
- **THEN** the row is `not-run`

#### Scenario: A file item with a failed run
- **WHEN** an item names only a file, a whole run of it passed and a run of one of its tests failed
- **THEN** the row is `fail`

#### Scenario: A name that its file does not define
- **WHEN** an item names `test_ghost` of an existing file that defines no `test_ghost`
- **THEN** the row is `not-run`, whatever a run says

### Requirement: A run item is proved by the identical command
A run item SHALL be proved only by a passed run whose command is the command of the item, and a failed run of that command SHALL fail the row. IF the secret filter changed the command, THEN the item SHALL never be proved, the row SHALL say why, and a failed run with the filtered text SHALL fail the row.

#### Scenario: A command that only contains the item
- **WHEN** the item holds `make check`, and the only run is `0 make check-fast && make check`
- **THEN** the row is `not-run`

#### Scenario: A failed run of the command
- **WHEN** the command of a run item exits 1 in a later round
- **THEN** the row is `fail`

#### Scenario: Two commands that the filter hides
- **WHEN** a row names a run whose command the filter changes, and another hidden command passed
- **THEN** the row is not `pass`, and its reason names the filter

## MODIFIED Requirements

### Requirement: Verification runs match the matrix rows
The merge SHALL match verification runs to the items of each matrix row and write `verified`. A name in an item or in a text cell of an older review matches a command only as a whole word.

#### Scenario: Runner keys
- **WHEN** `verification-runs.txt` holds a pytest path, a `Class.method` and a suite file name
- **THEN** each matches the matrix row whose item names it
- **AND** the row's `verified` is `pass` for exit 0 and `fail` otherwise

### Requirement: The merge accepts a post-merge row only for its proof task
IF a matrix row has status `post-merge`, and its task does not cover each requirement with that scenario, THEN the merge SHALL add a `blocker` row. The task of a row is its task item, or the text of a cell of an older review. A retry SHALL keep the status of a row that it does not grade again.

#### Scenario: A retry keeps a post-merge row
- **WHEN** a retry grades another requirement than the one of a `post-merge` row
- **THEN** the row keeps its status, does not count as `not-run`, and the merge adds no row for it

#### Scenario: A row for its proof task
- **WHEN** a row with status `post-merge` names a proof task whose `Covers:` holds the requirement of the scenario
- **THEN** the merge adds no row for it, and the row does not count as `not-run`

#### Scenario: A row for an ordinary task
- **WHEN** a row with status `post-merge` names a task outside the post-merge group
- **THEN** the verdict is `changes-requested`, and a finding names the scenario

#### Scenario: A row for another requirement
- **WHEN** the named proof task covers no requirement that holds the scenario
- **THEN** the verdict is `changes-requested`, and a finding names the scenario
