# Design

## Context

The Codex skill catalog gives the agent a path to the loaded skill and tells it to resolve relative references from that file. See [the catalog source](https://github.com/openai/codex/blob/main/codex-rs/ext/skills/src/catalog_prompt.rs). The plugin packages one runner at `scripts/run-script`. That runner uses the plugin directory for uv and keeps the caller's working directory for the script.

## Goals / Non-Goals

Give both harnesses commands that use their active copy of the plugin. Keep the existing runner, the direct Python call of the read-only lint role, and the existing Claude Code hook paths.

## Decisions

### D1: Locate scripts from the skill

Give the shared skill a path setup near its first command. Use the existing variables in Claude Code. In Codex, take the skill directory from its loaded file and the plugin root two directories above it. Quote both paths in commands.
### D2: Pass the script path in the lint brief

Give the Codex lint role its script path in the suite brief. Keep the Claude Code path as the default when the brief gives no path.

## Degraded behavior

Path resolution needs no engram, codegraph or GitHub service. A script keeps its existing behavior when any of its own services are unreachable. If the skill file path is missing in Codex, report the missing path.

## Risks / Trade-offs

A package path can contain spaces. Each command quotes the executable and script paths. The smoke test runs from a different repository so a command that uses the current checkout for its script fails.

## Open Questions

None.

## Requirement map

| Requirement | Decision |
|---|---|
| Shared skills locate scripts in the active plugin | D1, D2 |

## Reuse

- Use the existing `plugins/sb-agent-skills/scripts/run-script` for skill commands.
- Use the existing lint brief and the renderer in `scripts/render_agents.py` for the lint role.

## Invariants

- I1: The Python script runs in the caller's repository. Enforced: `plugins/sb-agent-skills/scripts/run-script`. Test: none: the installed lint smoke test uses Codex.
- I2: The lint role uses the Python standard library in its read-only session. Enforced: `agents/bodies/review-lint.md`. Test: none: the task has a read check.

## Not covered

Agent installation, hook changes, and the Claude-only OpenSpec workflows.
