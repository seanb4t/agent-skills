---
name: openspec-review
description: Review an OpenSpec change with single-purpose review agents, with three plan reviewers in one plan pass and one verify agent that grades the implementation by evidence. The controller runs the tests first, checks the JSON handoffs, merges the findings and writes review.md with a verdict into the change directory. It runs in the main session, never as an agent. Use when the operator runs /sb-agent-skills:openspec-review <change> [plan|implementation] or $sb-agent-skills:openspec-review, and when the spec-driven-reviewed schema's apply instruction calls for it. The operator can also say "review the change", "run the plan review" or "run the implementation review".
---

# OpenSpec review

You are the controller. You start the review agents, you run the tests, you
run the scripts, and you fix nothing. Every quote and every verdict in
`review.md` comes from a checked envelope or from a verification run you
made. You read no agent transcript.

If the `house-rules` skill is present, run its recall check first and
print any `ENGRAM_UNAVAILABLE` banner. Without it, say that the recall
step was skipped and go on.

Set `skill_dir` to the absolute directory of this skill and `plugin_root`
to the absolute plugin directory. In Claude Code use `${CLAUDE_SKILL_DIR}`
and `${CLAUDE_PLUGIN_ROOT}`. In Codex use the directory of the loaded
`SKILL.md` and go up two directories for the plugin. Stop if the path is
unknown. Use the resolved paths in each shell call from the repository root.
Run each script through `"$plugin_root/scripts/run-script"`. If the launcher
cannot lock the uv cache, use a private writable `UV_CACHE_DIR` outside
the checkout for all calls. Prepare that cache separately if necessary.
Never elevate the directory probe or a reviewer.

## Lifecycle

A change goes through twelve stages, in this order:

1. The exploration: before the proposal, `/sb-agent-skills:explore` writes a
   record, and the change adopts it as `explore.md`. A small change gets the
   short form, and only the operator skips it. With no usable `explore.md`, the
   spec check of stage 3 fails.
2. The clarify step: before the specs, the author records the ask as `goal`
   in `.openspec.yaml` and answers up to five questions in `clarify.md`.
   OpenSpec blocks `specs` and `design` until `clarify.md` exists.
3. The spec check: the prior step of a plan round runs `spec_check.py`. A
   failure is a `ctl-spec` `blocker`, and no plan agent starts.
4. The plan pass or its skip: one pass of the three plan agents, steps 1
   to 6. A small change skips it, and the merge records `plan: skipped`.
5. Decide: step 7.
6. The `blocker` fixes: the author commits each fix, with `/opsx:update`
   for the artifacts or `/opsx:apply` for the code. In the plan phase the
   next round is a check: no agent starts, and `spec_check.py` alone checks
   the fixed artifacts.
7. Record: step 8.
8. The implementation: `/opsx:apply`, which ticks a task only after its
   `Verify with` command exits 0 and the document of each of its read checks
   makes its statement, then `/sb-agent-skills:suite-review` on the branch with
   its fixes committed.
9. The test runs: step 5, before the agent.
10. The verify pass: `osr-verify` grades every requirement, steps 1 to 6,
    then Decide and Record again.
11. The verify retries: after the `blocker` fixes are committed, `osr-verify`
    grades again only what failed, at most twice. With nothing below `MET`, the
    next round is a pass.
12. The archive gate, or the escalation: after a round with no open `blocker`
    and no `not graded` requirement, `/opsx:archive`. After the second failed retry the merge
    escalates to the operator, who picks whether the spec, the code or the
    test is wrong. If a commit changes a reviewed file after the approval, the
    gate stops, and the next round is a narrow round or a pass.

## 1. Resolve the change and the phase

Use the change name from the arguments. Without one, infer it from the
conversation. If `openspec list --json` shows one active change, select
it. Otherwise ask.

Use the phase from the arguments. Without one, run:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" phase --base <default-branch> --repo-root <repository root>
```

If the diff from the default branch touches a path outside `openspec/`,
it prints `implementation`. Otherwise it prints `plan`. Announce the
change and the phase in one line.

## 2. Prepare the handoff directory

Set `head` to `git rev-parse HEAD`. Set `round` to the `round` of the
change's `review.md` plus one, or 1 without that file or that key.
In Codex run the following command with normal session permissions. Use
its output as the handoff directory for this round. It creates a fresh
private directory outside the checkout and tests writing and removing a
file. On failure, stop before dispatch. Show the path and tell the operator
to select a writable temporary directory outside the checkout. Keep the
directory from a successful run for any repair in this round.

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/codex_review.py" prepare
```

