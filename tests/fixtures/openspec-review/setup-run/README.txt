Recorded 2026-12-17 and 2026-12-18 from three runs of the skill openspec-review-setup on a fixture repository, with OpenSpec 2.3.0 and Claude Code.
The repository has `schema: spec-driven` and one change in flight, add-color, on that schema. In old-names, the repository is on `schema: spec-driven-reviewed`, and the change keeps `spec-driven`.

default: /sb-agent-skills:openspec-review-setup. OpenSpec 2.0.0 generated the files of the repository, so the run also updates them.
with-context: /sb-agent-skills:openspec-review-setup --with-context. The files are those of OpenSpec 2.3.0. Answers: the one-test command `pytest: uv run --with pytest python -m pytest -q <file>::<test>`, and the library row `| grepping/hooks/rg_hooklib.py | shell_stages, command_start | shell command reading |`.
old-names: /sb-agent-skills:openspec-review-setup, followed from its SKILL.md by a subagent of Claude Code. The configuration holds the two entries of the setup in the plugin sb, an own entry with a skill that moved, and an own entry with a skill that did not.

After each run: config.before.yaml and config.after.yaml are the configuration, config.diff is its `git diff`, status.txt is `git status --short`, change-schema.txt is the `schemaName` that `openspec status --change add-color --json` reports, and validate.txt is the output of `openspec validate --all`.
