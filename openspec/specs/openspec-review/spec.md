# openspec-review Specification

## Purpose
An agent-driven review of an OpenSpec change: six lens agents, a checked handoff, a merged verdict in `review.md`, and a gate on `openspec archive`.

## Requirements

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

### Requirement: The envelope matches the schema
`handoff_check.py <file> [--change-root <dir>]` SHALL test an envelope against `review_handoff_schema.json`. It SHALL also reject a file stem that differs from `agent` and a duplicate finding id. It SHALL reject a finding with no evidence and a quote over 200 characters.

#### Scenario: Valid envelope
- **WHEN** the script reads a fixture envelope that follows the schema
- **THEN** it exits 0

#### Scenario: Rejected shapes
- **WHEN** the script reads an envelope with empty evidence, a 201-character quote or a duplicate finding id
- **THEN** it exits 1 and names the rule that failed

### Requirement: The envelope follows the phase and the change
The script SHALL reject a `duplication` finding without two `replaces`. It SHALL reject a `not-applicable` envelope with findings or matrix rows. It SHALL reject `verified` in a plan envelope and a `verified` value outside `pass`, `fail` and `not-run`. With `--change-root`, it SHALL reject a matrix scenario that is no heading of the change's delta specs. It SHALL reject a secret-looking string.

#### Scenario: Rejected content
- **WHEN** the script reads an envelope with a duplication without `collapse` or with an unknown scenario
- **THEN** it exits 1 and names the rule that failed

#### Scenario: Rejected verified values
- **WHEN** the script reads an envelope with an unknown `verified` value, or with `verified` in a plan envelope
- **THEN** it exits 1 and names the rule that failed

### Requirement: The merge refuses before it approves
`review_merge.py` SHALL exit 2 and write no `review.md` in these cases: the handoff directory is missing or empty, or a required lens of the phase has no envelope. If an envelope names another change, phase or head, it SHALL refuse. If an envelope fails the checker, it SHALL refuse. If `--runs` is missing in the implementation phase, it SHALL refuse.

#### Scenario: Empty directory
- **WHEN** the merge runs on an empty handoff directory
- **THEN** it exits 2 and no `review.md` exists

#### Scenario: Wrong head
- **WHEN** one envelope carries a `head` other than `--head`
- **THEN** the merge exits 2 and names the envelope

### Requirement: The merge re-reads findings of low confidence
The merge SHALL re-read every finding with `confidence` below 0.7. If its first quote is not in the cited file or artifact, the merge SHALL drop it and list it under `## Dropped`. A first evidence item that cites a dependency SHALL count as not found.

#### Scenario: Low confidence dropped
- **WHEN** a finding has `confidence: 0.6` and its quote appears nowhere in the cited file
- **THEN** `review.md` lists it under `## Dropped` and not under `## Findings`

### Requirement: The merge joins findings at one place
The merge SHALL merge findings whose first evidence items share a path and a line within two lines. It SHALL merge findings whose first evidence items share an artifact, a heading and a quote. A merged row SHALL keep the highest severity, every lens name, and every distinct claim and action with its finding id. The scope of a merged row SHALL be the widest member scope, in the order `in-change`, `deviates-design`, `beyond-scope`.

#### Scenario: Merge by location
- **WHEN** two envelopes cite the same path at lines 10 and 11, one `note` and one `should-fix`
- **THEN** `review.md` holds one row with severity `should-fix` and both lens names
- **AND** the action cell holds both actions, each after its finding id

#### Scenario: Merged scope
- **WHEN** two findings at the same location merge, one with scope `beyond-scope` and one with scope `in-change`
- **THEN** the row has scope `in-change` and holds both claims and both actions

#### Scenario: Merged out-of-scope rows
- **WHEN** two findings at the same location merge, one `deviates-design` and one `beyond-scope`
- **THEN** the row has scope `deviates-design` and the `scope_basis` of that member

#### Scenario: Three lines apart
- **WHEN** two findings cite the same path at lines 10 and 13, and two more cite one dependency file at lines 10 and 13
- **THEN** `review.md` holds four rows

#### Scenario: One heading, two claims
- **WHEN** two findings cite the heading `D4` of `design.md`, one with the quote `the batch is empty` and one with `the counts differ`
- **THEN** `review.md` holds two rows, each with its own claim and action

#### Scenario: One heading, one quote
- **WHEN** two lenses cite the heading `D4` of `design.md` with quotes that differ only in spaces and line breaks
- **THEN** `review.md` holds one row with both lens names

#### Scenario: A merged row keeps every action
- **WHEN** three findings with three different actions merge into one row, one of them as a bridge between the other two
- **THEN** the row holds all three ids, all three claims and all three actions, each after its finding id

#### Scenario: Equal actions appear once
- **WHEN** two findings with the same action text merge into one row
- **THEN** the row holds the action once, after both finding ids

#### Scenario: Two dependency items
- **WHEN** two findings cite `batch.go` of one dependency at lines 10 and 12
- **THEN** `review.md` holds one row
- **AND** with the same path and line in two versions of the dependency, it holds two rows

#### Scenario: Dependency evidence stays apart
- **WHEN** a dependency item and a repository item cite the same `path` and `line`, and the repository file holds the quote
- **THEN** `review.md` holds two rows
- **AND** with `confidence: 0.6`, the dependency finding is listed under `## Dropped`

### Requirement: Verification runs match the matrix rows
The merge SHALL match verification runs to the items of each matrix row and write `verified`. A name in an item or in a text cell of an older review matches a command only as a whole word.

#### Scenario: Runner keys
- **WHEN** `verification-runs.txt` holds a pytest path, a `Class.method` and a suite file name
- **THEN** each matches the matrix row whose item names it
- **AND** the row's `verified` is `pass` for exit 0 and `fail` otherwise

### Requirement: The merge adds the controller rows
The merge SHALL add the controller rows `ctl-verify`, `ctl-unmatched` and `ctl-uncovered` as `blocker`, and `ctl-not-run`, `ctl-absent`, `ctl-weak` and `ctl-lens` as `should-fix`. `ctl-not-run` SHALL appear in the implementation phase only. The required lenses of each phase SHALL come from the `phases` object of `review_handoff_schema.json`. The merge SHALL write `not-applicable` for the lenses outside the phase.

#### Scenario: Controller rows
- **WHEN** the handoff holds a `covered` row with a failed run, a run that matches no row and a `covered` row with no run
- **AND** a delta scenario has no row, and a lens is `partial`
- **THEN** `review.md` holds one row each for `ctl-verify`, `ctl-unmatched`, `ctl-not-run`, `ctl-absent` and `ctl-lens`

### Requirement: The verdict follows the severities
The rule SHALL read the rows of `## Findings` whose ledger disposition is empty or `fixed`. Any such `blocker` SHALL give `changes-requested`, whatever its scope. Otherwise any such `in-change` `should-fix`, or any `not-run` row, SHALL give `approve-with-notes`. Otherwise the verdict SHALL be `approve`. A `suggestion`, a `note` and an out-of-scope `should-fix` SHALL not change the verdict.

#### Scenario: Verdict rules
- **WHEN** the merge runs on three handoffs: one with a `blocker`, one with only an `in-change` `should-fix`, and one with only `note` rows and every row `pass`
- **THEN** the verdicts are `changes-requested`, `approve-with-notes` and `approve`

#### Scenario: Out-of-scope rows do not move the verdict
- **WHEN** a handoff holds a `beyond-scope` `should-fix`, a `deviates-design` `should-fix` and an `in-change` `suggestion`
- **AND** it holds no other row, and every matrix row is `pass`
- **THEN** the merge gives the verdict `approve`

#### Scenario: An out-of-scope blocker still counts
- **WHEN** the merge runs on a handoff whose only row is a `blocker` with scope `beyond-scope`
- **THEN** the verdict is `changes-requested`

#### Scenario: The gate skips accepted rows
- **WHEN** an implementation `review.md` says `verdict: approve`, its only findings row is the `blocker` `R-2`, and the ledger shows `R-2` as `accepted`
- **THEN** the archive gate allows the command

#### Scenario: The gate uses the same rule
- **WHEN** an implementation `review.md` says `verdict: approve` and its only findings row is a `should-fix` with scope `beyond-scope`
- **THEN** the archive gate allows the command

### Requirement: The implementation phase keeps the plan review
In the implementation phase the merge SHALL keep the plan-phase findings and matrix under `## Plan review (<date>)`.

#### Scenario: Plan review survives
- **WHEN** the merge runs twice in the implementation phase after a plan-phase run
- **THEN** `review.md` still holds the `## Plan review (<date>)` section with the plan findings and matrix

### Requirement: The archive gate runs from the plugin hooks and allows outside its scope
A `PreToolUse` hook on `Bash` in the plugin's Claude Code hooks and in its Codex hooks SHALL run `openspec_review_gate.py`. The hook SHALL allow a command with no archive stage. It SHALL allow a repository with no `openspec/` root, if it can read the directory of the archive. It SHALL allow a change whose schema is not `spec-driven-reviewed`, read from its `.openspec.yaml`, else from `config.yaml`. `OPENSPEC_REVIEW_GATE=off` SHALL disable it.

#### Scenario: Other repositories
- **WHEN** the gate can read the directory of the archive, and the session's working directory has no `openspec/` root or the change uses `spec-driven`
- **THEN** the hook allows the command and prints nothing

#### Scenario: Escape variable
- **WHEN** `OPENSPEC_REVIEW_GATE=off` is set and the command archives a change with no `review.md`
- **THEN** the hook allows the command

#### Scenario: The Codex hooks
- **WHEN** the Codex hook file of the plugin is read
- **THEN** it has one `PreToolUse` group, and the matcher of that group matches the tool name `Bash` and no other tool name
- **AND** the second command of the group runs `openspec_review_gate.py` with `--harness codex`

#### Scenario: The same decision in Codex
- **WHEN** the gate runs with `--harness codex` and the command archives a change with no `review.md`
- **THEN** the gate denies the command with the missing-file reason
- **AND** with an approving `review.md`, the gate allows the command and prints nothing

#### Scenario: An answer that both read
- **WHEN** the gate denies a command, with `--harness claude` or with `--harness codex`
- **THEN** its answer is one JSON object with the key `hookSpecificOutput` and no other key
- **AND** that object holds `hookEventName` with the value `PreToolUse`, `permissionDecision` with the value `deny`, a `permissionDecisionReason` that is not empty, and no other key

### Requirement: The gate recognizes both archive forms
An archive stage runs `openspec archive`, or `mv` from a path under `openspec/changes/` to one under `openspec/changes/archive/`. The gate SHALL find the stage after wrappers and shell operators, with heredoc bodies stripped. It SHALL take the change from the positional argument or the `mv` source, else from the single active change. If several changes are active and one of them uses `spec-driven-reviewed`, it SHALL deny with a hint. If none of them uses it, it SHALL allow.

#### Scenario: Wrappers and heredocs
- **WHEN** the command is `env X=1 npx openspec archive <change>`, or `bash -c "openspec archive <change>"`, or a heredoc whose body mentions `openspec archive`
- **THEN** with no `review.md`, the first two are denied with the missing-file reason
- **AND** with an approving `review.md`, the first two are allowed
- **AND** the heredoc is allowed in both cases

#### Scenario: The mv form
- **WHEN** the command is `mv openspec/changes/<change> openspec/changes/archive/2026-11-07-<change>` and the change has no `review.md`
- **THEN** the hook denies with the same reason as for `openspec archive <change>`

#### Scenario: Several active changes
- **WHEN** the command is `openspec archive` with no change name and `openspec/changes/` holds two active changes, one of them on `spec-driven-reviewed`
- **THEN** the hook denies with a hint to name the change
- **AND** with both changes on `spec-driven`, the hook allows

### Requirement: The gate denies without an approving implementation review
The hook SHALL deny when `review.md` is missing, says `phase: plan` or says `verdict: changes-requested`. It SHALL deny when `lenses` lacks a name of `phases.implementation` in `review_handoff_schema.json`, or holds an unknown or `blocked` status. The six lens names of an earlier record SHALL count as complete. It SHALL deny when the verdict that the merge's rule computes from `## Findings` differs from the frontmatter, and on any exception, with its text.

#### Scenario: Allowed archive
- **WHEN** the command is `openspec archive <change> --yes` and the change's `review.md` says `phase: implementation` and `verdict: approve-with-notes`
- **AND** `review.md` lists `verify: ok` and has no open `blocker` row
- **THEN** the hook allows the command

#### Scenario: Denied archive
- **WHEN** `review.md` is missing, or says `phase: plan`, or says `verdict: changes-requested`
- **THEN** the hook denies with a reason that names the file, the condition and `OPENSPEC_REVIEW_GATE=off`

#### Scenario: Denied on lenses or findings
- **WHEN** `review.md` lacks `lenses`, or lists `verify: blocked`, or says `verdict: approve` over an open `blocker` row
- **THEN** the hook denies with a reason that names the file, the condition and `OPENSPEC_REVIEW_GATE=off`

#### Scenario: Error inside the decision
- **WHEN** `review.md` has unreadable frontmatter
- **THEN** the hook denies and the reason holds the parser's error text

#### Scenario: No status for the verify agent
- **WHEN** an approving implementation `review.md` lists the six lenses of an earlier record, each `ok`, and no `verify`
- **THEN** the hook allows the command

#### Scenario: A blocked verify agent
- **WHEN** the `lenses` map of an approving `review.md` lists `verify: blocked`
- **THEN** the hook denies with a reason that names `verify`

### Requirement: A finding carries a scope
Every finding in an envelope SHALL carry `scope`: `in-change`, `deviates-design` or `beyond-scope`. `handoff_check.py` SHALL reject a finding without `scope`. It SHALL reject a finding whose scope is not `in-change` unless the finding carries `scope_basis`: one evidence item of the artifact form that cites `proposal.md` or `design.md`.

#### Scenario: Scope missing
- **WHEN** the checker reads an envelope with a finding that has no `scope` key
- **THEN** it exits 1 and names the finding id and the rule

#### Scenario: Out-of-scope finding without a basis
- **WHEN** the checker reads a finding with `scope: beyond-scope` and no `scope_basis`
- **THEN** it exits 1 and names the finding id and the rule

#### Scenario: Basis cites another artifact
- **WHEN** a finding has `scope: deviates-design` and its `scope_basis` cites `tasks.md`
- **THEN** the checker exits 1 and names the finding id and the rule

#### Scenario: Valid basis
- **WHEN** a finding has `scope: deviates-design` and its `scope_basis` cites a heading of `design.md` with a quote
- **THEN** the checker exits 0

### Requirement: The scope basis quotes the cited artifact
With `--change-root`, `handoff_check.py` SHALL reject a `scope_basis` with a heading that the cited artifact does not hold. It SHALL also reject one with a quote that is not under that heading. It SHALL compare with whitespace squashed, and match the heading text at any `#` level. A line inside a fenced code block SHALL not count as a heading. When two headings have the cited text, a quote under either one SHALL pass. It SHALL apply its quote-length and secret rules to `scope_basis`.

#### Scenario: Invented heading
- **WHEN** a `scope_basis` cites `design.md` under a heading that `design.md` does not hold
- **THEN** the checker exits 1 and names the finding id and the heading

#### Scenario: A secret in the basis
- **WHEN** a `scope_basis` quote holds `api_key = sk_live_0123456789abcdef`
- **THEN** the checker exits 1 and names the finding id and the secret rule

#### Scenario: A hash line in fenced code
- **WHEN** the cited heading holds a fenced code block with a `# comment` line, and the quote comes after the block
- **THEN** the quote counts as under the heading, and the `# comment` line is no heading the basis can cite

