# Agent instructions

## What this is

This repository holds the plugin `sb-agent-skills` for Claude Code and
Codex. It is also the plugin marketplace `seanb4t`.

| Path | Content |
|------|---------|
| `.claude-plugin/marketplace.json` | The marketplace for Claude Code |
| `plugins/sb-agent-skills/` | The plugin. An install copies only this directory |
| `agents/` | The agent data and the agent instructions, each agent once |
| `scripts/render_agents.py` | Writes the agent files of the plugin from `agents/` |
| `tests/` | The tests of the plugin's scripts |
| `openspec/` | The specs of the plugin and its open changes |

## Rules

- This repository will be public. Write nothing that is private: no host
  name of a private network, no private address, no account name, no home
  directory path, and no credential.
- Never put a session link in a commit message or in pull request text. A
  public history cannot drop a link later.
- Use a GitHub noreply address as the author and the committer of each
  commit.
- Change `main` only through a pull request.
- The plugin must run with no site value. A script reads a site value from
  an environment variable. If the variable is not set, the script still
  works.
- A script finds the files of the plugin through the plugin root that the
  agent gives it, never through a fixed path.
- Never edit a file in `plugins/sb-agent-skills/agents/` or in
  `plugins/sb-agent-skills/codex-agents/`. Change `agents/`, then run the
  generator. If the files are stale, a test fails.
- Tests cover only the code of this repository. They need no file from
  another repository.

## Commands

```bash
uv run --with pytest --with pyyaml python -m pytest -q tests/
uv run --no-config scripts/render_agents.py
```

## License

Apache License 2.0. Each plugin manifest names the license `Apache-2.0`.
