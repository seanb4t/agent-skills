# security-trigger Specification

## Purpose
The security reviewer runs on the changes that can affect security and on no others, and every review says why it ran or did not run. A three-line docs edit no longer costs a Fable run, and a hook or a pin change never goes without one.

## Requirements

### Requirement: Sensitive file classes always fire
The security trigger SHALL fire when any changed path or added line falls in a sensitive class: secrets or credentials, hooks, agent instructions, agent or MCP config, permission rules, CI workflows, third-party code or version pins, or an added line that runs a shell or network command. The decision SHALL name the class and the first path that matched.

#### Scenario: Hook change
- **WHEN** the diff changes `.claude/hooks/rm-guard.py`
- **THEN** the trigger fires with the reason `class hooks: .claude/hooks/rm-guard.py`

#### Scenario: Agent instructions
- **WHEN** the diff changes only `skills/pr-watch/SKILL.md`
- **THEN** the trigger fires with the class `agent-instructions`

#### Scenario: Pin bump
- **WHEN** the diff changes a SHA in `agent-skills.json`
- **THEN** the trigger fires with the class `third-party`

### Requirement: Docs prose alone never fires
When every changed path is a prose file under `docs/` or `openspec/`, or a README or changelog file, and no sensitive class matched, the trigger SHALL NOT fire, and the decision SHALL say `skip (docs only)`. A `SKILL.md`, an `AGENTS.md` and a `CLAUDE.md` SHALL have the class `agent-instructions` in each directory, also under `docs/` and `openspec/`.

#### Scenario: Plan update
- **WHEN** the diff changes only `docs/plans/a-plan.md` and `docs/log.md`
- **THEN** the trigger does not fire and the reason is `skip (docs only)`

#### Scenario: Agent instructions under docs
- **WHEN** the diff changes only `docs/CLAUDE.md`
- **THEN** the trigger fires with the class `agent-instructions`

### Requirement: The judge decides the unclassified remainder
The judge is the command that `SB_AGENT_SKILLS_JUDGE` names. When no rule above decides, the trigger SHALL ask the judge a `noul` question: could this change alter security-relevant behaviour? It SHALL fire when the probability is 0.3 or more, and it SHALL report the probability in the reason. The judge SHALL receive only the changed paths and the added lines of the unclassified files, with each line that looks like a secret replaced by a marker.

#### Scenario: Low probability
- **WHEN** a diff changes only a shell abbreviation file and the judge answers 0.08
- **THEN** the trigger does not fire and the reason is `skip (judge p=0.08)`

#### Scenario: High probability
- **WHEN** the judge answers 0.55 for an unclassified diff
- **THEN** the trigger fires with the reason `judge p=0.55`

### Requirement: The trigger fails toward running
When no judge is configured, the judge is unavailable, the operator passes `--no-judge`, or the paths and added lines pass 20,000 characters, an unclassified diff SHALL fire the trigger. The reason SHALL be `judge not configured`, `judge unavailable`, `judge off` or `judge state over 20000 characters`. The judge is not asked about a state over the limit. The operator's `--security` flag SHALL fire it whatever the classes say.

#### Scenario: No judge
- **WHEN** `SB_AGENT_SKILLS_JUDGE` is unset for an unclassified diff
- **THEN** the trigger starts no judge and fires with the reason `judge not configured`

#### Scenario: A judge path that does not exist
- **WHEN** `SB_AGENT_SKILLS_JUDGE` names a file that does not exist
- **THEN** the trigger fires with a `judge unavailable` reason that names the path

#### Scenario: Judge down
- **WHEN** the judge prints a line of the form `<NAME>_UNAVAILABLE (<reason>)` for an unclassified diff
- **THEN** the trigger fires with the reason `judge unavailable (<reason>)`

#### Scenario: Diff too large for the judge
- **WHEN** the changed paths and added lines of an unclassified diff pass 20,000 characters
- **THEN** the trigger fires with the reason `judge state over 20000 characters`, and the judge receives nothing

#### Scenario: Forced
- **WHEN** the operator runs the review with `--security` on a docs-only diff
- **THEN** the trigger fires with the reason `forced`