In Claude Code create
`<scratchpad>/handoff/review-<change>-<phase>-r<round>/`. The scratchpad
is the session scratchpad directory, else `${TMPDIR:-/tmp}/openspec-review/`.
Each round has its own directory, so an agent finds no envelope of an
earlier round. Write two things there:

- `head.txt` with `head`.
- `prompts/<agent>.txt`, one per agent of the round, with the prompt of
  step 3. The files prove later that no artifact text was sent.

The first round of a phase is a pass, and its agents are the agents of the
phase. In the plan phase a later round is a check: it has no agent and no
prompt file, the prior step runs `spec_check.py` alone, and you go to the
merge (step 6). A second agent pass over a plan needs `--full --reason
<why>`, which the operator asks for.

A small change skips the plan pass. It is small when its delta specs hold at
most 3 added or modified requirements, none removed or renamed, and
`proposal.md` holds no `BREAKING` item. Its first plan round is a check, and
the merge records `plan: skipped`. The prior step reads the size with
`openspec show <change> --type change --json --deltas-only`; when that fails,
the change counts as not small. When the operator asks for the plan agents on
a small change, add `--plan-pass` to the prior step, the file list and the
merge. It starts the one plan pass, and is refused once a pass has run. In the implementation phase a later
round is a retry of `osr-verify`, after the author committed the fixes of
the round before. After a round that asked for no change, it is a narrow round
or a pass, as "A narrow round" below says. A retry with nothing to grade, because
`review.md` holds no requirement below `MET`, is a pass, except after a narrow
round, as "A narrow round" says. That pass starts the count of
retries again. It carries the failed runs that are still live, and no passed one,
and its merge needs a run of each `Verify with` command.

In the implementation phase, run the tests first (step 5, before the
agent), and add `--runs <handoff-dir>/verification-runs.txt` to the prior
step.

After the prompt files exist, run the prior step:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" prior --change-root <change root> --handoff <handoff-dir> \
  --phase <phase> --head <sha> --repo-root <repository root> --base <default-branch>
```

It prints the kind of the round: `round <n>: pass (<reason>)`,
`round <n>: check (<reason>)`, `round <n>: retry (<reason>)` or
`round <n>: narrow (<reason>)`. The reason of a narrow round gives the count of
requirements that it grades and the changed files. In the plan
phase its last line says whether the round starts the plan agents; when it
says `starts no agent`, start none and go to the merge. A pass of the
implementation phase allows two retries. The prior step exits 2 for a retry
in four cases:

- A file of the change is not committed.
- Nothing was committed since the round before.
- The pass or narrow round and its two retries all asked for a change, and the
  delta specs are unchanged: the operator picks whether the spec, the code or the test is
  wrong. A change to the delta specs starts a new pass, and so does
  `--full --reason <why>`.
- The head of the round before is no commit.

Commit first, then run the round.

In a round that starts agents, the prior step also exits 2 if
`prompts/<agent>.txt` of one of them is absent or has no value for its
`phase:`, `change root:` or `head:` line. The hand-back gate reads that file
by its exact name, so it cannot test the envelope of such an agent. The
message names each file to correct. Give the file its right name or write the
line, then run the prior step again. Start no agent before it exits 0.

If the operator asks for a new pass, add
`--full --reason <why>` here, in the file list and in the merge. The prior
step writes `<handoff-dir>/prior.json` with the ledger rows of earlier
rounds. It adds these lines to each prompt file:

- a `kind:` line
- the uncommitted line, while files of the change are not committed
- a `diff-hunks.txt:` line
- a `verification-runs.txt:` line, in the implementation phase
- a `retry requirements:` and a `retry rows:` line, in a retry or a narrow
  round
- a `changed files:` line, in a narrow round that replaces no round
- an `unnamed files:` line, in a round that reads documentation pages for no
  requirement
- a `verify batch:` and a `verify requirements:` line, in each batch prompt
  of a verify round with more than one batch
- an `instructions:` line, in a round that starts agents
- a `prior: <path>` line

If it exits
2, it names the action rows of the latest round that have no disposition.
Stop the round and show the operator those ids: decide them first (step 7).

In the plan phase the prior step then runs `spec_check.py` on the change and
writes its failure lines to `<handoff-dir>/spec-check.txt`. It prints
`spec check: clean`, or `spec check: <n> failures` with each line. With a
failure, start no agent and write no `diff-files.txt`: go to the merge
(step 6), which makes each line a `ctl-spec` `blocker`. Show the operator the
lines. The author fixes the artifacts, and the next round runs the script
again. If `spec_check.py` cannot read the change, the prior step exits 2 and
says why.

In a check round, the script also reads the `## Intent` table of `review.md`.
If a row names a task that holds no read check, the round fails with a line
of the rule `intent`. The author puts the read check back, or the operator
asks for a new pass with `--full --reason <why>`, which writes the table
again. The script skips a row of `What Changes` whose item is no longer in
`proposal.md`.

