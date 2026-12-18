# spec-contract Specification

## Purpose

Lets the author of a change write the checks into the plan, and lets a script test them, so that the review reads a plan that already holds its answers.

## Requirements

### Requirement: Questions are answered before the specs are written
The `spec-driven-reviewed` schema SHALL hold a `clarify` artifact that generates `clarify.md` and requires `proposal`. The `specs` and `design` artifacts SHALL require `clarify`. Its instruction SHALL tell the author to record the requester's ask as `goal` in `.openspec.yaml`, and to ask at most 5 questions that change a behaviour of the change and that no file or command answers. Each answer SHALL be recorded in `clarify.md`. `None.` SHALL pass when nothing needs asking.

#### Scenario: The specs wait for the answers
- **WHEN** a change on `spec-driven-reviewed` has `proposal.md` and no `clarify.md`
- **THEN** `openspec status --change <name> --json` lists `specs` and `design` as blocked by `clarify`

#### Scenario: An unanswered question
- **WHEN** `clarify.md` holds a question with no answer under it
- **THEN** `spec_check.py` exits 1 and names `clarify.md`, the question and the rule `clarify`

#### Scenario: No goal
- **WHEN** a change has `clarify.md` and its `.openspec.yaml` has no `goal`
- **THEN** `spec_check.py` exits 1 and names `.openspec.yaml` and the rule `clarify`

#### Scenario: An older change
- **WHEN** a change made before the `clarify` artifact has no `clarify.md`
- **THEN** `spec_check.py` passes the `clarify` rule, and `openspec instructions apply --change <name> --json` does not report the change as blocked

### Requirement: Each requirement states its trigger and its response
The `specs` instruction of the `spec-driven-reviewed` schema SHALL tell the author to write each requirement statement in one EARS pattern: ubiquitous, event (`WHEN`), state (`WHILE`), unwanted behaviour (`IF ... THEN`) or option (`WHERE`). The statement SHALL hold `SHALL` or `MUST`. `openspec validate --strict` refuses a statement with neither word, and `spec_check.py` SHALL report that issue as a `validate` line.

#### Scenario: The instruction names the patterns
- **WHEN** the `specs` instruction of `schema.yaml` is read
- **THEN** it names the five EARS patterns, with one example of each

#### Scenario: A statement with no SHALL
- **WHEN** `spec_check.py` reads a change whose delta spec has the requirement statement `The gate denies a stale review.`
- **THEN** it exits 1, and prints a `validate` line that names the file and the message of `openspec validate`

### Requirement: The design holds the sections a reviewer would check
The design template SHALL hold the headings `## Requirement map`, `## Reuse`, `## Invariants` and `## Not covered`. The `design` instruction SHALL say what each holds: each requirement with its decision; the existing pattern or library that each new component follows; each invariant with where it is enforced and its test; each edge case left out, with why. `spec_check.py` SHALL refuse a `design.md` that lacks one of the four headings. A section that holds only `None.` SHALL pass.

#### Scenario: The template holds the sections
- **WHEN** `plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/design.md` is read
- **THEN** it holds the four headings, and its first line is a `#` title

#### Scenario: A missing section
- **WHEN** `spec_check.py` reads a change whose `design.md` has no `## Invariants` heading
- **THEN** it exits 1 and names `design.md`, the heading and the rule `design-sections`

#### Scenario: An empty section
- **WHEN** the `## Not covered` section of `design.md` holds only `None.`
- **THEN** `spec_check.py` passes that rule

### Requirement: Each requirement maps to a decision
`spec_check.py` SHALL refuse a change in which an ADDED or MODIFIED requirement of its delta specs is named by no line of `## Requirement map`, a line that names no requirement of the change, and a line whose decision cell names no `D<n>` or a `D<n>` with no `### D<n>` heading in `design.md`. A REMOVED requirement SHALL need no line.

#### Scenario: An unmapped requirement
- **WHEN** a delta spec adds `The gate names the file`, and `## Requirement map` does not name it
- **THEN** `spec_check.py` exits 1 and names the requirement and the rule `unmapped`

#### Scenario: A map line for no requirement
- **WHEN** `## Requirement map` names `The gate names the path`, and no delta spec holds that requirement
- **THEN** `spec_check.py` exits 1 and names the line and the rule `unmapped`

#### Scenario: A map line for a missing decision
- **WHEN** a `## Requirement map` line gives `D12`, and `design.md` has no `### D12` heading
- **THEN** `spec_check.py` exits 1 and names the line, `D12` and the rule `unmapped`

