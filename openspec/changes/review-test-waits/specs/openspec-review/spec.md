# Spec Delta

## ADDED Requirements

### Requirement: The verify pass checks what each wait in a test proves
`osr-verify` SHALL read each wait that a new or changed test relies on, and name the state that the next step needs and the component that holds it. IF the wait does not prove that state in that component, THEN the agent SHALL write an `unproven-wait` finding. It is a `blocker` with consequence `false-test`, and it cites the test's file and line.

#### Scenario: The checker holds the severity
- **WHEN** `handoff_check.py` reads an `unproven-wait` finding with `severity: should-fix`
- **THEN** it exits 1 and says that the finding must be a `blocker` with consequence `false-test`

#### Scenario: A wait finding with no test
- **WHEN** `handoff_check.py` reads an `unproven-wait` finding that cites `design.md` and no test
- **THEN** it exits 1 and says that the finding must cite the test by path and line

#### Scenario: The agent text names the wait
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** it tells the agent to read what a wait helper waits for, and says that the name of the helper is no proof
- **AND** it tells the agent to name the order of events in which the test fails with correct code
