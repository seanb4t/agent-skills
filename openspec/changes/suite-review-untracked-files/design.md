# Design

## Context

The plan reads `git diff --merge-base <base>`, which holds committed, staged, unstaged and intent-to-add files. The quality reviewers and the lint script read the same kind of diff. `codex review --base` tells its reviewer to run `git diff <merge base sha>` (`codex-rs/prompts/src/review_request.rs` in openai/codex). The scope and impact agents read `<base>...HEAD`.

## Goals / Non-Goals

**Goals:** no file is left out of a review without a line in the report.

**Non-Goals:** review of the content of a nested repository or of a submodule.

## Decisions

### D1: Refuse, and list the files with git
The plan runs `git ls-files --others --exclude-standard -z` at the repository root, before the lint step and the judge. A nested repository is the entry that ends with `/`. The operator chose refusal: to include the files hands a private scratch file to each reviewer, and each lane then needs its own change. The printed command is `git -C <root> --literal-pathspecs add -N -- <names>`, so a name is never a pathspec pattern. A name that is not printable is written in the bash form `$'...'`, byte for byte.

### D2: The end of the plan checks the list
The plan already records the worktree at its end. When the untracked entries of that record differ from the list, the plan fails. A file that appears later changes the status, so the merge fails as before.

### D3: The names travel in the run
`plan.json` holds `not_reviewed`, the names in their printable form. The merge copies the list into the report and raises `DONE` to `DONE_WITH_CONCERNS`.

### D4: One diff for the lanes
The two agent bodies and `SKILL.md` name `git diff --merge-base <base>`. The second reader reads commits only, and this change only says so in the reason of its lane.

## Risks / Trade-offs

- A lane reads uncommitted edits that the pull request will not hold. The plan and two lanes read them today.
- A repository with many untracked files gets a long command. The command stays exact, so it adds no file that the message does not name.

## Requirement map

| Requirement | Decision |
|---|---|
| An untracked file stops the plan | D1, D2 |
| A review without the untracked files says so | D3 |
| Each lane reads the diff of the plan | D4 |

## Reuse

- The list, the refusal and the report part are in `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`, with its `git` helper and its `Failure`.
- The diff command is the one in `plugins/sb-agent-skills/skills/suite-review/SKILL.md`, used in `agents/bodies/review-scope.md` and `agents/bodies/review-impact.md`.

## Invariants

- I1: Each untracked file that git does not ignore is in the diff or in `not_reviewed`, or the plan fails. Enforced: `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`. Test: `tests/test_suite_review.py::UntrackedTest`.

## Not covered

- The files inside a nested repository and the uncommitted content of a submodule: each is its own repository.
- A file that git ignores: the operator told git to leave it out.
- A tracked file marked assume-unchanged or skip-worktree: git hides its change from each diff.
- A run of `review_lint.py` or `second_reader.py` alone: out of scope.
