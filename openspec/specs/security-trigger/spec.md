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
When every changed path is a prose file under `docs/` or `openspec/`, or a README or changelog file with a document extension at the root, and no sensitive class matched, the trigger SHALL NOT fire, and the decision SHALL say `skip (docs only)`. When the other changed files only moved, the decision SHALL say `skip (docs and moved files only)`. A `SKILL.md`, an `AGENTS.md` and a `CLAUDE.md` SHALL have the class `agent-instructions` in each directory, also under `docs/` and `openspec/`.

#### Scenario: A changed record of a change
- **WHEN** the diff changes only the line `schema:` of `openspec/changes/x/.openspec.yaml`, and the judge answers 0.1
- **THEN** the trigger does not fire and the reason is `skip (judge p=0.10)`

#### Scenario: Plan update
- **WHEN** the diff changes only `docs/plans/a-plan.md` and `docs/log.md`
- **THEN** the trigger does not fire and the reason is `skip (docs only)`

#### Scenario: Agent instructions under docs
- **WHEN** the diff changes only `docs/CLAUDE.md`
- **THEN** the trigger fires with the class `agent-instructions`

#### Scenario: Documents and moved code
- **WHEN** the diff changes `docs/log.md` and only moves `src/a.py` to `lib/a.py`, and no judge is configured
- **THEN** the trigger does not fire and the reason is `skip (docs and moved files only)`

### Requirement: The judge decides the unclassified remainder
The judge is the command that `SB_AGENT_SKILLS_JUDGE` names. When no rule above decides, the trigger SHALL ask the judge a `noul` question about each piece of the change: could this change alter security-relevant behaviour? When the probability of one piece is 0.3 or more, the trigger SHALL fire and SHALL report that probability in the reason. Otherwise it SHALL report the highest probability. The first piece that decides, in the order of the files, SHALL give the reason.

#### Scenario: Low probability
- **WHEN** a diff changes only a shell abbreviation file and the judge answers 0.08
- **THEN** the trigger does not fire and the reason is `skip (judge p=0.08)`

#### Scenario: High probability
- **WHEN** the judge answers 0.55 for an unclassified diff
- **THEN** the trigger fires with the reason `judge p=0.55`

#### Scenario: Several low answers
- **WHEN** a diff changes three files, and the judge answers 0.05, 0.20 and 0.10 for them
- **THEN** the trigger does not fire and the reason is `skip (judge p=0.20)`

#### Scenario: One high answer among several files
- **WHEN** a diff changes three files, and the judge answers 0.05, 0.55 and 0.10 for them
- **THEN** the trigger fires with the reason `judge p=0.55`

### Requirement: The trigger fails toward running
When no judge is configured, the judge is unavailable for one piece, the operator passes `--no-judge`, or the change passes a limit, an unclassified diff SHALL fire the trigger. The limits are 100 pieces, and 20,000 characters in the lines that the marker replaces. The reason SHALL name the cause. The judge is not asked about a change that passes a limit. The operator's `--security` flag SHALL fire it whatever the classes say.

#### Scenario: No judge
- **WHEN** `SB_AGENT_SKILLS_JUDGE` is unset for an unclassified diff
- **THEN** the trigger starts no judge and fires with the reason `judge not configured`

#### Scenario: A judge path that does not exist
- **WHEN** `SB_AGENT_SKILLS_JUDGE` names a file that does not exist
- **THEN** the trigger fires with a `judge unavailable` reason that names the path

#### Scenario: Judge down
- **WHEN** the judge prints a line of the form `<NAME>_UNAVAILABLE (<reason>)` for an unclassified diff
- **THEN** the trigger fires with the reason `judge unavailable (<reason>)`

#### Scenario: Judge down for one piece
- **WHEN** a diff changes two files, and the judge answers 0.05 for one and fails for the other
- **THEN** the trigger fires with a `judge unavailable` reason

#### Scenario: Diff too large for the judge
- **WHEN** an unclassified diff adds 101 files
- **THEN** the trigger fires with the reason `judge text over 100 pieces`, and the judge receives nothing

#### Scenario: The last allowed piece
- **WHEN** an unclassified diff gives 100 pieces, and the judge answers 0.08 each time
- **THEN** the trigger does not fire

#### Scenario: One file over the limit of pieces
- **WHEN** an unclassified diff adds one file with text for more than 100 pieces
- **THEN** the trigger fires with the reason `judge text over 100 pieces`, and the judge receives nothing

#### Scenario: Much text behind the marker
- **WHEN** an unclassified diff adds one line of 20,001 characters that looks like a secret
- **THEN** the trigger fires with the reason `over 20000 characters hidden from the judge`, and the judge receives nothing

#### Scenario: Forced
- **WHEN** the operator runs the review with `--security` on a docs-only diff
- **THEN** the trigger fires with the reason `forced`

### Requirement: The judge reads one file at a time
Each piece for the judge SHALL hold the path and the added and removed lines of one file, at most 20,000 characters. A larger file SHALL give several pieces, which together hold each changed line. The judge SHALL NOT receive a document that the docs rule skips, or a file that only moved. A marker SHALL replace each line that looks like a secret.

#### Scenario: A removed check
- **WHEN** a diff only removes the line `if not user.may_edit(page): raise Forbidden()` from `views.py`
- **THEN** the judge receives the removed line, with a mark that it was removed

#### Scenario: A large file
- **WHEN** a diff adds 50,000 characters to one file, and the judge answers 0.08 each time
- **THEN** each text that the judge receives names the file and holds at most 20,000 characters, the texts hold each added line, and the trigger does not fire

#### Scenario: One line over the limit
- **WHEN** a diff adds one line of 50,000 characters
- **THEN** the judge receives the whole line in several pieces

#### Scenario: Documents beside code
- **WHEN** a diff changes `docs/guide.md` and `views.py`
- **THEN** the judge receives the text of `views.py` and no text of `docs/guide.md`

#### Scenario: A secret in a removed line
- **WHEN** a diff removes a line that holds an access key
- **THEN** the judge receives the marker in place of the line

#### Scenario: A secret at the cut of a long line
- **WHEN** a diff adds a line of 20,000 characters that ends with an access key, so the key crosses the limit of a piece
- **THEN** the judge receives the marker and no part of the line

#### Scenario: A new mode
- **WHEN** a branch only makes the file `tool` executable
- **THEN** the judge receives the path with the old and the new mode

#### Scenario: A file with no text
- **WHEN** a diff only makes `tool.py` executable
- **THEN** the judge receives the path of the file

### Requirement: A change of the git attributes fires the trigger
A change of a file with the name `.gitattributes`, in any letter case, SHALL fire the trigger with the class `hooks`, because the file names filters that git runs, and a filter can change the text that a diff shows.

#### Scenario: A filter for code
- **WHEN** a branch adds `.gitattributes` with the line `*.py filter=hide` and changes a module
- **THEN** the trigger fires with the reason `class hooks: .gitattributes`, and the judge receives nothing

### Requirement: A new commit of a submodule fires the trigger
A change of the commit or the path of a submodule SHALL fire the trigger with the class `third-party`.

#### Scenario: A submodule moves to another commit
- **WHEN** a branch changes only the commit of the submodule `vendor/lib`
- **THEN** the trigger fires with the reason `class third-party: vendor/lib`
