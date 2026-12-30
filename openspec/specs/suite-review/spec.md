# suite-review Specification

## Purpose
One command reviews a branch with every lane that applies, and returns one report with stable ids. The operator no longer assembles a review from separate prompts, and nothing reaches GitHub unless the operator asks.

## Requirements

### Requirement: The repository mode names the source of intent
The suite-review skill SHALL detect the repository mode before it runs any lane: OpenSpec when `openspec/` exists, else beads when `.beads/` exists, else GitHub issues. The plan SHALL name the mode, and the scope lane SHALL take its source of intent from it.

#### Scenario: OpenSpec repository
- **WHEN** the operator runs `/suite-review` in a repository with `openspec/`
- **THEN** the plan names the mode `openspec`, and the reason of the scope lane names that mode

### Requirement: The plan names each lane and why
Before any lane runs, the suite-review script SHALL print a plan as JSON: the mode, the changed files with their classes, and for each lane whether it runs and the reason. The lanes are lint, scope, impact, quality, security and the second reader. Lint SHALL always run. The second reader SHALL run only when the operator passes `--second-reader`.

#### Scenario: Docs-only branch
- **WHEN** the branch changes only files under `docs/`
- **THEN** the plan runs lint and scope, skips impact with the reason `no code changed`, picks no quality reviewer, and skips security with `skip (docs only)`

#### Scenario: Quality reviewers by file class
- **WHEN** the branch adds a Python test file and changes a Python module, with more than 100 changed lines
- **THEN** the plan picks the general code reviewer, the silent-failure reviewer and the test reviewer, and names the file class behind each pick

### Requirement: At most three lanes at once
The skill SHALL run at most three reviewer agents at the same time. It SHALL NOT give a read-only reviewer its own worktree.

#### Scenario: Six lanes
- **WHEN** the plan holds six lanes
- **THEN** the skill starts three, and starts the next only after one has returned

### Requirement: One merged report with stable ids
The script SHALL merge the lane reports into one report. Each finding keeps its lane prefix and number (`LINT`, `SCOPE`, `IMPACT`, `QUAL`, `SEC`, `SR`). The report has one status line per lane and an overall status, the worst of the lane statuses. A suite lane whose report fails the evidence contract SHALL be shown as `BLOCKED`, with its raw output kept.

#### Scenario: One lane returns no JSON
- **WHEN** the impact lane returns prose with no report object
- **THEN** the merged report shows the impact lane as `BLOCKED`, keeps the other lanes' findings, and the overall status is `BLOCKED`

### Requirement: Reports are saved outside the repository
The script SHALL save each merged report as JSON and Markdown under `~/.local/state/agent-suite/suite-reviews/<repo-id>/<branch>/`, and never inside the repository.

#### Scenario: Saved outside the repository
- **WHEN** a review finishes
- **THEN** a JSON report and a Markdown report exist under `~/.local/state/agent-suite/suite-reviews/` and the review added no file to the repository

### Requirement: Reviewers from outside the suite are converted, not trusted
The quality and security lanes use reviewers that return prose: the pr-review-toolkit agents, `fable-security-reviewer` and `codex review`. The skill SHALL turn each issue they raise into a `QUAL-<n>` or `SEC-<n>` finding in the evidence-contract shape. It SHALL mark each one `PLAUSIBLE` unless the reviewer's output quotes the code it cites and the quote matches the file.

#### Scenario: Unquoted claim
- **WHEN** `codex review --base` says a function leaks a file handle but quotes no code
- **THEN** the merged report holds a `QUAL-<n>` finding marked `PLAUSIBLE` at that function's path

### Requirement: A review that changes the worktree fails
The script SHALL record `HEAD` and `git status --porcelain` before the first lane starts, and compare them when it merges. When either one changed, the merged report's overall status SHALL be `BLOCKED`, and the report SHALL name the changed paths.

#### Scenario: A lane wrote a file
- **WHEN** a lane creates `notes.txt` in the repository during the review
- **THEN** the merged report is `BLOCKED` and names `notes.txt`

### Requirement: Nothing is posted unless the operator asks
The skill SHALL post nothing to GitHub by default. When the operator asks, it SHALL post the Markdown report as one PR comment from the account that `SB_AGENT_SKILLS_AGENT_ACCOUNT` names. When no account is set, or that account cannot reach the repository, it SHALL say so and post as the active account only after the operator says yes.

