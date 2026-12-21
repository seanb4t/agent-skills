---
name: evidence-contract
description: The shape every agent-suite finding and report takes - finding fields, severity words, CONFIRMED or PLAUSIBLE, the status words DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT and BLOCKED, and the ban on self-grading. Read it before writing any review finding, lint report, forecast or agent result, and when checking another agent's report.
---

# Evidence contract

A finding is a claim that a reader can check and refute. A report is a list
of findings and one status word. Zero findings is a valid report.

## Finding

| Field | Content |
|---|---|
| `id` | Stable across review cycles: a short prefix and a number (`LINT-3`, `R2-7`). Reuse the id when the same finding comes back. |
| `severity` | One word from the table below. |
| `confidence` | `CONFIRMED` or `PLAUSIBLE`. |
| `path`, `line` | Where it is. A line in the new file, not the diff. |
| `claim` | One sentence: what is wrong. |
| `evidence` | The quoted line, or the command and the part of its output that shows the problem. |
| `refute` | The check that would prove the claim wrong. |
| `fix` | Optional. The smallest change that resolves it. |

Machine output is one JSON object:

```json
{"status": "DONE", "findings": [{"id": "LINT-1", "severity": "minor", "confidence": "CONFIRMED", "path": "a.py", "line": 12, "claim": "...", "evidence": "...", "refute": "..."}]}
```

## Severity

| Word | Meaning |
|---|---|
| `blocker` | Wrong behaviour, data loss, a security hole, or a broken build. Do not merge. |
| `major` | A real defect or a broken house rule that a user or a later change will hit. Fix before merge. |
| `minor` | A defect with a small effect, or a house rule broken without harm yet. Fix in this change when cheap. |
| `nit` | Taste. The author decides. |

Pick the lowest word that is true. A finding you cannot place is `PLAUSIBLE`
at its lowest likely severity.

## Confidence

- `CONFIRMED`: you ran the command, read the line, or reproduced the failure,
  and the evidence field shows it.
- `PLAUSIBLE`: the claim follows from what you read, but you did not
  reproduce it. Say what would confirm it.

## Status

Every report ends with one status word.

| Word | Meaning |
|---|---|
| `DONE` | The work is complete and every check passed. |
| `DONE_WITH_CONCERNS` | Complete, with findings or limits the reader must see. |
| `NEEDS_CONTEXT` | A fact only the operator has is missing. Name it. |
| `BLOCKED` | The work cannot finish: a tool failed, a budget or a deadline ran out. Give the partial result. |

## No self-grading

- Never score the quality of your own report, and never print a confidence
  percentage.
- Never upgrade `PLAUSIBLE` to `CONFIRMED` without new evidence.
- A finding another reader refuted stays refuted until new evidence appears.
  Do not report it again.

## The gate

The suite reviewers `review-scope`, `review-impact`, `review-lint` and
`pr-triage` run `evidence_gate.py` when they report. The hook files of
this plugin run it. In Claude Code it runs on the `SubagentHandback` call that
carries the report, and when the agent stops. In Codex it runs when the agent
stops.

- The gate reads the last ```` ```json ```` block of the report, else its
  last balanced JSON object. End the report with that block. Prose before
  it, or a short note after it, is fine.
- It checks the status word, the findings array, each finding's fields, the
  severity and confidence words, integer or null lines, and that no field
  states a confidence percentage.
- The id prefix must match the agent: `SCOPE`, `IMPACT`, `LINT` or `TRIAGE`.
  A `pr-triage` finding also needs `item`, a `draft_reply` and a `verdict`:
  `CONFIRMED`, `PLAUSIBLE`, `REFUTED`, `OUT-OF-SCOPE` or `QUESTION`. A
  `PLAUSIBLE` verdict cannot have `CONFIRMED` evidence.
- `line` is a positive integer or null, `fix` is text, and `notes` is text
  or a list of text.
- On a defect, the gate sends the agent back once with the list: Claude
  denies the handback, or the stop is blocked. A second failure goes to
  `~/.local/state/agent-suite/evidence-gate.jsonl`, and the report goes
  through.

To check a saved report the same way:

Set `plugin_root` to the absolute path of the plugin and `skill_dir` to the
absolute path of this skill directory. In Claude Code, use
`${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}`. In Codex, use the directory
of the `SKILL.md` that Codex loaded as `skill_dir`, and go up two directories
from it to get `plugin_root`. If Codex gives no skill path, report that it is
missing. Use the resolved paths in each shell call.

```bash
"$plugin_root/scripts/run-script" "$skill_dir/scripts/evidence_gate.py" check <file> --agent <name> --json
```

It exits 0 for a valid report, 1 with the defects, and 2 when it cannot read
the file. `--json` prints `ok`, `defects` and the parsed `report`.
