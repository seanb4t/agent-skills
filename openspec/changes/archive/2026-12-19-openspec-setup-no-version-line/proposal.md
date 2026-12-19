# Proposal

## Why

The setup check reads the version of each generated `openspec-*` skill from its `generatedBy` line, and it reports a file with no readable version as outdated. OpenSpec 2.1.0 and later remove that line on purpose, so each session in a repository with current files asks the operator to update a setup that is up to date (issue #94).

## What Changes

- When a generated skill has no version that the check can read, `openspec_review_setup.py status` and the hook of the session start ask the installed `openspec` command. The files count as current if `openspec --version` is 2.3.0 or later and `openspec update --dry-run --json` lists no change and no failure.
- If the dry run lists changes, the line says how many files `openspec update` has to change. If the installed OpenSpec is older than 2.3.0, the line names its version.
- If the command is missing, fails, prints output that the check cannot read, or does not answer in 5 seconds, the line stays as it is today: no version can be read in the named files.
- Each call runs with telemetry and the update check of OpenSpec turned off, so the hook stays offline.
- A file with a readable version keeps the test of today.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review-setup`: one new requirement for a generated file with no version. The requirement of the outdated setup changes its scenario for a version that cannot be read.

## Out of scope

- The skill `openspec-review-setup`. It already decides with the same dry run before it runs `openspec update`.
- A check of which files the dry run lists. A listed change counts as outdated, because the setup updates the same files.
- An edit of another repository. Its next session gets the new behavior after the plugin update.

## Impact

- `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`.
- `tests/test_openspec_review.py`, and a fake `openspec` command in `tests/fixtures/openspec-review/setup-bin/`.
- A session start in a repository with no version line runs two short `openspec` commands, about 0.3 seconds on a current machine.
- No change must merge first, and no external action is needed. After the merge, an install of the plugin must be updated before a session gets the new behavior.