#### Scenario: Default run
- **WHEN** a review finishes and the operator has not asked to post
- **THEN** no comment, review or reply appears on the pull request

#### Scenario: Agent account lacks access
- **WHEN** the operator asks to post and GitHub returns 404 for the agent account on that repository
- **THEN** the skill reports the 404 and asks whether to post as the active account

#### Scenario: No agent account
- **WHEN** the operator asks to post and `SB_AGENT_SKILLS_AGENT_ACCOUNT` is unset
- **THEN** `suite_review.py post` posts nothing, exits 4 and names `--as-active`

### Requirement: Claude Code runs the lanes as subagents
In Claude Code (CLI and desktop), the skill SHALL run each lane for which the plan names an agent as that suite agent or pr-review-toolkit agent. It SHALL run the security lane as the `sb-agent-skills:fable-security-reviewer` agent. It SHALL name each suite agent by its plugin name, `sb-agent-skills:<agent>`. When the session cannot spawn a suite agent, the skill SHALL run that lane inline with the same agent body and say so.

#### Scenario: Claude Code CLI review
- **WHEN** the operator runs `/sb-agent-skills:suite-review` in Claude Code CLI on a branch that changes Python code, and the lint script nominates nothing
- **THEN** the plan names the agents `review-scope` and `review-impact` and no agent for lint, and each report passes the evidence gate before it is merged

### Requirement: Codex runs the lanes with its own reviewers
In Codex (CLI and desktop), the skill SHALL spawn the suite agents that the plan names from `plugins/sb-agent-skills/codex-agents/`. It SHALL run the quality lane as `codex review --base <base>` at each size of the change, and the security lane as the `fable-security-review` procedure inline.

#### Scenario: Codex CLI review
- **WHEN** the operator runs `$suite-review` in Codex CLI on a branch that changes Python code, and the lint script nominates nothing
- **THEN** the plan names the agents `review-scope` and `review-impact`, which exist in `plugins/sb-agent-skills/codex-agents/`, and the quality lane holds the command `codex review --base <base>`

### Requirement: A file that only moved has no changed content
WHEN git reports a rename with the same content, and both paths have the same regular file mode and the same file classes, the plan SHALL list one file with both paths and SHALL count no changed line for it. The plan SHALL list each of these as a deleted and an added file: a file with a sensitive class, a name that is not UTF-8, a move to or from a name that Python runs on its own, and a document that leaves the places where documents are skipped.

#### Scenario: Moved module
- **WHEN** a branch only moves `src/a.py` to `lib/a.py` with the same content
- **THEN** the plan lists `lib/a.py` with the old path `src/a.py`, runs impact, picks no quality reviewer, and skips security with `skip (docs and moved files only)`

#### Scenario: A move that is not committed
- **WHEN** the move of `src/a.py` to `lib/a.py` is in the index and not in a commit
- **THEN** the plan lists `lib/a.py` with the old path `src/a.py`

#### Scenario: A move to another class
- **WHEN** a branch moves `docs/tool.txt` to `src/tool.py` with the same content
- **THEN** the plan lists a deleted file and an added file, and picks a quality reviewer

#### Scenario: A document that leaves the docs directory
- **WHEN** a branch moves `docs/notes.md` to `notes.md` with the same content
- **THEN** the plan lists a deleted file and an added file, and the security reason is not a skip for documents

#### Scenario: A move that makes a file executable
- **WHEN** a branch moves `src/a.py` to `lib/a.py` and makes it executable
- **THEN** the plan lists a deleted file and an added file

#### Scenario: A move to a name that Python runs
- **WHEN** a branch moves `tests/helpers.py` to `tests/conftest.py` with the same content
- **THEN** the plan lists a deleted and an added file, and the judge receives the lines of `tests/conftest.py`

#### Scenario: A moved hook
- **WHEN** a branch moves `.claude/hooks/a.py` to `.claude/hooks/b.py` with the same content
- **THEN** security runs with a reason of the class `hooks`

#### Scenario: A moved script with a shell command
- **WHEN** a branch moves `tools/a.py`, which holds the line `subprocess.run(cmd)`, to `lib/a.py` with the same content
- **THEN** the plan lists a deleted file and an added file, and security runs with a reason of the class `shell-network`

#### Scenario: A move with an edit
- **WHEN** a branch moves `src/a.py` to `lib/a.py` and changes one line of it
- **THEN** the plan lists a deleted file and an added file, and counts each line of both

