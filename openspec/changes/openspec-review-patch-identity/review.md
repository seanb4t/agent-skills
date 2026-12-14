---
verdict: approve
phase: plan
reviewed_at: 2026-12-14T12:24:15+00:00
head: 758d41d183176348fe38837910add89a1acc9d4d
round: 2
next_id: 12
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

- osr-plan-approach: What do the prerequisite changes `review-base-default-branch` and `openspec-review-check` change in `default_branch()`, `content_changes()` and the `## Reviewed files` record? D3 and Not covered rely on `default_branch()` reading only `origin`, as it does at head.

## Intent

| item | source | requirements |
|---|---|---|
| design the patch identity | goal | The merge records the patch of each reviewed file; A patch keeps a file current before the change lands; A patch keeps a file current after the change lands; The gate compares reviewed content, not paths |
| The implementation merge records a patch hash for each reviewed file outside the change directory. A patch is the added lines, the removed lines and the file mode lines from the merge base to the reviewed head. | what-changes | The merge records the patch of each reviewed file |
| Before the change lands on the default branch, the archive gate also accepts a file whose patch of today has the recorded hash. | what-changes | A patch keeps a file current before the change lands; The gate compares reviewed content, not paths |
| After the change lands, the gate finds the commit that brought the record to the default branch. If that commit holds the reviewed content or the recorded patch of a file, the gate accepts the file. A later commit on the default branch does not count. | what-changes | A patch keeps a file current after the change lands; The gate compares reviewed content, not paths |
| `SKILL.md` of the skill says how the gate compares. | what-changes | none |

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
| 1 | plan | pass | e9cfea1abdd03bb29057d949a9ae678ae714e5ff | 5e33162e58fcfcb29b8e117b478725cfc01ffdc9fe157906d632460df14ac65e | 70f56fe1cbb4 | changes-requested | 11 | 0 | 0 | 0 |  |
| 2 | plan | check | 758d41d183176348fe38837910add89a1acc9d4d | cc7f88a410346b8b31b410375aa57d342d0b592d404738e43fc8fc0803d24eb1 | af9e308e24d1 | approve | 0 | 0 | 0 | 0 |  |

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
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"`SKILL.md` of the skill says how the gate compares."] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  | severity? should-fix 0.77 | The What Changes item about SKILL.md has no requirement in the delta spec. Only task 3.1 carries it, with Covers: none, so no scenario states what the skill text must say about the patch comparison. |
| R-2 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A record with no patch hash"],"**WHEN** `## Reviewed files` holds no patch hash, and the base branch changed another line of a recorded file"] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | The new scenario of a record with no patch hash (invariant I2) has no planned test: task 2.1 names a base edit, a rebase, a new edit and a reverted edit, and no existing gate test edits the base in a recorded file. |
| R-3 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The merge records the patch of each reviewed file"],"A diff setting of the user or of the repository SHALL not change the hash."] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | D2 says its flags pin the diff, but they leave out the indent heuristic. git diff reads `diff.indentHeuristic` from the user or repository config, and that setting moves slider hunks and so changes which added lines are hashed. The requirement says no diff setting changes the hash. |
| R-4 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D2: the script pins the diff"],"The script runs `git diff` with `-U0`, `--no-renames`, `--no-ext-diff`, `--no-textconv`, `--no-color` and `--diff-algorithm=myers`"] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | ped-1: The pinned flags of D2 leave the indent heuristic to git config. A probe with diff.indentHeuristic=false turned the added lines "  a", "", "  b" of one diff into "  b", "  a", "", so the hash changes.; ped-2: D2 pins no path prefix, and the reused diff parser strips a leading b/ from the header path: a probe of changed_text() with diff.noprefix=true keyed the file b/x.txt as x.txt.; pfi-1: D2 states a second pinned `git diff` option list beside the one in changed_text(), shares none of it, and omits the `--literal-pathspecs` that the lib puts on each diff of a path list. |
| R-5 | 1 | 1 | should-fix | in-change | false-test | ["path","plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py",138] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | The hash must cover removed lines, the missing-newline line and mode lines, but changed_text() of Reuse keeps only the new side: a probe gave a deletion-only file a count of 0 and no text. No planned test uses a deletion-only or mode-only edit, so a hash of added lines passes the reverted-edit test. |
| R-6 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A diff setting of the user"],"**THEN** the merge records the same patch hash as with no setting"] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | Task 1.1 plans only tests for the patch column, which prove that a row holds a hash, not that a diff setting leaves the hash unchanged. |
| R-7 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A base edit in the same file"],"**THEN** the patch hash of the file is the same as before"] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | Task 1.1 names no test that compares the hash before and after the change takes in a base edit, so the independence of the hash from line numbers goes unproven. |
| R-8 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A binary file and a file of the change"],"**THEN** neither row holds a patch hash"] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | The rule that a binary file and a file under the change root get no patch hash has no planned test: task 1.1 only says to record a hash for each file outside the change root. |
| R-9 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D5: the change directory keeps the content rule"],"A plan record and `openspec_review_check.py` compare only these files, so they stay as they are."] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | A `patch` column changes the shared table writer, which the plan merge of the prerequisite change also calls with rows that have no patch. The design names neither that writer nor the second caller. |
| R-10 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/openspec-review/spec.md","Requirement: A patch keeps a file current after the change lands"],"The current commit adds no patch to the file against its merge base."] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | The after-landing rule never requires the current commit to descend from the landing commit. A checkout older than the landing commit adds no patch, so the rule accepts it although it lacks the change. |
| R-11 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D3: the record itself names the landing commit"],"The gate takes the newest of those commits whose `review.md` holds the line."] | fixed | 758d41d183176348fe38837910add89a1acc9d4d | 1 |  |  | D3 confirms the landing commit by looking for a text line, while the gate already reads the head of a record with read_frontmatter(). Neither D3 nor Reuse names that reader. |
