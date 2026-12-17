# Spec Delta

## MODIFIED Requirements

### Requirement: The skill states the review lifecycle
`SKILL.md` SHALL state the lifecycle in this order: the exploration, the clarify step, the spec check, the plan pass or its skip, Decide, the `blocker` fixes, Record, the implementation, the test runs, the verify pass, the verify retries, then the archive gate or the escalation.

#### Scenario: Lifecycle in the skill
- **WHEN** `SKILL.md` of `sb-agent-skills:openspec-review` is read
- **THEN** a Lifecycle section names the twelve stages in that order
