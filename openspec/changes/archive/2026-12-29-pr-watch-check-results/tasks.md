# Tasks

## 1. Check states, a passed head and a cancelled run

- [x] 1.1 Write failing tests for issues 88 and 124 in `tests/test_pr_watch.py`, one for each scenario of the two requirements. Give the snapshots of `ChecksPassedTests` a valid `headRefOid` (the recorded fixture has none, so the older tests stay as they are), and make each negative test differ from a passing two-poll control in the one state that it names. Add a table test of D3 (equal start, missing and zero start, `SKIPPED`, another workflow), tests of a missing, null, empty and spaced `headRefOid` and of a null check list, a `FetchTests` assertion that `gh pr view` asks for `headRefOid` and `statusCheckRollup` by name, and a hostile check name in `UntrustedTextTests`. Then add the states, the settled poll, `checks-passed` and `check-cancelled` to `pr_watch.py` (D1 to D3). Verify with `mise run test tests/test_pr_watch.py`. Covers: A passed head commit is reported once; A cancelled run is not a failure; An event line holds an id and no text of another party

## 2. The follow phase after a merge

- [x] 2.1 Write failing tests for issue 122 in `tests/test_pr_watch.py`, one for each scenario of the requirement, with the exact lines and exit status, and a hostile check name that is pending at the deadline. Then add the follow phase (D4) and update the header of the script. Verify with `mise run test tests/test_pr_watch.py`. Covers: A merge does not end the watch of pending checks; A followed watch names the checks still pending; One line per event until a deadline

## 3. The skill text and integration

- [x] 3.1 Add the three lines and the rules after a merge to the pr-watch skill (D5). Verify by a read of `plugins/sb-agent-skills/skills/pr-watch/SKILL.md`: in Claude Code and in Codex, on `checks-passed` the session reports the review decision and the merge state; on `check-cancelled` a run that did not finish; on `checks-unfinished` checks that nobody watches; on a failure after `merged` that the base branch may be broken; and after a merge it arms no second watch and runs no second cleanup. Covers: The session reports a check result
- [x] 3.2 Run all checks. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Archive the change after it merges.
