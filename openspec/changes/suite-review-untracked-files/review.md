---
verdict: approve-with-notes
phase: plan
reviewed_at: 2026-12-30T15:32:03+00:00
head: c8d6c8edac786622cd6d02a329c3aea8b82d1e28
round: 1
next_id: 8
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
| suite-review must not leave untracked files out in silence (issue 129). | goal | An untracked file stops the plan; A review without the untracked files says so |
| No path may end with a report that looks complete while a file was left out. | goal | An untracked file stops the plan; A review without the untracked files says so; Each lane reads the diff of the plan |
| **BREAKING**: if the worktree holds an untracked file that git does not ignore, the plan stops. It names the files and prints the `git add -N` command. | what-changes | An untracked file stops the plan |
| A new option `--without-untracked` plans without them. The merged report lists them as not reviewed, and its status is not `DONE`. | what-changes | A review without the untracked files says so |
| The scope and impact agents read the diff that the plan reads, `git diff --merge-base <base>`. The skill text gives the same diff to the security lane. | what-changes | Each lane reads the diff of the plan |
| With uncommitted changes, the reason of the second-reader lane says that it reads commits only. | what-changes | Each lane reads the diff of the plan |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-edges | should-fix | in-change | git ls-files exits 0 when it cannot open a directory, so the listing of D1 and the check of D2 both miss an untracked file in an unreadable directory, and I1 does not hold. | design.md > Invariants — "Each untracked file that git does not ignore is in the diff or in `not_reviewed`, or the plan fails." | In D1, make the plan fail with the text of git when the listing command writes to stderr, and add a case to UntrackedTest with a directory of mode 000 that holds one file. Or list the unreadable directory in Not covered and narrow I1. |  |  | unmet-requirement |
| R-2 | plan-edges,plan-fit | should-fix | in-change | ped-2: No scenario passes --without-untracked with a name that is not UTF-8. The end record decodes names with a replacement character, so a byte-exact list never equals it, and the check of D2 can refuse every such plan.; pfi-1: D1 adds a second way to list untracked files (ls-files) beside the `??` entries of worktree_state, and D2 compares the two. The record decodes non-UTF-8 names with U+FFFD, so a byte-exact ls-files list would never match it. | design.md > D2: The end of the plan checks the list — "When the untracked entries of that record differ from the list, the plan fails." | ped-2: Say in D2 that both sides of the comparison use the same bytes. Add a case to UntrackedTest that plans and merges with --without-untracked for a name with a newline and a name with the byte 0xff, and asserts both printable names in the JSON and the Markdown report. Skip the 0xff case where the file system refuses the name, as APFS does.; pfi-1: In D1, D2 and Reuse, move the status read and the `??` filter of worktree_state into one helper that reads bytes (os.fsdecode). Use it for the first list and for the end check, and do not add ls-files. The same start read can tell D4 whether a change is uncommitted. |  | severity? blocker 0.60 | wrong-behaviour |
| R-3 | plan-edges | should-fix | in-change | The test of the raised status can pass with no code that raises it: each valid lane fixture already has the status DONE_WITH_CONCERNS, and the task does not ask for lanes that are all DONE. | specs/suite-review/spec.md > Scenario: Only untracked files — "the merged report names the file under Not reviewed, with the status `DONE_WITH_CONCERNS`" | In task 1.1, say that this test gives each lane that runs a report with the status DONE and no findings, and asserts DONE_WITH_CONCERNS. Assert DONE for the same lanes in the scenario No untracked file. |  |  | false-test |
| R-4 | plan-edges | should-fix | in-change | The requirement binds the lanes that run in the session, but the read check of task 2.2 proves only the operator choice. A SKILL.md with no diff for the security lane passes each check of the plan. | specs/suite-review/spec.md > Requirement: Each lane reads the diff of the plan — "The lanes that run in the session or as suite agents SHALL read the changes from the merge base to the worktree" | Add a second read check to task 2.2 for SKILL.md: the security lane reads the diff from the merge base to the worktree in Claude Code and in Codex. Set its Covers line to Each lane reads the diff of the plan. |  |  | unmet-requirement |
| R-5 | plan-edges | should-fix | in-change | Task 2.1 changes one diff command, but the report example of the scope agent also uses the three-dot diff as proof of missing work. Its read check does not reach the example, which reports an uncommitted file as missing. | tasks.md > 2. The texts — "the agent reads uncommitted changes of tracked and intent-to-add files" | In task 2.1, name each diff command of review-scope.md: line 41 with its --stat form, and the evidence and refute commands of the example on line 72. Extend the read check: no command of the agent compares only commits. |  |  | wrong-behaviour |
| R-6 | plan-edges | suggestion | in-change | No scenario has a repository root with a space or a quote in its path. D1 puts the root into the printed command and states a quoting rule for names only. | design.md > D1: Refuse, and list the files with git — "The printed command is `git -C <root> --literal-pathspecs add -N -- <names>`" | Say in D1 that the root is quoted like a name, and run the test of The command works in a repository whose directory name holds a space. |  |  |  |
| R-7 | plan-edges | suggestion | in-change | The scenarios of the second reader cover only a file that was added. An edit that is not staged, and an untracked file with --without-untracked, are also changes that it does not read. | specs/suite-review/spec.md > Scenario: An uncommitted change and the second reader — "the plan has `--second-reader`, and a file is added but not committed" | Say in D4 that any entry of the recorded worktree status sets the reason, and give the test three cases: a staged file, an edit that is not staged, and an untracked file with --without-untracked. |  | severity? should-fix 0.61 |  |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | c8d6c8edac786622cd6d02a329c3aea8b82d1e28 | dae3f29c910f8fde08d5d19aeac53f9afe1be4c0efc4a037f357d7284b202f16 | 313bf8b97e9c | approve-with-notes | 7 | 0 | 0 | 0 |  |