#### Scenario: Quote not under the heading
- **WHEN** a `scope_basis` quote appears in `design.md` but under another heading
- **THEN** the checker exits 1 and names the finding id

### Requirement: Severity has a word for an optional improvement
The severity words SHALL be `blocker`, `should-fix`, `suggestion` and `note`, in that order of rank. The `severity_definitions` object of the handoff schema SHALL define each word, and the shared agent text SHALL state the same definitions. A `blocker` must be fixed before the change ships. A `should-fix` is a defect with a stated consequence that the change can ship with. A `suggestion` is an improvement, and a `note` asks for no action.

#### Scenario: Suggestion accepted
- **WHEN** the checker reads a finding with `severity: suggestion` and `scope: in-change`
- **THEN** it exits 0

#### Scenario: Suggestion merges below should-fix
- **WHEN** a `suggestion` and a `should-fix` merge at one location, and a `suggestion` and a `note` merge at another
- **THEN** the first row has severity `should-fix` and the second has severity `suggestion`

#### Scenario: Lens text defines the words
- **WHEN** `render_agents.py` writes the four `osr-*` agents
- **THEN** each rendered agent file defines the three `scope` words and the five `consequence` words
- **AND** it holds each definition of `severity_definitions` word for word

### Requirement: A finding can name the earlier row it repeats
A finding can carry `prior`, the `R-<n>` id of an earlier ledger row. With `--prior <file>`, `handoff_check.py` SHALL reject a `prior` id that the file does not hold. If `<handoff>/prior.json` exists, the merge SHALL pass it as `--prior`.

#### Scenario: Unknown prior id
- **WHEN** the checker runs with `--prior prior.json` on a finding with `prior: R-9`, and `prior.json` holds `R-1` to `R-4`
- **THEN** it exits 1 and names `R-9`

#### Scenario: The merge checks prior ids
- **WHEN** the handoff directory holds `prior.json` with `R-1` to `R-4` and an envelope tags a finding `prior: R-9`
- **THEN** the merge exits 2, names `R-9`, and writes no `review.md`

### Requirement: Every scope cell is a scope word
The merge SHALL write one of the three scope words in every `scope` cell of `## Findings`. The gate SHALL read a missing `scope` column as `in-change`. It SHALL deny an empty cell or a word that is not a scope word.

#### Scenario: Misspelt scope
- **WHEN** an implementation `review.md` has a `## Findings` row whose `scope` cell is `beyond`
- **THEN** the gate denies and names the row and the cell

### Requirement: The scope label uses the out-of-scope text
The lens text SHALL tell each lens to read the `Out of scope` section of `proposal.md` and the non-goals of `design.md`. It SHALL state that a finding whose fix is in one of them has the scope `beyond-scope`, with that section as its basis. The judge SHALL get the `Out of scope` section of `proposal.md` with its scope question.

#### Scenario: Lens text names the out-of-scope text
- **WHEN** each `osr-*` agent is rendered
- **THEN** its text names the `Out of scope` section of `proposal.md` and the non-goals of `design.md` as sources of `beyond-scope`

#### Scenario: The judge gets the out-of-scope section
- **WHEN** `proposal.md` has an `Out of scope` section, and the merge asks the judge a scope question
- **THEN** the text that the judge gets holds that section

#### Scenario: A proposal with no out-of-scope section
- **WHEN** `proposal.md` has no `Out of scope` section, and the merge asks the judge a scope question
- **THEN** the merge exits 0, and the text that the judge gets names no such section

### Requirement: The merge records the reviewed content
An implementation merge SHALL record each reviewed file and a hash of its content in `review.md`. The reviewed files SHALL be the files that differ between the reviewed head and its merge base with the base. The base is `--base`, else the default branch. A moved file SHALL count as one removed file and one new file. The merge SHALL write no record for an empty list. The record SHALL leave out the `review.md` of the change. The hash of the `tasks.md` of the change SHALL ignore checkbox marks.

#### Scenario: The record of an implementation merge
- **WHEN** the implementation merge runs with `--base main`, and the reviewed head changes two files against its merge base with `main`
- **THEN** `review.md` lists those two files under `## Reviewed files`, each with its content hash

#### Scenario: A file that the change removes
- **WHEN** the reviewed head removes a file that its merge base holds
- **THEN** `## Reviewed files` lists that file with the word `absent`

#### Scenario: A file that the change moves
- **WHEN** the reviewed head moves a file of its merge base to a new path
- **THEN** `## Reviewed files` lists the old path with the word `absent` and the new path with its content hash

#### Scenario: A merge with no base
- **WHEN** the implementation merge runs with no `--base`, and the repository has a default branch
- **THEN** `## Reviewed files` lists the files that differ from the merge base with that branch

#### Scenario: A merge with no default branch
- **WHEN** the implementation merge runs with no `--base`, and no default branch names a commit
- **THEN** the merge exits 0, and `review.md` holds no reviewed-content record

### Requirement: An evidence item can cite a dependency file
An evidence item SHALL have one of three forms. The form for a file of a pinned dependency SHALL hold `dependency`, `path`, `line` and `quote`. The `dependency` value SHALL name the module and its version, with a non-empty text on each side of the last `@`. The secret rule SHALL apply to it, but a version of exactly 40 hexadecimal digits after the `@` SHALL pass. `review.md` SHALL show such an item as `<dependency>:<path>:<line>`.

#### Scenario: Dependency evidence passes the checker
- **WHEN** `handoff_check.py` reads a finding whose evidence is `{"dependency": "github.com/cockroachdb/pebble/v2@v2.1.7", "path": "batch.go", "line": 1237, "quote": "..."}`
- **THEN** it exits 0

#### Scenario: A dependency with no version or with a secret
- **WHEN** `handoff_check.py` reads evidence items with the `dependency` values `pebble`, `@v1.2.3` and `pebble@`
- **AND** it reads one whose `dependency` is a 40-character run of letters and digits with no `@`-version of 40 hexadecimal digits, such as `pebble@AKIA` followed by 36 letters and digits
- **THEN** it exits 1 for each, with a schema problem for the first three and a `secret` problem for the last

#### Scenario: A scoped package and a commit pin
- **WHEN** `handoff_check.py` reads evidence items with the `dependency` values `@types/node@20.1.0` and `actions/checkout@` followed by 40 hexadecimal digits
- **THEN** it exits 0 for both

#### Scenario: Mixed forms are rejected
- **WHEN** `handoff_check.py` reads an evidence item with both `dependency` and `artifact`
- **THEN** it exits 1 and names the schema rule that failed

### Requirement: A duplication finding names its kind
The schema SHALL allow the finding key `duplication_kind`. Its values are `change-internal`, `change-vs-repo`, `third-copy` and `concept`. `handoff_check.py` SHALL reject a `duplication` finding without it. It SHALL reject the key on a finding of another category. A `third-copy` finding SHALL have the severity `blocker` or `note`. A finding of another kind SHALL have the severity `should-fix`. The script SHALL reject every other pair.

#### Scenario: Kind present
- **WHEN** the script reads a `duplication` finding with `duplication_kind: third-copy`, severity `blocker` and a valid `collapse`
- **THEN** it exits 0
- **AND** it exits 0 for `third-copy` with `note`, and for `change-internal` with `should-fix`

#### Scenario: Kind missing or misplaced
- **WHEN** the script reads a `duplication` finding without `duplication_kind`, or an `unmotivated` finding with it
- **THEN** it exits 1 and names the rule `duplication-kind`

#### Scenario: Every pair of kind and severity
- **WHEN** the script reads one `duplication` finding for each of the twelve pairs of a kind and a severity
- **THEN** it exits 0 for `third-copy` with `blocker` or `note`, and for the other three kinds with `should-fix`
- **AND** it exits 1 with the rule `duplication-kind` for the other seven pairs

#### Scenario: An unknown kind
- **WHEN** the script reads a `duplication` finding with `duplication_kind: fourth-copy`
- **THEN** it exits 1 and names the rule `duplication-kind`

### Requirement: The secret rule passes long names
The secret rule SHALL NOT reject a run of 40 or more letters that holds no digit, `+` or `=`. A run in which every letter is a hexadecimal digit is the exception. It SHALL NOT reject a Go test function name. Such a name starts with `Test`, `Benchmark`, `Fuzz` or `Example` in exactly that case, and an upper-case letter or `_` follows. It SHALL still reject a run of 40 or more characters that holds a digit and is no such name.

#### Scenario: A long test name is quoted
- **WHEN** a finding quotes `TestBoundedWriterFlushesBatchWhenTheEntryCountReachesTheCap2`
- **THEN** `handoff_check.py` reports no `secret` problem

#### Scenario: A long name with no digit is quoted
- **WHEN** a finding quotes a 40-letter run that holds the letter `z` and no digit
- **THEN** `handoff_check.py` reports no `secret` problem

#### Scenario: A key-shaped run is still refused
- **WHEN** three findings quote 40-character runs of letters and digits that start with `Testi`, `testA` and `TESTA`
- **AND** a fourth finding quotes a 40-letter run with one `=`, a fifth quotes a 40-letter run with one `+`, and a sixth quotes 64 times the letter `a`
- **THEN** `handoff_check.py` exits 1 with a `secret` problem for each

### Requirement: The hand-back gate tests a lens envelope
`evidence_gate.py handback` SHALL act on a hand-back of an agent `sb-agent-skills:osr-<lens>`. It SHALL take the envelope path from the last `File:` line of the report, stripped of surrounding spaces and backticks. It SHALL run `handoff_check.py` on that file as a separate process. The change root, the phase and the head SHALL come from `prompts/<agent>.txt` of the same directory. If the checker reports a problem, the gate SHALL deny the hand-back.

#### Scenario: A bad envelope goes back to its lens
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-fit` whose envelope has `notes` as a string
- **THEN** it prints a `deny` decision

#### Scenario: A valid envelope passes
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-test-coverage` with a valid envelope that holds matrix rows, in a handoff directory whose path holds a space
- **THEN** it prints nothing and exits 0

#### Scenario: The File line has backticks or comes twice
- **WHEN** the report of `sb-agent-skills:osr-fit` holds two `File:` lines, and the last one names a valid envelope inside backticks with a trailing space
- **THEN** the gate prints nothing and exits 0

#### Scenario: A lens repairs its envelope in one run
- **WHEN** a lens agent hands back during a plan review with an envelope whose `notes` is a string
- **THEN** a `denied` marker exists for that agent run, and the envelope then passes `handoff_check.py`
- **AND** the controller restarts no agent

### Requirement: A lens denial has its own reason
The reason of a denied lens hand-back SHALL hold the checker lines and an order to write the envelope again. It SHALL NOT hold the JSON report shape that the gate asks of the other suite agents.

#### Scenario: The reason names the checker line
- **WHEN** the gate denies a hand-back of `sb-agent-skills:osr-fit` whose envelope has `notes` as a string
- **THEN** the reason holds the checker line for `notes` and the path of the envelope, and no `"findings"` shape

### Requirement: The gate refuses a missing or unreadable envelope
The gate SHALL deny a hand-back of a lens whose report has no `File:` line with an absolute path, unless the report holds the line `Status: blocked`. It SHALL deny a hand-back whose file does not exist or is not named `<agent>.json`. It SHALL deny a file that is not valid JSON. Each denial SHALL name its cause.

#### Scenario: The envelope is not JSON
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-approach` whose envelope file holds the text `not json`
- **THEN** it prints a `deny` decision, and the reason holds the JSON error

#### Scenario: The report names no file
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-approach` whose report has no `File:` line, or whose `File:` line holds a relative path
- **THEN** it prints a `deny` decision that asks for the absolute envelope path

#### Scenario: A blocked lens with no envelope passes
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-approach` whose report holds `Status: blocked` and no `File:` line
- **THEN** it prints nothing and exits 0

#### Scenario: The file is absent or belongs to another lens
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-fit` whose `File:` line names a path that does not exist
- **AND** it reads a second hand-back of `sb-agent-skills:osr-fit` whose `File:` line names a valid `osr-approach.json`
- **THEN** it prints a `deny` decision for each, and each reason names its cause

### Requirement: The checker compares the envelope identity
`handoff_check.py` SHALL accept `--expect-change`, `--expect-phase` and `--expect-head`. For each one given, it SHALL report a problem with the rule `identity` if the envelope holds another value. The merge SHALL make its comparison with the same function. The gate SHALL pass the directory name of the change root, the phase and the head from the prompt file.

#### Scenario: A wrong head is reported
- **WHEN** the script reads a valid envelope with `--expect-head` set to another commit id
- **THEN** it exits 1, and the `identity` line names both values

#### Scenario: A valid envelope has the change name
- **WHEN** the gate reads a valid envelope whose `change` is the directory name of the `change root:` line
- **THEN** it prints nothing and exits 0

#### Scenario: The gate passes the handoff values
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-fit` whose envelope is valid and holds a `head` other than the `head:` line of `prompts/osr-fit.txt`
- **THEN** it prints a `deny` decision that holds the `identity` line

### Requirement: The gate sends a lens back once
The gate SHALL apply to a lens the bound it applies to every suite agent. It SHALL deny at most one hand-back for each agent run. If the second hand-back of a run still fails, it SHALL let it through and write one line to `evidence-gate.jsonl`. If the hook input has no agent id, it SHALL let a failing hand-back through and write one line.

#### Scenario: The second failure passes and is logged
- **WHEN** the same run of `sb-agent-skills:osr-fit` hands back twice with an envelope that fails both times
- **THEN** the first hand-back is denied, the second prints nothing, and `evidence-gate.jsonl` holds one line for the run

#### Scenario: No agent id
- **WHEN** the gate reads a failing hand-back of `sb-agent-skills:osr-fit` with no `agent_id`
- **THEN** it prints nothing, exits 0 and writes one line

### Requirement: The gate passes a lens it cannot test
If `prompts/<agent>.txt` is absent or lacks a `phase:`, `change root:` or `head:` line, the gate SHALL let the hand-back through and write one line to `evidence-gate.jsonl`. It SHALL do the same if `UV` is not set, if the checker process does not start, and if it runs longer than 8 seconds. It SHALL do the same if the process exits 1 and prints no problem line, or exits 2 with no `unreadable:` line.

#### Scenario: The prompt file is absent
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-fit` from a directory with no `prompts/osr-fit.txt`
- **THEN** it prints nothing, exits 0 and writes one line that names the absent file

#### Scenario: The checker does not start or runs long
- **WHEN** the gate reads three hand-backs of `sb-agent-skills:osr-fit`: one with `UV` not set, one with a checker command that does not exist, and one with a checker that runs past the limit
- **THEN** it prints nothing, exits 0 and writes one line for each

#### Scenario: The checker fails without a problem line
- **WHEN** the checker process exits 1 with an empty standard output, as `uv` does with no network and a cold cache
- **THEN** the gate prints nothing, exits 0 and writes one line

#### Scenario: Other suite agents are not changed
- **WHEN** the gate reads a hand-back of `sb-agent-skills:review-scope` with a valid report, and one of an agent with no `sb-agent-skills:` prefix
- **THEN** it prints nothing and exits 0 for both, as it does today

### Requirement: The gate runs the checker on the hook interpreter
The gate SHALL start the checker with `--no-managed-python` and `--python` set to its own interpreter.

#### Scenario: A hostile project interpreter
- **WHEN** the gate runs for a lens from a directory with a `.venv`, a `.python-version` and `UV_PYTHON` that all name another interpreter
- **THEN** that interpreter does not run