#### Scenario: A map line with no decision
- **WHEN** a `## Requirement map` line has an empty decision cell
- **THEN** `spec_check.py` exits 1 and names the line and the rule `unmapped`

### Requirement: Each invariant names where it is enforced and its test
Each item of `## Invariants` SHALL have the form `I<n>: <statement>. Enforced: <path>. Test: <test or none: reason>.` `spec_check.py` SHALL refuse an item with no `Enforced:` path, with no `Test:` part, or with `Test: none` and no reason.

#### Scenario: An invariant with no test
- **WHEN** `## Invariants` holds `I1: The gate denies on error. Enforced: scripts/openspec_review_gate.py.`
- **THEN** `spec_check.py` exits 1 and names `I1` and the rule `invariant`

#### Scenario: A stated exception
- **WHEN** an item ends with `Test: none: the hook has no harness yet.`
- **THEN** `spec_check.py` passes that item

### Requirement: Cited paths exist at head
`spec_check.py` SHALL read each backticked token that holds a `/` in `## Reuse` and in `### Source files` of `design.md` as a path. It SHALL refuse a path that does not exist in the repository at head, unless the same list item marks it `(new)` or `(removed)`. A token with `*` SHALL be refused, so each item names one path.

#### Scenario: A stale path
- **WHEN** `## Reuse` cites `scripts/review_lib.py`, and no such file exists
- **THEN** `spec_check.py` exits 1 and names the path and the rule `citation`

#### Scenario: A new file
- **WHEN** `### Source files` lists `scripts/spec_check.py (new)`, and the file does not exist yet
- **THEN** `spec_check.py` passes that line

#### Scenario: A marker on the wrapped line of an item
- **WHEN** a `## Reuse` item names a new path and its `(new)` marker sits on the next line of the same item
- **THEN** `spec_check.py` passes that item

#### Scenario: A glob in place of a path
- **WHEN** `### Source files` lists `agents/osr-*.md.tmpl`
- **THEN** `spec_check.py` exits 1 and names the token and the rule `citation`

### Requirement: Each guaranteed edge case is a scenario
The `specs` instruction SHALL tell the author to write each edge case that the change guarantees as its own scenario, and to list the rest under `## Not covered` of `design.md`.

#### Scenario: The instruction states the rule
- **WHEN** the `specs` instruction of `schema.yaml` is read
- **THEN** it tells the author to write each guaranteed edge case as a scenario and to list the rest under `## Not covered`

### Requirement: Each task names the requirements it covers and its verification
The `tasks` instruction SHALL tell the author to end each task with a `Covers:` line and a verification. The `Covers:` line SHALL name one or more requirements of the change's delta specs by their exact names, or `none` for a task that changes no behaviour, such as a doc or a cleanup. `spec_check.py` SHALL refuse a task with no `Covers:` line, a `Covers:` name that is no requirement of the change, a task with no verification, and a `Verify with` that holds no command beside a read check.

#### Scenario: A task traces to a requirement
- **WHEN** a task line ends with `Covers: The plan pass runs three reviewers once` and a `Verify with` command, and that requirement is in the change's delta specs
- **THEN** `spec_check.py` passes that task

#### Scenario: An unknown requirement name
- **WHEN** a task's `Covers:` line names `The plan pass runs twice`, and no delta spec of the change holds that requirement
- **THEN** `spec_check.py` exits 1 and names the task number and the name

#### Scenario: A task with no verification
- **WHEN** a task names its requirements and holds no verification command and no read check
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

#### Scenario: A Verify with that holds no command beside a read check
- **WHEN** a task holds `Verify with pytest.` with no backticked command, and a read check with a path and a statement
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

### Requirement: Every requirement of the change has a task
`spec_check.py` SHALL refuse a change in which an ADDED or MODIFIED requirement of its delta specs is named by no task's `Covers:` line. A REMOVED requirement SHALL need no task.

#### Scenario: An orphan requirement
- **WHEN** a delta spec adds the requirement `The gate names the file`, and no task covers it
- **THEN** `spec_check.py` exits 1 and names the requirement and the rule `untasked`

#### Scenario: A removed requirement
- **WHEN** a delta spec removes a requirement, and no task names it
- **THEN** `spec_check.py` passes that rule

### Requirement: A task is ticked only after its verification passes
The `apply` instruction of the `spec-driven-reviewed` schema SHALL tell the implementer to run a task's verification command and to tick the task only when the command exits 0. On another exit, it SHALL tell the implementer to leave the box open and fix the work or the task.

