# Design

## Context

`suite_review.py plan` reads the changed files with `--no-renames`, so a moved file is a deleted file and an added file, and its whole text counts as new. The judge gets one text with the paths and the added lines of each file, documents too. If that text has more than 20,000 characters, the security lane starts. The quality lane picks a reviewer for each file class. The session starts an agent for the lint script.

`explore.md` holds the measurements behind the limits of this design. See `proposal.md` for the reason of the change.

## Goals / Non-Goals

**Goals:**

- Git, the paths and the count of lines decide what is small or mechanical. Nothing that the branch says about itself counts.
- The plan step does each thing that needs no model.

**Non-Goals:**

- A model that chooses the quality reviewers.
- An estimate that learns from earlier reports.

## Decisions

### D1: Git names the files that only moved

`plan` reads the files from `git diff --merge-base <base> --raw -M100% --no-abbrev -z`. With `-M100%`, git reports only renames with the same content (https://git-scm.com/docs/git-diff). The raw format gives both modes, and it also finds a rename in the index. If all of these are true, `changed_files()` keeps a rename as one entry with `path`, `from` and the status `R`:

- Both modes are the same, and they are `100644` or `100755`. A symbolic link or a submodule is no regular file.
- `path_classes` gives the same classes for both paths, and `docs_only` gives the same answer.
- No class is in `FIRE`. `classify` first reads the lines of the moved file as added lines, so the classes `shell-network` and `third-party` from a line count too.
- Neither name is one that Python runs with no import that names it: a name whose part before the first dot is `conftest`, `__init__`, `__main__`, `sitecustomize`, `usercustomize` or `setup` and that ends in an extension that Python loads, such as `__init__.cpython-312-darwin.so`, or a `.pth` file, in any letter case. A move to such a name makes old code run, so the content needs a review again.
- Both names are UTF-8. Two other names can become one name with the character U+FFFD, and the plan then loses the lines of one file.

Otherwise the rename becomes the entries `D` and `A` that the plan has today. The text of the diff still comes with `--no-renames`, and the plan drops the lines of both paths of a kept rename. So the line classes, the counts and the judge see nothing of it, and each later rule needs no special case.

The other choice was a mark for a whole change, such as `mechanical: archive`. A hand edit inside an archive then gets no review. A rule for each file has no such gap.

### D2: `.openspec.yaml` of a change is a document

`path_classes` returns `{'docs'}` for a file of that name under `openspec/changes/`. OpenSpec reads the file, but it holds the name of a schema, a date and the goal, and the scope agent still reads it. Without this rule, an archive starts impact and security.

The schema in that file decides the review steps of the change, so a branch could pick a schema with no review for its own change. So `mark_records` marks each record file that could change the schema of a change, and `security_decision` sends its lines to the judge. Only two cases need no judge: a record that a branch adds in a change directory that the base does not have, and a record that moves with each file of its change, as in an archive. A marked record that only moved becomes a deleted and an added file, so the judge reads its lines. Both rules compare paths after case folding and the Unicode form NFC, because a file system that ignores either one puts `openspec/changes/X/` into the directory `openspec/changes/x/` of the base.

### D3: One reader of the diff gives both kinds of lines

`changed_lines(diff)` replaces `added_lines`. It returns the path with a list of pairs of the sign and the text. A deleted file takes its path from the `---` header. `classify` and the rules for types and comments use only the added lines, as today.

The call of git has `--text`, `--no-textconv`, `--src-prefix=a/` and `--dst-prefix=b/`. Without them, a line such as `*.py -diff` in the `.gitattributes` of the branch hides the text of each module, and the setting `diff.mnemonicPrefix` of the operator gives headers that the reader does not know (https://git-scm.com/docs/diff-options). With `--text`, an image also gives lines. So `binary()` drops the lines of a file with a NUL byte in its first 8,000 bytes, which is the rule of git itself. The changed lines must hold such a byte too, because an attribute can give a worktree file in UTF-16 a diff in UTF-8. `classify` reads the lines before they go. A file with an extension of `CODE_EXT`, with no extension, or with `#!` at its start always keeps its lines, because a shell runs a script with such a byte.

These options do not stop a `filter` or a `working-tree-encoding` in `.gitattributes`, which change the text before git compares it. So a changed `.gitattributes` has the class `hooks`, starts the security lane, and is never a small change for D5.

The raw output of git also has both modes of a file. If the mode changed, the text for the judge names both. The commit and the path of a submodule have the class `third-party`, because the judge sees only markers for them.

### D4: The judge reads one file in each piece

`judge_pieces` gives one text for each file that is no skipped document and did not only move. The text is `--- <path>` and then each changed line with its sign. A file over the limit gives several texts, each with the path. The cut is between lines, and a line over the limit is cut inside. A file with no changed line gives a text with the path, the status and the words `no changed text line`. For a binary file, the words are `binary content not shown`. `secret_free` replaces a whole line before any cut, so no half of a secret passes.

A piece with several files saves more. In a trial, a removed access check scored 0.29 to 0.43 in such a piece, and 0.81 or more in a piece of its own. `Q1` of `clarify.md` has the decision. The old text held only added lines, so the judge never saw a removed check.

`security_decision` sends at most 8 pieces at the same time, and takes the answers in the order of the files. The first failure, or the first probability of 0.3 or more, decides and stops the calls that did not start. The worker that gets this answer stops them, so no other worker starts one first. So the reason is the same in each run with the same answers, and a judge that hangs costs one timeout and not one for each piece. More than 100 pieces start the lane with no call.

A long line with a word such as `key` reaches the judge only as the marker. So a branch can hide much text in it. If the lines behind the marker hold more than 20,000 characters, the lane starts with no call. In 6 of 48 replayed reviews they do.

### D5: The count of lines picks one reviewer

`quality_picks` takes the code and test files that did not only move. It adds up their added and removed lines, and a line counts `ceil(length / 200)` times, at least one time. Up to `SMALL_LINES = 100` it returns one reviewer. The reason is `small change (<n> lines): <path>`. The quality lane gets the keys `small` and `lines`. A file with no text line counts 0, but it still gets the reviewer, because the rule asks for a changed file and not for a line.

`SKILL.md` holds the brief for a small lane: it asks for wrong behavior, hidden failures, behavior with no test, weak types and wrong comments. The other choice was a limit on the number of files too. A change of 100 lines in many files is still small to read, and the impact lane looks at the rest of the repository.

In Codex the quality lane is one `codex review` at each size, so this decision changes nothing there.

### D6: The plan step runs the lint script

`plan` runs `review_lint.py --base <merge base> --root <root> --json` with the same interpreter, as the lint agent does. The script needs only the standard library. With nominations and a judge, the lane keeps `agent: review-lint`. Otherwise the lane has `agent: null`, and the `plan` command writes `lint.txt` to the run directory. The merge checks that file with the evidence gate, as each report.

The report follows `agents/bodies/review-lint.md`: one `LINT-<n>` finding for each gate, `minor` and `CONFIRMED`, and the nominations apart. The script cannot know that the operator corrected a rule before, so it never writes `major`. The script cuts an excerpt at 200 characters, and the reason of a gate can hold text of the line. So the plan step reads the whole line from the file. If the line does not hold the excerpt, the marker replaces the texts too. If that line or a field of the item matches `CREDENTIAL_PATTERN`, the marker replaces the excerpt, the reason and the detail. If the output is no JSON object with both lists, the report is `BLOCKED` with the stderr of the script.

`review_lint.py` reads the diff of git with fixed prefixes, plain names and replaced bytes, and a line ends only at a newline. Today a form feed in a line makes it lose a later line, and a file that is not UTF-8 stops it.

The other choice was a command of its own for the session. It adds a step that a session can forget.

### D7: The estimate is a table in the script

`ESTIMATE` maps each agent to a median of earlier runs. A lane that runs gets `estimate_tokens`, the sum over its agents, and a lint lane with `agent: null` gets 0. The second reader and each lane that does not run get null. The spec of `run-budgets` forbids an estimate in the ledger of headless runs. This estimate is in the plan only, under a name that says what it is, and no ledger or report holds it.

The other choice was the median of the recorded reports on the machine. It needs a fallback for a new machine, so the table is there in each case.

### D8: The session writes the tokens, and the merge copies them

In Claude Code, each subagent ends with its `subagent_tokens`. The session adds up the numbers for each lane, with each agent that it started again, and writes `tokens.json` to the run directory. `merge` puts the number into `tokens` of the lane. An unusable number or file gives null and one line on stderr, because a review must not fail for a count. Codex gives the session no such number, so it writes no file there.

The Markdown report gets the column `Tokens` in the table of the lanes.

## Degraded behavior

- engram: the change reads nothing from it.
- codegraph: the change does not use it. The impact lane handles a missing index as today.
- GitHub: the plan reads the local clone only.
- No judge: code starts the security lane, and the lint step writes its report with no score.

## Requirement map

| Requirement | Decision |
|---|---|
| A file that only moved has no changed content | D1, D3 |
| No setting hides a changed line from the plan | D3 |
| The record file of a change is a document | D2 |
| A small change gets one quality reviewer | D5 |
| The plan step writes the lint report | D6 |
| The plan estimates the tokens of each lane | D7 |
| The merged report records the tokens of each lane | D8 |
| The plan names each lane and why | D5 |
| Claude Code runs the lanes as subagents | D6 |
| Codex runs the lanes with its own reviewers | D5, D6 |
| A change of the git attributes fires the trigger | D3 |
| A new commit of a submodule fires the trigger | D3 |
| Docs prose alone never fires | D1, D2 |
| The judge reads one file at a time | D3, D4 |
| The judge decides the unclassified remainder | D4 |
| The trigger fails toward running | D4 |

## Reuse

- The reader of the diff follows `added_lines` in `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`, and replaces it.
- The pieces use `secret_free`, `ask_judge` and `judge_command` of `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`.
- The lint step starts `plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py`, and its report follows `agents/bodies/review-lint.md`.
- The merge checks the lint report with `plugins/sb-agent-skills/skills/evidence-contract/scripts/evidence_gate.py`.
- The tests use `Repo`, `PlanBase` and `MergeTest` of `tests/test_suite_review.py`, and the fake judge `tests/fixtures/suite-review/judge`.

## Invariants

- I1: A file with a sensitive class never counts as only moved. Enforced: plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py. Test: the tests of a move for each sensitive class, from the path and from a line, in tests/test_suite_review.py.
- I2: A changed code or test file that did not only move always gets a quality reviewer. Enforced: plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py. Test: the tests of the small change in tests/test_suite_review.py.
- I3: With no usable answer for one piece, the security lane runs. Enforced: plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py. Test: the test of a judge that fails for one piece in tests/test_suite_review.py.
- I4: No line that looks like a secret reaches the judge, added or removed. Enforced: plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py. Test: the tests of secret lines, and of a secret across the cut of a piece, in tests/test_suite_review.py.
- I5: The pieces of a text file hold each of its changed lines, or the marker in place of a line. Enforced: plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py. Test: the tests of a large file, of a long line and of `.gitattributes` in tests/test_suite_review.py.
- I6: No field of the lint report of the plan step holds a known form of a credential. Enforced: plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py. Test: the tests of a credential in the line, in the reason, at the cut and in a line that the plan cannot find in tests/test_suite_review.py.

## Not covered

- A removed check between many edits of the same file. The judge can answer below 0.3 for it, so the lane does not start. The operator accepted this.
- A removed check whose line looks like a secret, for example a check of a token. The judge sees only the marker, as today for an added line.
- Code with an early NUL byte in a file with another extension and no `#!`. The judge sees only its path, as today.
- Up to 20,000 characters of code in lines that look like a secret, for example with the word `key` in a comment on each line. The judge sees only markers. Today it has no limit at all.
- A filter that the base branch already has in `.gitattributes`, for a file that the branch changes.
- The lint script with the attributes of D3. It reads its own diff, as it does when the agent starts it, so a gate can miss a line there.
- What the moved code does in its new place. The impact lane reads the callers, and no security lane starts for the move.
- A moved empty file. The plan can list it as a deleted and an added file, which only makes the review larger.
- Both modes of a file that moved and changed its mode. The judge sees its whole text as a deleted and an added file.
- Whether one reviewer finds what the special reviewers find in a small change. No test of a script can show it. The recorded reports show it later.
- A lint finding whose line states a confidence in percent. The evidence gate refuses it, so the lane shows `BLOCKED`, as with the agent.

## Risks / Trade-offs

- [The fixed medians get old] → The plan calls them an estimate, and each report records the real numbers.
- [Up to 100 calls of the judge for one plan] → 8 run at the same time, and the first deciding answer stops the rest. The largest replayed review had 54.
- [An old run directory has a plan with no `agent: null`] → The merge reads a missing key as a lane with an agent.

## Migration Plan

The new keys add to the plan and the report, and no present key changes. A revert of the commit restores the old plan, and a report with `tokens` stays readable.
