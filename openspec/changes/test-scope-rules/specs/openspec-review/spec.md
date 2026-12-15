# Spec Delta

## ADDED Requirements

### Requirement: The edges reviewer reports a planned test that is out of scope
WHEN a plan asks for a test that is out of scope, `osr-plan-edges` SHALL report it with the category `out-of-scope-test`. Such a test is a test of a test, of a thing that the repository does not own, or of the text of a document. The finding SHALL be a `blocker` if only such a test can decide a scenario of the delta specs, and a `should-fix` if not.

#### Scenario: A scenario that only a read of a document decides
- **WHEN** the THEN step of a scenario says that the README names a flag, and its task plans a test that reads the README
- **THEN** the `osr-plan-edges` envelope holds an `out-of-scope-test` `blocker` whose evidence quotes the scenario

#### Scenario: A planned test of a fixture
- **WHEN** a task plans a test that asserts the content of a test fixture, and each scenario has another test
- **THEN** the envelope holds an `out-of-scope-test` `should-fix` that cites the task

#### Scenario: A planned test of a file that the product reads
- **WHEN** a task plans a test in which the code of the project refuses its configuration file with a key removed
- **THEN** the envelope holds no `out-of-scope-test` finding

### Requirement: The verify pass reads each read check
`osr-verify` SHALL read, at `head`, the document that each read check of `tasks.md` names. If the document does not make the statement of the read check, or the path does not exist, it SHALL report an `unstated-document` `blocker` with consequence `unmet-requirement`. The evidence SHALL quote the read check. It SHALL judge the meaning of the document, and SHALL NOT ask for the words of the statement.

#### Scenario: A document that does not make the statement
- **WHEN** a task holds ``Verify by a read of `README.md`: it says how to turn the export on.``, and the README at `head` does not name the export
- **THEN** the `osr-verify` envelope holds an `unstated-document` `blocker` whose evidence quotes the read check

#### Scenario: A document that makes the statement in other words
- **WHEN** a task holds the same read check, and the README at `head` holds a section that gives the flag `--export`
- **THEN** the envelope holds no `unstated-document` finding

#### Scenario: A read check of a path that does not exist
- **WHEN** a read check names `docs/export.md`, and no such file exists at `head`
- **THEN** the envelope holds an `unstated-document` `blocker` whose evidence quotes the read check

#### Scenario: The checker holds the severity of a failed read check
- **WHEN** `handoff_check.py` reads an `unstated-document` finding with `severity: should-fix`
- **THEN** it exits 1 and says that the finding must be a `blocker` with consequence `unmet-requirement`

### Requirement: A document item maps to the tasks that hold its read checks
WHEN a part of the ask only changes the text of a document, `osr-plan-approach` SHALL name, in the `tasks` key of its intent entry, each task whose read check carries that part. `handoff_check.py` SHALL accept an intent entry with no requirement if each task that it names holds a read check in `tasks.md`. It SHALL refuse an entry that names a task with no read check, with or without a requirement. The merge SHALL write the task numbers in the row of `## Intent`.

#### Scenario: A document item with a read check
- **WHEN** `proposal.md` lists `The README says how to turn the export on`, and task 2.3 holds a read check of `README.md` with that statement
- **THEN** the intent entry of that item holds no requirement and names task `2.3`
- **AND** the envelope holds no `unaddressed` finding that quotes the item

#### Scenario: A document item with no read check
- **WHEN** `proposal.md` lists the same item, and no task holds a read check for it
- **THEN** the envelope holds an `unaddressed` `blocker` that quotes the item

#### Scenario: An entry that names a task with no read check
- **WHEN** `handoff_check.py` reads an intent entry with no requirement that names task `2.1`, task 2.1 holds no read check, and no `unaddressed` `blocker` quotes the item
- **THEN** it exits 1 and names the rule `intent` and the task

#### Scenario: An entry with a requirement that names a task with no read check
- **WHEN** `handoff_check.py` reads an intent entry that names a requirement of the change and task `2.1`, and task 2.1 holds no read check
- **THEN** it exits 1 and names the rule `intent` and the task

