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
- The plugin must run with no site value. A script reads a site value from
  an environment variable. If the variable is not set, the script still
  works.
- Tests cover only the code of this repository, and they need no file from
  another repository. Use a fake command from `tests/fixtures/` in place of
  a real service such as GitHub.
- An eval case covers the text of a skill or of an agent, and pytest covers
  a script. An eval case lives in `evals/`, outside the plugin. No test
  covers an eval case or a grader.
- A change to the behavior of the plugin starts as an OpenSpec change. A
  change to tooling or documentation alone needs none.

## Gotchas

- `plugins/sb-agent-skills/agents/` and
  `plugins/sb-agent-skills/codex-agents/` are generated. Edit `agents/`,
  then run `mise run render`.
- After a change to `[tools]` in `mise.toml`, run
  `mise lock --platform linux-x64,linux-arm64,macos-arm64`. Commit
  `mise.lock` and `.mise/locks/` with it.
- The version of `hk` is in `mise.toml` and in two lines of `hk.pkl`. Change
  them together.
- The OpenSpec schema `spec-driven-reviewed` is not in `openspec/`. It comes
  from the user directory of OpenSpec. Make sure that
  `openspec schema which spec-driven-reviewed` finds it.
- `openspec instructions <artifact> --change <name>` prints the rules of
  `openspec/config.yaml` for an artifact. Run it before you write one.
- `claude plugin eval` reads the cases of `evals/`. The page "Test plugins
  with evals" of the Claude Code documentation gives the format of a case.
- An eval run starts each shell command in the OS sandbox. In the sandbox, a
  command can read the repository. It cannot read `/tmp`, and on macOS it
  cannot read the home directory. Write a fake command for a case as a POSIX
  shell script in `tests/fixtures/evals/bin/`. A command of a run cannot
  write in `.git/`.
- The `fixture.py` of an `osr-verify-*` case gives the files and the recorded
  test runs of a small project. `osr_verify_fixture.py` in
  `tests/fixtures/evals/bin/` builds the project from it, and its docstring
  gives the format. This program runs before the eval run and outside the
  sandbox, so it can be Python. Make sure that the defect of a new fixture is
  real, and that each recorded run has the same exit code when you run it.
- The `eval` workflow runs the eval cases on demand. Each week it runs only
  the cases that a change affected, and every four weeks it runs each case.
  `python3 scripts/eval_cases.py origin/main` names the affected cases of your
  branch. When you add cases for another skill or agent, add its files to
  `DEPENDS` in that script.
- The `eval` workflow signs in to the Claude API with workload identity
  federation, so the repository holds no API key. The four `ANTHROPIC_*`
  repository secrets name the federation rule and its account.
- An eval run deletes its transcript. To keep the transcript of a case, add
  `--keep-temp` to the command of the `eval` task.
