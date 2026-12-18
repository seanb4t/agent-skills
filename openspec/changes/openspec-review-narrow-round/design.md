# Design

## Context

`round_plan` in `openspec_review_lib.py` gives each round its kind. After an approval it always gives a pass. A retry already grades a list of requirements and keeps the rest, so most of the parts exist. A retry starts from a round that failed, so its rules trust old results more than a round after an approval can.

`## Reviewed files` records the content of each file of the change. The archive gate compares this table with the present commit to call a review stale.

## Goals / Non-Goals

**Goals:**

- One late commit costs the grading of the requirements that it touches.
- A grade from before the commit never stands for a requirement that the round must grade.

**Non-Goals:**

- A full map from a requirement to each file that it depends on. The evidence of `osr-verify` is a sample, and the operator accepted that (A1 of `explore.md`).
- Fewer test runs. The agents are the cost that this change removes.

## Decisions

### D1: `narrow` is a kind of its own

`## Rounds` gets the kind `narrow`, and `KNOWN_KINDS` holds it. `verify_run` ends at a pass or at a narrow round, so the count of retries starts again at a narrow round. `round_plan` also treats `narrow` as it treats a pass in its two rules about a rerun: a merge at the same head replaces the round, and a fix that is recorded but not committed refuses the round. `round_agents` already gives each later implementation round `osr-verify` alone, so the handoff schema keeps its keys.

The other choice was a form of `retry`. It uses up the retries of the next failure, and one word then means both "what failed" and "what changed".

`round_lines` refuses a kind that it does not know. So a plugin without this change exits 2 on such a `review.md` and names the kind. It skips no check, and the archive gate does not call `round_lines`.

### D2: The changed files come from `## Reviewed files`

The plan of the round compares the recorded content of each row with the content at the head, as `content_changes` of the gate does. This needs no base. The base is needed only to find a new file: `covered_files` lists the files of the change at the head, and a file with no row is new.

After a squash merge, the list against the default branch is empty. So each recorded file outside the change directory must be in the list of `change_files`. If one is not there, the round is a pass. A file that the author set back to the content of the base also leaves the list, so it gives a pass too. `openspec/review.json` is in each table, even in a change that does not touch it, so this rule leaves it out.

The table alone misses two changes: a new file mode, and a file that a requirement cites but the change never edited, which a merge of the default branch can change. So the plan also lists the files that differ between the head of the last round and the present head. A file of this list counts if the table holds it. Another file counts if a requirement names it and a file of the table changed too. The old head can be gone, for example in a new clone after a rebase. Then nothing shows these two changes, and the round is a pass.

The other choice was this list alone. It holds each file that a merge of the default branch brought in, so most of it says nothing about the change.

### D3: The rules run in one order, and each one gives a reason

After an approval with the same delta specs, the first rule that holds makes the round a pass:

1. Two narrow rounds ran since the latest pass.
2. A file of the change directory is not committed.
3. `## Reviewed files` is absent or does not parse, or git cannot list the files of the change.
4. The list against the base misses a recorded file outside the change directory.
5. A file is new.
6. A file of the change directory changed. `tasks.md` compares as `comparable_tasks` gives it, so a checkbox mark is no change.
7. The head of the latest round is no commit of the repository.
8. No file of the table changed.
9. A changed file is named by no requirement. One such file is enough, whatever the other files are and whatever the grades are.

`--full` comes before all of these rules, as in each other round. If no rule holds, the round is narrow. Rules 4 to 9 compare committed content only. A file name with a line break goes into the line as its `repr`, so it cannot start a line of its own. The reason goes into the line that the prior step, the file list and the merge already print, for example `round 4: narrow (grades 2 of 14 requirements, changed: tests/test_a.py)`.

### D4: What a narrow round grades

These requirements are in the round:

- A requirement whose `evidence` cell names a changed file.
- A requirement with a matrix row that names a changed file in `covered by`.
- A requirement whose grade is not `MET`.
- A requirement that shares a scenario name with a requirement of the round.

The last rule repeats until it adds nothing. A matrix row names no requirement, so with this rule each old row belongs either to the round or to the rest, and the merge needs none of the matching that a retry does for a shared name.

If the whole path of a file stands in a cell, the cell names the file. So `a/b.py` does not match in `x/a/b.py`. A character before or after the path that can belong to a path stops the match, so `a/b.pyi` does not count, and `a/b.py:12` and `a/b.py: Class.test` do. The match must be exact, because a wrong match hides a file from rule 9. A path with a leading `./` counts. The quoted line of an evidence item does not count, because it can mention any file. The table holds paths from the top of the git repository, and a cell holds paths from the repository root of the review. So the compare first takes the path from that root. A file outside that root has no such path, so no requirement names it.

The plan carries the names, so the prior step, the join of the batches and the merge use one list. In a rerun, `review.md` already holds the content of the present head, so nothing looks changed. The list then comes from the `round` cell, as in a rerun of a retry: each requirement that the replaced round graded, and each one whose grade is not `MET`.

### D5: The merge drops old results of the round first

For a requirement of the round, the merge keeps neither the old grade nor the old matrix rows. If the envelope leaves the requirement out, it becomes `not graded`, and its `ctl-ungraded` row is a `blocker`, as in a retry. A retry keeps the old grade in this case, which is safe there because that grade is a failure. In a narrow round it is `MET` from before the commit.

### D6: A narrow round carries no test run

