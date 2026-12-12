# Spec Delta

## ADDED Requirements

### Requirement: The impact review checks what each wait in a test proves
For each test that the diff adds or changes, the `review-impact` agent SHALL read each wait that the test relies on. IF the wait does not prove the state that the next step needs, in the component that takes that step, THEN the agent SHALL report a `major` finding at the test's path and line.

#### Scenario: The impact text names the wait
- **WHEN** the tests read the rendered `review-impact.md` and `review-impact.toml`
- **THEN** both tell the agent to name the state that the next step needs, and say that the name of a helper is no proof
- **AND** both ask for a `major` finding that names the order of events in which the test fails

### Requirement: A race is searched in every test
WHEN the diff fixes a race in a test, or its text or a commit message of the branch describes one, the `review-impact` agent SHALL search every test of the repository for the same wait. It SHALL report a `major` finding for each test that keeps the race, and name the search in `notes`.

#### Scenario: The agent text asks for the search
- **WHEN** the tests read the rendered `review-impact.md` and `review-impact.toml`
- **THEN** both tell the agent to search every test for the same wait when the branch fixes or describes a race
- **AND** both ask for a `major` finding for each test that keeps the race, and for the search in `notes`
