---
verdict: approve-with-notes
phase: implementation
reviewed_at: 2026-12-30T02:00:06+00:00
head: 9bade6073bf5e093f4c68ad74714f2ff381a8a4d
round: 3
next_id: 15
lenses:
  spec-lint: not-applicable
  plan-approach: not-applicable
  plan-fit: not-applicable
  plan-edges: not-applicable
  verify: ok
  second-opinion: not-applicable
---
# Review

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-14 | verify | blocker | in-change | the requirement 'The session reports a check result' is PARTIAL: The skill text states all of the behavior, so the instruction side holds. Neither scenario has a test: both are about what a session reports, verification-runs.txt holds only pytest and mise run check, and evals/ has no pr-watch case. The read check of task 3.1 proves text only. To reach MET, record a run on a fixture for each scenario: a session that gets checks-passed on an open pull request and reports the review decision and merge state, and one that gets check-failed after merged and reports the check and the base branch. | review > requirement — "The session reports a check result" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

| id | severity | disposition | reason | ticket |
|---|---|---|---|---|
| R-14 | blocker | accepted | Operator accepts: the skill text states the behaviour and passed its read check; the two eval cases that would prove it need a paid run and follow in an issue. | https://github.com/seanb4t/agent-skills/issues/172 |

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 7271732f9b6a8096452c39b703110051699bae8b | 99992e11c62bc1792020f6ecdecaf8774f6b703fde7a5f6cc695c615c501cd90 | eca3fcf164a0 | approve-with-notes | 13 | 0 | 0 | 0 |  |
| 2 | plan | check | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 9a9e793a09309e52a02153213b75dbdfde41651d17b695a3d51c048514bad40a | 62e30cf9f273 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | 9bade6073bf5e093f4c68ad74714f2ff381a8a4d | 44c9a9a5e5719dfd03f7601ba3d5a9234cb6b9865f68121d5a3c0e9824b98b9f | 62e30cf9f273 | changes-requested | 1 | 0 | 0 | 13 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| One line per event until a deadline | MET | plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:245 — "return self.merged and (self.settled or not self.following)"; plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:406 — "emit('deadline')"; tests/test_pr_watch.py:548 — "self.assertEqual((status, lines), (0, ['merged']))"; tests/test_pr_watch.py:558 — "self.assertEqual((status, lines), (3, ['deadline']))" |  | 3 |
| An event line holds an id and no text of another party | MET | plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:97 — "return 'check-' + hashlib.sha256((name or '').encode()).hexdigest()[:8]"; plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:285 — "head = safe_id(view.get('headRefOid'))"; tests/test_pr_watch.py:259 — "self.assertEqual(self.watcher.events(snap),"; tests/test_pr_watch.py:354 — "self.assertRegex(lines[1], r'^checks-unfinished check-[0-9a-f]{8}$')" |  | 3 |
| A passed head commit is reported once | MET | plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:294 — "if self.settled and states == {'passed'} and head and head not in self.passed_heads:"; tests/test_pr_watch.py:155 — "self.assertEqual(check_lines(snap, snap, snap), [[], [self.PASSED], []])"; tests/test_pr_watch.py:150 — "self.assertFalse([line for line in lines if line.startswith('checks-passed')], lines)"; tests/test_pr_watch.py:187 — "self.assertEqual(check_lines(one, two, two), [[], [], []])" |  | 3 |
| A cancelled run is not a failure | MET | plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:153 — "return 'passed' if replaced(check, checks) else 'cancelled'"; plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:289 — "if self.settled or (final and not pending):"; tests/test_pr_watch.py:223 — "self.assertEqual(self.lines(run_check(1, 'CANCELLED')), [self.CANCELLED])"; tests/test_pr_watch.py:236 — "self.assertEqual(self.lines(run_check(1, 'CANCELLED'), later), expected)"; tests/test_pr_watch.py:623 — "self.assertEqual((status, lines), (0, ['merged', 'check-cancelled ' + self.LINT]))" |  | 3 |
| A merge does not end the watch of pending checks | MET | plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:333 — "self.following = bool(self.pending)"; plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:337 — "return lines + ['merged'] + check_lines"; tests/test_pr_watch.py:594 — "self.assertEqual((status, lines), (0, ['merged', 'check-failed ' + self.LINT]))"; tests/test_pr_watch.py:629 — "self.assertEqual((status, lines), (0, ['checks-passed ' + HEAD, 'merged', 'checks-passed ' + HEAD]))" |  | 3 |
| A followed watch names the checks still pending | MET | plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py:380 — "emit('checks-unfinished ' + ' '.join(watcher.pending))"; tests/test_pr_watch.py:603 — "self.assertEqual((status, lines), (0, ['merged', 'checks-unfinished ' + self.LINT]))"; tests/test_pr_watch.py:608 — "self.assertEqual((status, lines), (2, ['merged', 'checks-unfinished ' + self.LINT]))"; tests/test_pr_watch.py:615 — "self.assertEqual((status, lines), (2, ['merged', 'checks-unfinished ' + self.LINT]))" |  | 3 |
| The session reports a check result | PARTIAL | plugins/sb-agent-skills/skills/pr-watch/SKILL.md:119 — "`gh pr view <n> --json reviewDecision,mergeStateStatus`, and report the"; plugins/sb-agent-skills/skills/pr-watch/SKILL.md:113 — "on a merged pull request, so the base branch may be broken. Do not commit"; plugins/sb-agent-skills/skills/pr-watch/SKILL.md:147 — "request, do not run that skill a second time." | The skill text states all of the behavior, so the instruction side holds. Neither scenario has a test: both are about what a session reports, verification-runs.txt holds only pytest and mise run check, and evals/ has no pr-watch case. The read check of task 3.1 proves text only. To reach MET, record a run on a fixture for each scenario: a session that gets checks-passed on an open pull request and reports the review decision and merge state, and one that gets check-failed after merged and reports the check and the base branch. | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| Merge | [{"file":"tests/test_pr_watch.py","test":"WatchLoopTests::test_merge_exits_0"}] | covered | pass | 3 |
| Deadline | [{"file":"tests/test_pr_watch.py","test":"WatchLoopTests::test_deadline_exits_3_after_a_last_poll"}] | covered | pass | 3 |
| Inline review comment | [{"file":"tests/test_pr_watch.py","test":"WatcherTests::test_new_inline_comment_is_printed_once"}] | covered | pass | 3 |
| All checks pass | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_all_checks_pass_once_on_the_second_poll"}] | covered | pass | 3 |
| A new head commit | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_a_new_head_prints_again"}] | covered | pass | 3 |
| A check failed | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_a_failed_check"}] | covered | pass | 3 |
| A failed run beside a later passing run | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_a_failed_run_beside_a_later_pass"}] | covered | pass | 3 |
| A check is pending | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_a_pending_check"}] | covered | pass | 3 |
| A state the script does not know | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_a_state_the_script_does_not_know"}] | covered | pass | 3 |
| No checks | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_no_checks"}] | covered | pass | 3 |
| A check that registers late | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_a_check_that_registers_late"}] | covered | pass | 3 |
| GitHub cannot be read | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_github_cannot_be_read"}] | covered | pass | 3 |
| Head or checks that cannot be read | [{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_a_head_that_cannot_be_read"},{"file":"tests/test_pr_watch.py","test":"ChecksPassedTests::test_a_null_list_of_checks"}] | covered | pass | 3 |
| Replaced by a later pass | [{"file":"tests/test_pr_watch.py","test":"CancelledRunTests::test_replaced_by_a_later_pass"}] | covered | pass | 3 |
| No later pass | [{"file":"tests/test_pr_watch.py","test":"CancelledRunTests::test_no_later_pass_prints_once"}] | covered | pass | 3 |
| Only an earlier pass | [{"file":"tests/test_pr_watch.py","test":"CancelledRunTests::test_what_replaces_a_cancelled_run"}] | covered | pass | 3 |
| A later run is still pending | [{"file":"tests/test_pr_watch.py","test":"CancelledRunTests::test_a_later_run_still_pending"}] | covered | pass | 3 |
| A later run that does not count | [{"file":"tests/test_pr_watch.py","test":"CancelledRunTests::test_what_replaces_a_cancelled_run"}] | covered | pass | 3 |
| Cancelled at a merge | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_a_cancelled_run_at_a_merge"}] | covered | pass | 3 |
| A check name in a cancel line | [{"file":"tests/test_pr_watch.py","test":"UntrustedTextTests::test_no_check_name_reaches_a_cancel_or_unfinished_line"}] | covered | pass | 3 |
| A late failure | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_a_late_failure"}] | covered | pass | 3 |
| A late pass | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_a_late_pass"}] | covered | pass | 3 |
| A failure that the merge poll shows first | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_a_failure_that_the_merge_poll_shows_first"}] | covered | pass | 3 |
| A pass that printed before the merge | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_a_pass_that_printed_before_the_merge_prints_again"}] | covered | pass | 3 |
| Comments after the merge | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_no_comment_line_after_the_merge"}] | covered | pass | 3 |
| Pending at the deadline | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_pending_at_the_deadline"}] | covered | pass | 3 |
| GitHub fails after the merge | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_gh_fails_after_the_merge"}] | covered | pass | 3 |
| One failed poll ends the follow | [{"file":"tests/test_pr_watch.py","test":"MergeFollowTests::test_one_failed_poll_ends_the_follow"}] | covered | pass | 3 |
| A check name after a merge | [{"file":"tests/test_pr_watch.py","test":"UntrustedTextTests::test_no_check_name_reaches_a_cancel_or_unfinished_line"}] | covered | pass | 3 |
| Checks pass on an open pull request |  | missing | not-run | 3 |
| Failure after the merge |  | missing | not-run | 3 |

### Not run

- Checks pass on an open pull request: Model-driven behavior. The skill text asks for it, and no recorded run on a fixture shows a session that does it.
- Failure after the merge: Model-driven behavior. The skill text asks for it, and no recorded run on a fixture shows a session that does it.

## Verification runs

- exit 0: `mise run test tests/test_pr_watch.py` (round 3)
- exit 0: `mise run check` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::CancelledRunTests::test_a_later_run_still_pending` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::CancelledRunTests::test_no_later_pass_prints_once` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::CancelledRunTests::test_replaced_by_a_later_pass` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::CancelledRunTests::test_what_replaces_a_cancelled_run` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_a_check_that_registers_late` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_a_failed_check` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_a_failed_run_beside_a_later_pass` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_a_head_that_cannot_be_read` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_a_new_head_prints_again` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_a_null_list_of_checks` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_a_pending_check` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_a_state_the_script_does_not_know` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_all_checks_pass_once_on_the_second_poll` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_github_cannot_be_read` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::ChecksPassedTests::test_no_checks` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_a_cancelled_run_at_a_merge` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_a_failure_that_the_merge_poll_shows_first` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_a_late_failure` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_a_late_pass` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_a_pass_that_printed_before_the_merge_prints_again` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_gh_fails_after_the_merge` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_no_comment_line_after_the_merge` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_one_failed_poll_ends_the_follow` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::MergeFollowTests::test_pending_at_the_deadline` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::UntrustedTextTests::test_no_check_name_reaches_a_cancel_or_unfinished_line` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::WatcherTests::test_new_inline_comment_is_printed_once` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::WatchLoopTests::test_deadline_exits_3_after_a_last_poll` (round 3)
- exit 0: `mise run test tests/test_pr_watch.py::WatchLoopTests::test_merge_exits_0` (round 3)

## Dropped

None.

## Lens notes

- verify: All 13 rows of prior.json were checked against the artifacts, the code and the tests at head. None of their defects is still there.
- verify: The read check of task 3.1 holds: SKILL.md lines 97-99, 112-123, 144-147 and 173-177 make each part of the statement for Claude Code and for Codex.
- verify: The new tests use a fake clock and in-memory snapshots, so no wait depends on another component.
- verify: unlisted-edge: an unreplaced cancelled run that only the last poll before the deadline shows prints no check-cancelled. After a merge with a pending check the watch then prints only merged and exits 0. The Not covered section lists this for a pass, not for a cancel.
- verify: No test has two pending checks at the end of a followed watch. The code joins every pending id, so the requirement holds by reading.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/pr-watch/spec.md","Requirement: One line per event until a deadline"],"until a `--deadline` passes or the pull request is closed or merged"] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The modified first requirement still ends the polling at every merge, which is the fault of issue 122 and contradicts the added requirement that a merge does not end the watch of pending checks. |
| R-2 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D2: A pass and a cancel need two polls that agree"],"`checks-passed` is kept per head SHA in memory, so it prints once in one watch."] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | If checks-passed printed before the merge and a check that registered later is pending at the merge, D2 prints nothing when that check passes, although Q4 and the scenario A late pass promise checks-passed. No reason is recorded. |
| R-3 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: A merge starts a follow phase inside the same loop"],"The merge poll prints its comment and review lines, then `merged`, then its check lines"] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | No scenario or task tests a check that is first seen failed in the merge poll itself with nothing pending. D4 moves check lines after `merged`, and the loop returns on `merged`, so that check-failed line can be lost. Today it prints before `merged`. |
| R-4 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["design.md","D2: A pass and a cancel need two polls that agree"],"The head SHA is the new field `headRefOid` of the view."] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The planned tests feed snapshots to the watch, so none proves that the script asks gh for `headRefOid`. If the field is missing from VIEW_FIELDS, the script never prints checks-passed and every planned test passes. The existing fetch test compares VIEW_FIELDS with itself. |
| R-5 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["design.md","D2: A pass and a cancel need two polls that agree"],"A value that is no plain id gives no pass line."] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The recorded snapshot that the tests extend has no `headRefOid`, and D2 prints no pass without one. Each scenario of the form 'no poll prints checks-passed' then passes on that fixture whatever the state logic does. No task adds the field. |
| R-6 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D3: A cancel is replaced only by a later pass"],"A missing or zero `startedAt` on either side replaces nothing."] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The rule that replaces a cancelled run has no test at its edges: an equal `startedAt`, a missing or zero `startedAt` on either side, a later SKIPPED run, and a passing run of the same check name in another workflow. The scenarios use only a clearly later or earlier SUCCESS. |
| R-7 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["design.md","Invariants"],"I2: No check name reaches a printed line."] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | I2 names UntrustedTextTests, but no task extends that class to the new lines. Its cases use failed checks only, and the one scenario of the requirement is about an inline comment. A check name in `check-cancelled` or `checks-unfinished` would pass every planned test. |
| R-8 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/pr-watch/spec.md","Requirement: A passed head commit is reported once"],"the script cannot read the head commit or its checks, it SHALL NOT print the line"] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The requirement forbids checks-passed when the head commit or its checks cannot be read, but the only scenario is a gh error. A successful poll with a missing or malformed `headRefOid`, or a null check list, has no test. A probe with a null list crashes the present script with TypeError; whether gh ever returns null was not checked. |
| R-9 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/pr-watch/spec.md","Requirement: A merge does not end the watch of pending checks"],"IF a check is still pending when the watch ends, THEN it SHALL print `checks-unfinished` with the id of each."] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The follow phase can end in four ways, and the scenarios test two: the deadline and three failed polls. An authentication error ends the watch at once, and one failed poll at the deadline exits 2 today, while the requirement allows 2 only after repeated errors. No test holds checks-unfinished on either path. |
| R-10 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["tasks.md","3. The skill text and integration"],"the session knows what to do on `checks-passed`, `check-cancelled`, `checks-unfinished` and a failure after `merged`"] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The read check of task 3.1 says only that the session knows what to do on each line. The scenarios need more: the review decision and merge state on checks-passed, and a report that the base branch may be broken after a late failure. A skill text without those passes the check. |
| R-11 | 1 | 3 | suggestion | in-change |  | ["artifact",["specs/pr-watch/spec.md","Requirement: A cancelled run is not a failure"],"WHEN no check is pending on two polls in a row, it SHALL print `check-cancelled <id>` once for each cancelled run"] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  | severity? should-fix 0.65 | The spec prints check-cancelled, and ends the follow phase, after two polls with nothing pending. D2 and D4 also need an equal set of entries, so when a finished check appears between the two polls the design waits one poll longer than the spec says. |
| R-12 | 1 | 3 | suggestion | in-change |  | ["artifact",["design.md","D4: A merge starts a follow phase inside the same loop"],"With no entry pending the watch ends, as today."] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  | severity? should-fix 0.81 | When the merge poll is the first poll with nothing pending, the watch ends before a second poll can agree, so neither checks-passed nor check-cancelled prints. Auto-merge on the last check makes this likely, and a cancelled run is then silent. Not covered lists only a pass at the deadline and a check that registers after the merge. |
| R-13 | 1 | 3 | suggestion | in-change |  | ["artifact",["specs/pr-watch/spec.md","Scenario: A late pass"],"the script prints `merged`, then `checks-passed <head>`, and exits 0"] | resolved | resolved in round 3 from fixed 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  | severity? should-fix 0.74 | A head that already printed checks-passed can gain a late check that is pending at the merge and then passes. The once-per-head rule prints nothing, while the scenario 'A late pass' promises a second checks-passed. Neither the specs nor Not covered names this input. |
| R-14 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The session reports a check result"] | accepted | ticket: https://github.com/seanb4t/agent-skills/issues/172; reason: Operator accepts: the skill text states the behaviour and passed its read check; the two eval cases that would prove it need a paid run and follow in an issue. |  | operator override |  | the requirement 'The session reports a check result' is PARTIAL: The skill text states all of the behavior, so the instruction side holds. Neither scenario has a test: both are about what a session reports, verification-runs.txt holds only pytest and mise run check, and evals/ has no pr-watch case. The read check of task 3.1 proves text only. To reach MET, record a run on a fixture for each scenario: a session that gets checks-passed on an open pull request and reports the review decision and merge state, and one that gets check-failed after merged and reports the check and the base branch. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/pr-watch-check-results/.openspec.yaml | d64a902b15a9f9e3094d0e73bbf6f4c669b76457 |  |
| openspec/changes/pr-watch-check-results/clarify.md | c66e8cce45236cf9b47223aa991740a49b13f353 |  |
| openspec/changes/pr-watch-check-results/design.md | c24b11d05ba625ba4f450eca97e3695d78121a50 |  |
| openspec/changes/pr-watch-check-results/explore.md | bd225c53320e7326edf3f290a53b0ad3513cadae |  |
| openspec/changes/pr-watch-check-results/proposal.md | cbbc9bcf7b091167dfc8a3b5bfd7c3007cfe9f00 |  |
| openspec/changes/pr-watch-check-results/specs/pr-watch/spec.md | 1a95148a6773d0a0b1d100aa834c947cbc331f80 |  |
| openspec/changes/pr-watch-check-results/tasks.md | sha256:92692b54b066832ba94c835f22c69d23e208e9caabd46ad361d9536ff8605c4a |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/pr-watch/SKILL.md | 0628a1be34fa562cf7b08b837c1584c3f5a8a220 | sha256:d748cadd70ea48e459f0e2a38cfbfeac87c78db23ee63663ea6709b1cc376d7a |
| plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py | 27b3041acad1ccd23a6db3e41dac10b9b6b4b53f | sha256:1f34d701b9bd2c46e924b879af57f50d67993d2b22988faebd5db241f65e24ca |
| tests/test_pr_watch.py | 0a86ec88932aa20d739901763d7623a49fdd999d | sha256:e94e17ba7e7a08371a768a881913bba51f584bff88972a2b245183a6add667ff |

## Plan review (2026-12-30)

Verdict approve at head 067711aefdebccda1b8c8cda2e79d1df43c2e8fb.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