### Requirement: The checker never ends in a traceback
For every JSON value, `handoff_check.py` SHALL exit 0, or exit 1 with at least one problem line on standard output. For a file that is not JSON, it SHALL exit 2 with a line that starts with `unreadable:`.

#### Scenario: Wrong types
- **WHEN** the script reads an envelope whose `collapse.replaces` is the number 5, and one whose matrix `scenario` is a list
- **THEN** it exits 1 for each and prints a `schema` line

#### Scenario: Random field types
- **WHEN** a test replaces one random field of a valid envelope with a random JSON type, over 20 seeds
- **THEN** each run exits 0 or exits 1 with a problem line

### Requirement: The checker reads the envelope time
`handoff_check.py` SHALL reject a `generated_at` value that is not an RFC 3339 date and time with the offset `Z` or `+00:00`.

#### Scenario: Three times and seven non-times
- **WHEN** the script reads envelopes with the `generated_at` values `2026-11-09T21:00:00Z` and `2026-11-09T21:00:00+00:00`
- **AND** it reads an envelope with `2026-11-09T21:00:00.123Z`
- **AND** it reads envelopes with `2026-11-09T21:00:00+01:00`, `2026-11-09T21:00:00-00:00`, `2026-11-09 21:00:00Z` and `2026-02-30T21:00:00Z`
- **AND** it reads envelopes with `2026-W45-1T21:00:00Z`, `2026-11-09T21:00:00.000` and `generated at some time`
- **THEN** it exits 0 for the first three, and exits 1 with the rule `generated-at` for the other seven

#### Scenario: The controller time passes the rule
- **WHEN** the tests read the `now:` value of each recorded prompt under `tests/fixtures/openspec-review/prompts-plan`
- **THEN** each value passes the `generated-at` rule

### Requirement: The shared body holds the only list of envelope keys
The shared lens body SHALL name every top-level key of the envelope schema with its type. It SHALL name every key of a finding, of a matrix row, of the three evidence forms and of `collapse`. It SHALL say that the `scenario` of a row is the heading text with no prefix. It SHALL hold one complete example envelope. No lens body SHALL list the finding keys.

#### Scenario: Keys match the schema
- **WHEN** the tests read `review_handoff_schema.json` and the rendered `osr-fit` agent file
- **THEN** every key under `properties` appears in the file in backticks
- **AND** so does every key of `$defs.finding`, `$defs.row`, `$defs.collapse` and each evidence form

#### Scenario: The example is valid
- **WHEN** the tests extract the JSON example from `agents/bodies/osr-common.md`
- **THEN** it passes the schema and every checker rule

#### Scenario: One copy of the finding keys
- **WHEN** the tests read the six `agents/bodies/osr-<lens>.md` bodies
- **THEN** none holds the sentence that starts with `Each finding carries`

### Requirement: Each lens has its own id prefix
The `lenses` object of the schema SHALL map each lens to one id prefix, and no two lenses SHALL share a prefix. The prefix of `test-honesty` SHALL be `hon`. `handoff_check.py` SHALL reject a finding id whose prefix is not the prefix of the envelope's agent. Each lens body SHALL name the prefix that the schema maps to its lens.

#### Scenario: Six prefixes
- **WHEN** the tests read the `lenses` object of the schema and the six lens bodies
- **THEN** the six prefixes differ, and each body names the prefix of its lens

#### Scenario: A foreign prefix is refused
- **WHEN** the script reads `osr-test-honesty` envelopes with the finding ids `tes-1` and `hone-1`, and an `osr-test-coverage` envelope with `test-1`
- **THEN** it exits 1 for each and names the rule `id-prefix`
- **AND** it exits 0 for an `osr-test-honesty` envelope with `hon-1`

#### Scenario: One list of lenses
- **WHEN** the tests read the schema
- **THEN** the keys of `lenses` equal the `$defs.lens` values, and the `agent` values are `osr-` plus each key

### Requirement: Each lens file states its turn limit
Each rendered lens file SHALL state the turn limit of its agent, taken from `maxTurns` in `agents/agents.yaml`. It SHALL state the turn at which the lens stops reading, which is the limit minus 15. A rendered agent file with no shared lens body SHALL hold no such sentence. Every agent entry with a shared body SHALL have a `maxTurns` above 15.

#### Scenario: The limit comes from the agent entry
- **WHEN** `render_agents.py` writes `osr-approach` with `maxTurns: 60`
- **THEN** the rendered file states a turn limit of 60 and a stop turn of 45
- **AND** with `maxTurns: 90` in the entry, it states 90 and 75

#### Scenario: Every shared-body agent has a limit
- **WHEN** the tests read `agents/agents.yaml`
- **THEN** every entry with `shared` has a `maxTurns` above 15, and its rendered file holds the sentence

#### Scenario: Other agents get no sentence
- **WHEN** `render_agents.py` writes `review-lint`, which has `maxTurns: 15` and no shared body
- **THEN** the rendered file holds no stop-turn sentence

### Requirement: A lens leaves an envelope before its turn limit
The shared lens body SHALL tell a lens to write an envelope with `status: partial` before its first repository read. That envelope SHALL name every requirement and decision of the change in `gaps`. The body SHALL tell a lens to write the envelope again at half of the limit. It SHALL tell a lens to write the final envelope at the stop turn. `handoff_check.py` SHALL reject an envelope with `status: partial` and no `gaps` entry that holds text.

#### Scenario: The body orders three writes
- **WHEN** the tests read `agents/bodies/osr-common.md`
- **THEN** it names the early envelope with `status: partial`, the write at half of the limit and the final write at the stop turn

#### Scenario: Partial needs a gap
- **WHEN** the script reads `partial` envelopes with the `gaps` values `[]`, `[""]` and `["  "]`, and one with one gap that holds text
- **THEN** it exits 1 with the rule `partial-gaps` for the first three, and exits 0 for the last

### Requirement: The review names incomplete lenses
If a lens of the phase reports `partial` or `blocked`, `review.md` SHALL hold an `## Incomplete lenses` section directly under `# Review`. The section SHALL name each such lens, its status and its count of gaps. It SHALL say that the verdict covers only what the lenses checked. The claim of the `ctl-lens` row SHALL hold the count of gaps. If every lens of the phase reports `ok`, the section SHALL be absent.

#### Scenario: One partial lens
- **WHEN** the merge runs on a handoff whose `approach` envelope has `status: partial` and five `gaps`
- **THEN** `review.md` holds `## Incomplete lenses` before `## Findings`, with a line that names `approach`, `partial` and 5
- **AND** the `ctl-lens` row's claim holds `5`

#### Scenario: One blocked lens with no gaps
- **WHEN** the merge runs on a handoff whose `fit` envelope has `status: blocked` and no `gaps`
- **THEN** the section names `fit`, `blocked` and 0

#### Scenario: All lenses complete
- **WHEN** the merge runs on a handoff whose lenses all report `ok`
- **THEN** `review.md` holds no `## Incomplete lenses` heading

### Requirement: A lens judges the change at head alone
The shared agent body SHALL tell an agent never to read `review.md` of the change. It SHALL tell an agent to write one finding per defect instance, so that two decisions with the same fault are two findings. It SHALL tell an agent to copy the `now:` line of the prompt into `generated_at`. It SHALL tell an agent to stop with `Status: blocked` if the prompt has no `now:` line.

#### Scenario: The rules are in every lens file
- **WHEN** the tests read the four rendered `osr-*` agent files
- **THEN** each one forbids a read of `review.md` and states the rule of one finding per defect instance
- **AND** each one names the `now:` line as the source of `generated_at`, and the `blocked` stop without it

### Requirement: A blocker or should-fix finding states its consequence
A finding with severity `blocker` or `should-fix` SHALL carry `consequence`: `wrong-behaviour`, `unmet-requirement`, `false-test`, `next-change` or `drift`. The `consequence_definitions` object of the handoff schema SHALL define each word. `handoff_check.py` SHALL reject a `blocker` or `should-fix` finding without it, and SHALL accept a `suggestion` or `note` without it. It SHALL reject `drift` on a finding whose category is not `duplication`.

#### Scenario: Should-fix without a consequence
- **WHEN** the checker reads a finding with `severity: should-fix` and no `consequence`
- **THEN** it exits 1 and names the missing `consequence`

#### Scenario: Should-fix with a consequence
- **WHEN** the checker reads a finding with `severity: should-fix` and `consequence: false-test`
- **THEN** it exits 0

#### Scenario: Suggestion without a consequence
- **WHEN** the checker reads a finding with `severity: suggestion` and no `consequence`
- **THEN** it exits 0

#### Scenario: An unknown consequence
- **WHEN** the checker reads a finding with `severity: blocker` and `consequence: style`
- **THEN** it exits 1

#### Scenario: Drift outside a duplication
- **WHEN** the checker reads a `should-fix` finding with `consequence: drift` and a category other than `duplication`
- **THEN** it exits 1 and names `drift`

### Requirement: The merge keeps the consequence
The merge SHALL write the consequence of each row in a `consequence` column of `## Findings` and of `## Ledger`. A merged row SHALL keep the consequence of its highest-severity finding. A controller row SHALL carry `unmet-requirement`.

#### Scenario: Consequence column
- **WHEN** the merge reads a `should-fix` finding with `consequence: wrong-behaviour`
- **THEN** its `## Findings` row and its `## Ledger` row both show `wrong-behaviour`

#### Scenario: A controller row
- **WHEN** the merge adds a `ctl-not-run` row
- **THEN** the row shows the consequence `unmet-requirement`

### Requirement: Each round lists its changed line ranges
The `files` command SHALL take `--handoff <dir>` and write `diff-files.txt` and `diff-hunks.txt` there. `diff-hunks.txt` SHALL hold one line per hunk: the path, the new-side start and the count of new lines, from the hunks that `ChangedText` keeps for the bound. A hunk that only removes lines SHALL have the count 0 and git's new-side start. A deleted file SHALL have the line `<path> 0 0`. Each prompt SHALL carry the path of `diff-hunks.txt` on a `diff-hunks.txt:` line.

#### Scenario: A changed range
- **WHEN** the diff of a round changes lines 40 to 42 of `scripts/a.py`
- **THEN** `diff-hunks.txt` holds the line `scripts/a.py 40 3`

#### Scenario: A removed block
- **WHEN** the diff of a round only removes lines of `scripts/a.py` after its new line 9
- **THEN** `diff-hunks.txt` holds the line `scripts/a.py 9 0`

#### Scenario: A removal at the top of a file
- **WHEN** the diff of a round only removes the first three lines of `scripts/a.py`
- **THEN** `diff-hunks.txt` holds the line `scripts/a.py 0 0`

#### Scenario: A deleted file
- **WHEN** the diff of a round deletes `scripts/old.py`
- **THEN** `diff-hunks.txt` holds the line `scripts/old.py 0 0`

#### Scenario: Prompt line
- **WHEN** the controller writes the prompt files of a round
- **THEN** each prompt file holds one `diff-hunks.txt:` line with an absolute path

### Requirement: The controller recommends an action for each open row
Triage SHALL have two steps, Decide and Record. In Decide, the controller SHALL show one recommended action, and its rule, for each open row. A `blocker` gets fix. A `should-fix` whose consequence is `wrong-behaviour` or `unmet-requirement` gets fix. Any other `should-fix` and every `suggestion` get log, into the review's one follow-up issue. A `note` gets none. The operator SHALL accept or change each recommendation before any triage command runs. Only a `blocker` fix SHALL lead to a new pass.

#### Scenario: The rule in the skill
- **WHEN** `SKILL.md` of `sb-agent-skills:openspec-review` is read
- **THEN** its Decide step states the three actions and the two consequences of a `should-fix` that gets fix, and says that only a `blocker` fix leads to a new pass

#### Scenario: A should-fix that gets fix
- **WHEN** Decide reads an open `should-fix` row with consequence `wrong-behaviour` and one with consequence `drift`
- **THEN** it recommends fix for the first and log for the second

#### Scenario: Record after the fix
- **WHEN** `SKILL.md` of `sb-agent-skills:openspec-review` is read
- **THEN** its Record step runs `triage <id> fixed --evidence <commit>` only after the fix commit exists, and then `triage --defer-open` once

### Requirement: The skill states the review lifecycle
`SKILL.md` SHALL state the lifecycle in this order: the exploration, the clarify step, the spec check, the plan pass or its skip, Decide, the `blocker` fixes, Record, the implementation, the test runs, the verify pass, the verify retries, then the archive gate or the escalation.

#### Scenario: Lifecycle in the skill
- **WHEN** `SKILL.md` of `sb-agent-skills:openspec-review` is read
- **THEN** a Lifecycle section names the twelve stages in that order

### Requirement: The gate compares reviewed content, not paths
The covered files SHALL be the recorded files, the files of the change and the files under the change root. Exempt paths and the change's `review.md` SHALL not count. A file's reviewed content SHALL be its recorded content, else its content at the reviewed head. A difference at the current commit, task marks and proof commands of `tasks.md` cleared, SHALL make the review stale, unless a recorded patch still matches. A delta spec with an edit that is not committed SHALL stop the archive.

#### Scenario: A squash merge with the same content
- **WHEN** the reviewed head is no ancestor of the current commit, and each recorded file has the same content at the current commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A delta spec edit that is not committed
- **WHEN** the review approves the current commit, and a delta spec of the change differs on disk from that commit
- **THEN** the gate denies the archive and names the file

#### Scenario: A reviewed head that is no commit
- **WHEN** the reviewed head is no commit of the repository, and each recorded file has the same content at the current commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A removed file stays removed
- **WHEN** the reviewed head is no ancestor of the current commit, and the record lists a file as `absent`
- **AND** the current commit holds no such file
- **THEN** the gate does not deny the archive as stale

#### Scenario: A removed file is back
- **WHEN** the reviewed head is no ancestor of the current commit, and the record lists a file as `absent`
- **AND** the current commit holds that file
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: A recorded file changed
- **WHEN** one recorded file has other content at the current commit, and no recorded patch matches it
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: Task marks only
- **WHEN** the `tasks.md` of the change differs from its reviewed content only in its checkbox marks
- **THEN** the gate does not deny the archive as stale

#### Scenario: The default branch merged into the change
- **WHEN** the reviewed head is an ancestor of the current commit
- **AND** a merge of the default branch brings a file that the change does not touch
- **THEN** the gate does not deny the archive as stale

#### Scenario: A new file of the change
- **WHEN** the reviewed head is an ancestor of the current commit
- **AND** a later commit adds a file to the change that the record does not list
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: The review committed after its round
- **WHEN** the merge wrote `review.md` at the reviewed head `A`, and commit `B` adds only that `review.md`
- **THEN** the gate does not deny the archive at `B` as stale

#### Scenario: A change file after a merge to the default branch
- **WHEN** the change merged into the default branch with its history
- **AND** `review.md` is an implementation review, and a later commit on that branch rewrote a spec delta of the change
- **THEN** the gate denies the archive, and the reason names that spec delta

#### Scenario: A record from the old merge
- **WHEN** `review.md` holds a `## Reviewed files` record that the current merge wrote, and the reviewed head is no ancestor
- **AND** each recorded file has its recorded content at the current commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A record with no patch hash
- **WHEN** `## Reviewed files` holds no patch hash, and the base branch changed another line of a recorded file
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: No record and no ancestor
- **WHEN** `review.md` holds no reviewed-content record, and the reviewed head is no commit of the repository
- **THEN** the gate denies the archive and asks for a new review

#### Scenario: A corrected proof command
- **WHEN** the `tasks.md` of the change differs from its reviewed content only in the command of a proof task
- **THEN** the gate does not deny the archive as stale

