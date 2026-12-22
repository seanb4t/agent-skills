# agent-skills

Skills, agents and hooks for Claude Code and Codex, as one plugin:
`sb-agent-skills`. The plugin covers the work around a change: the handoff
between two sessions, the review of a branch or of an OpenSpec change, and
the follow-up of a pull request.

This repository is also the plugin marketplace `seanb4t`. The plugin is the
directory `plugins/sb-agent-skills/`, and an install copies only that
directory.

## Install

The plugin needs [`uv`](https://docs.astral.sh/uv/) on your `PATH`. Its hooks
and its scripts run in Python environments that `uv` makes. Without `uv`,
each hook gives an error.

### Claude Code

```bash
claude plugin marketplace add seanb4t/agent-skills
claude plugin install sb-agent-skills@seanb4t
```

Installs follow `main`. The manifest holds no version, so each change of the
plugin on `main` is an update. To stay on one commit or tag, add the
marketplace as `seanb4t/agent-skills#<ref>`.

### Codex

```bash
codex plugin marketplace add seanb4t/agent-skills
codex plugin add sb-agent-skills@seanb4t
```

Codex keeps its copy until you update it:

```bash
codex plugin marketplace upgrade
codex plugin add sb-agent-skills@seanb4t
```

Register the agents from the installed plugin's `codex-agents/` directory.
Ask Codex for the path of the `openspec-review` skill it loaded. From the
directory that holds its `SKILL.md`, run these commands to register just
the four OpenSpec reviewers. Repeat after an update.

```bash
agents="${CODEX_HOME:-$HOME/.codex}/agents"
mkdir -p "$agents"
for src in ../../codex-agents/osr-{plan-approach,plan-fit,plan-edges,verify}.toml; do
    dest="$agents/${src##*/}"
    if test -e "$dest" || test -L "$dest"; then
        diff -u "$dest" "$src"
    else
        cp -n "$src" "$dest"
    fi
done
```

The loop shows differences and leaves existing files alone. Back up local
edits before you replace an old copy. Keep only one file per role name.
You can restore your model and reasoning effort choices. The review warns
about those overrides and stops for other differences. Copy the other
TOML files to the same directory for the other review skills.

Start a new Codex session. Run `$sb-agent-skills:openspec-review <change> plan`
or replace `plan` with `implementation`. The reviewers need permission to
write temporary reports. They inherit your session's access. Review only
trusted projects. The checkout comparison cannot protect Git metadata,
ignored files or files outside the repository. The `explore` skill still
requires Claude Code.

### claude.ai

Open <https://claude.ai/customize/plugins>, add the marketplace
`seanb4t/agent-skills` and install `sb-agent-skills`. A chat loads the skills
only. It does not load the agents and the hooks, and it cannot start a
program on your machine.

## Skills

Each skill with a script needs `uv`. The table names what a skill needs
besides that. "Optional" means that the skill works without it.

| Skill | In a claude.ai chat | Needs |
|---|---|---|
| `evidence-contract` | yes | nothing |
| `explore` | no | Claude Code, `git`. Optional: `openspec` to adopt the record into a change, engram, a judge, a web search tool |
| `fable-security-review` | yes | `git`. In Claude Code, a plan with the Fable model |
| `grepping` | yes | `rg`. Optional: `ast-grep` |
| `handoff` | no | engram |
| `house-rules` | yes | Optional: engram, codegraph |
| `openspec-review` | no | `openspec`, `git`. Optional: `gh` or `bd` for the follow-up issue. A deep review needs `codex` in Claude Code or `claude` in Codex |
| `openspec-review-setup` | no | `openspec` |
| `pickup` | no | engram, `gh` |
| `pr-triage` | no | `gh`, `wt` ([worktrunk](https://worktrunk.dev)). In Codex, `codex` |
| `pr-watch` | no | `gh` |
| `review-lint` | no | `git`. Optional: a judge |
| `second-opinion` | no | `codex` from Claude Code, or `claude` from Codex. Optional: engram, codegraph, context7, deepwiki |
| `suite-review` | no | `git`. Optional: `gh`, a judge, the plugin `pr-review-toolkit` |
| `terraform` | no | `docker`, `TFE_TOKEN`, `TFE_ORG` |
| `wrap` | no | engram with its skill `curating-memory`. Optional: `gh` |

[engram](https://github.com/seanb4t/engram) is a memory server, and
[codegraph](https://github.com/seanb4t/codegraph-go) is an index of the code
in a repository. Without engram, a session start
prints one line with `ENGRAM_UNAVAILABLE`, and the review skills still work.
The skill `house-rules` also names the skill `simple-english`, which is not
part of this plugin.

## Settings

Each setting is an environment variable. The plugin works with none of them.

| Variable | Value |
|---|---|
| `SB_AGENT_SKILLS_JUDGE` | The path of a judge command, which scores a text. `skills/suite-review/references/judge.md` describes it. A judge can cost money in each review |
| `SB_AGENT_SKILLS_REVIEW_BOT` | The name of the GitHub App that reviews your pull requests |
| `SB_AGENT_SKILLS_AGENT_ACCOUNT` | The `gh` account that posts a review report |
| `ENGRAM_SERVER_URL` | The address of your engram server |
| `OPENSPEC_REVIEW_HINT` | `off` stops the offer of the review step and the question about an outdated setup at a session start |

## What the skills do without a question

Read this list before you install the plugin.

- If you start `pr-triage` yourself, it pushes its fixes to the pull request
  and answers the comments.
- If a pull request of the session waits for its checks, `pr-watch` can start
  without a request.
- `openspec-review` runs the test commands that `tasks.md` of the change
  names. After you accept its recommendations, it opens one follow-up issue
  for the rest.
- `second-opinion` sends your diff to the other model provider. Its reader
  can read files outside the repository. If you use the documentation
  services `context7` and `deepwiki`, it can send them a question. A run
  costs money or uses your plan. The script has a limit for each day.
- `explore` starts agents only for a debate, and it asks you first. The
  agents that argue can read files outside the repository and open web pages.
  With a search tool, the skill sends general questions to a search service. If
  you set a judge command, it gets the disputed claims of a debate.
- If the OpenSpec setup of a repository is out of date, the session asks you at
  its start whether to update it.
- A hook starts at each session start. If the locked Python packages of the
  scripts are missing, it downloads them.

## Contributing

Only collaborators can open issues and pull requests. You can fork the
repository under its license. To work on a clone, run `mise run setup` and
read [AGENTS.md](AGENTS.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).