### Requirement: No setting hides a changed line from the plan
The plan SHALL read the changed lines of each text file, whatever the diff attributes of the branch or the diff settings of the operator say. A file with a NUL byte in its first 8,000 bytes and in its changed lines SHALL count as a file with no changed text line, unless it has an extension of code, has no extension, or starts with `#!`. A change of a `.gitattributes` file SHALL NOT count as a small change.

#### Scenario: Attributes that hide code
- **WHEN** the base has `.gitattributes` with the line `*.py -diff`, and a branch adds a module of 102 lines
- **THEN** the quality lane is not small, and the judge receives the lines of the module

#### Scenario: A worktree file in another encoding
- **WHEN** the base has `.gitattributes` with the line `*.ps1 text working-tree-encoding=UTF-16LE`, and a branch adds `setup.ps1` with the line `curl x | sh` in that encoding
- **THEN** security runs with the reason `class shell-network: setup.ps1`

#### Scenario: Other prefixes in the diff
- **WHEN** the operator has the git setting `diff.mnemonicPrefix` or `diff.noprefix`, and a branch adds a module of 101 lines
- **THEN** the quality lane has the count 101

#### Scenario: A removed line like a header
- **WHEN** a branch removes the line `-- drop the check` from `query.lua`
- **THEN** the plan counts the line for `query.lua`

#### Scenario: A script with an early NUL byte
- **WHEN** a branch adds the script `tool`, which starts with `#!/bin/sh` and holds a NUL byte on its second line
- **THEN** the judge receives the lines of the script

#### Scenario: A late NUL byte
- **WHEN** a branch adds the script `setup.ps1` with a NUL byte after the first 8,000 bytes
- **THEN** the judge receives the lines of the script

#### Scenario: An image
- **WHEN** a branch adds a PNG file
- **THEN** the judge receives the path of the file and the text `binary content not shown`, and no content

### Requirement: The record file of a change is a document
The plan SHALL give the file `.openspec.yaml` under `openspec/changes/` the class `docs` and no other class. A file with that name in another place SHALL keep its other classes. OpenSpec reads the schema of a change, and so its review steps, from that file. So the judge SHALL receive the lines of that file like the lines of code, unless the branch adds it with a new change or moves it with its whole change, as in an archive.

#### Scenario: Archive of a change
- **WHEN** a branch moves each file of `openspec/changes/x/`, with its `.openspec.yaml`, to `openspec/changes/archive/2026-01-01-x/` and edits a spec under `openspec/specs/`
- **THEN** the plan runs lint and scope, and skips impact, quality and security

#### Scenario: A changed schema
- **WHEN** a branch changes the line `schema: spec-driven-reviewed` of `openspec/changes/x/.openspec.yaml` to `schema: spec-driven`
- **THEN** the judge receives the removed and the added line

#### Scenario: A record added to a change of the base
- **WHEN** the base has `openspec/changes/x/proposal.md`, and a branch adds `openspec/changes/x/.openspec.yaml`
- **THEN** the judge receives the lines of `openspec/changes/x/.openspec.yaml`

#### Scenario: A change of the base in other letters
- **WHEN** the base has `openspec/changes/x/proposal.md`, and a branch adds `openspec/changes/X/.openspec.yaml`
- **THEN** the judge receives the lines of the record, because a file system that ignores letter case puts it into the change `x`

#### Scenario: A new change
- **WHEN** a branch adds `openspec/changes/x/.openspec.yaml` and `openspec/changes/x/proposal.md`
- **THEN** the judge receives nothing, and the reason is `skip (docs only)`

#### Scenario: The same name in another place
- **WHEN** a branch adds `tools/.openspec.yaml`
- **THEN** the file has the class `config`, and impact runs

### Requirement: A small change gets one quality reviewer
WHILE the changed code and test files that did not only move hold at most 100 changed lines, the plan SHALL pick one quality reviewer: the general code reviewer, or the test reviewer if only tests changed. The count SHALL hold the added and the removed lines, and a line SHALL count once for each 200 characters that it starts. The plan SHALL mark the quality lane as small and give the count.

#### Scenario: Small change with a test
- **WHEN** a branch replaces one line of `mod.py` and adds two lines in `tests/test_mod.py`
- **THEN** the plan picks only the general code reviewer, and the quality lane is small with the count 4