#### Scenario: The instruction states the rule
- **WHEN** the `apply` instruction of `schema.yaml` is read
- **THEN** it says to tick a task only after its verification command exits 0

### Requirement: The spec check is a script, not an agent
`spec_check.py <change-root>` SHALL use no model and SHALL read requirements only from OpenSpec's JSON output. It SHALL print one `<rule> <file> <location> <message>` line per failure, and exit 0 with none, 1 with any, 2 on an unreadable change.

#### Scenario: An issue OpenSpec finds
- **WHEN** `openspec validate --strict --json` reports an issue for the change
- **THEN** `spec_check.py` prints it as a `validate` line and exits 1, and reads the requirements from `openspec show --type change --json --deltas-only`

#### Scenario: A failure of its own rules
- **WHEN** the change breaks a rule that OpenSpec does not check
- **THEN** the line names one of `explore`, `clarify`, `design-sections`, `unmapped`, `invariant`, `citation`, `covers`, `untasked`, `verify`, `breaking` and `capability`

#### Scenario: A clean change
- **WHEN** `spec_check.py` runs on the fixture change `tests/fixtures/spec_check/clean`
- **THEN** it exits 0 and prints nothing

#### Scenario: A removed requirement with no BREAKING item
- **WHEN** a delta spec holds `## REMOVED Requirements` and `proposal.md` holds no `BREAKING`
- **THEN** `spec_check.py` exits 1 and names the rule `breaking`

#### Scenario: OpenSpec cannot run
- **WHEN** `openspec` is not on `PATH`
- **THEN** `spec_check.py` prints one `validate` line that says OpenSpec did not run, runs no rule that needs the deltas, and exits 1

#### Scenario: An unknown capability
- **WHEN** the change holds `specs/review-gates/spec.md` with `## MODIFIED Requirements`, and `openspec/specs/review-gates/` does not exist
- **THEN** `spec_check.py` exits 1 and names the rule `capability`

#### Scenario: A missing change
- **WHEN** `spec_check.py` runs on a path that holds no `proposal.md`
- **THEN** it exits 2 and names the path

### Requirement: A failed spec check is a blocker row
In the plan phase, the controller SHALL run `spec_check.py` before any agent starts. The merge SHALL add one `ctl-spec` row with severity `blocker` and consequence `unmet-requirement` for each failure line. With one or more `ctl-spec` rows, the controller SHALL start no plan agent until the author fixes them and the script exits 0.

#### Scenario: A failure becomes a row
- **WHEN** `spec_check.py` prints two failure lines for the change
- **THEN** `review.md` holds two `ctl-spec` rows with severity `blocker`, and no plan agent ran

#### Scenario: A clean check starts the plan pass
- **WHEN** `spec_check.py` exits 0
- **THEN** the controller starts the three plan agents, or skips them for a small change

### Requirement: The schema stays a fork of the upstream schema
Each artifact instruction of `spec-driven-reviewed` that comes from OpenSpec's `spec-driven` schema SHALL hold the upstream text first, then the additions of this repository after one line that reads `sb additions:`. The repository SHALL keep a copy of the upstream `schema.yaml` of the pinned OpenSpec version under `tests/fixtures/openspec-upstream/`. A test SHALL refuse a forked instruction whose text before the marker differs from the copy.

#### Scenario: Upstream text kept
- **WHEN** the tests compare the `specs` instruction before `sb additions:` with the upstream copy
- **THEN** the two texts are equal

#### Scenario: A drifted fork
- **WHEN** the upstream copy is replaced by a newer version whose `design` instruction differs
- **THEN** the test fails and names the `design` artifact

### Requirement: A read check is a verification of a task
`spec_check.py` SHALL accept a read check as the verification of a task. A read check is the words `Verify by a read of`, a path in backticks, a colon and a statement that the document at that path must make. A task MAY hold a verification command and one or more read checks. `spec_check.py` SHALL refuse a read check with no statement, and a read check whose path is outside the repository.

#### Scenario: A task with a read check alone
- **WHEN** a task ends with ``Verify by a read of `README.md`: it says how to turn the export on.`` and `Covers: none`, and holds no `Verify with` command
- **THEN** `spec_check.py` passes that task

#### Scenario: A task with a command and a read check
- **WHEN** a task holds a `Verify with` command and a read check of `docs/export.md`
- **THEN** `spec_check.py` passes that task

#### Scenario: A read check with no statement
- **WHEN** a task holds ``Verify by a read of `README.md`.`` with no colon and no statement, and no `Verify with` command
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

