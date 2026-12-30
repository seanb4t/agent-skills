---
verdict: approve
phase: plan
reviewed_at: 2026-12-30T01:33:46+00:00
head: bc1eee4f778db11c16926225b8f6ab939c58054d
round: 2
next_id: 19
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
| make a small edit after an approval cost a small review round (#154, #158) | goal | The prior step and the gate keep a file current by one rule; A narrow round reads an unnamed document; No round is needed when nothing changed; A fix of a narrow round gets a narrow round; A round after an approval grades what changed; A round that cannot be narrow is a pass |
| The prior step and the archive gate use one function to decide whether a recorded patch keeps a file current. | what-changes | The prior step and the gate keep a file current by one rule; A round after an approval grades what changed |
| A changed documentation page (`.md`, `.mdx`, `.rst`, `.adoc`) that no requirement names no longer forces a pass. It adds no requirement to the narrow round, and `osr-verify` reads its changed lines. | what-changes | A narrow round reads an unnamed document; A round that cannot be narrow is a pass; A rerun of a narrow round grades the same requirements |
| **BREAKING** When no reviewed file changed, each requirement has a grade and `verify` reported `ok`, the prior step refuses and says that no round is needed. It used to plan a pass. | what-changes | No round is needed when nothing changed; A round that cannot be narrow is a pass |
| A narrow round that must read such a page, with `verify` `partial` or `blocked`, gets a `ctl-lens` `blocker`. | what-changes | An unread document is a blocker |
| A fix after a narrow round that left no requirement below `MET` gets a narrow round by the same rules, not an automatic pass. | what-changes | A fix of a narrow round gets a narrow round; A retry with nothing to grade is no retry; A narrow round starts a count of retries |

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
| 1 | plan | pass | af435205c784d0c0f7bdf2c130dbae7fc2b3d9c4 | efa0ebec2f2ba0908b641a7bd3124740efa378f3e7bae915a5b9aab2733ffbf8 | 9c4a447e90cf | changes-requested | 18 | 0 | 0 | 0 |  |
| 2 | plan | check | bc1eee4f778db11c16926225b8f6ab939c58054d | 72b29052660e1ed26fc3d3be877ef1ab81ee838a6c95d51295fe28929fb4ff61 | 61821fd45518 | approve | 0 | 0 | 0 | 0 |  |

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
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"It adds no requirement to the narrow round, and `osr-verify` reads its changed lines."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | A document that a partial narrow round did not read is approved unread by the retry that follows. Say round n is narrow with a requirement R and an unnamed page, and verify is partial with R ungraded or below MET. The author commits, and round n+1 is a retry. The design writes `unnamed files:` only for a narrow round and its rerun, so the retry prompt does not name the page. The merge then closes the ctl-lens blocker of round n when the retry returns ok, because older_lens_rows() keeps only a row that is older than the narrow round. The verdict can be approve. The `## Not covered` item on this retry speaks of other fixed files, and does not say that an unread page is approved. |
| R-2 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: No round is needed when nothing changed"],"THEN the prior step SHALL exit 2 without `--full`, say that no round is needed, and name `--full --reason`."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? blocker 0.62 | The requirement also covers a prior step at the same head as the approved round, where no file changed after it. There the design gives no refusal: round_plan() returns the rerun before it reaches the approval branch, where D5 raises RoundRefused. A refusal there would break the rule that a merge at the phase, head and digest of the latest round replaces it. So the sentence is false for that input, or its literal build removes the rerun of an approved round. |
| R-3 | 1 | 1 | should-fix | in-change | next-change | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: After two narrow rounds"],"two narrow rounds followed the latest pass, the second approved, and no reviewed file changed"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | The delta leaves the main requirement `Two narrow rounds lead to a pass` unchanged, and it contradicts the new scenario `After two narrow rounds`. After two narrow rounds and an approval with no changed file, the main spec says that the next round SHALL be a pass, and the delta says that the prior step refuses. After the archive the spec holds both. |
| R-4 | 1 | 1 | should-fix | deviates-design | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A fix of a narrow round gets a narrow round"],"WHEN a narrow round asked for a change and left no requirement below `MET`, the next round SHALL follow the rules of a round after an approval"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | scope? in-change 0.82 | D6 gives a narrow round in a case where the delta spec asks for a pass. Say a narrow round leaves R below MET, its retry grades R MET and raises a new blocker, and a commit follows. The run began with a narrow round, so D6 gives a narrow round. The spec allows one only when the narrow round itself left no requirement below MET, so this round SHALL be a pass. |
| R-5 | 1 | 1 | should-fix | deviates-design | wrong-behaviour | ["artifact",["design.md","D6: A retry with nothing to grade can be narrow"],"A retry with nothing to grade after a pass stays a pass, because that pass carries the failed runs."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | scope? in-change 0.60 | D6 loses a known failed test after a narrow round. When the test of a kept MET requirement fails in round n, there is a ctl-verify blocker and no requirement below MET. Today the next round is a pass that carries the live failed run. With D6 it is a narrow round, whose merge carries no earlier run. If `--runs` holds no run of that test, the kept row is only not-run, which gives approve-with-notes. If the round grades that requirement and its new row names another test, the verdict can be approve. D6 keeps the pass after a pass for this very reason, and says nothing of the same loss after a narrow round. |
| R-6 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Goals / Non-Goals"],"no changed line of the branch is approved unread"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? blocker 0.86 | A retry closes the D4 blocker with the document still unread. A narrow round grades one requirement and has an unnamed page, and verify is partial, so that requirement is not graded. After any commit the next round is a retry, whose prompt has no `unnamed files:` line. When it reports ok, resolve_lens_rows() closes the ctl-lens row, because older_lens_rows() raises only rows older than the narrow round, and the verdict can be approve. `## Not covered` names such a retry, but not that it closes this blocker. |
| R-7 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A retry with nothing to grade is no retry"],"That pass SHALL carry the live failed runs of the earlier rounds"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? blocker 0.76 | The narrow round of D6 drops a live failed run. A narrow round keeps each requirement MET but records a failed run of the test of a kept matrix row, and its row is triaged fixed. Today the next round is a pass that carries the failed run. Under D6 it can be narrow, which carries no run of an earlier round, so with no new run of that test the row is only not-run and the verdict can be approve-with-notes, which the gate accepts. |
| R-8 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A fix of a narrow round gets a narrow round"],"narrow while the changed files allow it and fewer than two narrow rounds followed the latest pass, else a pass"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | No scenario or task tests the cap on the path of D6, which has its own cap check. The scenarios of the requirement use one narrow round only, and the scenarios of the cap all follow an approval. A check that is off by one, or missing, passes every planned test and gives a third narrow round. |
| R-9 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: The prior step and the gate keep a file current by one rule"],"Both SHALL use the same function, before the change lands on the default branch and after it."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | The rule does not hold in narrow_scope() after the change lands. Once the head holds the landed change, the file list against the default branch lacks its files, so narrow_scope() returns the pass reason `misses the reviewed file` before any call of patch_changes(). The gate can accept the same commit. Only an older --base reaches the shared function, so the planned test of the landed change can pass with that input and miss the default one. |
| R-10 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: No round is needed when nothing changed"],"each requirement has a grade, and `verify` reported `ok`"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | No scenario or task tests the guard of D5 on the verify lens. The scenario `No changed file` tests only a requirement with no grade. With each requirement graded, verify partial and no changed file, the round must be a pass, and an implementation that leaves out the lens condition refuses it and passes every planned test. |
| R-11 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A rerun of a narrow round grades the same requirements"],"WHEN a merge replaces a narrow round, the round SHALL stay of the kind `narrow`."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? blocker 0.68 | ped-6: D3 gives a pass for a rerun of a narrow round when the head of the round before is no commit, but the modified requirement says without exception that such a rerun stays narrow. No scenario and no task names this input, so the plan contradicts its spec on it.; pap-6: D3 makes the rerun of a narrow round a pass when the head of the round before the replaced one is no commit. The requirement that the map gives to D3 says that such a rerun stays narrow, with no exception. |
| R-12 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D1: `patch_changes()` moves to the library"],"An `UnsafeRepository` error gives a pass."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | No task tests the failure path of the new patch_changes() call. D1 names UnsafeRepository only, but patch_changes() also calls change_files() and patch_id() outside its own try, and both raise ValueError. The CLI catches Refusal alone, so a missed exception ends the prior step in a traceback, not in the pass that the design states. |
| R-13 | 1 | 1 | should-fix | deviates-design | drift | ["artifact",["design.md","D6: A retry with nothing to grade can be narrow"],"A scope with no reason and not `current` gives a narrow round."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | scope? in-change 0.73 | D6 writes a second copy in plan_of() of the after-approval branch of round_plan(): the cap test, the narrow() call, the reason test and the NARROW plan with its scope. |
| R-14 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D3: The unnamed files are a prompt line"],"It takes each document outside the change directory that differs between the head of the round before the replaced one and the head."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | D3 derives the unnamed documents of a rerun by a second rule beside narrow_scope() of D2, with no shared function for the diff, change-directory and suffix filters. |
| R-15 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D2: Only documentation pages may be unnamed"],"`DOCUMENT_SUFFIXES` of the library holds `.md`, `.mdx`, `.rst` and `.adoc`, compared without case."] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | DOCUMENT_SUFFIXES restates the documentation suffix set DOC_EXT of suite_review.py less .txt; review_lint.py PROSE_FILE holds the list too, and D2 names neither. |
| R-16 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D3: The unnamed files are a prompt line"],"so no line since the approval is left out"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? should-fix 0.60 | A late commit that only takes text out of an unnamed page, or deletes a page that the base holds, is not described. diff-hunks.txt is a diff against the base, so added lines that are gone again leave no hunk, and a deleted page is `0 0`. The batch gets the file name and no line that shows the late edit, although D3 says that no line is left out. |
| R-17 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: No round is needed when nothing changed"],"no file of the change changed after it"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  | severity? should-fix 0.69 | The prior step run again at the head of an approved round is not described. The new requirement asks for exit 2, because no file changed, while the rerun rule of round_plan() returns first and plans a rerun, as the scenario `A second merge at the same head` expects. |
| R-18 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D5: No round when nothing changed"],"`NarrowScope.current` is true when no file changed"] | fixed | 74660dcdc9878cfbba214013920e41936d2b5c57 | 1 |  |  | A base merge that edits no reviewed file but breaks a test is not described. `--runs` then holds a failed run, and the prior step still says that no round is needed. Until now this head got a pass, whose merge made the failed run a blocker. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-small-rounds/.openspec.yaml | 85fcd507bca3965178dc5dda1371da0e87ca51da |  |
| openspec/changes/openspec-review-small-rounds/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/openspec-review-small-rounds/design.md | 82373d40b28f16e04956c8cbdcb0f331060f2a4f |  |
| openspec/changes/openspec-review-small-rounds/explore.md | 4cce6500096ef50adc7fe00d13476bb65ca6ac39 |  |
| openspec/changes/openspec-review-small-rounds/proposal.md | 4cc4b40dfb923219e5375907152a43eeaa26050a |  |
| openspec/changes/openspec-review-small-rounds/specs/openspec-review-rounds/spec.md | a6b01a1fdccc9453ecdc3b4b0be4ec7ea9715d82 |  |
| openspec/changes/openspec-review-small-rounds/tasks.md | sha256:1d7bf2238f701ee6d302bdca2e907cb67d666fc34b495cc035f17f4287582c36 |  |
