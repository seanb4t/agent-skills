# Design

## Context

`pr_watch.py` reads `statusCheckRollup` of `gh pr view` on each poll and prints `check-failed` for each failed entry, with no other view of the checks. The watch returns on the first `merged` line. The list keeps a cancelled run beside a later run of the same check (issue 124 saw both). No printed line holds a check name, and that stays.

## Goals / Non-Goals

**Goals:** report a pass, a cancel and a late failure, and never report a pass that was not read.

**Non-Goals:** memory across watches, a journal, and a look at the required checks of branch protection.

## Decisions

### D1: Each entry of the list has one state

`passed`, `failed`, `cancelled`, `pending` or `other`. A check run with a failed conclusion (`FAILURE`, `TIMED_OUT`, `ACTION_REQUIRED`, `STARTUP_FAILURE`) is `failed`. Then a status other than `COMPLETED` is `pending`, `CANCELLED` is `cancelled`, and `SUCCESS`, `NEUTRAL` and `SKIPPED` are `passed`. A status context is `passed` on `SUCCESS`, `failed` on `FAILURE` and `ERROR`, and `pending` on `PENDING` and `EXPECTED`. All else is `other`. Only `passed` and a replaced cancel count toward a pass, so a state that GitHub adds later cannot read as a pass. Alternative: a list of bad states. It lost, because a new state then passes.

### D2: A pass and a cancel need two polls that agree

When no entry is pending, and the head SHA and the set of entries with their states equal those of the poll before, the poll is settled. `checks-passed` and `check-cancelled` print only on a settled poll. A check that registers late, or a new run that a concurrency group has not listed yet, then changes the set. `check-failed` prints at once, as today. The head SHA is the new field `headRefOid` of the view. A value that is no plain id gives no pass line. `checks-passed` is kept per head SHA in memory, so it prints once in one watch. A merge with a pending check forgets the mark of that head, so the follow phase can print the pass again (operator, after the plan review). Alternative: print on the first poll. The operator chose two polls.

### D3: A cancel is replaced only by a later pass

Same workflow name and check name, concluded `SUCCESS` or `NEUTRAL`, with a `startedAt` no earlier than that of the cancelled run. A missing or zero `startedAt` on either side replaces nothing. `SKIPPED` does not replace, because a skipped run ran nothing. A failed run is never replaced (answer Q2): the list gives no event of a run, so a push run and a `pull_request` run of one name look alike.

### D4: A merge starts a follow phase inside the same loop

The merge poll prints its comment and review lines, then `merged`, then its check lines, so `merged` comes before every check result of that poll. With no entry pending the watch ends, as today. The merge poll then prints each unreplaced cancel at once, because no second poll comes. Else later polls print check lines only, and the watch ends on the first settled poll, or at the deadline. At the deadline, or when a `gh` error ends the watch, it prints `checks-unfinished` with the pending ids of the last good poll. The deadline is the one of the watch; the follow phase adds no time. Alternative: a second script or a longer deadline. Both lost, because each gives the session one more thing to manage.

### D5: The skill text carries the session behaviour

The line table and the line handling of `SKILL.md` gain the three lines. After `merged` the Monitor keeps running, `/loop` arms no new watch, and a second `merged` line for one pull request starts no second run of the work after a merge. `gh pr view` and `gh api` with a repository argument work in a removed directory (run on this Mac), so a cleanup that removes the worktree of the watch does not stop it.

## Risks / Trade-offs

- [A check registers more than one interval after all others passed] → `checks-passed` prints early. A failure still prints `check-failed`.
- [A re-armed watch prints `checks-passed` and `check-cancelled` again] → accepted. The change `pr-watch-journal` owns memory across watches.
- [The watch now lives on after a merge] → it is bounded by its deadline.

## Degraded behavior

engram and codegraph: the script uses neither. GitHub unreachable: a failed poll prints no line and changes no state. Three failed polls in a row, one authentication error, or a failed poll at the deadline end the watch with exit 2, as today. After a merge, `checks-unfinished` prints first.

## Requirement map

| Requirement | Decision |
|---|---|
| One line per event until a deadline | D4 |
| An event line holds an id and no text of another party | D2, D4 |
| A passed head commit is reported once | D1, D2 |
| A cancelled run is not a failure | D1, D2, D3 |
| A merge does not end the watch of pending checks | D4 |
| A followed watch names the checks still pending | D4 |
| The session reports a check result | D5 |

## Reuse

- The state of an entry and the follow phase extend `Watcher`, `failed_check` and `check_id` in `plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py`.
- The tests extend `run_watch` in `tests/test_pr_watch.py`.

## Invariants

- I1: `checks-passed` never prints while an entry is failed, pending, unknown or an unreplaced cancel. Enforced: `plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py`. Test: `tests/test_pr_watch.py` `ChecksPassedTests`.
- I2: No check name reaches a printed line. Enforced: `plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py`. Test: `tests/test_pr_watch.py` `UntrustedTextTests`.
- I3: A watch does not poll again after its deadline. Enforced: `plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py`. Test: `tests/test_pr_watch.py` `MergeFollowTests`.

## Not covered

- A check that registers after the two polls of D2: the list holds no sign of a check that is still to come.
- A required check that never reports: it is not in the list, so `checks-passed` can print while the merge state is `BLOCKED`. The skill reports the merge state with the pass.
- A check that registers after a merge whose poll showed nothing pending: the watch ended.
- A pass that only the last poll before the deadline saw: it is not settled, so no line prints.
- A pass that the merge poll shows first with nothing pending: the watch ends, and no `checks-passed` prints.
- A check run of the same workflow and name from another event: D3 treats the two as one check.
- A head commit whose SHA and check list GitHub serves out of step for two polls.
- Whether a re-run of a failed job keeps the old run in the list: if it does, `checks-passed` stays held back, which is the safe side.