A retry carries the passed runs of earlier rounds. A narrow round must not, because the runs are what finds a requirement that the file map missed. So the merge takes only `--runs`. A kept matrix row with no new run becomes `not-run`, and the verdict cannot be `approve`.

No row stands for a `Verify with` command. If `--runs` does not hold one, the merge refuses. It leaves out the commands of proof tasks, which run after the merge. The reader of `--runs` hides each command that looks like a secret behind one marker. So the compare reads the runs file with no filter, and only the message goes through it. A task can name the phrase `Verify with` in backticks, and the parser of the commands skips such a phrase.

### D7: The prompt says what to grade

The prompt has the line `kind: narrow`. It names the requirements in the line `retry requirements:` and the fixed rows in `retry rows:`, as a retry does, because the batch prompts and the checks of the prompt already know both keys. A new line `changed files:` names the changed files. It is absent in a rerun, where the files are no longer known. `PROMPT_KEYS` holds its key, so a second run of the prior step removes the old line.

`osr-verify` grades each named requirement as a pass does. An approval can leave notes that the author then fixed, so the agent also checks the fixed rows. It raises a new finding only in a changed file or when the finding changes a grade. `agents/bodies/osr-common.md` lists the kinds of a round, so it changes too.

In a round with several batches, batch 1 also reads each fixed row that belongs to no requirement of any batch. Without this rule no agent reads the fixed row of a requirement outside the round, and the merge closes it as `resolved`. A retry had the same gap, and one text covers both.

### D8: The gap of an earlier agent stays open

A `partial` `osr-verify` leaves a `ctl-lens` row, which the next `ok` round closes. An `ok` narrow round read a part of the change only. So the merge raises an open row of `verify` again if the row is older than the narrow round, and the same holds for the retries after that round. The verdict stays at `approve-with-notes` until a pass reads the gap or the operator accepts the row.

The other choice was a pass after each `partial` round. It costs the full grading for one late commit, which this change removes.

## Risks / Trade-offs

- [The commit breaks a requirement that names none of the changed files, and no test fails] → The requirement keeps `MET` until the next pass, after two narrow rounds at most. The operator accepted this.
- [A central file is in the evidence of most requirements] → The round grades most of them, and costs about as much as a pass.
- [An older plugin reads a narrow round] → It stops with a message until it is upgraded.

## Degraded behavior

The change reads `review.md`, `tasks.md`, the handoff files and the local git repository. It needs no engram, codegraph or GitHub. If git cannot answer, the round is a pass. The scripts run the same way under Claude Code and Codex, and they read no site value.

## Requirement map

| Requirement | Decision |
|---|---|
| A round after an approval grades what changed | D1, D2, D4, D7 |
| A round that cannot be narrow is a pass | D2, D3 |
| Two narrow rounds lead to a pass | D3 |
| A narrow round keeps no old result of what it grades | D4, D5 |
| A narrow round rests on new test runs | D6 |
| A narrow round keeps the gap of an earlier agent open | D8 |
| A narrow round starts a count of retries | D1 |
| A rerun of a narrow round grades the same requirements | D4 |
| An ungraded requirement adds one row | D5 |
| A third failed verify escalates | D1 |
| A lens row does not block the rerun of its lens | D8 |
| A rerun lens row closes after the lens returns ok | D8 |
| The gap rows of a partial verify do not block a verify rerun | D1 |
| A verify batch of a retry reads only its own fixed rows | D7 |

## Reuse

- The choice of the kind follows `round_plan` in `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The compare of the content follows `content_changes` in `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`, and uses `covered_files` and `content_id` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The list of requirements, the batches and the prompt lines follow the retry in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- A narrow round passes its list of requirements to `failed_requirements`, `graded_requirements`, `retry_matrix` and `join_verify`, which a retry uses. It differs from a retry in two points only: it drops the old results of the list (D5), and it skips `carried_runs` and `joined_runs` (D6). No second copy of these functions is written.
- The tests follow `RoundKindTests` and `VerifyTests` in `tests/test_openspec_review.py`.

## Invariants

- I1: A requirement that a narrow round must grade never shows a grade of an earlier round after the merge. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `NarrowTests`, the scenario "A requirement that the agent leaves out".
- I2: A narrow round never approves with a covered matrix row whose test did not run at its head. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `NarrowTests`, the scenario "A kept requirement whose test did not run".
- I3: A new file, a missing file or a changed file that no requirement names never gives a narrow round. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `NarrowTests`, the scenarios of "A round that cannot be narrow is a pass".

## Not covered

- A requirement that depends on a changed file that neither its evidence nor its matrix rows name, when another requirement names that file. The evidence is a sample. The test runs and the limit of two rounds bound the error.
- A requirement that was `MET` before a retry, when the fix commit of that retry changed a file that it names. A retry keeps such a grade today, and the next pass reads it again. A narrow round after that retry sees no change in the file, so the grade stays until the pass after two narrow rounds.
- A file that the archive gate exempts, such as a file under `docs/`. Its change alone makes no review stale. In a round that runs for another reason, it counts as each other file does, so it can give a pass where a narrow round was enough.
- A reviewed file that changed only through a merge of the default branch. It counts as changed, so the round can grade more than the commit of the author touched.
- A `review.md` that another person wrote by hand. A narrow round keeps its `MET` grades, as a retry does today. The skill text tells the controller to start with `--full` if it did not run the earlier rounds.
- A round after the operator refuted the only `blocker`. `## Rounds` still says `changes-requested`, so the next round is a retry, as today, and not a narrow round.
- An edit outside the change directory that is not committed. Each round reads the head, as today.
