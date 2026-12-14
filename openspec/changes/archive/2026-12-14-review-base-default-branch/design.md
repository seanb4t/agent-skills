# Design

## Context

`SKILL.md` tells the session to pass `--base <default-branch>`, and a session can write `main`. The archive gate has no such argument: it uses `default_branch()`, which prefers `origin/HEAD`. So the record and the gate can compare with two different commits.

## Goals / Non-Goals

**Goals:**

- If the local default branch is behind, the record still holds only the files of the change.

**Non-Goals:**

- A fetch. The scripts read the refs that the clone holds.

## Decisions

### D1: the scripts replace a base that is behind

The skill text stays. A change of the text alone depends on each session. A refusal costs a turn, and the newer branch is never the worse base: its merge base with the head is the same commit or a later one.

### D2: only a branch that the remote contains is replaced

A base that is ahead, is divergent or is no local branch stays. So a stacked branch keeps its parent.

### D3: the spec states the current fallback

The code and its tests already use the default branch without `--base`.

## Degraded behavior

The change calls only `git` on local refs. With engram, codegraph or GitHub unreachable, it behaves the same. A clone that never fetched holds no newer remote ref, so the given base stays.

## Risks / Trade-offs

- An operator who wants an old local branch as the base cannot name it by its branch name. A commit id as `--base` stays as given.

## Requirement map

| Requirement | Decision |
|---|---|
| A local base that is behind gives way to its remote branch | D1, D2 |
| The merge records the reviewed content | D3 |

## Reuse

The new function follows `default_branch()` and `resolve_commit()` in `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.

## Invariants

I1: a base that is not a local branch behind `origin/<name>` stays as given. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`. Test: `tests/test_openspec_review.py`.

## Not covered

- A remote with a name other than `origin`, because `default_branch()` reads only `origin`.
- A clone that did not fetch after the newer commits came in by another route.