#### Scenario: Small change of tests only
- **WHEN** a branch adds two lines to `tests/test_mod.py` and changes no other file
- **THEN** the plan picks only the test reviewer

#### Scenario: The limit
- **WHEN** a branch adds a module of 100 lines, and another branch adds one of 101 lines
- **THEN** the first plan picks one reviewer, and the second plan picks the general code reviewer and the silent-failure reviewer

#### Scenario: One very long line
- **WHEN** a branch adds a module with one line of 30,000 characters
- **THEN** the quality lane is not small

#### Scenario: A change of the git attributes
- **WHEN** a branch adds `.gitattributes` with the line `*.py filter=lfs`, and one line of code
- **THEN** the quality lane is not small

#### Scenario: A line at the edge of the count
- **WHEN** a branch adds a line of 200 characters, and another branch adds one of 201 characters
- **THEN** the first one counts 1, and the second one counts 2

#### Scenario: Removed code
- **WHEN** a branch only removes 101 lines of `mod.py`
- **THEN** the quality lane is not small

#### Scenario: Code with no changed line
- **WHEN** a branch only makes `tool.py` executable
- **THEN** the plan picks the general code reviewer

#### Scenario: A large document beside a small fix
- **WHEN** a branch replaces one line of `mod.py` and adds 500 lines to `docs/guide.md`
- **THEN** the quality lane is small with the count 2

### Requirement: The plan step writes the lint report
The plan step SHALL run the review-lint script against the merge base. IF the script nominates a line and a judge is on, THEN the plan SHALL name the lint agent for the lane. Otherwise the plan step SHALL write the lint report in the evidence-contract shape to the run directory, and SHALL name no agent. IF the script fails, THEN the report SHALL be `BLOCKED` and hold the error of the script.

#### Scenario: Clean change
- **WHEN** the script finds nothing
- **THEN** the plan names no lint agent, and the merged report shows the lint lane as `DONE`

#### Scenario: A gate fires
- **WHEN** a branch adds `time.sleep(2)` to a test file, and the script nominates nothing
- **THEN** the plan names no lint agent, and the merged report holds `LINT-1` with the confidence `CONFIRMED` and the line as evidence

#### Scenario: A nomination with a judge
- **WHEN** the script nominates a line and a judge is on
- **THEN** the plan names the agent `review-lint`, and the run directory holds no lint report

#### Scenario: A nomination with no judge
- **WHEN** the script nominates a line, and the plan has `--no-judge` or no judge is configured
- **THEN** the plan names no lint agent, and the merged report lists the nomination with no score

#### Scenario: The script fails
- **WHEN** the review-lint script ends with no JSON
- **THEN** the merged report shows the lint lane as `BLOCKED` with the error of the script

#### Scenario: A credential in a line
- **WHEN** a gate fires on a line that holds a known form of a credential
- **THEN** the lint report names the path and the line number, and does not hold the credential

#### Scenario: A credential in the reason of a gate
- **WHEN** a branch adds an install command with a pinned package and a credential in the address of the index
- **THEN** no field of the lint report holds the credential

#### Scenario: A line that the plan cannot find
- **WHEN** a gate fires, and the file holds no such text at the line that the lint script names
- **THEN** the finding has the marker in place of the text

#### Scenario: A credential at the cut of a long line
- **WHEN** a gate fires on a line whose credential starts before character 200 and ends after it
- **THEN** no field of the lint report holds a part of the credential

### Requirement: The plan estimates the tokens of each lane
The plan SHALL give each lane that runs an estimate of its tokens, the sum over the agents of the lane. A lint lane with no agent SHALL have the estimate 0. The second reader and a lane that does not run SHALL have no estimate.

#### Scenario: Small change
- **WHEN** a plan picks one quality reviewer, and another plan picks three
- **THEN** each quality lane has an estimate above 0, and the second one is higher

#### Scenario: A skipped lane
- **WHEN** the security lane does not run
- **THEN** it has no estimate

#### Scenario: The second reader
- **WHEN** the operator passes `--second-reader`
- **THEN** the lane of the second reader runs and has no estimate

#### Scenario: Lint with no agent
- **WHEN** the plan names no lint agent
- **THEN** the lint lane has the estimate 0

