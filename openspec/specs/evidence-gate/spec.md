# evidence-gate Specification

## Purpose
A suite reviewer cannot hand the session a report that lacks evidence. The gate checks the reviewer's final message against the evidence contract before the session uses it, in both harnesses.

## Requirements

### Requirement: The gate checks each suite reviewer's final report
When a suite reviewer agent (`review-scope`, `review-impact`, `review-lint` or `pr-triage`) stops, the gate SHALL read its final message. It SHALL find exactly one JSON report object with a `status` word and a `findings` array, and check it against the evidence contract. Agents outside the suite SHALL pass the gate unchecked.

#### Scenario: Valid report
- **WHEN** `review-scope` ends with a JSON object whose status is `DONE_WITH_CONCERNS` and whose two findings each carry `id`, `severity`, `confidence`, `path`, `claim`, `evidence` and `refute`
- **THEN** the gate lets the agent stop and adds nothing to its output

#### Scenario: Zero findings
- **WHEN** `review-impact` ends with `{"status": "DONE", "findings": []}`
- **THEN** the gate lets the agent stop

#### Scenario: Agent outside the suite
- **WHEN** an `Explore` agent stops with a prose answer and no JSON
- **THEN** the gate lets it stop

### Requirement: A failing report is sent back once
When the report is missing, is not valid JSON, has a status outside `DONE`, `DONE_WITH_CONCERNS`, `NEEDS_CONTEXT` and `BLOCKED`, or has a finding with an empty `evidence` or `refute`, the gate SHALL block the stop and give a reason that names each defect. When the agent is already continuing because of a stop hook, the gate SHALL let it stop and log the failure.

#### Scenario: Missing evidence
- **WHEN** `review-lint` ends with a finding whose `evidence` is empty, on its first stop
- **THEN** the gate blocks with a reason that names that finding's id and the empty field, and the agent continues

#### Scenario: Second failure
- **WHEN** the same agent stops again with the same defect while it is already continuing because of a stop hook
- **THEN** the gate lets it stop and appends one line with the agent type, the agent id and the defects to `~/.local/state/agent-suite/evidence-gate.jsonl`

### Requirement: Self-grading fails the gate
The gate SHALL treat a severity outside `blocker`, `major`, `minor` and `nit`, a confidence outside `CONFIRMED` and `PLAUSIBLE`, or a confidence percentage anywhere in a finding as a defect.

#### Scenario: Confidence percentage
- **WHEN** a finding's claim says "92% confident this is a race"
- **THEN** the gate blocks and names the self-grading in its reason

### Requirement: Claude Code runs the gate from the plugin hooks
In Claude Code (CLI and desktop), the plugin's hooks SHALL declare the gate. The gate SHALL act only for a suite reviewer agent, which it finds by the `agent_type` field of the hook input. A `PreToolUse` hook on `SubagentHandback` SHALL check a report the agent hands back through that tool. A `SubagentStop` hook whose matcher names the suite reviewer agent types SHALL check a report given as the final message. No agent file SHALL declare the gate in its frontmatter.

#### Scenario: Gate fires in a Claude Code session
- **WHEN** a Claude Code CLI session spawns `sb-agent-skills:review-scope` and it stops with no JSON report
- **THEN** the subagent receives the gate's reason as its next instruction

#### Scenario: Another agent hands back a report
- **WHEN** a pr-review-toolkit agent calls `SubagentHandback` in the same session
- **THEN** the gate allows the call and logs nothing

### Requirement: The gate sends an agent run back at most once
Across the `SubagentHandback` hook and the `SubagentStop` hook, the gate SHALL send one agent run back at most once and log its failure at most once.

#### Scenario: Report handed back through SubagentHandback
- **WHEN** `sb-agent-skills:review-lint` calls `SubagentHandback` with a report whose finding has an empty `evidence`, then calls it again with the same report
- **THEN** the first call is denied with the gate's reason, the second goes through, and `evidence-gate.jsonl` gains one line

### Requirement: Codex runs the gate from the plugin hooks
In Codex (CLI and desktop), the plugin's Codex hooks SHALL declare the gate as a `SubagentStop` hook. Its matcher SHALL name the suite reviewer agent types. It SHALL print a JSON object on every exit 0, as Codex requires for this event. The user hook file `~/.codex/hooks.json` SHALL hold no gate entry.

#### Scenario: Gate fires in a Codex session
- **WHEN** a Codex CLI session spawns `review-impact` and it stops with a report whose status is `FINISHED`
- **THEN** the hook prints `{"decision": "block", "reason": ...}` naming the invalid status, and the subagent continues

#### Scenario: Gate allows in Codex
- **WHEN** a Codex reviewer's report is valid
- **THEN** the hook prints `{}` and exits 0
