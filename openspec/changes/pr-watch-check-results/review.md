---
verdict: approve
phase: plan
reviewed_at: 2026-12-30T01:34:22+00:00
head: 067711aefdebccda1b8c8cda2e79d1df43c2e8fb
round: 2
next_id: 14
lenses:
  spec-lint: ok
  plan-approach: ok
  plan-fit: ok
  plan-edges: ok
  verify: not-applicable
  second-opinion: not-applicable
---
# Review

## Questions

None.

## Intent

| item | source | requirements |
|---|---|---|
| #88: pr_watch.py prints nothing when all checks of the head commit pass. | goal | A passed head commit is reported once |
| #122: it stops at merged while a check still runs, so nobody hears about a later failure. | goal | A merge does not end the watch of pending checks; One line per event until a deadline; The session reports a check result |
| #124: it reports a run that GitHub cancelled as check-failed. | goal | A cancelled run is not a failure |
| When every check of the head commit passed, a new line `checks-passed <head>` prints. | what-changes | A passed head commit is reported once; One line per event until a deadline; An event line holds an id and no text of another party |
| A cancelled run prints no `check-failed`. A cancelled run that no later passing run replaced prints `check-cancelled <id>`. | what-changes | A cancelled run is not a failure; One line per event until a deadline; An event line holds an id and no text of another party |
| After `merged`, the watch follows the checks that are still pending. It prints each failure, and at the deadline `checks-unfinished <id>...`. | what-changes | A merge does not end the watch of pending checks; One line per event until a deadline; An event line holds an id and no text of another party |
| The `pr-watch` skill says what the session does with each new line, and with a failure after a merge. | what-changes | The session reports a check result |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 7271732f9b6a8096452c39b703110051699bae8b | 99992e11c62bc1792020f6ecdecaf8774f6b703fde7a5f6cc695c615c501cd90 | eca3fcf164a0 | approve-with-notes | 13 | 0 | 0 | 0 |  |
| 2 | plan | check | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 9a9e793a09309e52a02153213b75dbdfde41651d17b695a3d51c048514bad40a | 62e30cf9f273 | approve | 0 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/pr-watch/spec.md","Requirement: One line per event until a deadline"],"until a `--deadline` passes or the pull request is closed or merged"] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The modified first requirement still ends the polling at every merge, which is the fault of issue 122 and contradicts the added requirement that a merge does not end the watch of pending checks. |
| R-2 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D2: A pass and a cancel need two polls that agree"],"`checks-passed` is kept per head SHA in memory, so it prints once in one watch."] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | If checks-passed printed before the merge and a check that registered later is pending at the merge, D2 prints nothing when that check passes, although Q4 and the scenario A late pass promise checks-passed. No reason is recorded. |
| R-3 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: A merge starts a follow phase inside the same loop"],"The merge poll prints its comment and review lines, then `merged`, then its check lines"] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | No scenario or task tests a check that is first seen failed in the merge poll itself with nothing pending. D4 moves check lines after `merged`, and the loop returns on `merged`, so that check-failed line can be lost. Today it prints before `merged`. |
| R-4 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","D2: A pass and a cancel need two polls that agree"],"The head SHA is the new field `headRefOid` of the view."] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The planned tests feed snapshots to the watch, so none proves that the script asks gh for `headRefOid`. If the field is missing from VIEW_FIELDS, the script never prints checks-passed and every planned test passes. The existing fetch test compares VIEW_FIELDS with itself. |
| R-5 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","D2: A pass and a cancel need two polls that agree"],"A value that is no plain id gives no pass line."] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The recorded snapshot that the tests extend has no `headRefOid`, and D2 prints no pass without one. Each scenario of the form 'no poll prints checks-passed' then passes on that fixture whatever the state logic does. No task adds the field. |
| R-6 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D3: A cancel is replaced only by a later pass"],"A missing or zero `startedAt` on either side replaces nothing."] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The rule that replaces a cancelled run has no test at its edges: an equal `startedAt`, a missing or zero `startedAt` on either side, a later SKIPPED run, and a passing run of the same check name in another workflow. The scenarios use only a clearly later or earlier SUCCESS. |
| R-7 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","Invariants"],"I2: No check name reaches a printed line."] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | I2 names UntrustedTextTests, but no task extends that class to the new lines. Its cases use failed checks only, and the one scenario of the requirement is about an inline comment. A check name in `check-cancelled` or `checks-unfinished` would pass every planned test. |
| R-8 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/pr-watch/spec.md","Requirement: A passed head commit is reported once"],"the script cannot read the head commit or its checks, it SHALL NOT print the line"] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The requirement forbids checks-passed when the head commit or its checks cannot be read, but the only scenario is a gh error. A successful poll with a missing or malformed `headRefOid`, or a null check list, has no test. A probe with a null list crashes the present script with TypeError; whether gh ever returns null was not checked. |
| R-9 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/pr-watch/spec.md","Requirement: A merge does not end the watch of pending checks"],"IF a check is still pending when the watch ends, THEN it SHALL print `checks-unfinished` with the id of each."] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The follow phase can end in four ways, and the scenarios test two: the deadline and three failed polls. An authentication error ends the watch at once, and one failed poll at the deadline exits 2 today, while the requirement allows 2 only after repeated errors. No test holds checks-unfinished on either path. |
| R-10 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["tasks.md","3. The skill text and integration"],"the session knows what to do on `checks-passed`, `check-cancelled`, `checks-unfinished` and a failure after `merged`"] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  |  | The read check of task 3.1 says only that the session knows what to do on each line. The scenarios need more: the review decision and merge state on checks-passed, and a report that the base branch may be broken after a late failure. A skill text without those passes the check. |
| R-11 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/pr-watch/spec.md","Requirement: A cancelled run is not a failure"],"WHEN no check is pending on two polls in a row, it SHALL print `check-cancelled <id>` once for each cancelled run"] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  | severity? should-fix 0.65 | The spec prints check-cancelled, and ends the follow phase, after two polls with nothing pending. D2 and D4 also need an equal set of entries, so when a finished check appears between the two polls the design waits one poll longer than the spec says. |
| R-12 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D4: A merge starts a follow phase inside the same loop"],"With no entry pending the watch ends, as today."] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  | severity? should-fix 0.81 | When the merge poll is the first poll with nothing pending, the watch ends before a second poll can agree, so neither checks-passed nor check-cancelled prints. Auto-merge on the last check makes this likely, and a cancelled run is then silent. Not covered lists only a pass at the deadline and a check that registers after the merge. |
| R-13 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/pr-watch/spec.md","Scenario: A late pass"],"the script prints `merged`, then `checks-passed <head>`, and exits 0"] | fixed | 067711aefdebccda1b8c8cda2e79d1df43c2e8fb | 1 |  | severity? should-fix 0.74 | A head that already printed checks-passed can gain a late check that is pending at the merge and then passes. The once-per-head rule prints nothing, while the scenario 'A late pass' promises a second checks-passed. Neither the specs nor Not covered names this input. |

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