In a round that starts agents, the prior step runs `openspec instructions
<artifact> --change <change> --json` and writes the output to
`<handoff-dir>/instructions/<artifact>.json`: in a plan pass with
`spec check: clean`, one file for each planning artifact, and in the
implementation phase `apply.json`, whose `contextFiles` and `tasks` are what
`osr-verify` reads. The plan agents judge each artifact against its file and
ask for nothing past it. An artifact whose command fails is printed as
`instructions gap:`, and the merge records it in the round's decision. Show
the operator the gap and start the agents anyway.

Then write `diff-files.txt` and `diff-hunks.txt` after the prior step, with
the same arguments:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" files --change-root <change root> \
  --phase <phase> --head <sha> --repo-root <repository root> --base <default-branch> --handoff <handoff-dir>
```

`diff-files.txt` lists the files that differ from the merge base with the
default branch. `diff-hunks.txt` holds one `<path> <new start> <count>`
line per changed range of those files, and `<path> 0 0` for a deleted
file.

### A narrow round

A narrow round follows an approval when a later commit changed a reviewed file.
A file changed when its content is not the reviewed one and no recorded patch
keeps it current. The prior step and the archive gate use the same function for
that, so a base edit to other lines of a file changes nothing. `osr-verify`
grades only these requirements:

- each one whose evidence, or a test of whose matrix rows, names a changed file.
  A file that the change never edited counts too, and so does a new file mode
- each one whose grade is not `MET`
- each one that shares a scenario name with a requirement of the round

A changed documentation page (`.md`, `.mdx`, `.rst` or `.adoc`) that no
requirement names adds no requirement. The `unnamed files:` line names it, and
`osr-verify` reads the whole page. So a round can grade no requirement. A
`SKILL.md` or another prompt text counts as such a page. A page of the change
directory does not, and neither does a deleted page. If `verify` then reports
`partial` or `blocked`, its `ctl-lens` row is a `blocker`. A rerun of the round,
and a retry after it, read the pages that changed since the round before it.

The merge keeps the grades and the matrix rows of the others. They rest on the
tests, so in a narrow round you run each `Verify with` command and each test of
the coverage matrix again (step 5).

The prior step chooses the kind, and you never choose it yourself. In each of
these cases the round after an approval is a pass, and its line gives the
reason:

- The delta specs changed, or the text of another file of the change directory
  changed. A checkbox mark of `tasks.md` does not count.
- A file of the change directory is not committed.
- A file is new, or no requirement names a changed file that is no such page.
  A code, test, configuration or `.txt` file therefore gets a pass.
- No reviewed file changed, and a requirement is not graded, `verify` was not
  `ok` or a run failed.
- `review.md` holds no `## Reviewed files` table, or the file list against
  `--base` misses one of its files. After a squash merge, give `--base` the
  commit before the one that landed.
- The head of the round before is no commit of this repository.
- Two narrow rounds ran since the latest pass.

If no reviewed file changed since an approval, each requirement has a grade,
`verify` was `ok` and no run failed, the prior step exits 2: no round is needed,
because the archive gate reads the record that exists. `--full --reason <why>`
still starts a pass.

If a narrow round asks for a change, the next round is a retry, or a pass when no
requirement is below `MET`. With no requirement below `MET`, the round stays a
retry that grades nothing when the files that changed since are only such pages.
Two retries are allowed after a narrow round. `--full --reason <why>` still starts a pass.

If `osr-verify` was `partial` in an earlier round, its `ctl-lens` row stays open
in a narrow round and in its retries, so the verdict is at most
`approve-with-notes`. Only a pass reads that gap again. The operator can also
accept the row.

