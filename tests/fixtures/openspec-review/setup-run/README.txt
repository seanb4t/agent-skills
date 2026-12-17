Recorded 2026-12-17 from two runs of the skill openspec-review-setup on a fixture repository, with OpenSpec 2.3.0 and Claude Code.
The repository has `schema: spec-driven` and one change in flight, add-color, on that schema.

default: /sb-agent-skills:openspec-review-setup. OpenSpec 2.0.0 generated the files of the repository, so the run also updates them.
with-context: /sb-agent-skills:openspec-review-setup --with-context. The files are those of OpenSpec 2.3.0. Answers: the one-test command `pytest: uv run --with pytest python -m pytest -q <file>::<test>`, and the library row `| grepping/hooks/rg_hooklib.py | shell_stages, command_start | shell command reading |`.

After each run: config.before.yaml and config.after.yaml are the configuration, config.diff is its `git diff`, status.txt is `git status --short`, change-schema.txt is the `schemaName` that `openspec status --change add-color --json` reports, and validate.txt is the output of `openspec validate --all`.
