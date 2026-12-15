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