The round trusts the grades in `review.md`. If another person committed that file
and you did not run its rounds, start with `--full --reason <why>`.

## 3. Start the agents

The agents of a pass come from the `phases` object of
`scripts/review_handoff_schema.json`, by phase. The agents of a later round
come from its `later_rounds` object, by phase: no agent in a plan check,
and `osr-verify` alone in an implementation retry or narrow round.
Read both objects. This file does not repeat them.

In Codex, after the prior step, file list and controller tests, run this
once just before dispatch. Use the phase and kind that the prior step gave.

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/codex_review.py" start "<handoff-dir>" --phase <phase> --kind <kind>
```

It checks the required personal roles, refuses a duplicate in the project
and saves the checkout state. Keep the digest it prints in the controller
session. Never take a digest from a reviewer or a handoff file. Stop on
failure. For a missing or invalid role, show the copy instruction with
both paths and the restart step. Never overwrite a registration. Report
model and effort warnings.
Use the bare names `osr-plan-approach`, `osr-plan-fit`, `osr-plan-edges`
and `osr-verify` in Codex. The reviewers inherit your permissions.
In Claude Code start the agents in one message as `sb-agent-skills:osr-<name>`.

In the implementation phase the prior step prints one `verify batch <k>:` line per
batch. With more than one batch, it replaces `prompts/osr-verify.txt` with
`prompts/osr-verify-<k>.txt`, one per batch, and keeps the original as
`prompts/osr-verify.base`. In Claude Code start one `sb-agent-skills:osr-verify` for each
`prompts/osr-verify-<k>.txt`, in the same message, each with the text of
its file. In Codex start only as many roles as there are free slots. Queue
the rest in order. When a role ends, release its slot and start the next
one. Send each reviewer only its own prompt file's contents.
For `osr-verify.txt` require `osr-verify.json`. Only numbered prompts
require numbered reports, one per batch.
After all reviewers finish and after any repair,
run the comparison below before any more tests or a merge. On a difference
or read error, report it and stop. Never restore files.

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/codex_review.py" compare "<handoff-dir>" --digest "<digest>"
```

Each prompt holds exactly these lines, and nothing else:

```
phase: <plan|implementation>
change root: <absolute change root>
repository root: <absolute repository root>
handoff directory: <absolute handoff directory>
head: <sha>
diff-files.txt: <absolute path>
now: <RFC 3339 UTC, from `date -u +%Y-%m-%dT%H:%M:%SZ`>
fit rulebook: <absolute path of $skill_dir/references/fit-lens.md for osr-plan-fit only>
fit rules: <absolute path of the repository rows, when config.yaml context names them>
kind: <pass|retry|narrow, added by the prior command>
The change artifacts are uncommitted: read them with the Read tool, not git show.
diff-hunks.txt: <absolute path, added by the prior command>
verification-runs.txt: <absolute path and the count of failed runs, added by the prior command in the implementation phase>
retry requirements: <the requirements that the round grades, added by the prior command in a retry or a narrow round>
changed files: <the changed files, added by the prior command in a narrow round that replaces no round>
verify batch: <the batch number, added by the prior command in a batch prompt>
verify requirements: <the requirements of the batch, added by the prior command in a batch prompt>
retry rows: <the fixed rows to check, added by the prior command in a retry or a narrow round>
instructions: <absolute path of the instructions directory, added by the prior command>
prior: <absolute path of prior.json, added by the prior command>
```

Write the lines up to `fit rules`. The prior step refuses a fit prompt
without an absolute `fit rulebook:` path to a file. It adds the other
lines, and only the ones that apply. If the repository's
`openspec/config.yaml` `context` has no library rows, drop the
`fit rules` line. No artifact text and no diff text go in a prompt.
Run the `date` command once and give every agent the same `now:` value.
An agent has no clock, and it copies the value into `generated_at`.

An agent type registers at session start. If the agent files were applied
after this session started, the type is not registered. Stop and ask the
operator to start a new session. Stop on a dispatch failure or an ambiguous
registration. Never substitute a general-purpose agent.

### A deep pass

Run a deep pass only when the operator gives `--deep`. Without it, start no
`sb-agent-skills:second-opinion` run. A deep pass belongs to a pass, never to a check, a
retry or a narrow round, and starts after the agents of the pass, once their envelopes pass
step 4. It is one read-only `sb-agent-skills:second-opinion` cycle. In Claude Code set
`harness=claude` and `reader=codex`. In Codex set `harness=codex` and
`reader=claude`. Use only the other model family.