#### Scenario: A statement that is only the Covers line
- **WHEN** a task holds ``Verify by a read of `README.md`: Covers: none`` and no `Verify with` command
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

#### Scenario: A read check on a continuation line
- **WHEN** a task holds its read check on an indented line below its first line, and holds no `Verify with` command
- **THEN** `spec_check.py` passes that task

#### Scenario: A read check of a path outside the repository
- **WHEN** a task holds ``Verify by a read of `../notes.md`: it names the flag.``
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

#### Scenario: A statement that holds the words of a verification
- **WHEN** the statement of a read check is ``it tells the reader to verify with `make check` first.``, and the task holds no `Verify with` command
- **THEN** `spec_check.py` passes that task
- **AND** `make check` is no verification command of the task

#### Scenario: The phrase in a code span
- **WHEN** a task names ``the phrase `Verify by a read of` `` in a code span, and holds a `Verify with` command and no read check
- **THEN** `spec_check.py` passes that task

### Requirement: Each task has its own number
IF two or more tasks of `tasks.md` have the same number, THEN `spec_check.py` SHALL exit 1 and print one line for that number, with the rule `number`.

#### Scenario: Two tasks with one number
- **WHEN** `tasks.md` holds two tasks with the number `1.2`, and one of them holds a read check
- **THEN** `spec_check.py` exits 1 and prints one line with the rule `number` and the number `1.2`

#### Scenario: A proof task that repeats a number
- **WHEN** a proof task and a task of another group have the number `3.1`
- **THEN** `spec_check.py` exits 1 and prints one line with the rule `number` and the number `3.1`

#### Scenario: Numbers that start alike
- **WHEN** `tasks.md` holds the tasks `1.2` and `1.20`, and no number repeats
- **THEN** `spec_check.py` prints no line of the rule `number`

### Requirement: The proposal waits for the exploration
The `spec-driven-reviewed` schema SHALL hold an `explore` artifact that generates `explore.md` and requires nothing, and the `proposal` artifact SHALL require it. No other artifact and not the apply phase SHALL require `explore`.

#### Scenario: The order of the artifacts
- **WHEN** `schema.yaml` is read
- **THEN** `explore` requires nothing, `proposal` requires `explore`, and no other `requires` list names `explore`

#### Scenario: One template
- **WHEN** `explore_record.py new` writes a full record
- **THEN** the record has the headings of `templates/explore.md` of the schema except `## Triggers`, in the same order

### Requirement: A plan holds its exploration record
`spec_check.py` SHALL refuse a change with no `explore.md`, and the message SHALL name the command that adopts a record and the command that skips the exploration. It SHALL apply the rules of a ready record to an `explore.md` with the mode `full` or `short`, SHALL refuse one whose status is not `adopted`, and SHALL print each defect under the rule `explore`. With the mode `skipped` it SHALL only ask for a reason. Each other mode SHALL be a defect.

#### Scenario: No record
- **WHEN** `spec_check.py` reads a change that has `proposal.md` and no `explore.md`
- **THEN** it exits 1, and the line of the rule `explore` names `adopt` and `skip`

#### Scenario: An adopted record
- **WHEN** the change holds a ready record with `status: adopted`
- **THEN** `spec_check.py` passes the rule `explore`

#### Scenario: A record that no command adopted
- **WHEN** the change holds a ready record with `status: not-building` or `status: open`
- **THEN** `spec_check.py` exits 1 and names the status and the rule `explore`

#### Scenario: A row that was opened again
- **WHEN** the author sets an assumption of the adopted record back to `open`
- **THEN** `spec_check.py` exits 1 and names the assumption and the rule `explore`

#### Scenario: A skipped exploration
- **WHEN** `explore.md` has `mode: skipped` and a reason
- **THEN** `spec_check.py` passes the rule `explore`

#### Scenario: A skipped exploration with no reason
- **WHEN** `explore.md` has `mode: skipped`, and `## Reason` is empty, holds only an HTML comment or is missing
- **THEN** `spec_check.py` exits 1 and names `explore.md` and the rule `explore`

#### Scenario: An unknown mode
- **WHEN** `explore.md` has `mode: light` or no mode
- **THEN** `spec_check.py` exits 1 and names the rule `explore`

#### Scenario: A file with no frontmatter
- **WHEN** `explore.md` is empty or has no frontmatter block
- **THEN** `spec_check.py` exits 1 and names `explore.md` and the rule `explore`, with no traceback
