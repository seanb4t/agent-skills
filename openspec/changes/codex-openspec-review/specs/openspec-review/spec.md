# Spec Delta

## ADDED Requirements

### Requirement: Codex checks the roles and the handoff directory
WHEN a round needs reviewers, the Codex controller SHALL compare the required personal roles with the active plugin before dispatch. Only model and reasoning effort overrides can differ. The controller SHALL create a private handoff directory and test that it can write and remove a file there with the permissions that the reviewers inherit. A failed prerequisite SHALL stop dispatch and name the remedy.

#### Scenario: A fresh installation
- **WHEN** the registered roles match and the directory supports the write and removal
- **THEN** the controller can dispatch the round and leaves no probe file

#### Scenario: A role needs registration
- **WHEN** a required role is missing, unreadable, malformed or differs in any field other than model or reasoning effort
- **THEN** the controller names the role, shows how to copy it from the installed plugin and starts no reviewer

#### Scenario: A local model choice
- **WHEN** only the model or reasoning effort differs
- **THEN** the controller warns and continues without replacing the user's file

#### Scenario: A directory cannot take reports
- **WHEN** the controller cannot create the private directory, write the probe or remove it
- **THEN** it names the directory and starts no reviewer

#### Scenario: A round with no agents
- **WHEN** the plan round is a check
- **THEN** it needs no registered role and runs the existing spec check

### Requirement: Codex checks each expected report before merge
WHEN a Codex reviewer finishes, the controller SHALL check the expected JSON report for its role and batch against the change, phase, head and prior record. A missing or invalid report SHALL get one repair attempt by that reviewer. The controller SHALL refuse the merge if the report still fails. A valid partial report keeps its gaps and follows the existing rules for incomplete work.

#### Scenario: A reviewer repairs a report
- **WHEN** the first report identifies the wrong head and the replacement passes all checks
- **THEN** only the replacement enters the merge

#### Scenario: A batch never supplies its own report
- **WHEN** a verify batch still lacks its numbered report after a repair attempt
- **THEN** the controller stops without writing a review, even if an unnumbered report exists

#### Scenario: A valid partial report
- **WHEN** the reviewer leaves a valid partial report with a gap
- **THEN** the merge records the incomplete work without a repair request or an approval

### Requirement: Codex detects checkout changes during review
WHEN Codex dispatches reviewers, the controller SHALL compare the checkout before dispatch and after all reviewers finish, before running more tests or merging. A changed commit, Git status, tracked diff or nonignored untracked file content SHALL stop the round. The controller SHALL report the difference and leave the checkout as it found it at the end of the round.

#### Scenario: An unchanged dirty checkout
- **WHEN** an uncommitted proposal is identical before and after review
- **THEN** the checkout comparison permits the review to continue

#### Scenario: A file already had edits
- **WHEN** tracked or untracked file content changes while its Git status stays the same
- **THEN** the controller reports the change and stops without reverting the file or merging

#### Scenario: Git cannot report a state
- **WHEN** either snapshot fails or the head moves
- **THEN** the controller reports the problem and writes no review

## MODIFIED Requirements

### Requirement: The controller runs in the session and reads only checked files
The `openspec-review` skill SHALL run in the main Claude Code or Codex session, never as an agent. It SHALL resolve the change and the phase. It SHALL start the agents of the phase, and the `--deep` pass when asked. It SHALL run `handoff_check.py` on every envelope and then `review_merge.py`. It SHALL read no agent transcript. Every quote and every verdict in `review.md` SHALL come from a checked envelope, from `spec_check.py`, or from a verification run the controller made.

#### Scenario: Phase from the diff
- **WHEN** the operator runs `/sb-agent-skills:openspec-review <change>` with no phase on a branch whose diff from the default branch touches a path outside `openspec/`
- **THEN** the controller announces `implementation`, and with only `openspec/` paths it announces `plan`

#### Scenario: Prompts carry paths only
- **WHEN** the controller starts `osr-plan-approach` for the change `openspec-review` in the `plan` phase
- **THEN** the prompt holds the phase, the change root, the repository root and the handoff directory
- **AND** it holds `head`, the path of `diff-files.txt` and a `now:` line with the current time in RFC 3339 UTC
- **AND** it holds the path of `instructions/`, and no artifact or diff text

#### Scenario: The controller is the only test runner
- **WHEN** the phase is `implementation`
- **THEN** the controller runs each task's verification command and each `covered` or `partial` row's test itself
- **AND** it writes `<exit code> <command>` per line to `verification-runs.txt`
- **AND** in Claude Code only `osr-plan-edges` has `Bash`. In both products only that role can probe an enforcement script with its own inputs in the handoff directory. No reviewer runs the project tests

#### Scenario: Prompt files
- **WHEN** the controller starts the plan agents for the change `openspec-review`
- **THEN** `<handoff-dir>/prompts/` holds `osr-plan-approach.txt`, `osr-plan-fit.txt` and `osr-plan-edges.txt`, and `rg -q` of any sentence from `proposal.md` over `prompts/` exits 1 (no match)

