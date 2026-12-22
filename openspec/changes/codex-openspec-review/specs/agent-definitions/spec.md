# Spec Delta

## MODIFIED Requirements

### Requirement: Both files carry the same name, description and body
For each agent that runs in both Claude Code and Codex, the generator SHALL write the same name, description and instructions into both files. For a reviewer with a shared body, the instructions SHALL include the shared text, the turn limit and the stop turn. In Codex these numbers guide the reviewer. Only Claude Code gets a `maxTurns` setting.

#### Scenario: Rendered pair matches
- **WHEN** `scripts/render_agents.py` runs
- **THEN** `plugins/sb-agent-skills/agents/pr-triage.md` and `plugins/sb-agent-skills/codex-agents/pr-triage.toml` carry the same name, the same description and the same body text

#### Scenario: A description changes in one place
- **WHEN** the description of `review-scope` changes in `agents/agents.yaml` and `scripts/render_agents.py` runs
- **THEN** both rendered `review-scope` files carry the new description

#### Scenario: A shared reviewer saves progress on the same turns
- **WHEN** the generator renders `osr-verify` with a limit of 60 turns
- **THEN** both bodies give a limit of 60 and a stop turn of 45
- **AND** the Codex file has no `maxTurns` key

#### Scenario: The limit changes
- **WHEN** the limit of that entry changes to 90
- **THEN** both bodies give a limit of 90 and a stop turn of 75
- **AND** an agent without shared text still gets no stop turn