```bash
R="$plugin_root/scripts/run-script"
W="$plugin_root/skills/second-opinion/scripts/second_reader.py"
"$R" "$W" preflight --reader "$reader"
"$R" "$W" run --reader "$reader" --focus-file <handoff-dir>/deep-focus.md \
  --doc <artifact> ...            # the plan phase: each artifact of the change
"$R" "$W" run --reader "$reader" --focus-file <handoff-dir>/deep-focus.md \
  --base <default-branch>         # the implementation phase: the diff
```

Write `deep-focus.md` first, from facts and paths only: the change, the
phase, the `goal` of `.openspec.yaml`, and the rules the merge holds the
pass to. In both phases, an edge case outside the scenarios and
`## Not covered` is minor, unless a stated requirement or scenario gives a
wrong result on it, and an edge case that `## Not covered` lists gets no
finding. In the plan phase: a blocker quotes the line of `proposal.md`,
`clarify.md`, a delta spec or `.openspec.yaml` that it breaks, and the pass
reports at most 10 findings. In the implementation phase: judge the code and
the tests against the delta specs and the ask, and report only defects. Each
finding cites a path and a line.

The last line of the run names the cycle directory. Turn its report into
an envelope:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" deep <cycle dir>/cycle-<n>.json --harness "$harness" \
  --handoff <handoff-dir> --change-root <change root> --phase <phase> --head <sha> --repo-root <repository root>
```

It writes `osr-second-opinion.json` under the rules of the phase agents,
and puts what those rules leave out in its notes. It refuses an incomplete
cycle or a reader or model outside the expected family. When the run or the command
fails, tell the operator in one line and merge without the deep pass. Then
check the envelope in step 4 like the others. A second deep pass on the
same branch is the next `sb-agent-skills:second-opinion` cycle, which first asks for the
triage of the findings of the cycle before.

## 4. Check every envelope

For each agent of the round, run the checker on its envelope. A single
verify prompt needs `osr-verify.json`. A numbered verify
batch `k` wrote `osr-verify-<k>.json`, so run it on each of those files:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/handoff_check.py" "<handoff-dir>/osr-<lens>.json" --change-root "<change root>" \
  --expect-change "<change>" --expect-phase <phase> --expect-head <sha> --prior "<handoff-dir>/prior.json"
```

In Codex derive every expected path from the prompt and its batch number.
Never trust a returned path or transcript. Exit 3 means an unreadable prior
record. Stop and correct the controller input. For exit 1 or 2, including
a missing file, give that role its assignment and checker diagnostics once.
Compare the checkout again and repeat the check. If it still fails, stop
without merging or writing a review. Do not restart a reviewer for a
failed second opinion. Follow the deep pass failure rule instead.
A valid partial report needs no repair.
Only in a round with numbered prompts, after all numbered reports pass,
move a stray `osr-verify.json` outside
the handoff directory to another private directory for inspection.

In Claude Code the hand-back gate of the plugin already ran the same checker on each
envelope at hand-back. It sent an agent with a failing envelope back once.
It reads the phase, the change root and the head from
`prompts/<agent>.txt`, which the prior step made sure of.
This step still runs, because the gate passes what it cannot test.

An agent that reached its turn limit left the last envelope it wrote, with
`status: partial` and its unchecked items in `gaps`. Do not resume it: the
merge reports the partial agent in `## Incomplete lenses`, and the verdict
cannot be `approve`. A retry, a narrow round or a `--full` pass reruns it, and its `ctl-lens`
row needs no disposition first. The prior step lets the row through, and the
merge resolves it when the lens returns `ok`, but not in a narrow round that
came later. A partial `osr-verify` also
leaves `ctl-absent` and `ctl-ungraded` rows. They need no disposition before
a verify pass, a retry or a narrow round either. The merge resolves each one that it does not
raise again, and its basis says why.

In a retry or a narrow round, a `ctl-ungraded` row is a `blocker`, because such a
round must grade each requirement that its prompt names. `decide` recommends `fix` for it, but there is nothing to commit.
Do not triage the row, and do not commit. Start `osr-verify` again once at the
same head, then merge the new envelope, which replaces the round. If a
`ctl-ungraded` `blocker` is still open after that, stop and report it to the
operator. The same holds for the last retry: if its only open `blocker` rows are
`ctl-ungraded` rows, the merge does not escalate.

