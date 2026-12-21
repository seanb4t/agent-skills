# Tasks

## 1. The audit of tool items

- [x] 1.1 In `plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py`, add `CODEX_SAFE_TOOLS`, collect the tool names in `parse_codex_events()` and report the refused ones in `audit_codex()`, as D1 to D4 say. Add one test for each scenario of the two requirements to `tests/test_second_reader.py`: the tests of the audit in `AuditTest`, and the scenarios that name the status, the exit code or the ledger as runs of the whole wrapper. Make sure that a test of a refused tool fails before the change to `audit_codex()`, and that each test passes after it. Verify with `mise run test tests/test_second_reader.py`. Covers: Codex script tool items pass the audit; Another Codex tool item fails the audit

## 2. Integration

- [x] 2.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run one review with Codex CLI 0.179.0 as the reader through the wrapper of the branch. Make sure that the wrapper exits zero and that the ledger holds the cycle. The wrapper keeps the raw stream only for a failed run, so the run cannot show its `tool_call` items.
- Run `/sb-agent-skills:openspec-review second-reader-codex-tool-call implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change, and close issue #138.
