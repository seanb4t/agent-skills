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
- **WHEN** the branch adds a Python test file and changes a Python module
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
In Claude Code (CLI and desktop), the skill SHALL run each lane as its suite agent or pr-review-toolkit agent. It SHALL run the security lane as the `sb-agent-skills:fable-security-reviewer` agent. It SHALL name each suite agent by its plugin name, `sb-agent-skills:<agent>`. When the session cannot spawn a suite agent, the skill SHALL run that lane inline with the same agent body and say so.

#### Scenario: Claude Code CLI review
- **WHEN** the operator runs `/sb-agent-skills:suite-review` in Claude Code CLI on a branch that changes Python code
- **THEN** the session spawns `sb-agent-skills:review-lint`, `sb-agent-skills:review-scope` and `sb-agent-skills:review-impact`, and each one's report passes the evidence gate before it is merged

### Requirement: Codex runs the lanes with its own reviewers
In Codex (CLI and desktop), the skill SHALL spawn the suite agents from `plugins/sb-agent-skills/codex-agents/`. It SHALL run the quality lane as `codex review --base <base>`, and the security lane as the `fable-security-review` procedure inline.

#### Scenario: Codex CLI review
- **WHEN** the operator runs `$suite-review` in Codex CLI on a branch that changes Python code
- **THEN** the session spawns `review-lint`, `review-scope` and `review-impact` from `plugins/sb-agent-skills/codex-agents/`, and the merged report holds `QUAL-<n>` findings taken from the `codex review --base` output
