# Proposal

## Why

The plan of the suite review does not look at the size or the kind of a change. A change of 22 lines in three files cost about 734,000 tokens and had no blocker, and an archive of an OpenSpec change started four lanes. Each agent has a high fixed cost. For a small or mechanical change, the plan must therefore start fewer agents.

## What Changes

- A file that only moved counts as no change of content. It adds no lines to any count, and the judge does not read it. The content, the file mode and the file classes must be the same at both paths, and a file of a sensitive class never counts as only moved.
- `.openspec.yaml` of an OpenSpec change counts as a document. An archive then gets the lint script and the scope agent only.
- The judge of the security lane reads the changed code in pieces, one file in each piece. It now also sees the removed lines. The size of a change alone no longer starts the security lane, up to 100 pieces.
- A change of a `.gitattributes` file, or of the commit or the path of a submodule, starts the security lane. The first one can hide text from a diff, and the second one brings code of a third party.
- A change of at most 100 code and test lines gets one quality reviewer, which asks the questions of all the special reviewers. A change of code or tests never gets none.
- The plan step runs the lint script and writes the lint report. If the script nominates a line and a judge is on, the lint agent starts. Otherwise no lint agent starts.
- The plan gives an estimate of the tokens for each lane that runs.
- The merged report records the tokens that each lane used. If Claude Code or Codex gives no number, the report says so.

With no judge, or with `--no-judge`, code still starts the security lane, as today.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `suite-review`: files that only moved, the record file of a change, the quality reviewer of a small change, the lint step, the estimate and the recorded tokens.
- `security-trigger`: what the judge reads, what happens to a large change, and two more sensitive changes.

## Out of scope

- A budget in the brief of each agent that follows the size of the change (proposal 6 of the issue). It is a later change.
- A second review after a small fix. #56 has it, in the planned change `suite-review-rereview`.
- File class patterns for one repository (#9).
- A change to the review gate of `openspec-review`, which the last section of the issue describes. #56 has it.
- A model that chooses the quality reviewers. A test on 62 changes showed that it does no better than the count of lines.

## Impact

- `plugins/sb-agent-skills/skills/suite-review/`: `scripts/suite_review.py`, `SKILL.md` and `references/judge.md`.
- `plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py`: how it reads the diff of git.
- `tests/test_suite_review.py`, with its fixtures in `tests/fixtures/suite-review/` and `tests/fixtures/self-merge/`.
- A tool in another repository can read the merged JSON report. Each present key stays, and each lane gets the new key `tokens`.
- No change must merge first, and no external action is needed. After the merge, an install of the plugin must be updated before a session gets the new behavior.