#### Scenario: A changed proof task
- **WHEN** a commit changes the `Covers:` line of a proof task, or removes the task
- **THEN** the gate denies the archive, and the reason names `tasks.md`

#### Scenario: A changed command of an ordinary task
- **WHEN** a commit changes the command of a task outside the post-merge group
- **THEN** the gate denies the archive, and the reason names `tasks.md`

### Requirement: The gate finds the files of the change from the default branch
The files of the change SHALL be the files that differ between the current commit and its merge base with the default branch. `default_branch` in `openspec_review_lib.py` SHALL name that branch: `origin/HEAD`, else `origin/main`, else `main`. With no merge base, the files of the change SHALL be empty, and the gate SHALL compare the recorded files and those under the change root, but SHALL deny a shallow clone after a later commit.

#### Scenario: No default branch
- **WHEN** the repository has no `origin/HEAD`, no `origin/main` and no `main`, and each recorded file and each file under the change root has its reviewed content
- **THEN** the gate does not deny the archive as stale, and it raises no merge-base error

#### Scenario: The origin fallback
- **WHEN** the repository has no `origin/HEAD` and has `origin/main`
- **THEN** `default_branch` returns `origin/main`

#### Scenario: A shallow clone after a later commit
- **WHEN** a shallow clone has no merge base with the default branch, and the recorded head is not the current commit
- **THEN** the gate denies the archive

### Requirement: Exempt paths never make a review stale
The exempt paths SHALL be the globs of `exempt` in `openspec/review.json` at the current commit, never in the working tree. If that file is missing, they SHALL be `docs/**`. In the implementation phase, the change's own `proposal.md` and `design.md` SHALL also be exempt. The gate SHALL not count a change to an exempt path. The `files` command SHALL leave them out of a follow-up round's lists. A file of a change's `specs/` and `openspec/review.json` itself SHALL never be exempt.

#### Scenario: A doc fix after the review
- **WHEN** a commit after the implementation round changes only `docs/reference/openspec-review.md`, and `openspec/review.json` is missing
- **THEN** the gate does not deny the archive as stale

#### Scenario: A design fix after the implementation review
- **WHEN** a commit after the implementation round changes only the change's `design.md`
- **THEN** the gate does not deny the archive as stale

#### Scenario: A spec delta after the implementation review
- **WHEN** a commit after the implementation round changes a file under the change's `specs/`, and `openspec/review.json` lists `openspec/**` as exempt
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: A configured glob
- **WHEN** `openspec/review.json` holds `{"exempt": ["notes/**"]}`, and a commit after the round changes only `docs/a.md`
- **THEN** the gate denies the archive as stale

#### Scenario: An uncommitted exempt list
- **WHEN** the working tree widens `openspec/review.json` to `**`, the commit holds `docs/**`, and a commit after the round changes `scripts/b.py`
- **THEN** the gate denies the archive, and the reason names `scripts/b.py`

#### Scenario: The exempt list is never exempt
- **WHEN** `openspec/review.json` lists `openspec/**` as exempt, and a commit after the round changes only `openspec/review.json`
- **THEN** the gate denies the archive, and the reason names `openspec/review.json`

#### Scenario: Exempt files leave the follow-up list
- **WHEN** a follow-up round's diff changes `docs/a.md` and `scripts/b.py`
- **THEN** `diff-files.txt` lists `scripts/b.py` and not `docs/a.md`

### Requirement: An unreadable prior file leaves the lens untested
`handoff_check.py` SHALL read the `--prior` file before the envelope. If that file is absent, or is not a JSON array of objects with an `id`, the checker SHALL print one `unreadable-prior: <path>: <error>` line on standard error and exit 3. It SHALL NOT check the envelope in that case. The gate SHALL let such a hand-back through and write one line to `evidence-gate.jsonl`, because the prior file is the controller's and the lens cannot repair it.

#### Scenario: A malformed prior file
- **WHEN** the checker reads a valid envelope with `--prior` naming a file that holds `{"id": "R-1"}`
- **THEN** it exits 3, and standard error starts with `unreadable-prior:` and the path

#### Scenario: The prior file is absent or malformed
- **WHEN** the gate reads two hand-backs of `sb-agent-skills:osr-fit` whose prompt file has a `prior:` line, one naming a file that does not exist and one naming a file that holds `{"id": "R-1"}`
- **THEN** it prints nothing, exits 0 and writes one line for each that holds `unreadable-prior:`

### Requirement: The gate refuses an ok report over a partial envelope
The gate SHALL deny a hand-back of a lens whose last `Status:` line says `ok` while its envelope has `status: partial`. It SHALL read the word without case, backticks, asterisks, underscores or trailing punctuation. The reason SHALL say that the envelope still has `status: partial` and that the lens must write its final envelope. A report whose `Status:` line says `partial` over the same envelope SHALL pass.

#### Scenario: The final write is missing
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-fit` with `Status: ok`, and the envelope holds `status: partial` and the gap `Requirements and decisions not yet read`
- **THEN** it prints a `deny` decision whose reason says that the envelope still has `status: partial`

#### Scenario: A decorated or repeated Status line
- **WHEN** the gate reads hand-backs of `sb-agent-skills:osr-fit` over the same envelope with `Status: `ok``, with `**Status:** OK.`, and with `Status: partial` followed by `Status: ok`
- **THEN** it prints a `deny` decision for each

#### Scenario: An honest partial report
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-fit` with `Status: partial` over the same envelope
- **THEN** it prints nothing and exits 0

### Requirement: The secret rule passes code that reads a secret
The secret rule SHALL NOT reject an assignment to a key-like name when the value is a name, or a dotted chain of names, followed by `(`, `[` or `::`. Such a value is code that reads the secret. A `::` after the key-like name SHALL NOT count as an assignment. A literal value SHALL still be rejected.

#### Scenario: Code in a login change
- **WHEN** a quote holds `let password = password.expose().to_owned();`, `token = os.environ["TOKEN"]`, `api_key: config.api_key(),`, `let secret = Secret::new(value);` or `token::refresh(client)`
- **THEN** `handoff_check.py` reports no `secret` problem

#### Scenario: A literal value
- **WHEN** a quote holds `password=hunter2!!`, `token = "abc.defghij"`, `password=P.ssw0rd99` or `password=hunter2abc.`
- **THEN** `handoff_check.py` exits 1 with a `secret` problem

### Requirement: The plan pass runs three reviewers once
The plan phase SHALL run `spec_check.py`, then `osr-plan-approach`, `osr-plan-fit` and `osr-plan-edges` in parallel, once per change. After the fixes, the controller SHALL run `spec_check.py` again and SHALL start no second plan pass. Only `--full --reason <text>` SHALL start one, and `## Rounds` SHALL record the reason.

#### Scenario: One pass
- **WHEN** the operator runs `/sb-agent-skills:openspec-review <change> plan`, fixes the two `blocker` rows and records them as `fixed`
- **THEN** `## Rounds` holds one plan round with three agent statuses, and the skill recommends the implementation phase

#### Scenario: A second pass needs a reason
- **WHEN** the operator runs the plan phase again with no `--full`
- **THEN** the controller runs only `spec_check.py` and starts no agent
- **AND** with `--full --reason "the design changed after the first pass"`, it starts the three agents and `## Rounds` records the reason

### Requirement: The plan agents have fixed models and tools
In Claude Code each plan agent SHALL have `maxTurns: 60` and the tools Read, Grep, Glob and Write. `osr-plan-approach` and `osr-plan-edges` SHALL run on `model: opus` with `effort: high`. `osr-plan-fit` SHALL run on `model: sonnet` with `effort: medium`. Only `osr-plan-edges` SHALL also have `Bash`.

#### Scenario: Models and tools
- **WHEN** `render_agents.py` writes the three plan agents into `plugins/sb-agent-skills/agents/`
- **THEN** each file has the model, effort and tools that the requirement names, and only `osr-plan-edges.md` lists `Bash`

### Requirement: The approach reviewer keeps the classes of the approach lens
`osr-plan-approach` SHALL carry the classes `unaddressed`, `unmotivated`, `false-rejection`, `stale-citation`, `unproducible`, `undocumented-deviation`, `paper-mitigation`, `answered-open-question` and `no-rollback`. It SHALL check `## Requirement map` of `design.md` against the decisions it names.

#### Scenario: The classes in the agent file
- **WHEN** the tests read the rendered `osr-plan-approach.md`
- **THEN** it names the nine classes and `## Requirement map`

### Requirement: The fit reviewer reads the fit rulebook
`osr-plan-fit` SHALL read `references/fit-lens.md` of the skill first and carry its categories. It SHALL put a `collapse` object on each `duplication` finding. It SHALL check `## Reuse` of `design.md` against the closest existing pattern and the library preference rows.

#### Scenario: The rulebook in the agent file
- **WHEN** the tests read the rendered `osr-plan-fit.md`
- **THEN** it names `references/fit-lens.md`, the category `duplication` and `## Reuse`

### Requirement: The edges reviewer keeps the classes of the invariant and coverage lenses
`osr-plan-edges` SHALL carry the classes `unenforced`, `no-boundary-test`, `property-candidate`, `weakened`, `runtime-rejects`, `wrong-edge`, `uncovered-scenario`, `weak-assertion` and `breaking-unproven`. It SHALL check `## Invariants` and `## Not covered` of `design.md`, and the scenarios that the `Covers:` lines of the tasks reach.

#### Scenario: The classes in the agent file
- **WHEN** the tests read the rendered `osr-plan-edges.md`
- **THEN** it names the nine classes, `## Invariants` and `## Not covered`

#### Scenario: An edge run
- **WHEN** `osr-plan-edges` runs an enforcement script on an edge input
- **THEN** it writes the input under the handoff directory, and it runs no test command of the repository

### Requirement: Each plan reviewer reads the authoring contract
Before the plan agents start, the controller SHALL write the output of `openspec instructions <artifact> --change <name> --json` for `proposal`, `clarify`, `specs`, `design` and `tasks` to `<handoff-dir>/instructions/<artifact>.json`. Each plan agent prompt SHALL name that directory. Each plan agent text SHALL tell the agent to judge an artifact against the `instruction` and `rules` of its file, and to raise no finding that asks for more than they ask.

#### Scenario: The files exist first
- **WHEN** the controller starts the plan agents
- **THEN** `<handoff-dir>/instructions/` holds the five JSON files, and each prompt file names the directory

#### Scenario: OpenSpec cannot run
- **WHEN** `openspec instructions` exits non-zero for one artifact
- **THEN** the controller writes no file for it, starts the agents, and `review.md` records the gap under the round

### Requirement: A plan blocker names what it breaks
A plan agent SHALL give a finding the severity `blocker` only when its evidence quotes the requirement, scenario, `proposal.md` line or `goal` that the defect breaks, and its claim states the wrong result. `handoff_check.py` SHALL refuse an `osr-plan-*` `blocker` whose evidence holds no item of the artifact form that cites a delta spec, `proposal.md`, `clarify.md` or `.openspec.yaml`. When an agent is unsure between two severities, its text SHALL tell it to take the lower one.

#### Scenario: A blocker with no artifact evidence
- **WHEN** the checker reads an `osr-plan-fit` envelope with a `blocker` whose only evidence item cites a path in the repository
- **THEN** it exits 1 and names the finding and the rule `plan-blocker-basis`

#### Scenario: A blocker that quotes the requirement
- **WHEN** an `osr-plan-edges` `blocker` cites a heading of a delta spec with a quote under it, and states the wrong result
- **THEN** the checker exits 0

#### Scenario: The lower severity
- **WHEN** the three rendered plan agent files are read
- **THEN** each one tells the agent to take the lower severity when it is unsure

### Requirement: The plan pass checks the proposal's intent
`osr-plan-approach` SHALL map the `goal` of `.openspec.yaml`, if any, and each `## What Changes` item of `proposal.md` to the requirements that carry it, in an `intent` list. A part of the goal or an item that nothing carries SHALL be a `blocker` with category `unaddressed` and consequence `unmet-requirement`. A requirement that no item asks for SHALL be a `should-fix` with category `unasked` and consequence `next-change`. The merge SHALL write the list as `## Intent` in `review.md`.

#### Scenario: An item with no requirement
- **WHEN** `proposal.md` lists `A small change skips the plan agents`, and no delta spec carries it
- **THEN** the `osr-plan-approach` envelope holds an `unaddressed` `blocker` that quotes that item

#### Scenario: A goal the proposal drops
- **WHEN** the `goal` asks that the review verify what was built, and no requirement grades the implementation
- **THEN** the envelope holds an `unaddressed` `blocker` that quotes the goal

#### Scenario: The intent table
- **WHEN** the merge reads an `osr-plan-approach` envelope with an `intent` list of four items
- **THEN** `review.md` holds `## Intent` with four rows, each with the item and its requirement names

### Requirement: Each plan reviewer reports at most ten findings and two questions
A plan agent envelope SHALL hold at most 10 findings and at most 2 `questions`. A question SHALL ask only what changes a behaviour of the change and what neither `clarify.md` nor any file or command answers. `handoff_check.py` SHALL refuse an envelope over either cap. The controller SHALL show the questions to the operator before Decide, and the author SHALL record each answer in `clarify.md`.

#### Scenario: Eleven findings
- **WHEN** the checker reads an `osr-plan-fit` envelope with 11 findings
- **THEN** it exits 1 and names the rule `finding-cap`

#### Scenario: Questions before Decide
- **WHEN** the plan envelopes hold three questions in all
- **THEN** the controller shows the three questions before it shows any recommended action

### Requirement: Two plan reviewers that find one defect make one row
The merge SHALL keep one row for findings of two plan agents with the same location and category, with the higher severity and the evidence of both.

#### Scenario: The same defect from two agents
- **WHEN** `osr-plan-approach` and `osr-plan-edges` report a finding at the same requirement heading with the same category
- **THEN** `review.md` holds one row for it

### Requirement: An edge case that is not listed is a suggestion
The agent text of the three plan agents and of `osr-verify` SHALL state this rule. A finding about an input that no scenario names and that `## Not covered` of `design.md` does not list is a `suggestion` with category `unlisted-edge`. It SHALL be a `blocker` only when a stated requirement or scenario gives a wrong result for that input, and the finding SHALL then quote that requirement or scenario.

#### Scenario: The rule in every agent
- **WHEN** the four rendered `osr-*` files are read
- **THEN** each one states the `unlisted-edge` rule and its one exception

#### Scenario: A listed edge case
- **WHEN** `## Not covered` lists `an empty ledger`, and a finding is about an empty ledger
- **THEN** the agent text tells the agent to raise no finding for it

### Requirement: Rows that do not block go to one follow-up issue
In Record, one command SHALL give `deferred` to every open row that Decide logs, and open one ticket that lists them all. The skill SHALL run it after the fixes, with no operator step for each row. A `deferred` row SHALL stay closed in later passes unless new evidence reopens it.

#### Scenario: One issue
- **WHEN** the latest round has three open `should-fix` rows with consequence `next-change` and two open `suggestion` rows
- **THEN** one `triage --defer-open` command records all five as `deferred` with one ticket, and the ticket lists the five ids

#### Scenario: No open rows
- **WHEN** no row that Decide logs is open
- **THEN** the command prints `no open rows`, opens no ticket and exits 0

### Requirement: The verify pass grades every requirement with evidence
In the implementation phase, the controller SHALL run the verification commands and matrix tests. Then it SHALL start one `osr-verify` for each verify batch, in parallel. Each agent SHALL write the coverage matrix of its batch. It SHALL write one `requirements` entry per requirement of its batch, graded `MET`, `PARTIAL` or `NOT MET` with evidence. No evidence SHALL mean `NOT MET`.

