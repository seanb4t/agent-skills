# Design

## Context

`content_changes()` of the archive gate compares the content of each covered file at the current commit with the reviewed content. A base edit in a file of the change makes the two differ. After a squash merge, the reviewed commit is not on the default branch, so no comparison can use its history.

## Goals / Non-Goals

**Goals:**

- A base edit that leaves the lines of the change alone does not make the review stale.
- The comparison needs no network and no commit of a deleted branch.

**Non-Goals:**

- A new review round after the merge.

## Decisions

### D1: the record holds a hash of the lines of the change

`## Reviewed files` gets a third column, `patch`. `REVIEWED_COLUMNS` and `reviewed_files_table()` stay the only writer of the table. A plan row writes an empty `patch` cell through it. An earlier reader of the table ignores the column. A blob id of the file before and after is not enough, because a base edit changes both. `git patch-id --verbatim` also ignores line numbers. The script does not use it, because `git help patch-id` does not say that the ID covers file mode lines.

### D2: one list of pinned diff arguments

`openspec_review_lib.py` gets one tuple of arguments for `git diff`, and `changed_text()` and the patch function both use it. It holds `--literal-pathspecs`, `core.quotePath=false`, `-U0`, `--no-renames`, `--no-color`, `--no-ext-diff`, `--indent-heuristic`, `--src-prefix=a/` and `--dst-prefix=b/`. The patch function adds `--no-textconv` and `--diff-algorithm=myers` (source: `git help diff`). It hashes the added lines, the removed lines, the line about a missing last newline and the file mode lines. A diff with no such line gives no hash, because an empty patch would match each commit that does not edit the file. A binary file has no lines, so it gets no hash and compares by content. `openspec/review.json` gets no hash, because it bounds the gate itself.

### D3: the record itself names the landing commit

The gate runs `git log --first-parent -S'head: <sha>'` on `default_branch()` for the change's `review.md`. `-S` lists the commits that change the number of copies of the text, and `--first-parent` compares a merge commit with its first parent (source: `git help log`). The gate reads `review.md` of each of those commits with `git show`. It takes the newest commit whose `read_frontmatter()` result has the recorded `head`. A rebase merge puts the record in its own commit, so only the content rule passes there.

### D4: after the landing commit, only the branch of the operator counts

A later commit on the default branch is a separate change. An edit on the current branch has no review, so it still makes the review stale. A checkout that does not descend from the landing commit does not hold the change. The gate tests that with `git merge-base --is-ancestor`.

### D5: the change directory keeps the content rule

The archive applies these files from disk. A plan record and `openspec_review_check.py` compare only these files, so they stay as they are.

## Degraded behavior

The change calls only `git` on local refs. With engram, codegraph or GitHub unreachable, it behaves the same. A clone can lack the landing commit, because it did not fetch or because it is shallow. The change then reads as not landed, or the patch does not match. The gate then denies, as it does today.

## Risks / Trade-offs

- A block that moved inside one file keeps the same hash.
- A change and a base edit can work apart and fail together. The review did not see the merged result, and the tests of the repository must.
- The gate now allows more. Each new way to allow has a scenario for the nearest way to deny.

## Requirement map

| Requirement | Decision |
|---|---|
| The gate compares reviewed content, not paths | D1, D5 |
| The merge records the patch of each reviewed file | D1, D2 |
| A patch keeps a file current before the change lands | D1, D2 |
| A patch keeps a file current after the change lands | D3, D4 |

## Reuse

In `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`: `diff_names()`, `merge_base()`, `resolve_commit()`, `default_branch()`, `read_frontmatter()`, `reviewed_files()`, `REVIEWED_COLUMNS` and `reviewed_files_table()`. The gate compares in `content_changes()` of `openspec_review_gate.py`, and `review_merge.py` writes the record. `changed_text()` keeps only the new side of a diff, so it cannot make a patch. The patch function reads the diff text itself.

## Invariants

I1: a file whose content differs is current only through a recorded patch hash. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `tests/test_openspec_review.py`.

I2: a record with no patch hash gets the same decision as today. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `tests/test_openspec_review.py`.

## Not covered

- A change that was reverted on the default branch. Its record still passes, because a revert is a later commit.
- A rebase merge of a change whose base moved in one of its files. The gate denies.
- A binary file that the base also changed. The gate denies.
- A remote with a name other than `origin`, because `default_branch()` reads only `origin`.
- A repository attribute that marks a text file as binary. The file then compares by content.
- A commit that only puts back a file mode. It passes, as today, because a content id holds no mode.