In Claude Code, if one fails, restart that agent once with the checker output appended
to its prompt. If it fails again, leave the envelope out. The merge then
refuses, and that refusal is the review's result.

The merge also refuses an `ok` `osr-verify` envelope that grades no entry for
a requirement it should grade, or in a retry or a narrow round grades one it
should not: every ADDED and MODIFIED requirement in a pass, and the
`retry requirements` in the other two. After this refusal, restart the agent once with one more prompt line.
In Codex stop if the agent already used its one repair.

`The merge refused your requirements entries. Grade each requirement your
instructions name, and no other.` Never append the refusal text, because it
holds requirement headings. Then repeat steps 4 and 5 for the new envelope. A
second refusal is the result of the review.

## 5. Run the tests (implementation phase only)

The tests run twice, and you write every run to
`<handoff-dir>/verification-runs.txt`, one line each: `<exit code> <command>`.

1. Before the agent, so that `osr-verify` reads the results: run the
   `Verify with` command of each task of `tasks.md`. Run no command of a proof
   task: a task under a `## Post-merge` heading runs after the merge. In a retry, also run
   each test of the `## Coverage matrix` of `review.md` with status
   `covered` or `partial`. After a round that asked for no change, run them
   too, because the next round can be a narrow round. The merge of a narrow
   round takes no run of an earlier round. If `--runs` holds no run of a
   `Verify with` command, the merge exits 2 and names the command. Run it, add
   its line to the runs file and merge again.
2. After the agents: read the `matrix` of `osr-verify.json`, or of every
   `osr-verify-<k>.json` of a batched round, take every row
   with status `covered` or `partial` whose test has no run yet, and run it.
   The merge marks a `covered` row whose test has no run `not-run`.

Each row's `covered_by` is a list of items, or, in the `review.md` of an
older version, a text. Handle each item by its form:

| item | what you run |
|---|---|
| `file` and `test` | that one test at `head`, with the repository's one-test command for its runner. For pytest, `<file>::<Class>::<test>`. A bare name needs the whole function, and a case such as `test_a[x]` needs the case or the whole function |
| `file` alone | the whole file |
| `run` | nothing: the number is the line of a run that the file already holds |
| `command`, in `review.md` | that command again, exactly as written |
| `task` | nothing: a proof task runs after the merge |

Run each test alone: the row passes only when each item has a run. The
commands come from the `context` field of `openspec/config.yaml`
(`apply.json` holds it). Without them, ask once and record the answer in the
review's `## Verification runs`.

A `run` item names a line number. So once an agent started, only add lines at
the end of `verification-runs.txt`. Never change, move or remove a line: the
number would then name another run.

A run that collects no test is a failed run, whatever its exit code:
`python -m unittest -k <name>` exits 0 after running nothing, and pytest
exits 5. Read the runner's output. If it ran no test, write exit code 1
for that line. If a row cites a test name that its file does not define,
the merge marks that row `not-run` on its own.

You are the only test runner. No agent runs a test.

## 6. Merge and report

In Codex, if reviewers ran, chain the final comparison and the merge in
one shell command. In Claude Code and in a round without agents, omit the
first line and run the merge alone. Quote each path when you substitute it.

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/codex_review.py" compare "<handoff-dir>" --digest "<digest>" && \
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" merge <handoff-dir> \
  --change-root <change root> --phase <phase> --head <sha> --repo-root <repository root> \
  --base <default-branch> --runs <handoff-dir>/verification-runs.txt
```

Omit `--runs` in the plan phase. If the prior step had `--full --reason
<why>`, add it here too. The merge also writes `## Reviewed files`, a table
of each reviewed file with a hash of its content. In the plan phase, the
table holds the files of the change directory at the head. If a file of the
change is not committed, the plan merge writes no table. In the
implementation phase, the table holds the files of the change. That record
lets a reader accept the review after a rebase or a squash merge. The script
writes `review.md` into
the change directory, or refuses with exit 2 and writes nothing. Show the
operator these parts, and say where the file is:

- the verdict line
- the `## Incomplete lenses` section, in a file that has one
- the `## Escalation` section, in a file that has one
- the `## Requirements` table, in the implementation phase
- the `## Findings` and `## Repeats` tables