#### Scenario: Tests run before the agent
- **WHEN** the controller runs the implementation phase
- **THEN** `verification-runs.txt` exists before the controller starts `osr-verify`

#### Scenario: Model and tools of the verify agent
- **WHEN** `render_agents.py` writes `osr-verify`
- **THEN** the file has `model: opus`, `effort: high`, `maxTurns: 60` and no `Bash` tool

#### Scenario: The skill starts one agent per batch
- **WHEN** `SKILL.md` of `sb-agent-skills:openspec-review` is read
- **THEN** it tells the controller to start one `osr-verify` for each `prompts/osr-verify-<k>.txt`
- **AND** it tells the controller to read every `osr-verify-<k>.json` for the tests that run after the agents

### Requirement: A failed grade is a blocker
For each `PARTIAL` or `NOT MET` entry of a verify envelope, the merge SHALL add a `blocker` row with consequence `unmet-requirement`. It SHALL refuse an `ok` envelope that misses a requirement of its batch.

#### Scenario: One entry for each requirement
- **WHEN** the delta specs add four requirements and modify one, all in one batch, and the `ok` `osr-verify` envelope holds four entries
- **THEN** the merge exits 2 and names the requirement with no entry

#### Scenario: A requirement not met
- **WHEN** the envelope grades `The gate names the file` as `NOT MET`
- **THEN** `review.md` holds a `blocker` row with consequence `unmet-requirement` that names that requirement

### Requirement: The verify pass reads the change through OpenSpec
Before `osr-verify` starts, the controller SHALL write `openspec instructions apply --change <name> --json` to `<handoff-dir>/instructions/apply.json`. The agent SHALL read the artifacts from its `contextFiles` and the tasks from its `tasks`. It SHALL also read `clarify.md` and the `goal` of `.openspec.yaml`, which `contextFiles` may leave out, so that it grades the change against what was asked.

#### Scenario: The file exists first
- **WHEN** the controller starts `osr-verify`
- **THEN** `instructions/apply.json` exists, and the prompt file names it

#### Scenario: The ask is read too
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** it tells the agent to read `clarify.md` and the `goal` of `.openspec.yaml`

### Requirement: The verify pass checks tasks, decisions and invariants
`osr-verify` SHALL check the completeness and coherence of OpenSpec's verify step. A task that `apply.json` lists as not done, and that is no proof task, SHALL be a `blocker` with consequence `unmet-requirement`. A decision of `design.md` that the code does not follow SHALL be a `should-fix` with consequence `drift`. An `I<n>` of `## Invariants` not enforced at its `Enforced:` path, or whose test does not exist, SHALL be a `blocker` with consequence `wrong-behaviour`.

#### Scenario: An open task
- **WHEN** `apply.json` lists task 2.3 as not done
- **THEN** the envelope holds a `blocker` that names task 2.3

#### Scenario: An invariant enforced elsewhere
- **WHEN** `I1` names `scripts/openspec_review_gate.py`, and the check lives only in `scripts/review_merge.py`
- **THEN** the envelope holds a `blocker` that names `I1` and both paths

### Requirement: The verify pass checks that each new test can fail
`osr-verify` SHALL read each new or changed test. It SHALL report a `mock-echo`, `tautology`, `no-assertion`, `disabled`, `constant`, `masked-check`, `vacuous-gate` or `not-our-code` as a `blocker`, and a `weak-assertion` as a `should-fix`. A finding SHALL cite the test's file and line, with consequence `false-test`. A requirement whose only evidence is a test with one of these findings SHALL be graded `PARTIAL`.

#### Scenario: A tautology
- **WHEN** a new test asserts `result == result`
- **THEN** the `osr-verify` envelope holds a `tautology` `blocker` with consequence `false-test` that cites the test's line

#### Scenario: Weak evidence
- **WHEN** the only test for `The gate names the file` asserts only that the output is not empty
- **THEN** the envelope holds a `weak-assertion` `should-fix` and grades that requirement `PARTIAL`

#### Scenario: The checker holds the severity of a masked check
- **WHEN** `handoff_check.py` reads a `masked-check` finding with `severity: should-fix`
- **THEN** it exits 1 and says that the finding must be a `blocker` with consequence `false-test`

#### Scenario: The checker holds the severity of a test of other code
- **WHEN** `handoff_check.py` reads a `not-our-code` finding with `severity: should-fix`
- **THEN** it exits 1 and says that the finding must be a `blocker` with consequence `false-test`

#### Scenario: A test of other code that the project relies on
- **WHEN** a new test calls a function of the project that uses a library, and asserts the result of that function
- **THEN** the envelope holds no `not-our-code` finding

#### Scenario: A test of outside behavior that the design relies on
- **WHEN** a new test proves only the behavior of a library, and `design.md` says that the change relies on that behavior
- **THEN** the envelope holds a `not-our-code` `blocker` that cites the test's line

#### Scenario: A test of the text of a document
- **WHEN** a new test asserts only that the README holds a phrase, and no code of the project reads the README
- **THEN** the envelope holds a `not-our-code` `blocker` that cites the test's line

#### Scenario: A test of a file that the product reads
- **WHEN** a new test asserts that the code of the project refuses its configuration file with a key removed
- **THEN** the envelope holds no `not-our-code` finding

#### Scenario: A test of the text of a configuration file
- **WHEN** a new test asserts only that a configuration file holds a key, and runs no code of the project
- **THEN** the envelope holds a `not-our-code` `blocker` that cites the test's line

### Requirement: A small change skips the plan pass
A change SHALL be small when its delta specs hold at most 3 ADDED or MODIFIED requirements, no REMOVED requirement and no RENAMED requirement, and `proposal.md` holds no `BREAKING` item. For a small change, the plan phase SHALL run `spec_check.py` and no agent, and `review.md` SHALL record `plan: skipped`. `--plan-pass` SHALL start the plan agents for a small change. The implementation phase SHALL run for every change.

#### Scenario: A small change
- **WHEN** the change adds two requirements, removes none, and its proposal has no `BREAKING` item
- **THEN** the plan phase runs only `spec_check.py`, and `review.md` records `plan: skipped`

#### Scenario: A removed requirement
- **WHEN** the change adds one requirement and removes one
- **THEN** the controller starts the three plan agents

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

### Requirement: The prior step splits the verify requirements into batches
WHEN the prior step plans a verify pass, it SHALL split the delta requirements into batches. The delta requirements are the ADDED and MODIFIED ones. The prior step SHALL print one line per batch. A batch SHALL hold requirements of one capability only, in spec order. A batch SHALL hold at most 12 requirements and 40 scenarios. WHEN a capability is larger, the prior step SHALL cut it into the fewest batches under both limits.

#### Scenario: Two small capabilities
- **WHEN** the delta specs hold capability `a` with 3 requirements and capability `b` with 5, and the prior step plans a verify pass
- **THEN** it prints two batch lines, the first with the 3 requirements of `a` and the second with the 5 of `b`

#### Scenario: A capability over the requirement limit
- **WHEN** one capability holds 13 requirements with 2 scenarios each
- **THEN** the prior step prints two batches of that capability, and neither holds more than 12 requirements

#### Scenario: A capability over the scenario limit
- **WHEN** one capability holds 4 requirements with 15 scenarios each
- **THEN** the prior step prints two batches, and neither holds more than 40 scenarios

#### Scenario: One requirement over the scenario limit
- **WHEN** one requirement holds 45 scenarios
- **THEN** that requirement is a batch of its own, and the prior step prints no error

#### Scenario: Exactly at the limits
- **WHEN** one capability holds 12 requirements, or 4 requirements with 10 scenarios each
- **THEN** the prior step prints one batch for that capability

#### Scenario: One scenario past the limit
- **WHEN** one capability holds a requirement with 40 scenarios and then a requirement with 1
- **THEN** the prior step prints two batches of that capability

#### Scenario: One heading in two capabilities
- **WHEN** capability `a` and capability `b` each modify a requirement with the same heading
- **THEN** the heading is in one batch only, the batch of `a`, and that batch counts the scenarios of both

### Requirement: Each verify batch has its own prompt and envelope
WHEN the prior step plans more than one verify batch, it SHALL write `prompts/osr-verify-<k>.txt` for each batch `k`, counted from 1. Each file SHALL be a copy of `prompts/osr-verify.txt` with one more line. That `verify requirements:` line SHALL name the requirements of the batch. The prior step SHALL then remove `prompts/osr-verify.txt`. WHEN it plans one batch, it SHALL keep `prompts/osr-verify.txt` with no `verify requirements:` line, and write no batch file.

#### Scenario: Three batches
- **WHEN** the prior step plans three verify batches
- **THEN** the handoff holds `prompts/osr-verify-1.txt` to `prompts/osr-verify-3.txt`, each with one `verify requirements:` line, and no `prompts/osr-verify.txt`

#### Scenario: One batch
- **WHEN** the prior step plans one verify batch
- **THEN** the handoff holds `prompts/osr-verify.txt` with no `verify requirements:` line, and no `prompts/osr-verify-1.txt`

#### Scenario: A second run of the prior step
- **WHEN** the prior step runs twice on one handoff, first with three batches and then with two
- **THEN** the handoff holds `prompts/osr-verify-1.txt` and `prompts/osr-verify-2.txt` as its only verify prompt files

#### Scenario: A second run with one batch
- **WHEN** the prior step runs twice on one handoff, first with three batches and then with one
- **THEN** the handoff holds `prompts/osr-verify.txt` and no `prompts/osr-verify-<k>.txt`

### Requirement: A batch envelope names its batch
The envelope of verify batch `k` SHALL be `osr-verify-<k>.json` and SHALL hold `batch: k`. `handoff_check.py` SHALL accept the file name `osr-verify-<k>.json` for the agent `osr-verify`, where `k` is a whole number from 1. IF a batch envelope has no `batch` value, or one that differs from `k`, THEN it SHALL exit 1 with the rule `batch`. IF `osr-verify.json` holds a `batch` value, THEN it SHALL do the same.

#### Scenario: A matching batch
- **WHEN** `handoff_check.py` reads a valid `osr-verify-2.json` with `batch: 2`
- **THEN** it exits 0

#### Scenario: A batch file with no batch value
- **WHEN** `handoff_check.py` reads `osr-verify-2.json` with no `batch` key
- **THEN** it exits 1 with the rule `batch`

#### Scenario: A batch name of another agent
- **WHEN** `handoff_check.py` reads `osr-plan-fit-2.json` or `osr-verify-0.json`
- **THEN** it exits 1 with the rule `stem`

#### Scenario: A wrong batch number
- **WHEN** `handoff_check.py` reads `osr-verify-2.json` with `batch: 3`
- **THEN** it exits 1 with the rule `batch`

#### Scenario: A batch value without batches
- **WHEN** `handoff_check.py` reads `osr-verify.json` with `batch: 1`
- **THEN** it exits 1 with the rule `batch`

### Requirement: The merge joins the verify batches
The merge SHALL join the `requirements` entries and `matrix` rows of every verify batch envelope into one `## Requirements` table and one `## Coverage matrix`. IF one of these holds, THEN the merge SHALL exit 2, name the batch or the file and write no `review.md`. A batch prompt file has no envelope. A batch envelope has no batch. `osr-verify.json` sits beside batch envelopes. An envelope grades a requirement outside its batch. An `ok` envelope leaves out a requirement of its batch.

#### Scenario: Two ok batches
- **WHEN** batch 1 grades 3 requirements and batch 2 grades 5, both `ok`
- **THEN** `## Requirements` holds the 8 rows in spec order, and `## Coverage matrix` holds the rows of both batches

#### Scenario: A missing batch envelope
- **WHEN** the handoff holds three batch prompt files and two batch envelopes
- **THEN** the merge exits 2, names batch 3, and writes no `review.md`

#### Scenario: A requirement of another batch
- **WHEN** batch 1 grades a requirement that batch 2 holds
- **THEN** the merge exits 2, names batch 1 and the requirement, and writes no `review.md`

#### Scenario: An ok batch that leaves one out
- **WHEN** batch 2 reports `ok` and grades 4 of its 5 requirements
- **THEN** the merge exits 2, names batch 2 and the requirement with no grade, and writes no `review.md`

#### Scenario: A batch envelope left from an earlier run
- **WHEN** the prior step planned two batches, and the handoff holds `osr-verify-1.json` to `osr-verify-3.json`
- **THEN** the merge exits 2, names `osr-verify-3.json`, and writes no `review.md`

#### Scenario: A single envelope beside batch envelopes
- **WHEN** the handoff holds `osr-verify.json`, `osr-verify-1.json` and `osr-verify-2.json`
- **THEN** the merge exits 2, names `osr-verify.json`, and writes no `review.md`

#### Scenario: One scenario in two batches
- **WHEN** batch 1 and batch 2 each return a matrix row for the same scenario heading
- **THEN** the merge keeps one row for each batch's requirement, and adds no `ctl-absent` row for that scenario

### Requirement: The hand-back gate tests a verify batch with its own prompt
This requirement covers the Claude Code CLI agent `sb-agent-skills:osr-verify`. WHEN `evidence_gate.py handback` reads its hand-back with the envelope `osr-verify-<k>.json`, the gate SHALL accept that file name. It SHALL use `prompts/osr-verify-<k>.txt` of the same directory, and read the change root, the phase and the head from that file.

#### Scenario: A batch hand-back
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-verify` whose `File:` line names `osr-verify-2.json`, and the handoff holds `prompts/osr-verify-2.txt` and no `prompts/osr-verify.txt`
- **THEN** the gate runs `handoff_check.py` with the values of `prompts/osr-verify-2.txt`

#### Scenario: A batch name of another agent at hand-back
- **WHEN** the gate reads a hand-back of `sb-agent-skills:osr-plan-fit` whose `File:` line names `osr-plan-fit-2.json`
- **THEN** it prints a `deny` decision that names the file

### Requirement: An ungraded requirement adds one row
IF a `partial` or `blocked` verify envelope leaves out a requirement of its batch, and the requirement is `not graded` after the merge, THEN the merge SHALL add one `ctl-ungraded` row for it. The row SHALL name the requirement and have no consequence. Its severity SHALL be `should-fix` in a pass and `blocker` in any other round. The merge SHALL add no `ctl-absent` row for a scenario of an ungraded requirement. A scenario of a graded requirement with no matrix row SHALL still get `ctl-absent`.

#### Scenario: A partial batch
- **WHEN** a `partial` batch of a verify pass holds 10 requirements with 40 scenarios, and grades 4 requirements with 16 matrix rows
- **THEN** `## Findings` holds 6 `ctl-ungraded` rows of severity `should-fix`, no `ctl-absent` row, and one `ctl-lens` row of `verify`

#### Scenario: A requirement left ungraded by an earlier round
- **WHEN** `## Requirements` shows `The tool prints help` as `not graded` from an earlier round, and the retry leaves it out again
- **THEN** `## Findings` holds one `ctl-ungraded` `blocker` for it, and no `ctl-absent` row for its scenarios

#### Scenario: A failing requirement that a partial retry leaves out
- **WHEN** an earlier round graded `The tool prints help` as `NOT MET`, and a `partial` retry batch gives it no grade
- **THEN** `## Requirements` keeps `NOT MET` from the earlier round, `## Findings` holds no `ctl-ungraded` row for it, and the verdict is `changes-requested`

#### Scenario: A graded requirement with a missing row
- **WHEN** a `partial` batch grades a requirement with 3 scenarios and returns rows for 2
- **THEN** `## Findings` holds one `ctl-absent` row that names the third scenario

