# Proposal

## Why

Fifteen skills moved from the plugin `sb` to this plugin, so `/sb:openspec-review` became `/sb-agent-skills:openspec-review`. A repository that adopted the review step before the move still names the old skill in `openspec/config.yaml`, and an agent that follows the text runs a command that does not exist. No part of the setup finds such a name, and a new run of the setup skill can add the current entry next to the old one.

## What Changes

- `openspec_review_setup.py status` and the hook of the session start report a configuration that names a moved skill. The message lists the names of the moved skills, and no other text of the file.
- A new command, `openspec_review_setup.py rename-skills`, updates the configuration. It replaces the two entries that the old setup wrote by the current ones. Everywhere else it changes only the name of a moved skill.
- The skill `openspec-review-setup` runs that command before it adds an entry, and it adds no second entry for the implementation review or the archive.
- Only the fifteen names that moved count, in the form `/sb:<name>` and in the form `$sb:<name>`. The plugin `sb` still owns other skills, such as `sb:post-merge`, and their names stay.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review-setup`: one new requirement for the command `rename-skills`. The requirement of the skill run and the requirement of the outdated setup change.

## Out of scope

- The fault of issue #94 in the same script, where a generated file with no `generatedBy` line counts as outdated.
- An edit of another repository. When the operator of such a repository runs the setup skill, it gets the new names.
- An old name in a file other than `openspec/config.yaml`.

## Impact

- `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`.
- `plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md`.
- `tests/test_openspec_review.py`, and a third recorded run in `tests/fixtures/openspec-review/setup-run/`.
- A session in a repository with an old name asks about the setup at its start, until the setup skill ran there.
- No change must merge first, and no external action is needed. After the merge, an install of the plugin must be updated before a session gets the new behavior.
