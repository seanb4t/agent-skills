# Spec Delta

## ADDED Requirements

### Requirement: The verify pass grades by two questions
`osr-verify` SHALL grade each requirement by two questions. The first asks whether the code does all that the `SHALL` sentence and each scenario state. The second asks, for each scenario, whether a test that passed fails when that behavior is removed or wrong. Two full answers SHALL give `MET`, no behavior at all SHALL give `NOT MET`, and each other answer SHALL give `PARTIAL`.

#### Scenario: The agent text holds both questions
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** its section `## The grade` holds one question about the code and one about the tests, before the grade table
- **AND** the question about the code names the `SHALL` sentence and the scenarios

#### Scenario: A broken sentence needs proof
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** it tells the agent to quote the sentence and to name one input with its wrong result before it lowers a grade for that sentence
- **AND** it says that an input of `## Not covered` lowers no grade

### Requirement: The severity of a defect follows what it breaks
IF a `defect` breaks a requirement, a scenario or the ask of the change, THEN `osr-verify` SHALL write it as a `blocker`. It SHALL write each other `defect` as a `should-fix`.

#### Scenario: The agent text holds the rule
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** the row of `defect` names a `blocker` for a defect that breaks a requirement, a scenario or the ask, and a `should-fix` for each other defect

## MODIFIED Requirements

### Requirement: The verify pass checks that each new test can fail
`osr-verify` SHALL read each new or changed test. It SHALL report a `mock-echo`, `tautology`, `no-assertion`, `disabled`, `constant`, `masked-check` or `vacuous-gate` as a `blocker`, and a `weak-assertion` or `not-our-code` as a `should-fix`. A finding SHALL cite the test's file and line, with consequence `false-test`. A requirement whose only evidence is a test with one of these findings SHALL be graded `PARTIAL`.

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
- **WHEN** `handoff_check.py` reads a `not-our-code` finding with `severity: blocker`
- **THEN** it exits 1 and says that the finding must be a `should-fix` with consequence `false-test`

#### Scenario: A test of other code that the project relies on
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** the text about `not-our-code` allows a test that runs the code of the project through a library
- **AND** it allows a test of outside behavior that a requirement or `design.md` relies on