#### Scenario: Decide on an ungraded row
- **WHEN** the controller runs `decide` on a review with an open `ctl-ungraded` row of severity `should-fix`
- **THEN** it recommends `log` for that row

#### Scenario: A requirement that a narrow round leaves out
- **WHEN** a `partial` envelope of a narrow round leaves out `The tool prints help`, which the round had to grade
- **THEN** `## Findings` holds one `ctl-ungraded` `blocker` for it, and no `ctl-absent` row for its scenarios

### Requirement: Partial verify batches make one lens row
WHEN one or more verify batches report `partial` or `blocked`, the merge SHALL add one `ctl-lens` row for the lens `verify`. Its claim SHALL hold the summed count of gaps. `## Incomplete lenses` SHALL name `verify`, the worst status, the summed gaps and the numbers of the incomplete batches.

#### Scenario: Two partial batches
- **WHEN** batch 1 is `ok`, batch 2 is `partial` with 3 gaps and batch 3 is `partial` with 2 gaps
- **THEN** `## Findings` holds one `ctl-lens` row for `verify` whose claim holds `5`, and `## Incomplete lenses` names batches 2 and 3

#### Scenario: A blocked batch
- **WHEN** batch 1 is `partial` and batch 2 is `blocked`
- **THEN** `## Incomplete lenses` names `verify` with the status `blocked`

### Requirement: The verify pass checks what each wait in a test proves
For each wait that a new or changed test relies on, `osr-verify` SHALL name the state that the next step needs and the component that holds it. IF the wait does not prove that state there, THEN the agent SHALL write an `unproven-wait` `blocker` with consequence `false-test`. It SHALL cite the test's file and line, and name the order of events in which the test fails with correct code. IF the agent cannot name that order, THEN it SHALL write a note and no finding.

#### Scenario: The checker holds the severity
- **WHEN** `handoff_check.py` reads an `unproven-wait` finding with `severity: should-fix`
- **THEN** it exits 1 and says that the finding must be a `blocker` with consequence `false-test`

#### Scenario: A wait finding with no test
- **WHEN** `handoff_check.py` reads an `unproven-wait` finding that cites `design.md` and no test
- **THEN** it exits 1 and says that the finding must cite the test by path and line

#### Scenario: The agent text names the wait
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** it tells the agent to read what a wait helper waits for, and says that the name of the helper is no proof
- **AND** it tells the agent to name the order of events in which the test fails with correct code
- **AND** it tells the agent to write a note and no finding when it cannot name that order

### Requirement: The verify pass grades by two questions
`osr-verify` SHALL grade each requirement by two questions. The first asks whether the code does all that the `SHALL` sentence and each scenario state. The second asks, for each scenario, whether a test that passed fails when that behavior is removed or wrong. Two full answers SHALL give `MET`, no behavior at all SHALL give `NOT MET`, and each other answer SHALL give `PARTIAL`.

#### Scenario: The agent text holds both questions
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** its section `## The grade` holds one question about the code and one about the tests, before the grade table
- **AND** the question about the code names the `SHALL` sentence and the scenarios

#### Scenario: A broken sentence needs proof
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** it tells the agent to quote the sentence and to name one input with its wrong result before it lowers a grade for that sentence
- **AND** it says that an input of `## Not covered` lowers no grade

### Requirement: The severity of a defect follows what it breaks
IF a `defect` breaks a requirement, a scenario or the ask of the change, THEN `osr-verify` SHALL write it as a `blocker`. It SHALL write each other `defect` as a `should-fix`.

#### Scenario: The agent text holds the rule
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** the row of `defect` names a `blocker` for a defect that breaks a requirement, a scenario or the ask, and a `should-fix` for each other defect

### Requirement: A local base that is behind gives way to its remote branch
WHEN `--base` names a local branch that is behind, `review_merge.py` SHALL compare with `origin/<name>`. This rule covers `phase`, `files` and `merge`. Each one SHALL name both branches on stderr. If `origin/<name>` holds each commit of the local branch and more, the branch is behind.

#### Scenario: A record after the change merged the newer remote branch
- **WHEN** local `main` is behind `origin/main`, the reviewed head merged `origin/main`, and the merge runs with `--base main`
- **THEN** `## Reviewed files` lists no file that only that merge brought in

#### Scenario: The file list with a base that is behind
- **WHEN** local `main` is behind `origin/main`, the head merged `origin/main`, and `files` runs with `--base main`
- **THEN** the list holds no file that only that merge brought in

#### Scenario: A local base that is ahead or has diverged
- **WHEN** local `main` holds a commit that `origin/main` lacks
- **THEN** the command compares with local `main`

#### Scenario: A base with no remote branch
- **WHEN** `--base` names a local branch, and `origin` has no branch of that name
- **THEN** the command compares with the local branch

### Requirement: The merge records the patch of each reviewed file
With `--base`, a merge of the implementation phase SHALL record a patch hash for each file that the change edits, outside the change root and other than `openspec/review.json`. The patch is the added lines, the removed lines and the file mode lines from the merge base to the reviewed head. A diff setting of the user or of the repository SHALL not change the hash. A binary file SHALL get no patch hash.

#### Scenario: The record of an edited file
- **WHEN** the implementation merge runs with `--base main`, and the reviewed head edits a file outside the change root
- **THEN** the row of that file in `## Reviewed files` holds a patch hash

#### Scenario: A file that the change does not edit
- **WHEN** the record lists `openspec/review.json`, and the change does not edit it
- **THEN** its row holds no patch hash

#### Scenario: A base edit in the same file
- **WHEN** the base branch adds a line far from the edit of the change, the change takes it in, and the merge runs again
- **THEN** the patch hash of the file is the same as before

#### Scenario: A diff setting of the user
- **WHEN** the git configuration names another diff algorithm and no path prefix
- **THEN** the merge records the same patch hash as with no setting

#### Scenario: A binary file and a file of the change
- **WHEN** the reviewed head edits a binary file and the change's `proposal.md`
- **THEN** neither row holds a patch hash

### Requirement: A patch keeps a file current before the change lands
A change lands with the commit that brings the `head:` line of its record to the default branch. WHILE no such commit is there, the gate SHALL accept a covered file outside the change root by its recorded patch hash. To match, the patch from the merge base with the default branch to the current commit has that hash.

#### Scenario: A base edit in a file of the change
- **WHEN** the change takes in a base commit that edits another line of a recorded file
- **THEN** the gate does not deny the archive as stale

#### Scenario: A rebased change
- **WHEN** the change is rebased over such a base commit, and the reviewed head is no commit of the repository
- **THEN** the gate does not deny the archive as stale

#### Scenario: A new edit after the review
- **WHEN** a commit after the review changes one more line of a recorded file
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: An exempt list that the base edits too
- **WHEN** the change edits `openspec/review.json`, and the change takes in a base commit that edits another line of it
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: A reverted edit
- **WHEN** a commit after the review puts a recorded file back to its content at the merge base
- **THEN** the gate denies the archive, and the reason names that file

### Requirement: A patch keeps a file current after the change lands
WHILE the default branch holds the landing commit, the gate SHALL accept a covered file outside the change root by patch in one case only. The current commit descends from the landing commit and adds no patch to the file against its merge base. The landing commit holds the reviewed content or the recorded patch. The landing commit is the newest first-parent commit of the default branch that added the `head:` line. Its patch is against its first parent.

#### Scenario: A squash merge after the base moved
- **WHEN** the default branch edits another line of a recorded file, and the change then lands as one squash commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A merge commit after the base moved
- **WHEN** the same change lands as a merge commit
- **THEN** the gate does not deny the archive as stale

#### Scenario: A later commit on the default branch
- **WHEN** a commit on the default branch after the landing commit edits a recorded file
- **THEN** the gate does not deny the archive as stale

#### Scenario: Code that changed after the review
- **WHEN** a commit after the review edits a recorded file, and the change then lands as one squash commit
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: An edit on the archive branch
- **WHEN** a branch off the default branch edits a recorded file after the landing commit
- **THEN** the gate denies the archive, and the reason names that file

#### Scenario: A checkout older than the landing commit
- **WHEN** the default branch holds the landing commit, and the current commit is the commit before it
- **THEN** the gate denies the archive, and the reason names a recorded file

### Requirement: A post-merge group holds the proof tasks
A task under a `##` heading of `tasks.md` whose title begins `Post-merge`, after an optional group number, is a proof task. `spec_check.py` SHALL fail a proof task that does not hold exactly one `Verify with` command, or that covers no requirement. It SHALL also fail a list item of a post-merge group that is not read as a task, a group with no task, and a proof task whose number another task has.

#### Scenario: A complete proof group
- **WHEN** each task under `## 3. Post-merge` holds one command and names a requirement in `Covers:`
- **THEN** `spec_check.py` reports no line for that group

#### Scenario: A heading with no number
- **WHEN** a task with `Covers: none` is under `## Post-merge`
- **THEN** `spec_check.py` fails and names the task

#### Scenario: Other headings
- **WHEN** a task with two commands is under `## 3. Checks before Post-merge`, or under `## 4. Docs` after a post-merge group
- **THEN** `spec_check.py` does not treat it as a proof task

#### Scenario: Two commands in one proof task
- **WHEN** a proof task holds two backticked commands after `Verify with`
- **THEN** `spec_check.py` fails and names the task

#### Scenario: A proof task that covers nothing
- **WHEN** a proof task says `Covers: none`
- **THEN** `spec_check.py` fails and names the task

### Requirement: The verify pass leaves a proof task open
`osr-verify` SHALL raise no `open-task` finding for a proof task. For a scenario whose only missing part is a test that a proof task supplies, it SHALL write a `post-merge` matrix row that names the task. It SHALL grade a requirement `MET` when its code holds and each untested scenario has such a row, with the task as test evidence. `osr-plan-edges` SHALL count a proof task as a planned proof.

#### Scenario: The verify agent text holds the rule
- **WHEN** the tests read the rendered `osr-verify.md`
- **THEN** it names the `post-merge` status, excepts proof tasks from `open-task`, and keeps the code question for them
- **AND** its grade rule gives `MET` when the code holds and each untested scenario has a `post-merge` row
- **AND** its list of matrix statuses holds `post-merge`

#### Scenario: The edges agent text holds the rule
- **WHEN** the tests read the rendered `osr-plan-edges.md`
- **THEN** it says that a proof task is a proof of the scenarios that it covers

#### Scenario: The controller runs no proof before the merge
- **WHEN** the tests read `SKILL.md` of `openspec-review`
- **THEN** it tells the controller to run no command of a proof task in the implementation phase

### Requirement: The merge accepts a post-merge row only for its proof task
IF a matrix row has status `post-merge`, and its task does not cover each requirement with that scenario, THEN the merge SHALL add a `blocker` row. The task of a row is its task item, or the text of a cell of an older review. A retry SHALL keep the status of a row that it does not grade again.

#### Scenario: A retry keeps a post-merge row
- **WHEN** a retry grades another requirement than the one of a `post-merge` row
- **THEN** the row keeps its status, does not count as `not-run`, and the merge adds no row for it

#### Scenario: A row for its proof task
- **WHEN** a row with status `post-merge` names a proof task whose `Covers:` holds the requirement of the scenario
- **THEN** the merge adds no row for it, and the row does not count as `not-run`

#### Scenario: A row for an ordinary task
- **WHEN** a row with status `post-merge` names a task outside the post-merge group
- **THEN** the verdict is `changes-requested`, and a finding names the scenario

#### Scenario: A row for another requirement
- **WHEN** the named proof task covers no requirement that holds the scenario
- **THEN** the verdict is `changes-requested`, and a finding names the scenario

### Requirement: The merge lists the proofs that the change owes
The implementation merge SHALL write `## Post-merge proofs` in `review.md` with one row for each proof task: the task number, the requirements, the reviewed command, and empty cells for the command that ran, the exit code and the commit.

#### Scenario: Two proof tasks
- **WHEN** the implementation merge runs for a change with two proof tasks
- **THEN** the table holds two rows with their commands and no result

#### Scenario: No proof task
- **WHEN** `tasks.md` has no post-merge group
- **THEN** `review.md` has no `## Post-merge proofs` section

### Requirement: The proof command records a run after the change lands
`review_merge.py proof` SHALL read `<exit code> <command>` lines from `--runs`, and match them before any secret filter. For each proof task whose command has a line, it SHALL record that command, the exit code of the last such line and the current commit. It SHALL refuse, and write nothing, unless the current commit descends from the landing commit on the default branch, the default branch holds the current commit, `tasks.md` is committed, and `--runs` holds a line.

#### Scenario: Before the merge
- **WHEN** `proof` runs on the branch of the change, and the default branch holds no landing commit
- **THEN** it exits 2, and `review.md` is unchanged

#### Scenario: On the change branch after the merge
- **WHEN** the change landed, and `proof` runs on a commit of the old change branch
- **THEN** it exits 2, and `review.md` is unchanged

#### Scenario: A command that looks like a secret
- **WHEN** a proof command passes a token option, and `--runs` holds that command
- **THEN** the row of its task records the run

#### Scenario: A later run of one command
- **WHEN** a command has exit code 1 in an earlier line or call, and exit code 0 in a later one
- **THEN** its row holds exit code 0

#### Scenario: After a squash merge
- **WHEN** the change landed as one squash commit, and `proof` runs on the default branch with a run of each command
- **THEN** each row holds the command, the exit code and the current commit

#### Scenario: A corrected command
- **WHEN** the command of a proof task in `tasks.md` differs from the reviewed one, and the run names the new command
- **THEN** the row keeps the reviewed command, and holds the new command as the one that ran

#### Scenario: A task with no run
- **WHEN** `--runs` has a line for one of two proof tasks
- **THEN** the other row is unchanged, and the command names that task

#### Scenario: A run of no proof task
- **WHEN** a line of `--runs` holds a command that no proof task holds
- **THEN** it exits 2 and names the command, and `review.md` is unchanged

#### Scenario: A failed run
- **WHEN** the run of a proof task has exit code 1
- **THEN** its row holds exit code 1

### Requirement: The gate asks for each proof
The gate SHALL deny an archive unless each proof task of `tasks.md` has a row with exit code 0, the command that the task holds now with white space joined, and a commit that descends from the landing commit and that the current commit descends from. It SHALL also deny while `review.md` lists a proof task that `tasks.md` at the current commit does not hold, or a post-merge group holds a list item that is not read as a task.

#### Scenario: No proof yet
- **WHEN** the change landed, and no row holds a result
- **THEN** the gate denies the archive and names each proof task

#### Scenario: A failed proof
- **WHEN** a row holds exit code 1
- **THEN** the gate denies the archive and names that task

#### Scenario: Each proof passed
- **WHEN** `proof` recorded exit code 0 for each task after a squash merge
- **THEN** the gate does not deny the archive

#### Scenario: A proof of a commit outside this history
- **WHEN** the commit of a row is no ancestor of the current commit
- **THEN** the gate denies the archive and names that task

