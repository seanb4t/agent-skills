# Design

## Context

`narrow_scope()` of `review_merge.py` picks the requirements of a round after an approval. It returns a reason, and with it a pass, when no requirement names a changed file of the change. It counts a file as changed by its content, or by a diff from the head of the round before. It never reads the `patch` column, which the archive gate reads in `patch_changes()`.

## Goals / Non-Goals

Goals: the cost of a late edit follows the edit, and no changed line of the branch is approved unread.

Non-Goals: a change to the gate rules, the exempt paths, the cap of narrow rounds, the retry limit or the columns of `review.md`.

## Decisions

### D1: `patch_changes()` moves to the library
The function moves from `openspec_review_gate.py` to `openspec_review_lib.py`, and the gate and `narrow_scope()` both call it. It takes the head of the record from the front matter. `narrow_scope()` gives it each recorded file whose content changed, and each recorded file that differs from the head of the round before. It calls it under `isolated_git()`, as the gate does. So both read the same default branch and the same landing commit, not `--base`. A base that differs from that one can only keep a file in the list. An `UnsafeRepository` or `ValueError` gives a pass.

After the change lands, the file list against the default branch lacks its files, so the existing test of the base gives a pass first. With `--base` of the commit before the landing, as `SKILL.md` asks, the shared function applies the landing rule.

A file that the change never edited, but that a requirement names, still counts when a merge changes it, as before.

Alternative: the prior step compares patches itself. Rejected, because two copies of the rule can disagree again.

### D2: Only documentation pages may be unnamed
`DOCUMENT_SUFFIXES` of the library is `DOC_EXT` of `suite_review.py` less `.txt`, so it holds `.md`, `.mdx`, `.rst` and `.adoc`, compared without case. A changed file with one of them that the head holds and no requirement names goes to `NarrowScope.unnamed`. Each other unnamed file is the reason for a pass, as now. A new file and a file of the change directory are tested before this rule and still give a pass, and so does a deleted page, because no agent can read it. The operator chose this rule. `.txt` is left out, because `requirements.txt` and `CMakeLists.txt` are not documents.

Alternative: each existing file, which is the first idea of the issue as written. Rejected by the operator: a code or configuration edit can break any requirement, and a read of its lines can miss that.

### D3: The unnamed files are a prompt line
The prior step writes `unnamed files:` to each verify prompt. With no requirement to grade, `verify_batches()` gives no batch, so there is one prompt with `retry requirements: none`. In a batched round, batch 1 alone reads the files, as it alone reads the read checks. `agents/bodies/osr-verify.md` says what to check: the whole of each file at the head, not only its hunks, against the tasks, the design, `## Not covered` and the requirements. A statement that breaks one of them is a `defect`. A late commit that only takes text out leaves no hunk, so the whole file is read.

A rerun of a narrow round, and a retry of a run that a narrow round began, cannot use `narrow_scope()` for this, because the record already holds the content that round read. One function filters a set of paths to the documents of the change that the head holds, outside the change directory. `narrow_scope()` gives it the files that no requirement names. `plan_of()` gives it the diffs from the head of the round before the narrow round to the head of each round of the run and to the head, so a page whose text a fix restores is read again. That second list can hold a named page or a page of the base, which costs one more read. If one of those heads is no commit, the round is a pass.

Alternative: store the list in `review.md`. Rejected, because it adds a stored format for a value that git can give again.

### D4: An unread document blocks
The merge computes the same plan as the prior step. With unnamed files in the plan, of a narrow round, a rerun or a retry, and `verify` not `ok`, `controller_rows()` gives the `ctl-lens` row of `verify` the severity `blocker`. Without this, a round with no requirement and a `partial` envelope ends in `approve-with-notes`, and the gate accepts lines that nobody read. The operator can still accept the row by triage.

### D5: No round when nothing changed
`NarrowScope.current` is true when no file changed, no run of `--runs` failed, each row of `## Requirements` has a grade of `GRADES`, and the `verify` lens of the record is `ok`. `round_plan()` then raises `RoundRefused`, before it applies the cap of narrow rounds. With a requirement not graded, a lens not `ok` or a failed run, the round is a pass, as now, because one more read can help. A rerun at the same head returns before this rule.

Alternative: plan a round with no agent. Rejected, because it writes a new record that says no more than the old one.

### D6: A small fix after a narrow round stays a retry
`plan_of()` already replaces a retry with nothing to grade by a pass. It keeps the retry when the run began with a narrow round and `narrow_scope()` gives no reason, no requirement and at least one unnamed document. The kind stays `retry`, so the limit of two retries, the carried failed runs and the refusals apply with no new code. The cap of narrow rounds is not touched.

Alternative: plan a new narrow round. Rejected by the plan review: it needs a second copy of the after-approval branch of `round_plan()`, and it drops the failed runs that a pass carries.

## Risks / Trade-offs

- [A skill text is `.md`, so an edit that changes what an agent does can get a small round] → the batch reads the lines and can raise a blocker. The operator accepted it.
- [A block that moved inside one file keeps its patch hash, so no round reads the move] → the gate already accepts it, and `SKILL.md` says so.
- [The prior step now refuses where it planned a pass] → the message names `--full --reason`.

## Requirement map

| Requirement | Decision |
|---|---|
| The prior step and the gate keep a file current by one rule | D1 |
| A round after an approval grades what changed | D1 |
| A narrow round reads an unnamed document | D2, D3 |
| A round that cannot be narrow is a pass | D2 |
| A rerun of a narrow round grades the same requirements | D3 |
| A rerun and a retry after a narrow round read its documents again | D3, D4 |
| A small fix after a narrow round is a retry | D6 |
| Two narrow rounds lead to a pass | D5 |
| A retry with nothing to grade is a pass | D6 |
| An unread document is a blocker | D4 |
| No round is needed when nothing changed | D5 |

## Reuse

- `patch_changes()`, which moves from `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py` to `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`
- `narrow_scope()`, `plan_of()`, the prompt lines of `prior` and `controller_rows()`: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`
- The rule that batch 1 alone reads the read checks: `agents/bodies/osr-verify.md`

## Invariants

- I1: A round after an approval is narrow only when a requirement names each changed file of the change, or the `unnamed files:` line holds it. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py`.
- I2: A narrow round with unnamed files cannot approve unless `verify` reports `ok` or the operator triages the gap. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py`.
- I3: The prior step drops a changed file only when `patch_changes()` drops it. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py`.

## Degraded behavior

The changed code calls neither engram nor codegraph nor GitHub. When git cannot read the repository, the round is a pass.

## Not covered

- A moved block or another change that keeps the patch hash of a file.
- A `.txt` page, and documentation in any other format: it forces a pass.
- A document that a test or a script reads as data. It gets the small round, and the tests of the change run again.
- A retry that grades failed requirements reads a fixed code file only for new findings in its lines, as a retry after a pass does.
- After the change lands, with the default branch as the base: the round is a pass, because the base misses the files.
- An exempt path that the prior step counts as changed: the gate ignores it, and the prior step still reads it.