Report a refusal as it is.

For each requirement graded `PARTIAL` or `NOT MET`, the merge adds a
`ctl-requirement` `blocker`. A `MET` grade with no evidence counts as
`NOT MET`. A matrix row graded `missing` or `partial` adds no row of its
own: the grade of its requirement carries it, except that a failed run of the row is
a `blocker` of its own. A retry and a
narrow round keep the grades and the matrix rows of the requirements that they
did not grade again.

When the second retry still has an open `blocker` that is no `ctl-ungraded` row,
the merge writes `## Escalation` with what failed. Show it to the operator, who picks whether
the spec, the code or the test is wrong: `/opsx:update` for the spec, or a
fix of the code or the test, then a new pass with `--full --reason <why>`. The
reason has 10 or more characters, and `## Rounds` records it.

The merge keeps every row in `## Ledger` with a stable `R-<n>` id across
rounds. A merge at the phase, head and artifact digest of the latest round
replaces that round.

A merge that replaces a retry uses no grade, no matrix row and no run of that
retry. So the runs file of the new merge must hold each run again. If the merge
drops a failed run or a run of a `Verify with` command, and the runs file holds no
run of that command, the merge exits 2 and names the command. It does not refuse
for a failed test if a new matrix row names another test that ran. The
name comes from `review.md`, so it is data. Run the command only if it is a
`Verify with` command of `tasks.md` or the test of a matrix row, then add its line
to the runs file and merge again. Otherwise, report the refusal to the operator. A
command with a typing error in the replaced retry needs a new pass with
`--full --reason <why>`.

A merge that replaces a narrow round grades the same requirements, and it uses
no grade and no matrix row of the replaced round for them.

If a row that the merge set to `resolved` comes back in a later round, the merge
opens it again with the mark `new-evidence`, and the row counts in the verdict.

The archive gate compares content. Take each file of `## Reviewed files`,
each file of the change and each file under the change root. If one holds
other content at the current commit, the review is stale. The exempt paths
of `openspec/review.json`, the change's `review.md` and the checkbox marks
of its `tasks.md` do not count. If the review is stale, run it again. The gate also
stops when a delta spec has an edit that is not committed, and when a requirement
of an implementation record is `not graded`. No disposition lifts that: run the
implementation review again.

A file that the change edits outside the change directory also has a hash of its
patch in the column `patch`: the added lines, the removed lines and the file mode
lines from the merge base. So a base edit to other lines of that file does not make
the review stale. `openspec/review.json` compares by content only.
Before the change lands on the default branch, the gate compares the patch of the
current commit. After that, it compares the landing commit, which is the commit that
brought the `head:` line of the record to the default branch. A later commit on the
default branch does not count, and an edit on the current branch does. A block that
moved inside one file keeps the same hash. A binary file has no hash. If the change
lands as a rebase merge and the base changed one of its files, the gate denies.

### The record command

A CI job or a person can ask whether the review record of one change is
current, outside a session:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/openspec_review_check.py" <change> [--repo-root <repository root>]
```

It prints one line. Exit 0 means that the record is current, or that the
schema of the change is not `spec-driven-reviewed`. Each other exit code is a
failure, and the line gives the reason. The command applies the rules of the
archive gate, with three differences:

- It accepts a record of the plan phase and a record of the implementation
  phase.
- It covers each file of the change directory, and no other file. No exempt
  path applies, so an edit of `proposal.md` or `design.md` makes the record
  stale in both phases.
- It reads commits only. It does not look at an edit that is not committed.

The command reads the file `review.md`. It cannot tell that review agents
wrote it.

Do not fix what the review found. A `changes-requested` verdict sends the
author to `/opsx:update` for the artifacts or `/opsx:apply` for the code.

## 7. Decide

In the plan phase, show the operator the `## Questions` of `review.md`
first: `decide` prints each as `question <agent>: <text>`. A plan agent
asks at most two, and only what changes the built behaviour and what no
artifact answers. The answers go into `clarify.md`. Then show the
`## Intent` table, which maps each part of the ask to its requirements, or
to the tasks whose read checks carry it.

