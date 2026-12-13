# review-impact Specification

## Purpose
A reviewer finds what a change can break outside the lines it touches: callers, tests and the other layers that reference it. It states what its graph could not see, so a clean report is not mistaken for full coverage.

## Requirements

### Requirement: Blast radius from codegraph in an indexed repository
In a repository with a `.codegraph/` index, the `review-impact` agent SHALL use the codegraph CLI to find the reverse callers and the impacted tests of each changed symbol. It SHALL report an `IMPACT-<n>` finding for each caller or test that the change can break and the diff does not update.

#### Scenario: Signature change with a stale caller
- **WHEN** the diff adds a required parameter to a function, and codegraph lists a caller in an unchanged file
- **THEN** the report holds an `IMPACT-<n>` finding at the caller's path and line, with the codegraph command and its output as evidence

### Requirement: Coverage limits are stated
Every `review-impact` report SHALL list the changed files that the index does not cover: languages the index does not hold, files that are not indexed, and an index that `codegraph status` reports as stale. For those files, the agent SHALL use rg or ast-grep instead, and say that it did.

#### Scenario: Unindexed language
- **WHEN** the diff changes a fish script and the index holds only Python, JavaScript and TypeScript
- **THEN** the report lists the fish file under its coverage limits and shows the rg search it ran for the changed names

### Requirement: Infrastructure layers are traced together
When the repository has two or more of the directories `ansible/`, `tf/`, `argocd/` and `docs/operations/`, the agent SHALL search each of them for every name the diff changes in any one of them. It SHALL report a finding for each reference left stale.

#### Scenario: Renamed Terraform output
- **WHEN** the diff renames a Terraform output in `tf/` and an Argo CD manifest under `argocd/` still uses the old name
- **THEN** the report holds an `IMPACT-<n>` finding at the manifest's path and line

### Requirement: Degraded mode without codegraph
When `codegraph status --json` fails or reports no index, the report SHALL begin with `CODEGRAPH_UNAVAILABLE` and its class (`no index` or `unreachable`), and the agent SHALL run the rg and ast-grep follow-up for every changed file.

#### Scenario: Repository without an index
- **WHEN** the repository has no `.codegraph/` directory
- **THEN** the report starts with `CODEGRAPH_UNAVAILABLE (no index)` and lists every changed file under its coverage limits

### Requirement: Impact review runs in both harnesses
The `review-impact` agent SHALL exist for Claude Code (CLI and desktop) and for Codex (CLI and desktop), from one shared body. It SHALL run at Tier B: Claude `opus` at `high` effort, and Codex `gpt-6.2-sol` at `medium` reasoning effort. It SHALL have no file-editing tool in Claude Code.

#### Scenario: Rendered agent files
- **WHEN** `scripts/render_agents.py` runs
- **THEN** `plugins/sb-agent-skills/agents/review-impact.md` and `plugins/sb-agent-skills/codex-agents/review-impact.toml` exist and carry the same body text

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
