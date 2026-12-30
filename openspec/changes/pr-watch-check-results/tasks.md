# Tasks

## 1. Check states, a passed head and a cancelled run

- [ ] 1.1 Write failing tests for issues 88 and 124 in `tests/test_pr_watch.py`, one for each scenario of the two requirements, then add the states, the settled poll, `checks-passed` and `check-cancelled` to `pr_watch.py` (D1 to D3). Verify with `mise run test tests/test_pr_watch.py`. Covers: A passed head commit is reported once; A cancelled run is not a failure; An event line holds an id and no text of another party

## 2. The follow phase after a merge

- [ ] 2.1 Write failing tests for issue 122 in `tests/test_pr_watch.py`, one for each scenario of the requirement, then add the follow phase (D4) and update the header of the script. Verify with `mise run test tests/test_pr_watch.py`. Covers: A merge does not end the watch of pending checks; One line per event until a deadline

## 3. The skill text and integration

- [ ] 3.1 Add the three lines and the rules after a merge to the pr-watch skill (D5). Verify by a read of `plugins/sb-agent-skills/skills/pr-watch/SKILL.md`: the session knows what to do on `checks-passed`, `check-cancelled`, `checks-unfinished` and a failure after `merged`, in Claude Code and in Codex, and arms no second watch or cleanup after a merge. Covers: The session reports a check result
- [ ] 3.2 Run all checks. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Archive the change after it merges.