Show each open row of the latest round with its `judge` cell and one
recommended action, fix, log or none. Name the rule that gave the action.
`decide` prints both for every open row:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" decide --change-root <change root>
```

| severity | recommendation |
|---|---|
| `blocker` | fix |
| `should-fix` | fix when its consequence is `wrong-behaviour` or `unmet-requirement`, else log. A `judge` cell that flags `severity? suggestion` gives log. |
| `suggestion` | log, into the review's one follow-up issue |
| `note` | none |

A fix is a commit the author makes now. A log is a `deferred` row in the
one follow-up issue that Record opens. None leaves the row as it is. Only a
`blocker` fix leads to a new pass. A `should-fix` fix is committed and
recorded, and no new pass starts for it.

The `judge` cell holds the flags of the judge, for example
`scope? beyond-scope 0.81`. A flag is advice. The `severity? suggestion`
exception is the one place where a flag changes a recommendation. A flag
never changes a severity, a scope or the verdict.

Ask the operator to accept or change each recommendation. Run no triage
command before the operator answers. Ask once for the ticket target of the
follow-up issue: `gh` (a GitHub issue) or `beads` (a bead). Never choose it
yourself.

When the operator changes a recommendation, record that row by hand:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" triage <R-id>... <disposition> --change-root <change root> --repo-root <repository root> \
  [--evidence <R-id>] [--reason <text>] [--ticket gh|beads|none]
```

- `duplicate` takes `--evidence <R-id>`, the row it repeats. That row must hold:
  `## Findings` lists it, or it is `accepted`, `deferred` or `refuted`. A merge
  opens a duplicate again when it sees the finding and its target no longer holds.
- `refuted`, `accepted` and `deferred` take `--reason`. Triage refuses a
  reason that is too short. `accepted` and `deferred` take `--ticket`, and
  `deferred` needs `gh` or `beads`.

One command takes one or more row ids. It opens one ticket for all of its
rows, and the body of the ticket lists every row. To accept every open row
with one reason, run `triage --accept-open --reason <text> --ticket <target>`.
Add `--severity <word>` to accept only the open rows of that severity.
Triage recomputes the verdict and keeps the round. A closed `blocker` gets
`operator override`. If a ticket fails, triage records nothing. Run the
same command again after the fault clears.

The rows with the action fix wait for their fix commits.

## 8. Record

After the author commits the fix of a row, record it:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" triage <R-id>... fixed --evidence <commit> --change-root <change root> --repo-root <repository root>
```

Run it only after the fix commit exists, because `--evidence` must name
that commit. One command records every row that one commit fixes.

Then log the rest with one command, with no operator step for each row:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" triage --defer-open --ticket gh|beads --change-root <change root> --repo-root <repository root> [--reason <text>]
```

`--defer-open` gives `deferred` to every open row that `decide` logs, and
opens one follow-up issue that lists them all. Run it once. With no such
row it prints `no open rows` and opens nothing. If the issue fails, it
records nothing. Run it again after the fault clears.

If a `blocker` was fixed, start the next round at step 1. In the plan
phase it is a check, and in the implementation phase a retry, which grades
again the requirements below `MET` and checks the rows fixed since the round
before. With no requirement below `MET`, it is a pass, or the small retry of
"A narrow round".

After a plan round with no open `blocker`, recommend the implementation:
`/opsx:apply`, then the implementation phase of this review. After an
implementation round with no open `blocker`, recommend the archive gate. With a
`not graded` requirement the gate refuses, so recommend a verify pass then. Never
recommend a second pass. The operator can ask for one with
`--full --reason <why>`.

## 9. After the merge

A task under a `## Post-merge` heading of `tasks.md` is a proof task. The
change owes its proof, and the archive gate asks for it. When `review.md` has a
`## Post-merge proofs` table and the change is on the default branch:

1. Run `git fetch origin`, then check out the default branch at its newest
   commit. A commit of the change branch does not count.
2. Run the `Verify with` command of each proof task, and write one
   `<exit code> <command>` line for each run to a runs file. A command must be
   one that tests for the change itself, so that it fails on a system that does
   not hold the change.
3. Record the runs:

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_merge.py" proof --change-root <change root> \
  --repo-root <repository root> --runs <runs file>
```

It writes each command, exit code and commit into the table. It starts no
agent. A task with no line stays empty, and a later run replaces a failed one.
If a command is wrong, correct it in `tasks.md` and merge the correction through
a pull request. Then start this step again, with the new command. `proof` refuses
a commit that the default branch does not hold. The table keeps the reviewed
command beside the one that ran, and `proof` says when the two differ.
Commit `review.md` through a pull request, then archive.
