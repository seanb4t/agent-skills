# agent-definitions Specification

## Purpose
Defines each agent of the plugin once. The Claude Code agent file and the Codex agent file then always carry the same name, description and instructions.

## Requirements

### Requirement: One definition per agent
Every agent file that the plugin holds for Claude Code or Codex SHALL come from exactly one entry in `agents/agents.yaml`. The entry SHALL hold the agent's name, its description and the path of its shared body. It SHALL hold the settings that differ between Claude Code and Codex in one block for each.

#### Scenario: Every rendered agent has an entry
- **WHEN** the agent tests run
- **THEN** each rendered agent file names an entry in `agents/agents.yaml`, and no entry lacks a rendered file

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

### Requirement: Settings that one agent cannot express stay in that agent's block
The Claude Code block SHALL hold the model, the effort, the tool allowlist, the preloaded skills, the turn limit and the color. The Codex block SHALL hold the model, the reasoning effort, the sandbox mode and the feature switches. A setting in one block SHALL NOT appear in the other rendered file.

#### Scenario: Codex file has no Claude settings
- **WHEN** `plugins/sb-agent-skills/codex-agents/review-lint.toml` is read
- **THEN** it holds no `tools`, `skills`, `maxTurns` or `color` key, and `plugins/sb-agent-skills/agents/review-lint.md` holds no `sandbox_mode` or `features` key

### Requirement: The agent files are generated and committed
`scripts/render_agents.py` SHALL write the Claude Code agent files to `plugins/sb-agent-skills/agents/` and the Codex agent files to `plugins/sb-agent-skills/codex-agents/`. The repository SHALL hold those files. IF an agent entry or an agent body changes and the files do not, THEN a test SHALL fail.

#### Scenario: Stale agent files
- **WHEN** an agent body changes and `scripts/render_agents.py` did not run
- **THEN** `render_agents.py --check` names the stale file and exits 1, and the test of the agent files fails

#### Scenario: A file with no entry
- **WHEN** an agent file exists and no entry of `agents/agents.yaml` gives it
- **THEN** `render_agents.py --check` names it as extra, and a run without `--check` removes it