#### Scenario: An entry that names a task with a read check
- **WHEN** `handoff_check.py` reads an intent entry with no requirement that names task `2.3`, and task 2.3 holds a read check
- **THEN** it reports no problem of the rule `intent`

#### Scenario: The intent table names the tasks
- **WHEN** the merge reads an intent entry with no requirement and the task `2.3`
- **THEN** the row of that item in `## Intent` holds `task 2.3`

## MODIFIED Requirements

### Requirement: The verify pass checks that each new test can fail
`osr-verify` SHALL read each new or changed test. It SHALL report a `mock-echo`, `tautology`, `no-assertion`, `disabled`, `constant`, `masked-check`, `vacuous-gate` or `not-our-code` as a `blocker`, and a `weak-assertion` as a `should-fix`. A finding SHALL cite the test's file and line, with consequence `false-test`. A requirement whose only evidence is a test with one of these findings SHALL be graded `PARTIAL`.

#### Scenario: A tautology
- **WHEN** a new test asserts `result == result`
- **THEN** the `osr-verify` envelope holds a `tautology` `blocker` with consequence `false-test` that cites the test's line

#### Scenario: Weak evidence
- **WHEN** the only test for `The gate names the file` asserts only that the output is not empty
- **THEN** the envelope holds a `weak-assertion` `should-fix` and grades that requirement `PARTIAL`

#### Scenario: The checker holds the severity of a masked check
- **WHEN** `handoff_check.py` reads a `masked-check` finding with `severity: should-fix`
- **THEN** it exits 1 and says that the finding must be a `blocker` with consequence `false-test`

#### Scenario: The checker holds the severity of a test of other code
- **WHEN** `handoff_check.py` reads a `not-our-code` finding with `severity: should-fix`
- **THEN** it exits 1 and says that the finding must be a `blocker` with consequence `false-test`

#### Scenario: A test of other code that the project relies on
- **WHEN** a new test calls a function of the project that uses a library, and asserts the result of that function
- **THEN** the envelope holds no `not-our-code` finding

#### Scenario: A test of outside behavior that the design relies on
- **WHEN** a new test proves only the behavior of a library, and `design.md` says that the change relies on that behavior
- **THEN** the envelope holds a `not-our-code` `blocker` that cites the test's line

#### Scenario: A test of the text of a document
- **WHEN** a new test asserts only that the README holds a phrase, and no code of the project reads the README
- **THEN** the envelope holds a `not-our-code` `blocker` that cites the test's line

#### Scenario: A test of a file that the product reads
- **WHEN** a new test asserts that the code of the project refuses its configuration file with a key removed
- **THEN** the envelope holds no `not-our-code` finding

#### Scenario: A test of the text of a configuration file
- **WHEN** a new test asserts only that a configuration file holds a key, and runs no code of the project
- **THEN** the envelope holds a `not-our-code` `blocker` that cites the test's line

### Requirement: The plan pass checks the proposal's intent
`osr-plan-approach` SHALL map the `goal` of `.openspec.yaml`, if any, and each `## What Changes` item of `proposal.md` to the requirements that carry it, in an `intent` list. A part of the goal or an item that nothing carries SHALL be a `blocker` with category `unaddressed` and consequence `unmet-requirement`. A requirement that no item asks for SHALL be a `should-fix` with category `unasked` and consequence `next-change`. The merge SHALL write the list as `## Intent` in `review.md`.

#### Scenario: An item with no requirement
- **WHEN** `proposal.md` lists `A small change skips the plan agents`, and no delta spec carries it
- **THEN** the `osr-plan-approach` envelope holds an `unaddressed` `blocker` that quotes that item

#### Scenario: A goal the proposal drops
- **WHEN** the `goal` asks that the review verify what was built, and no requirement grades the implementation
- **THEN** the envelope holds an `unaddressed` `blocker` that quotes the goal

#### Scenario: The intent table
- **WHEN** the merge reads an `osr-plan-approach` envelope with an `intent` list of four items
- **THEN** `review.md` holds `## Intent` with four rows, each with the item and its requirement names