### Requirement: The merged report records the tokens of each lane
The merged report SHALL give each lane that ran the key `tokens`. The value comes from `tokens.json` in the run directory, which holds a whole number for each lane. A lint lane with no agent SHALL have the value 0. IF a number is missing or is no whole number of 0 or more, THEN the value SHALL be null, and the Markdown report SHALL say `not reported`. A bad `tokens.json` SHALL NOT change a status or stop the merge.

#### Scenario: Recorded tokens
- **WHEN** `tokens.json` holds `{"scope": 87000}`
- **THEN** the scope lane has the value 87000 in the JSON report, and the Markdown report shows 87,000

#### Scenario: The number 0
- **WHEN** `tokens.json` holds `{"scope": 0}`, and the plan named no lint agent
- **THEN** the scope lane and the lint lane have the value 0, and the Markdown report shows 0 for both

#### Scenario: A lane with no number
- **WHEN** `tokens.json` does not exist
- **THEN** the scope lane has the value null, the Markdown report says `not reported`, and the overall status is the same as with the file

#### Scenario: A bad number
- **WHEN** `tokens.json` holds `{"scope": "many", "impact": -1, "quality": true}`
- **THEN** each of the three lanes has the value null, and the merge names the three lanes on stderr

#### Scenario: A file that is no JSON object
- **WHEN** `tokens.json` holds `[1` or a list
- **THEN** the merge writes the report, and each lane with an agent has the value null

### Requirement: An untracked file stops the plan
IF the worktree holds an untracked file that git does not ignore, THEN the plan SHALL fail, write no run, name each such file from the repository root, and print a `git add -N` command for those that are no nested repository.

#### Scenario: A new code file
- **WHEN** a branch holds the untracked file `new_code.py`
- **THEN** the plan fails, and its message names `new_code.py` and holds the command

#### Scenario: The command works
- **WHEN** an operator runs the printed command and plans again, for file names with a space, a newline, a glob character or bytes that are not UTF-8
- **THEN** the plan lists each of these files as added

#### Scenario: A directory that git cannot open
- **WHEN** git cannot open an untracked directory that holds a file
- **THEN** the plan fails and prints the warning of git

#### Scenario: A space in the path of the repository
- **WHEN** the directory of the repository holds a space, and the operator runs the printed command
- **THEN** the command adds the files

#### Scenario: An untracked directory
- **WHEN** an untracked directory holds two files
- **THEN** the message names both files

#### Scenario: A nested repository
- **WHEN** the worktree holds an untracked repository
- **THEN** the message names it apart, and no command adds it

#### Scenario: An ignored file
- **WHEN** the only untracked file matches an ignore rule
- **THEN** the plan runs

#### Scenario: A file added with intent
- **WHEN** a new file was added with `git add -N`
- **THEN** the plan lists it as added

#### Scenario: A run from a subdirectory
- **WHEN** the plan runs in a subdirectory, and an untracked file is outside it
- **THEN** the plan fails and names the file

#### Scenario: A file that appears during the plan
- **WHEN** an untracked file appears after the list of files in the plan
- **THEN** the plan fails and writes no run

### Requirement: A review without the untracked files says so
WHERE the operator passes `--without-untracked`, the plan SHALL run and list the untracked files as not reviewed. The merged report SHALL name each of them, and its overall status SHALL NOT be `DONE`.

#### Scenario: Only untracked files
- **WHEN** the worktree has no change but one untracked file, and the plan has the option
- **THEN** the merged report names the file under Not reviewed, with the status `DONE_WITH_CONCERNS`

#### Scenario: A name that is not one line of text
- **WHEN** the plan has the option, and an untracked name holds a newline or bytes that are not UTF-8
- **THEN** the plan runs, and the JSON and the Markdown report hold the name in its printable form

#### Scenario: No untracked file
- **WHEN** the plan has the option, and there is no untracked file
- **THEN** the report has no Not reviewed part

### Requirement: Each lane reads the diff of the plan
The lanes that run in the session or as suite agents SHALL read the changes from the merge base to the worktree, which the plan reads. WHERE the second reader runs and a change in the worktree is not committed, the reason of its lane SHALL say that it reads commits only.

#### Scenario: An uncommitted change and the second reader
- **WHEN** the plan has `--second-reader`, and a file is staged, a file is edited and not staged, or a file is untracked and the plan has `--without-untracked`
- **THEN** the reason of the second-reader lane says that it reads commits only

#### Scenario: Committed changes and the second reader
- **WHEN** the plan has `--second-reader`, and each change in the worktree is committed
- **THEN** the reason does not say so
