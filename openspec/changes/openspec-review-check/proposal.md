# Proposal

## Why

The archive gate is the only reader of `review.md`. It reads a hook event, and it refuses a record of the plan phase. It runs only at the archive of a change. A repository that gates its pull requests in CI has no command that says whether the review record of one change is current.

A plan review also goes stale too easily. The plan merge records no content, so the gate can compare only with the commit that the record names. After a rebase or a squash, that commit is gone, and a plan that nobody edited reads as stale.

## What Changes

- A new script `openspec_review_check.py` in the `openspec-review` skill. It takes the name of one change. If the review record of that change is current, it exits 0. In every other case, it exits 1 with one reason line. It accepts a record of the plan phase and a record of the implementation phase. A change that does not use the schema `spec-driven-reviewed` needs no record.
- For this script, the covered files are the files of the change directory, in both phases. The archive gate exempts `proposal.md` and `design.md` after an implementation review. The script does not, because its caller asks whether the plan of today is the plan that was reviewed.
- The script and the archive gate apply one function for the rules of a record. The gate keeps each rule that it has today.
- The plan merge writes the table `## Reviewed files`, with each file of the change directory and a hash of its content. The reader of a plan record then compares content, and a rebase with no edit keeps the record current.
- `SKILL.md` of the skill names the script and says that the plan merge writes the table.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: three new requirements. One is for the command, one is for the files that it covers, and one is for the record of the plan merge.

## Out of scope

- A hook or a CI workflow that runs the script. The repository that wants the gate writes its own job.
- A change to what the archive gate allows or denies.
- A Codex form of the archive gate.
- A proof that review agents wrote the record. The script reads the file, and an author can write that file by hand.
- The files of the implementation outside the change directory. The archive gate covers them, and the script does not.

## Impact

- New file: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py`.
- Changed files: `openspec_review_gate.py`, `openspec_review_lib.py` and `review_merge.py` in the same directory, `SKILL.md` of the skill, and `tests/test_openspec_review.py`.
- A plan record that an earlier version wrote has no table. The script then compares with the commit that the record names. If that commit is gone, the script exits 1, and a new plan round writes the table.
- No change must merge first, and no setting of a repository changes. After the merge, an install of the plugin must be updated before a session writes a plan record with the table.