#### Scenario: A command with a pipe and two spaces
- **WHEN** a proof command holds `|`, `\` and two spaces in a row, and `proof` recorded exit code 0 for it
- **THEN** the gate does not deny the archive

#### Scenario: A command changed after its proof
- **WHEN** the command of a proof task changes after its row got exit code 0
- **THEN** the gate denies the archive and names that task

### Requirement: The guidance places the review before the merge
The `apply` instruction of the `spec-driven-reviewed` schema, and the guidance that `openspec-review-setup` writes, SHALL place the implementation review after the last task outside the post-merge group.

#### Scenario: The schema and the setup text
- **WHEN** the tests read `schema.yaml` and the setup `SKILL.md`
- **THEN** both name the last task outside the post-merge group, and neither names the final task group

### Requirement: The edges reviewer reports a planned test that is out of scope
WHEN a plan asks for a test that is out of scope, `osr-plan-edges` SHALL report it with the category `out-of-scope-test`. Such a test is a test of a test, of a thing that the repository does not own, or of the text of a document. The finding SHALL be a `blocker` if only such a test can decide a scenario of the delta specs, and a `should-fix` if not.

#### Scenario: A scenario that only a read of a document decides
- **WHEN** the THEN step of a scenario says that the README names a flag, and its task plans a test that reads the README
- **THEN** the `osr-plan-edges` envelope holds an `out-of-scope-test` `blocker` whose evidence quotes the scenario

#### Scenario: A planned test of a fixture
- **WHEN** a task plans a test that asserts the content of a test fixture, and each scenario has another test
- **THEN** the envelope holds an `out-of-scope-test` `should-fix` that cites the task

#### Scenario: A planned test of a file that the product reads
- **WHEN** a task plans a test in which the code of the project refuses its configuration file with a key removed
- **THEN** the envelope holds no `out-of-scope-test` finding

### Requirement: The verify pass reads each read check
`osr-verify` SHALL read, at `head`, the document that each read check of `tasks.md` names. If the document does not make the statement of the read check, or the path does not exist, it SHALL report an `unstated-document` `blocker` with consequence `unmet-requirement`. The evidence SHALL quote the read check. It SHALL judge the meaning of the document, and SHALL NOT ask for the words of the statement.

#### Scenario: A document that does not make the statement
- **WHEN** a task holds ``Verify by a read of `README.md`: it says how to turn the export on.``, and the README at `head` does not name the export
- **THEN** the `osr-verify` envelope holds an `unstated-document` `blocker` whose evidence quotes the read check

#### Scenario: A document that makes the statement in other words
- **WHEN** a task holds the same read check, and the README at `head` holds a section that gives the flag `--export`
- **THEN** the envelope holds no `unstated-document` finding

#### Scenario: A read check of a path that does not exist
- **WHEN** a read check names `docs/export.md`, and no such file exists at `head`
- **THEN** the envelope holds an `unstated-document` `blocker` whose evidence quotes the read check

#### Scenario: The checker holds the severity of a failed read check
- **WHEN** `handoff_check.py` reads an `unstated-document` finding with `severity: should-fix`
- **THEN** it exits 1 and says that the finding must be a `blocker` with consequence `unmet-requirement`

### Requirement: A document item maps to the tasks that hold its read checks
WHEN a part of the ask only changes the text of a document, `osr-plan-approach` SHALL name, in the `tasks` key of its intent entry, each task whose read check carries that part. `handoff_check.py` SHALL accept an intent entry with no requirement if each task that it names holds a read check in `tasks.md`. It SHALL refuse an entry that names a task with no read check, with or without a requirement. The merge SHALL write the task numbers in the row of `## Intent`.

#### Scenario: A document item with a read check
- **WHEN** `proposal.md` lists `The README says how to turn the export on`, and task 2.3 holds a read check of `README.md` with that statement
- **THEN** the intent entry of that item holds no requirement and names task `2.3`
- **AND** the envelope holds no `unaddressed` finding that quotes the item

#### Scenario: A document item with no read check
- **WHEN** `proposal.md` lists the same item, and no task holds a read check for it
- **THEN** the envelope holds an `unaddressed` `blocker` that quotes the item

#### Scenario: An entry that names a task with no read check
- **WHEN** `handoff_check.py` reads an intent entry with no requirement that names task `2.1`, task 2.1 holds no read check, and no `unaddressed` `blocker` quotes the item
- **THEN** it exits 1 and names the rule `intent` and the task

#### Scenario: An entry with a requirement that names a task with no read check
- **WHEN** `handoff_check.py` reads an intent entry that names a requirement of the change and task `2.1`, and task 2.1 holds no read check
- **THEN** it exits 1 and names the rule `intent` and the task

#### Scenario: An entry that names a task with a read check
- **WHEN** `handoff_check.py` reads an intent entry with no requirement that names task `2.3`, and task 2.3 holds a read check
- **THEN** it reports no problem of the rule `intent`

#### Scenario: The intent table names the tasks
- **WHEN** the merge reads an intent entry with no requirement and the task `2.3`
- **THEN** the row of that item in `## Intent` holds `task 2.3`

### Requirement: A command reports whether a review record is current
WHEN `openspec_review_check.py` gets the name of a change, it SHALL exit 0 if the review record of that change is current. In every other case it SHALL exit 1 and print one reason line that names the change. A current record passes the record rules of the archive gate for its own phase. No covered file of a current record differs from its reviewed content. A change whose schema is not `spec-driven-reviewed` SHALL need no record. An error inside the command SHALL exit 1.

#### Scenario: A current plan record
- **WHEN** the change has a `review.md` with `phase: plan` and `verdict: approve`, and no file of the change directory changed after the review
- **THEN** the command exits 0

#### Scenario: A current implementation record
- **WHEN** the change has a `review.md` with `phase: implementation` and `verdict: approve-with-notes`, and no file of the change directory changed after the review
- **THEN** the command exits 0

#### Scenario: A change with no record
- **WHEN** the change uses the schema `spec-driven-reviewed` and has no `review.md`
- **THEN** the command exits 1
- **AND** the reason line names the change and the command `/sb-agent-skills:openspec-review <change> plan`, with the name of the change in it

#### Scenario: A record that asks for changes
- **WHEN** the `review.md` of the change says `verdict: changes-requested`
- **THEN** the command exits 1

#### Scenario: An approval over an open blocker row
- **WHEN** the `review.md` of the change says `verdict: approve`, and its `## Findings` table holds an open row of severity `blocker`
- **THEN** the command exits 1, and the reason line names the computed verdict `changes-requested`

#### Scenario: A record of a skipped plan pass
- **WHEN** the plan record lists each lens of the plan phase as `not-applicable`, and no file of the change directory changed after the review
- **THEN** the command exits 0

#### Scenario: A plan record that lacks a plan lens
- **WHEN** the `lenses` map of the plan record does not hold the lens `plan-edges`
- **THEN** the command exits 1

#### Scenario: A change of another schema
- **WHEN** the `.openspec.yaml` of the change says `schema: spec-driven`, and the change has no `review.md`
- **THEN** the command exits 0

#### Scenario: A change that names no schema
- **WHEN** the `.openspec.yaml` of the change holds no `schema:` key, `openspec/config.yaml` says `schema: spec-driven-reviewed`, and the change has no `review.md`
- **THEN** the command exits 1

#### Scenario: A change with no metadata file
- **WHEN** the change has no `.openspec.yaml`, `openspec/config.yaml` says `schema: spec-driven-reviewed`, and the change has no `review.md`
- **THEN** the command exits 1

#### Scenario: A name that is no change
- **WHEN** the name is no directory under `openspec/changes/`
- **THEN** the command exits 1, and the reason line holds the name

#### Scenario: A record that does not parse
- **WHEN** the `## Ledger` table of the `review.md` has a header that the merge does not write
- **THEN** the command exits 1

### Requirement: The command covers each file of the change directory
For a record of either phase, the command SHALL compare each file under the change root at the current commit with its reviewed content. The reviewed content of a file SHALL be its row in `## Reviewed files`, else its content at the recorded head. The command SHALL leave out the `review.md` of the change, SHALL ignore the checkbox marks of its `tasks.md`, and SHALL apply no exempt path. It SHALL cover no file outside the change root.

#### Scenario: A design edit after a plan review
- **WHEN** a commit after the plan review changes one sentence of the change's `design.md`
- **THEN** the command exits 1, and the reason line names `design.md`

#### Scenario: A design edit after an implementation review
- **WHEN** a commit after the implementation review changes one sentence of the change's `design.md`
- **THEN** the command exits 1, and the reason line names `design.md`

#### Scenario: Task marks after the review
- **WHEN** a commit after the review changes only checkbox marks of the change's `tasks.md`
- **THEN** the command exits 0

#### Scenario: A new task line after the review
- **WHEN** a commit after the review adds one task line to the change's `tasks.md`
- **THEN** the command exits 1, and the reason line names `tasks.md`

#### Scenario: A new file in the change directory
- **WHEN** a commit after the review adds a delta spec under the change's `specs/`
- **THEN** the command exits 1, and the reason line names the new file

#### Scenario: A file that leaves the change directory
- **WHEN** a commit after the review deletes the change's `clarify.md`
- **THEN** the command exits 1, and the reason line names `clarify.md`

#### Scenario: An exempt path that holds the change
- **WHEN** `openspec/review.json` lists `openspec/**` as exempt, and a commit after the review changes the change's `proposal.md`
- **THEN** the command exits 1

#### Scenario: A code edit after an implementation review
- **WHEN** a commit after the implementation review changes only a file outside the change root that `## Reviewed files` lists
- **THEN** the command exits 0

#### Scenario: A record with no table and a head that is gone
- **WHEN** the `review.md` holds no `## Reviewed files`, and its `head` is no commit of the repository
- **THEN** the command exits 1

### Requirement: The plan merge records the files of the change
A merge of the plan phase SHALL write `## Reviewed files` in `review.md`. The table SHALL hold each file under the change root at the reviewed head, with a hash of its content. The record SHALL leave out the `review.md` of the change. For the `tasks.md` of the change, the hash SHALL ignore the checkbox marks. IF a file of the change is not committed, or the head is no commit, THEN the merge SHALL write no record.

#### Scenario: The record of a plan merge
- **WHEN** the plan merge runs at a head that holds each file of the change
- **THEN** `review.md` lists the change's `proposal.md`, `design.md`, `tasks.md` and delta spec under `## Reviewed files`, each with its content hash
- **AND** the table holds no row for `review.md`

#### Scenario: A plan merge over a file that is not committed
- **WHEN** the plan merge runs, and the change's `design.md` differs on disk from the head
- **THEN** the merge exits 0, and `review.md` holds no `## Reviewed files`

#### Scenario: A plan merge at a head that is no commit
- **WHEN** the plan merge runs with a `--head` that names no commit
- **THEN** the merge exits 0, and `review.md` holds no `## Reviewed files`

#### Scenario: A rebase with no edit
- **WHEN** the plan merge wrote the table, and the recorded head is then no commit of the repository
- **AND** each file of the change directory has the same content at the current commit
- **THEN** `openspec_review_check.py` exits 0 for the change

#### Scenario: A rebase that edits the proposal
- **WHEN** the plan merge wrote the table, and a later commit changes the change's `proposal.md`
- **THEN** `openspec_review_check.py` exits 1 for the change, and the reason line names `proposal.md`

### Requirement: A later plan round checks the tasks of the intent table
WHEN a check round of the plan phase starts and `review.md` holds rows in `## Intent`, the prior step SHALL write one failure line for each task that a row names and that holds no read check in `tasks.md`. The line SHALL name the rule `intent`, the task and the item. IF the source of a row is `what-changes` and the text of its item is not in `proposal.md`, THEN the step SHALL skip the row. A plan pass SHALL not check the rows, because it writes the table again.

#### Scenario: A removed read check
- **WHEN** a row of `## Intent` names `task 2.3`, its item is still in `proposal.md`, and the author removed the read check of task 2.3 before a check round
- **THEN** the prior step prints a failure line with the rule `intent`, the task `2.3` and the item
- **AND** the merge of that round writes a `ctl-spec` `blocker` with that line

#### Scenario: A removed task
- **WHEN** a row of `## Intent` names `task 2.3`, its item is still in `proposal.md`, and `tasks.md` holds no task 2.3 in a check round
- **THEN** the prior step prints a failure line with the rule `intent` and the task `2.3`

#### Scenario: A read check that is still there
- **WHEN** each task that the rows of `## Intent` name holds a read check in a check round
- **THEN** the prior step prints no line of the rule `intent`

#### Scenario: One of two tasks lost its read check
- **WHEN** a row of `## Intent` names `task 2.3` and `task 2.4`, its item is still in `proposal.md`, and only task 2.4 holds a read check
- **THEN** the prior step prints one line of the rule `intent`, and it names the task `2.3`

#### Scenario: An item that the proposal dropped
- **WHEN** a `what-changes` row of `## Intent` names `task 2.3`, and the author removed both the read check of task 2.3 and the item from `proposal.md`
- **THEN** the prior step prints no line of the rule `intent`

#### Scenario: A part of the goal
- **WHEN** a `goal` row of `## Intent` names `task 2.3`, its item is not in `proposal.md`, and task 2.3 holds no read check
- **THEN** the prior step prints a failure line with the rule `intent` and the task `2.3`

#### Scenario: A new plan pass
- **WHEN** a row of `## Intent` names a task with no read check, and the operator starts a pass with `--full --reason`
- **THEN** the prior step prints no line of the rule `intent`, and the plan agents can start

#### Scenario: A record with no intent table
- **WHEN** a check round starts, and `## Intent` of `review.md` holds only `None.`
- **THEN** the prior step prints no line of the rule `intent`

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

### Requirement: The archive gate runs no program that the repository configures

Each git call of the archive gate SHALL read no configuration of the repository that it reads, and SHALL take over only the repository format and the allowlisted content values, each with a value of its pattern. The configuration of the user and of the system still applies. If the gate cannot read the repository that way, it SHALL deny, and it SHALL NOT fall back to a call that reads the repository's configuration.

#### Scenario: A setting names a program

- **WHEN** the repository's own configuration, an included file, `config.worktree`, its hook directory or a nested repository names a program
- **THEN** the gate runs no such program

#### Scenario: An ordinary repository

- **WHEN** the repository is a plain one, a linked worktree, a reftable or SHA-256 repository, or a submodule checkout, or it holds a submodule outside the change
- **THEN** an approved and committed change is allowed
- **AND** an edit of a delta spec that is not committed is denied

#### Scenario: The gate cannot read the repository

- **WHEN** the repository has an unknown extension, an unknown value of an allowlisted key, a `core.worktree` that is not its work tree, or a committed file that git cannot read
- **THEN** the gate denies, and the reason says what it cannot read

#### Scenario: An edit that git status does not show

- **WHEN** a delta spec differs from the current commit, and an index flag, an ignore rule or an equal size and time hides that from git
- **THEN** the gate denies, and the reason names the file

#### Scenario: A replace ref or a graft that changes the merge base

- **WHEN** the merge base with the default branch differs with the replace refs and grafts of the repository, and the recorded head is not the current commit
- **THEN** the gate denies

#### Scenario: Git calls that take too long

- **WHEN** the git calls of one decision do not end inside their shared time limit
- **THEN** the gate denies before the time limit of its hook

#### Scenario: A shallow clone with no merge base

- **WHEN** the clone is shallow and has no merge base with the default branch, and the recorded head is not the current commit
- **THEN** the gate denies, and the reason says to run `git fetch --unshallow`

#### Scenario: Two names of one Unicode form

- **WHEN** the delta specs hold two names that differ only in their Unicode form
- **THEN** the gate denies, and the reason names them

#### Scenario: A link in the delta specs

- **WHEN** the delta specs hold a link
- **THEN** the gate denies, and the reason names it

#### Scenario: A submodule in the delta specs

- **WHEN** the delta specs of the change hold a submodule or a nested repository that git tracks, or are inside a submodule or another repository
- **THEN** the gate denies, and the reason names it

### Requirement: A failed run blocks in a row of any status
WHEN the `verified` cell of a coverage matrix row is `fail`, the merge SHALL add one `ctl-verify` `blocker` for that row, whatever its status.

