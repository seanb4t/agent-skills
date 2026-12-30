# Proposal

## Why

`suite_review.py plan` lists the changed files with `git diff`, which leaves out an untracked file. The file is in no lane, and the operator can take the report for a clean review (#129). The scope and impact agents also diff `<base>...HEAD`, so they read no uncommitted file, even after `git add -N`.

## What Changes

- **BREAKING**: if the worktree holds an untracked file that git does not ignore, the plan stops. It names the files and prints the `git add -N` command.
- A new option `--without-untracked` plans without them. The merged report lists them as not reviewed, and its status is not `DONE`.
- The scope and impact agents read the diff that the plan reads, `git diff --merge-base <base>`. The skill text gives the same diff to the security lane.
- With uncommitted changes, the reason of the second-reader lane says that it reads commits only.

Out of scope:

- `review_lint.py` and `second_reader.py`. When each one runs alone, it has a fault of the same kind.
- The content of a submodule that is not committed.
- The change `suite-review-rereview`.

No change must merge first, and there is no external action.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `suite-review`: the plan refuses untracked files, the report names what was not reviewed, and each lane reads one diff.

## Impact

- `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py` and `SKILL.md`.
- `agents/bodies/review-scope.md`, `agents/bodies/review-impact.md` and the generated agent files.
- `tests/test_suite_review.py`.
- A merged JSON report that left files out gets the key `not_reviewed`. Its present keys stay.
