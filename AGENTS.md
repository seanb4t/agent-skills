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
| `mise.toml`, `mise.lock`, `.mise/locks/` | The pinned tools and the tasks |
| `hk.pkl` | The lint steps and the git hooks |

## Commands

mise pins each tool and holds each command. CI runs `mise run check`.

| Command | Effect |
|---------|--------|
| `mise run setup` | Installs the tools and the git hooks. Run it once for each clone |
| `mise run check` | Runs the lint steps and all tests |
| `mise run lint` | Runs the lint steps on all files |
| `mise run fix` | Applies the fixes of the lint steps |
| `mise run test` | Runs all tests |
| `mise run test tests/test_pr_watch.py` | Runs one test file. A pytest id also works |
| `mise run render` | Writes the agent files of the plugin from `agents/` |

If `mise` refuses the configuration of a new worktree, run `mise trust` in
it.

After a change to `[tools]` in `mise.toml`, run
`mise lock --platform linux-x64,linux-arm64,macos-arm64`. Commit `mise.lock`
and `.mise/locks/` with it. The version of `hk` is also in the two package
lines of `hk.pkl`.

## Rules

### Public content

- This repository will be public. Write nothing that is private: no host
  name of a private network, no private address, no account name, no home
  directory path, and no credential.
- Never put a session link in a commit message or in pull request text. A
  public history cannot drop a link later. If the attribution text of your
  agent holds a session link, leave the link out. The commit hook refuses a
  message that holds one.
- Use a GitHub noreply address as the author and the committer of each
  commit.

### Git

- Change `main` only through a pull request. Its required check is `check`.
- Write each commit message and each pull request title as a Conventional
  Commit, for example `feat: import the review-lint skill`.

### The plugin

- The plugin must run with no site value. A script reads a site value from
  an environment variable. If the variable is not set, the script still
  works.
- A script finds the files of the plugin through the plugin root that the
  agent gives it, never through a fixed path.
- Never edit a file in `plugins/sb-agent-skills/agents/` or in
  `plugins/sb-agent-skills/codex-agents/`. Change `agents/`, then run
  `mise run render`. If the files are stale, the lint and a test fail.

### Tests

- Tests cover only the code of this repository. They need no file from
  another repository.
- Give a test a fake command from `tests/fixtures/` in place of a real
  service such as GitHub.

## OpenSpec

- `openspec/specs/` states what the plugin does. A change to that behavior
  starts as a change in `openspec/changes/`. A change to tooling or
  documentation alone needs none.
- `openspec/config.yaml` holds the schema, the context and the rules. Start
  each artifact with `openspec instructions <artifact> --change <name>`,
  which prints them.
- The schema `spec-driven-reviewed` comes from the user directory of
  OpenSpec. Make sure that `openspec schema which spec-driven-reviewed`
  finds it.
- Run `openspec validate --all` after each edit. The lint also runs it.

## License

Apache License 2.0. Each plugin manifest names the license `Apache-2.0`.