#### Scenario: A missing row whose test fails
- **WHEN** the requirement is graded `MET`, a matrix row has the status `missing` and names a test in `covered_by`, and the run of that test exits 1
- **THEN** `## Findings` holds one `ctl-verify` `blocker` that names the row, and the verdict is `changes-requested`

#### Scenario: A missing row whose test passes
- **WHEN** the same row names a test whose run exits 0
- **THEN** `## Findings` holds no `ctl-verify` row

### Requirement: The archive gate refuses an ungraded requirement
IF the `## Requirements` table of an implementation record holds a row whose grade is not `MET`, `PARTIAL` or `NOT MET`, as `not graded` is, THEN the archive gate and `openspec_review_check.py` SHALL refuse the record and name each such requirement. No disposition of a ledger row SHALL change that.

#### Scenario: A pass that stopped early
- **WHEN** an implementation `review.md` says `verdict: approve-with-notes`, lists `verify: partial`, and its `## Requirements` table shows `The tool prints help` as `not graded`
- **THEN** the hook denies the archive, and the reason names `The tool prints help`

#### Scenario: The operator accepted the row
- **WHEN** the same record shows the `ctl-ungraded` row of that requirement as `accepted`
- **THEN** the hook denies the archive

#### Scenario: Every requirement has a grade
- **WHEN** an approving implementation `review.md` holds only graded rows in `## Requirements`
- **THEN** the hook allows the command

#### Scenario: A record with no table
- **WHEN** an approving implementation `review.md` of an earlier version has no `## Requirements` section
- **THEN** the hook allows the command

#### Scenario: The record command
- **WHEN** `openspec_review_check.py` reads an implementation record with a `not graded` row and no other fault
- **THEN** it exits 1, and the reason line names the requirement

### Requirement: A matrix row lists one test or run in each item
The envelope checker SHALL require `covered_by` to be a list whose items each have one form: a test with `file` and an optional `test`, a run with the line number `run`, or a proof task with `task`. A task item SHALL be the one item of a `post-merge` row. The secret rule SHALL read each field. Each problem line SHALL say what to write.

#### Scenario: A list of items
- **WHEN** an envelope row holds a test item, a file item and a run item
- **THEN** the checker prints no line for the row

#### Scenario: A text cell
- **WHEN** an envelope row holds `covered_by` as one string
- **THEN** the checker prints a line that shows the item forms

#### Scenario: Two names in one item
- **WHEN** the `test` of an item is `test_a and test_b`, `test_a, test_b` or `test_a; test_b`
- **THEN** the checker prints a line that asks for one item for each test

#### Scenario: A compact parameter list
- **WHEN** the `test` of an item is `test_a[failed,missing]` or `test_a[failed|missing]`
- **THEN** the checker prints a line that asks for one item for each case, or the bare function

#### Scenario: A note or a run number in a name
- **WHEN** the `test` of an item is `game_a (A.b via c())` or `run 20`
- **THEN** the checker prints a line that names `reason` for the note, or the run item for the number

#### Scenario: A path in the wrong field
- **WHEN** the `file` of an item holds two files, `::` or `: `, or the `test` holds a file path
- **THEN** the checker prints a line that names the two fields

#### Scenario: A run number with no line
- **WHEN** `verification-runs.txt` of 2 lines lies beside the envelope, and a run item names 0, -1, 3 or a blank line
- **THEN** the checker prints a line that names the number, and a merge of that handoff writes no review

#### Scenario: Names that stay legal
- **WHEN** the `test` of an item is `login and logout`, `parse (empty input)`, `test_a[dir/f.py]` or `TestParse/empty`
- **THEN** the checker prints no line for the name

#### Scenario: A secret in an item
- **WHEN** the `file` or the `test` of an item holds a secret-looking string
- **THEN** the checker prints a `secret:` line for the row

#### Scenario: A task item outside a post-merge row
- **WHEN** a `covered` row holds a task item, or a `post-merge` row holds another item
- **THEN** the checker prints a line for the row

### Requirement: The review record keeps the items of a row
The merge SHALL write the `covered by` cell of a new row as the JSON list of its items, with each run number replaced by the command of that line. The cell SHALL read back unchanged. IF a run number names no line of a `--runs` file that does not lie beside the envelope, THEN the row SHALL be `not-run`.

#### Scenario: A run number becomes its command
- **WHEN** a row names run 2, and line 2 of the runs file is `0 jq -e .ok out.json`
- **THEN** the cell holds the command `jq -e .ok out.json` and no run number

#### Scenario: A command with a pipe and a backslash
- **WHEN** the command of a named run holds a `|`, a backslash, a quote and a backtick
- **THEN** the cell of `review.md` reads back as that same command

#### Scenario: A run number with no line
- **WHEN** a row names run 3, `--runs` has 2 lines and lies outside the handoff directory
- **THEN** the row is `not-run` with a reason that names run 3

#### Scenario: A text cell of an older review
- **WHEN** a later round keeps a row whose cell is the text `tests/t.py: ATests.test_a`
- **THEN** the merge reads the row as before, and the cell stays as it is

### Requirement: A test item is proved by a run of its test
A row SHALL be `fail` if a failed run names one of its items, else `not-run` if it has no item or an item has no passed run that proves it, and else `pass`. A passed run of a whole function or class proves it and each case of it, and a run of a part proves only that part. A failed run of any part fails an item of the whole or of that part.

#### Scenario: A case and a run of the whole function
- **WHEN** an item names `test_a[missing]`, and the only run is a passed run of `tests/t.py::test_a`
- **THEN** the row is `pass`

#### Scenario: A case with a failed run of another case
- **WHEN** an item names `test_a[missing]`, a run of it passed and a run of `test_a[failed]` failed
- **THEN** the row is `fail`

#### Scenario: A bare function and one case
- **WHEN** an item names `test_a`, and the only run is a passed run of `test_a[missing]`
- **THEN** the row is `not-run`

#### Scenario: Two full ids
- **WHEN** two items name two tests of one file, and each has a passed run
- **THEN** the row is `pass`

#### Scenario: One test of two has no run
- **WHEN** two items name two tests, and one has no run
- **THEN** the row is `not-run` with a reason that names it

#### Scenario: A covered row with an empty list
- **WHEN** a `covered` row holds an empty `covered_by` list
- **THEN** the row is `not-run`

#### Scenario: A part of a class or of a Go test
- **WHEN** an item names `ToolTests` or `TestParse`, and the only run is a passed run of `ToolTests::test_version` or of `TestParse/empty`
- **THEN** the row is `not-run`

#### Scenario: A failed part
- **WHEN** an item names `TestParse`, a run of it passed and a run of `TestParse/empty` failed
- **THEN** the row is `fail`

#### Scenario: A failed run beside a missing run
- **WHEN** a row has two items, a run of one failed and the other has no run
- **THEN** the row is `fail`

#### Scenario: A case id with dots and slashes
- **WHEN** an item names `ToolTests.test_a[1.5]` or `test_a[a/b]`, and a run of that case passed
- **THEN** the row is `pass`

#### Scenario: A node id of another file
- **WHEN** an item names `test_a` of `tests/t.py`, and the only run is a passed run of `tests/other.py::test_a`
- **THEN** the row is `not-run`

#### Scenario: A file item
- **WHEN** an item names only the file `tests/smoke.sh`, and the only run is a passed run of `tests/smoke.sh::one`
- **THEN** the row is `not-run`

#### Scenario: A file item with a failed run
- **WHEN** an item names only a file, a whole run of it passed and a run of one of its tests failed
- **THEN** the row is `fail`

#### Scenario: A name that its file does not define
- **WHEN** an item names `test_ghost` of an existing file that defines no `test_ghost`
- **THEN** the row is `not-run`, whatever a run says

### Requirement: A run item is proved by the identical command
A run item SHALL be proved only by a passed run whose command is the command of the item, and a failed run of that command SHALL fail the row. IF the secret filter changed the command, THEN the item SHALL never be proved, the row SHALL say why, and a failed run with the filtered text SHALL fail the row.

#### Scenario: A command that only contains the item
- **WHEN** the item holds `make check`, and the only run is `0 make check-fast && make check`
- **THEN** the row is `not-run`

#### Scenario: A failed run of the command
- **WHEN** the command of a run item exits 1 in a later round
- **THEN** the row is `fail`

#### Scenario: Two commands that the filter hides
- **WHEN** a row names a run whose command the filter changes, and another hidden command passed
- **THEN** the row is not `pass`, and its reason names the filter

### Requirement: The gate denies an archive in a directory that it cannot read
IF the directory of an archive stage holds a shell expansion that the gate cannot read, THEN the gate SHALL deny, whatever the session directory holds. The reason SHALL hold the word as the command has it, call it the directory and ask for the literal path. It SHALL NOT say that a review is missing. The gate SHALL expand no variable.

An expansion is a `$` form, a backquoted command, an unquoted glob or brace list, a `~` form that the gate does not resolve, or the `cd` operand `-`.

#### Scenario: A directory in a variable
- **WHEN** the command is `cd "$W"; openspec archive <change>`, and the session checkout holds an approved `<change>`
- **THEN** the gate denies, and the reason holds `$W` and calls it the directory

#### Scenario: No openspec root in the session directory
- **WHEN** the session directory has no `openspec/` root and the command is `cd "$W" && openspec archive <change>`
- **THEN** the gate denies with the same kind of reason

#### Scenario: Every form of expansion
- **WHEN** the operand of `cd` is `$W`, `${W}`, `$(pwd)`, `$(git rev-parse --show-toplevel)` with or without quotes, `$(ls | head -1)`, a backquoted command, an unquoted glob or brace list, `~+`, `~-`, the home of an unknown user or `-`
- **THEN** the gate denies an `openspec archive` stage that runs there, and the reason holds the word as the command has it

#### Scenario: Going up from an unreadable directory
- **WHEN** the command is `cd "$W/.."; openspec archive <change>` or `cd "$W"; cd ..; openspec archive <change>`
- **THEN** the gate denies

#### Scenario: A wrapper that moves the directory
- **WHEN** the directory comes from `env -C "$W"`, `env -C $(pwd)`, `sudo -D "$W"`, `git -C "$W"` or a `cd` before `bash -c`
- **THEN** the gate denies the archive stage

#### Scenario: A script that another shell reads
- **WHEN** the command is `bash -c 'cd "$W" && openspec archive <change>'`, a `bash <<'EOF'` body with that line, or `x=$(cd "$W"; openspec archive <change>)`
- **THEN** the gate denies

#### Scenario: A heredoc script after the cd
- **WHEN** `cd "$W"` comes before a `bash <<'EOF'` body that archives a change
- **THEN** the gate denies

#### Scenario: A heredoc of data before the cd
- **WHEN** a heredoc body that feeds `cat` holds one apostrophe, and `cd "$W" && openspec archive <change>` follows it
- **THEN** the gate denies

#### Scenario: A group in braces
- **WHEN** the command is `{ cd "$W"; openspec archive <change>; }`
- **THEN** the gate denies

#### Scenario: A later literal absolute cd
- **WHEN** the command is `cd "$W"; cd <literal absolute path> && openspec archive <change>`
- **THEN** the gate decides as it does for `cd <literal absolute path> && openspec archive <change>`

#### Scenario: Words that are literal
- **WHEN** a variable stands elsewhere, as in `echo "$X"; openspec archive <change>`, or the directory is in single quotes, or it is `~` or `~/<path>`
- **THEN** the gate decides as it did before this requirement

#### Scenario: Commands that are no archive
- **WHEN** the command is `cd "$X"; mv "$a" "$b"`, `cd "$X"; mv a b` or `cd "$X" && openspec list`
- **THEN** the gate allows it

#### Scenario: The escape variable
- **WHEN** `OPENSPEC_REVIEW_GATE=off` is set and the command is `cd "$W" && openspec archive <change>`
- **THEN** the gate allows it

### Requirement: The gate denies a change name that it cannot read
IF the change name of an archive stage holds a shell expansion that the gate cannot read, in a repository where the reviewed schema applies, THEN the gate SHALL deny. The reason SHALL hold the word as the command has it, call it the change name and ask for the literal name. It SHALL NOT say that a review is missing.

The reviewed schema applies when `openspec/config.yaml` or an active change uses `spec-driven-reviewed`.

#### Scenario: A name in a variable
- **WHEN** the command is `N=<change>; openspec archive "$N" --yes`
- **THEN** the gate denies, and the reason holds `$N` and calls it the change name

#### Scenario: Other forms
- **WHEN** the name is `${N}`, `"$(cat name)"`, `$(cat name)`, a backquoted command, a glob or a brace list
- **THEN** the gate denies, and the reason holds that word and calls it the change name

#### Scenario: A script that another shell reads
- **WHEN** the command is `bash -c 'openspec archive "$N"'`
- **THEN** the gate denies and calls `$N` the change name

#### Scenario: A repository on another schema
- **WHEN** neither the configuration nor an active change uses `spec-driven-reviewed`
- **THEN** the gate allows the command

#### Scenario: A literal name with a variable elsewhere
- **WHEN** the command is `openspec archive <change> $FLAGS` and `<change>` is approved
- **THEN** the gate allows the command

### Requirement: The gate denies a move that may be an archive
IF the source of `mv` is a change directory and the gate cannot read the destination, or the destination is the archive directory or a path in it and the gate cannot read the source, in a repository where the reviewed schema applies, THEN the gate SHALL deny. For a change directory as the source, the schema of that change counts.

#### Scenario: An unreadable source
- **WHEN** the command is `mv "$S" openspec/changes/archive/x`, `mv "$S" openspec/changes/archive/` or `mv -t openspec/changes/archive "$S"`
- **THEN** the gate denies, and the reason holds `$S`

#### Scenario: An unreadable destination
- **WHEN** the command is `mv openspec/changes/<change> "$D"` or `mv openspec/changes/<change> openspec/changes/archive/$(date +%F)-<change>`
- **THEN** the gate denies, and the reason holds the unreadable word

#### Scenario: A change on another schema
- **WHEN** the change uses `spec-driven`, the repository does not apply the reviewed schema and the command is `mv openspec/changes/<change> "$D"` or `mv "$S" openspec/changes/archive/x`
- **THEN** the gate allows it

#### Scenario: Moves that are no archive
- **WHEN** the command is `mv "$S" openspec/changes/<change>`, `mv openspec/changes/archive/old "$D"`, `mv "$S" openspec/changes/archive-notes/x` or `mv "$S" "$D"`
- **THEN** the gate allows it

### Requirement: The gate denies a move of a change that it cannot locate
IF a source of `mv` is a change directory with an unreadable directory above it, and the destination is in an archive, THEN the gate SHALL deny. IF the name of that change directory is unreadable, THEN the change name requirement applies.

#### Scenario: A variable before the openspec directory
- **WHEN** the command is `mv "$W/openspec/changes/<change>" "$W/openspec/changes/archive/x"`, `mv "$PWD/openspec/changes/<change>" openspec/changes/archive/x` or `cd "$W"; mv openspec/changes/<change> openspec/changes/archive/x`
- **THEN** the gate denies, and the reason holds `$W` and calls it the directory

#### Scenario: One word that holds both sides
- **WHEN** the command is `mv openspec/changes/{<change>,archive/<change>}` and the reviewed schema applies
- **THEN** the gate denies and calls the brace list the change name

#### Scenario: A change name in a move
- **WHEN** the command is `mv openspec/changes/"$N" openspec/changes/archive/"$N"` and the reviewed schema applies
- **THEN** the gate denies and calls `$N` the change name