#### Scenario: Codex selects the reviewers
- **WHEN** a full plan pass runs in Codex
- **THEN** it uses the three bare plan role names and passes the absolute path of the active plugin's fit rulebook to `osr-plan-fit` separately from any repository fit rules

#### Scenario: Codex has fewer slots than verify batches
- **WHEN** three verify batches have two free slots
- **THEN** the controller starts two, starts the third when a slot opens and collects one numbered report per batch

### Requirement: Each lens argues one case
The plugin SHALL carry the same four review agents for Claude Code and Codex: `osr-plan-approach`, `osr-plan-fit` and `osr-plan-edges` for the plan phase, and `osr-verify` for the implementation phase. Each agent file SHALL name the phase it serves, the checks that belong to `spec_check.py` and that it must not repeat, its defect classes with severity and category, and the excuses it rejects. An agent started in the other phase SHALL write a `not-applicable` envelope.

#### Scenario: Wrong phase
- **WHEN** `osr-plan-fit` is started with phase `implementation`
- **THEN** it writes an envelope with `status: not-applicable`, empty `findings` and empty `matrix`, and returns without another read

#### Scenario: Model tiers
- **WHEN** `render_agents.py` writes the `osr-*` entries of `agents/agents.yaml` into `plugins/sb-agent-skills/agents/`
- **THEN** exactly `osr-plan-approach.md`, `osr-plan-fit.md`, `osr-plan-edges.md` and `osr-verify.md` exist
- **AND** `osr-plan-fit.md` has `model: sonnet`, and the other three have `model: opus`

#### Scenario: Duplication needs a collapse
- **WHEN** `osr-plan-fit` reports a `duplication` finding
- **THEN** the finding carries a `collapse` object with `target`, `location` and two or more `replaces`

#### Scenario: Codex roles
- **WHEN** the plugin renders the reviewers
- **THEN** the Codex roles are `osr-plan-approach`, `osr-plan-fit`, `osr-plan-edges` and `osr-verify` with `gpt-6.2-sol` and medium reasoning effort
- **AND** each uses the shared instructions without a sandbox override

### Requirement: The plan agents have fixed models and tools
In Claude Code each plan agent SHALL have `maxTurns: 60` and the tools Read, Grep, Glob and Write. `osr-plan-approach` and `osr-plan-edges` SHALL run on `model: opus` with `effort: high`. `osr-plan-fit` SHALL run on `model: sonnet` with `effort: medium`. Only `osr-plan-edges` SHALL also have `Bash`.

#### Scenario: Models and tools
- **WHEN** `render_agents.py` writes the three plan agents into `plugins/sb-agent-skills/agents/`
- **THEN** each file has the model, effort and tools that the requirement names, and only `osr-plan-edges.md` lists `Bash`

### Requirement: A deep review adds one pass from another model family
With `--deep`, the controller SHALL run one read-only `sb-agent-skills:second-opinion` pass over the same artifacts or diff, after the phase's own agents. The pass SHALL use the model that `sb-agent-skills:second-opinion` sets, and that model SHALL come from a family other than the phase agents'. The merge SHALL treat its findings with the rules of the phase agents: the same caps, the same blocker basis and the same edge-case rule. Without `--deep`, no second-opinion pass SHALL run.

#### Scenario: A deep plan pass
- **WHEN** the operator runs the plan phase with `--deep`
- **THEN** the handoff holds the three plan envelopes and one second-opinion envelope, and `review.md` merges all four

#### Scenario: No flag
- **WHEN** the operator runs the plan phase with no `--deep`
- **THEN** no `sb-agent-skills:second-opinion` run starts

#### Scenario: Codex requests a deep review
- **WHEN** the Codex controller requests a deep review and supplies a completed Claude cycle with a Claude model
- **THEN** the converter accepts the cycle and the merge applies the usual phase rules

#### Scenario: A reader from the same family
- **WHEN** the reader or model belongs to the controller's family
- **THEN** the converter refuses the cycle and writes no second opinion report

#### Scenario: An existing call without a harness
- **WHEN** the converter receives no harness argument
- **THEN** it keeps the Claude Code default and accepts a completed Codex cycle with a GPT model

### Requirement: The gate says in Codex where the review runs
The archive gate SHALL give identical reasons for the same command and review state in Claude Code and Codex. Both products SHALL retain the review command in reasons that request a review.

#### Scenario: A missing review in Codex
- **WHEN** the gate runs with `--harness codex` on an archive with no review
- **THEN** it denies the archive and names the review command without claiming that review requires Claude Code

#### Scenario: A missing review in Claude Code
- **WHEN** the gate runs with `--harness claude` on the same command
- **THEN** it gives the same reason

#### Scenario: A reason with no review command
- **WHEN** the gate fails closed because a file beside it cannot load and the command may archive
- **THEN** the reason is the same for both harnesses
