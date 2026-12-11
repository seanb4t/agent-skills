# Proposal

## Why

`pr_watch.py` keeps the ids it saw in memory only. A watch that `/loop` re-arms lists every open item again, and a restarted watch cannot tell old events from new ones. The operator then sorts the repeats by hand. A journal per pull request lets each watch print only the events that no earlier watch printed.

This change came out of the split of a larger change on 2026-12-01. It is the journal part of that change. It needs no terminal tool and depends on no other change.

## What Changes

- Every watch appends each line that it prints to a journal for the pull request. The first watch also journals a baseline of the comments, approvals and resolved review threads that it absorbs without printing. The first poll writes the baseline before it journals any line. A watch with no baseline entry absorbs, so a watch that died at its first poll does not make the next one print old items.
- A re-armed watch prints only the events that the journal does not hold. This holds under `/loop` and after a restart. `--fresh` neither reads nor writes the journal.
- The key of a failed check hashes its name, its URL and its `startedAt`, so a re-run that fails again prints again.
- A lock allows one watch of a pull request at a time. A second watch exits 5 with the new exit status.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `pr-watch`: three requirements. They cover the journal, the re-armed watch and the one-watch lock.

## Out of scope

- The detached watch, program status and `follow`. The change `pr-watch-detached` owns them.

## Impact

- Changed: `plugins/sb-agent-skills/skills/pr-watch/SKILL.md` and `scripts/pr_watch.py`.
- Tests: `tests/test_pr_watch.py`.

```bash
uv run --with pytest --with pyyaml python -m pytest -q tests/test_pr_watch.py
```
