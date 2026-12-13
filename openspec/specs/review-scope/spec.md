# review-scope Specification

## Purpose
A reviewer checks that a branch did the work it was asked to do, and no more. It compares the diff with the repository's own statement of intent, so missing and extra work are found before merge.

## Requirements

### Requirement: The source of intent comes from the repository mode
The `review-scope` agent SHALL take its source of intent in this order. First, an OpenSpec change named in the brief or the only active change: its `tasks.md` and delta specs. Second, the issue the branch or the PR body links. Third, the PR body. With none of these, it SHALL return `NEEDS_CONTEXT` and name what is missing.

#### Scenario: OpenSpec repository with one active change
- **WHEN** the repository has `openspec/` and one active change, and the brief names no change
- **THEN** the report names that change as its source and reads its `tasks.md` and every delta spec under it

#### Scenario: No source of intent
- **WHEN** the branch has no OpenSpec change, no linked issue and no PR
- **THEN** the agent returns `NEEDS_CONTEXT` with no findings and says which source was missing

### Requirement: Missing work is a finding
The agent SHALL report a `SCOPE-<n>` finding for each task marked done with no matching change in the diff. It SHALL also report one for each requirement scenario in a delta spec that no changed code and no changed test addresses. The evidence SHALL quote the task or scenario and name what the diff lacks.

#### Scenario: Task ticked without a change
- **WHEN** `tasks.md` marks task 2.3 done and the diff touches no file that task names
- **THEN** the report holds a `SCOPE-<n>` finding that quotes task 2.3 and lists the files it names

### Requirement: Extra work is a finding
The agent SHALL report a `SCOPE-<n>` finding for each changed file or hunk that no task, requirement, issue or PR statement covers. The severity SHALL be `minor` unless the extra change alters behaviour that the source of intent puts out of scope, and then it SHALL be `major`.

#### Scenario: Unrequested refactor
- **WHEN** the diff renames a function in a file that no task or requirement mentions
- **THEN** the report holds a `minor` `SCOPE-<n>` finding that names the file and the hunk

### Requirement: Scope review runs in both harnesses
The `review-scope` agent SHALL exist for Claude Code (CLI and desktop) and for Codex (CLI and desktop), from one shared body. It SHALL run at Tier B: Claude `opus` at `high` effort, and Codex `gpt-6.2-sol` at `medium` reasoning effort. It SHALL have no file-editing tool in Claude Code.

#### Scenario: Rendered agent files
- **WHEN** `scripts/render_agents.py` runs
- **THEN** `plugins/sb-agent-skills/agents/review-scope.md` and `plugins/sb-agent-skills/codex-agents/review-scope.toml` exist and carry the same body text. The Claude file's tools list holds no `Edit`, `Write` or `NotebookEdit`