## Judge

judge: 14 questions, 0.000 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Lens notes

- plan-approach: The claim of design.md about codex-rs/prompts/src/review_request.rs in openai/codex names a file outside this repository. It has a source, and I could not read that source here.
- plan-approach: The behaviour of git (ls-files --others, status --untracked-files=all, add -N) was judged from knowledge, not from a run: this reviewer has no shell.
- plan-approach: The example report at the end of agents/bodies/review-scope.md also holds `main...HEAD` in its evidence and refute texts. D4 and task 2.1 name the diff command of the bodies, so change the example in the same edit.
- plan-approach: The read check of task 2.2 states only the choice of the operator. The security-lane diff in SKILL.md is in the task text and in D4, but no read check states it.
- plan-approach: The rules in design.json ask for a section `Degraded behavior`, and design.md has none. No category of this reviewer covers it.
- plan-edges: I1: Each untracked file that git does not ignore is in the diff or in not_reviewed, or the plan fails \| enforced at suite_review.py plan (planned, D1 and D2) \| boundary test UntrackedTest (planned), none for an unreadable directory, see ped-1
- plan-edges: I2: A plan that fails writes no run \| enforced at main() of suite_review.py, which makes the run directory only after plan() returns \| boundary test the scenario A file that appears during the plan; the test of A new code file can assert it too
- plan-edges: I3: The printed command adds exactly the named files \| enforced at the quoting of D1 with --literal-pathspecs \| boundary test the scenario The command works, none for the root path, see ped-6
- plan-edges: I4: A nested repository is never in the command \| enforced at the trailing slash of the git ls-files entry \| boundary test the scenario A nested repository
- plan-edges: I5: A report with not_reviewed files never has the status DONE \| enforced at merge() (planned, D3) \| boundary test the scenario Only untracked files, see ped-3
- plan-edges: I6: The untracked list at the start equals the list at the end of the plan \| enforced at the end of plan() (planned, D2) \| boundary test the scenario A file that appears during the plan, none for names that are not UTF-8, see ped-2
- plan-edges: I7: The worktree does not change between the plan and the merge \| enforced at worktree_changes() in merge(), which exists \| boundary test test_each_kind_of_worktree_change_blocks, whose setup holds an untracked notes.txt, so it needs --without-untracked and must keep that case
- plan-edges: I8: Each session or suite lane reads the diff from the merge base to the worktree \| enforced at SKILL.md and two agent bodies (text only) \| boundary test none, read checks only, see ped-4 and ped-5
- plan-edges: Probe with git 2.98.0 in a scratch repository: git ls-files and git status list the same entries for a space, a newline, a glob, a nested repository with and without a commit, an empty one, and one inside an untracked directory. Each nested repository ends with a slash.
- plan-edges: Probe: with a directory of mode 000 that holds one file, both git commands print a warning and exit 0, and neither names the file. The current plan exits with a normal result. An ignored directory of mode 000 gives no warning.
- plan-edges: Probe: APFS refuses a file name with the byte 0xff, so that case runs only on the Linux runner of the check workflow.
- plan-edges: ReportFormatTest compares the keys of a merged report with tests/fixtures/self-merge/report.json, so the key not_reviewed needs a change of that fixture, which Impact does not name. The test says that a reader in another repository holds the same fixture.
- plan-edges: The search found no property-test library in mise.toml or in tests/, so there is no property-candidate finding for the quoting round trip.
- plan-fit: D1 names the $'...' form for names that are not printable only. For the printable names the standard library has shlex.quote, which openspec_review_setup.py already uses through shlex.join; no hand-written quoting is needed for them.
- plan-fit: The library row for git calls names pr-triage/scripts/worktrees.py. suite_review.py has its own git helper with a bytes mode, and the change adds no new one, so no finding.
- plan-fit: The diff command of D4 is the one that SKILL.md already names for the quality lane. The stub suite-review-rereview needs no component of this change to move.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","Invariants"],"Each untracked file that git does not ignore is in the diff or in `not_reviewed`, or the plan fails."] | fixed | 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | git ls-files exits 0 when it cannot open a directory, so the listing of D1 and the check of D2 both miss an untracked file in an unreadable directory, and I1 does not hold. |
| R-2 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D2: The end of the plan checks the list"],"When the untracked entries of that record differ from the list, the plan fails."] | fixed | 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  | severity? blocker 0.60 | ped-2: No scenario passes --without-untracked with a name that is not UTF-8. The end record decodes names with a replacement character, so a byte-exact list never equals it, and the check of D2 can refuse every such plan.; pfi-1: D1 adds a second way to list untracked files (ls-files) beside the `??` entries of worktree_state, and D2 compares the two. The record decodes non-UTF-8 names with U+FFFD, so a byte-exact ls-files list would never match it. |
| R-3 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/suite-review/spec.md","Scenario: Only untracked files"],"the merged report names the file under Not reviewed, with the status `DONE_WITH_CONCERNS`"] | fixed | 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | The test of the raised status can pass with no code that raises it: each valid lane fixture already has the status DONE_WITH_CONCERNS, and the task does not ask for lanes that are all DONE. |
| R-4 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Requirement: Each lane reads the diff of the plan"],"The lanes that run in the session or as suite agents SHALL read the changes from the merge base to the worktree"] | fixed | 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | The requirement binds the lanes that run in the session, but the read check of task 2.2 proves only the operator choice. A SKILL.md with no diff for the security lane passes each check of the plan. |
| R-5 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["tasks.md","2. The texts"],"the agent reads uncommitted changes of tracked and intent-to-add files"] | fixed | 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | Task 2.1 changes one diff command, but the report example of the scope agent also uses the three-dot diff as proof of missing work. Its read check does not reach the example, which reports an uncommitted file as missing. |
| R-6 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D1: Refuse, and list the files with git"],"The printed command is `git -C <root> --literal-pathspecs add -N -- <names>`"] | fixed | 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  |  | No scenario has a repository root with a space or a quote in its path. D1 puts the root into the printed command and states a quoting rule for names only. |
| R-7 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/suite-review/spec.md","Scenario: An uncommitted change and the second reader"],"the plan has `--second-reader`, and a file is added but not committed"] | fixed | 8b37aaf013af3e0f9c67cd8e350bb8d138b8dc00 | 1 |  | severity? should-fix 0.61 | The scenarios of the second reader cover only a file that was added. An edit that is not staged, and an untracked file with --without-untracked, are also changes that it does not read. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/suite-review-untracked-files/.openspec.yaml | 9fcc5d148c658f15ccd4021a9a0129476bdcfa5b |  |
| openspec/changes/suite-review-untracked-files/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/suite-review-untracked-files/design.md | 1069a7eca01749acc834fbb50c67e079b0c1b3b0 |  |
| openspec/changes/suite-review-untracked-files/explore.md | ccebe925771d22d50c4a9010d6ef3a5fd6e23e3c |  |
| openspec/changes/suite-review-untracked-files/proposal.md | 6787588af71e0d06a20d88453d9387dc437ce55b |  |
| openspec/changes/suite-review-untracked-files/specs/suite-review/spec.md | b10755f5790f18cea87460f1d6f131da681a9cc1 |  |
| openspec/changes/suite-review-untracked-files/tasks.md | sha256:adf99e7a6eb003be4735da8f8ef16ac2953f38cd79851713b54652138a508adf |  |
