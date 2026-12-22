# Agent instructions

This repository holds the plugin `sb-agent-skills` for Claude Code and
Codex, and the plugin marketplace `seanb4t`.

## Commands

- Set up a clone: `mise run setup`
- Run one test file or one test: `mise run test tests/test_pr_watch.py`
- Run each check, as CI does: `mise run check`
- Run the lint steps only: `mise run lint`
- Write the agent files from `agents/`: `mise run render`
- Run the eval cases on a real model: `mise run eval`. A run costs money,
  and the `check` workflow does not run it. To run fewer cases, give a glob
  of case names: `mise run eval 'pickup-*'`

If `mise` refuses the configuration of a new worktree, run `mise trust` in
it.

## Public content

- This repository will be public. Write nothing that is private: no host
  name of a private network, no private address, no account name, no home
  directory path, and no credential.
- Never put a session link in a commit message or in pull request text. If
  the attribution text of your agent holds one, leave the link out. A public
  history cannot drop a link later.
- Use a GitHub noreply address as the author and the committer of each
  commit.

## Conventions

- Change `main` only through a pull request. Write its title as a
  Conventional Commit, as in each commit message.
- An install copies only `plugins/sb-agent-skills/`. A script finds the
  files of the plugin through the plugin root that the agent gives it, never
  through a fixed path.
- A skill text starts a script of the plugin through
  `${CLAUDE_PLUGIN_ROOT}/scripts/run-script`, never with `uv run`. `uv run`
  reads the working directory, which can be a repository of another person.
- The plugin must run with no site value. A script reads a site value from
  an environment variable. If the variable is not set, the script still
  works.
- Tests cover only the code of this repository, and they need no file from
  another repository. Use a fake command from `tests/fixtures/` in place of
  a real service such as GitHub.
- An eval case covers the text of a skill or of an agent, and pytest covers
  a script. An eval case lives in `evals/`, outside the plugin. No test
  covers an eval case or a grader.
- A change to the behavior of the plugin starts as an OpenSpec change. A bug
  fix that makes the plugin do what a spec in `openspec/specs/` already says
  needs none. A change to tooling or documentation alone needs none.

## Gotchas

- `plugins/sb-agent-skills/agents/` and
  `plugins/sb-agent-skills/codex-agents/` are generated. Edit `agents/`,
  then run `mise run render`.
- A script with a dependency has a lock file next to it. After a change to
  its metadata block, run `uv lock --script <path>` and commit both files.
- After a change to `[tools]` in `mise.toml`, run
  `mise lock --platform linux-x64,linux-arm64,macos-arm64`. Commit
  `mise.lock` and `.mise/locks/` with it.
- Renovate runs `mise lock` when it updates a tool. If the dashboard reports
  a lock error, compare the worker's mise version with `constraints.mise` in
  `renovate.json`. A worker with `binarySource=global` uses its installed
  binary and ignores that constraint. It must support lockfile format 5.
- The version of `hk` is in `mise.toml` and in two lines of `hk.pkl`. Change
  them together.
- The OpenSpec schema `spec-driven-reviewed` is not in `openspec/`. It comes
  from the user directory of OpenSpec. Make sure that
  `openspec schema which spec-driven-reviewed` finds it.
- `openspec instructions <artifact> --change <name>` prints the rules of
  `openspec/config.yaml` for an artifact. Run it before you write one.
- Before you write, change or run an eval case, read `evals/README.md`.
