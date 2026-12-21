# Tasks

## 1. Installed script paths

- [ ] 1.1 Update shared skill instructions that use Claude path variables. Update the Codex lint brief and authored lint role, and render the installed agent files. Make sure that the rendered agents match their source. Verify with `mise run render`. Verify by a read of `plugins/sb-agent-skills/skills/review-lint/SKILL.md`: The installed skill starts the bundled script from the target repository. Verify by a read of `plugins/sb-agent-skills/skills/suite-review/SKILL.md`: The Codex lint brief supplies the script path. Verify by a read of `agents/bodies/review-lint.md`: The role uses the supplied path. Covers: Shared skills locate scripts in the active plugin
- [ ] 1.2 Update the installation notes. Make sure that the notes describe how scripts are located and the separate installation step for roles. Verify by a read of `README.md`: Codex install notes describe script discovery and role installation. Covers: none

## Workflow follow-up

- Run installed review-lint from a separate repository in Codex CLI.
- Run the implementation review before the change merges.
