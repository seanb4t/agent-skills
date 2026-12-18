---
verdict: <!-- approve | approve-with-notes | changes-requested -->
phase: <!-- plan | implementation -->
reviewed_at: <!-- RFC 3339 UTC -->
head: <!-- commit id the review read -->
round: <!-- the latest round. Rounds count up across both phases. -->
next_id: <!-- the number of the next ledger id. It only grows. -->
lenses:
  spec-lint: <!-- ok | partial | blocked | not-applicable -->
  plan-approach: <!-- plan phase: ok | partial | blocked | not-applicable -->
  plan-fit: <!-- plan phase: ok | partial | blocked | not-applicable -->
  plan-edges: <!-- plan phase: ok | partial | blocked | not-applicable -->
  verify: <!-- implementation phase: ok | partial | blocked | not-applicable -->
---
# Review

## Incomplete lenses

<!-- Present only when a lens reports partial or blocked: one line per lens with its status and its count of gaps. -->

## Questions

<!-- Plan phase only: up to two questions of each plan reviewer, as `- osr-<lens>: <question>`, or `None.`. Decide
shows them first, and their answers go into clarify.md. -->

## Intent

<!-- Plan phase only: each part of the ask (the goal of .openspec.yaml and each What Changes item) with the
requirements that carry it, from osr-plan-approach. A part with no requirement is an unaddressed blocker; a
requirement that no part names is a ctl-unasked should-fix. -->

| item | source | requirements |
|---|---|---|

## Escalation

<!-- Present only after the last retry of a verify pass, when a blocker that is no ctl-ungraded row is open: each such
blocker. No round follows on its own: decide whether the spec, the code or the test is wrong. -->

## Findings

<!-- The rows of the latest round. id: R-<n> of the ledger. severity: blocker | should-fix | suggestion | note.
scope: in-change | deviates-design | beyond-scope. mark: new-evidence (a closed or resolved row reopened) | regression (a fixed
row came back) | empty. judge: an advisory flag that never moves the verdict. consequence: wrong-behaviour |
unmet-requirement | false-test | next-change | drift, on a blocker or should-fix. -->

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

## Repeats

<!-- Findings that raise an accepted, deferred, refuted or duplicate row again at its place with no higher severity.
They do not count. A resolved row opens again instead. -->

## Accepted

<!-- Every accepted and deferred ledger row, with its severity, reason and ticket. Written by `review_merge.py triage`. -->

## Rounds

<!-- One line per round: a round is its phase, head and artifact digest. kind: pass (the agents of the phase) | check
(a later plan round: spec_check.py alone) | retry (a later implementation round: osr-verify on what failed) | narrow (a
round after an approval: osr-verify on the requirements that the changed files touch; after two of them the next one is
a pass); the `full` and `follow-up` rows of an older record read as past rounds. specs: the first 12 hex digits of the digest of
the delta specs; a change starts a new pass. resolved: the count of fixed rows that the round no longer raised.
decision: the --reason of a round that --full made a pass, an instructions gap, or the escalation. -->

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|

## Judge

<!-- One line: `judge: <n> questions, <sum> USD`, and `, stopped: <reason>` after an early stop. The judge only fills
the `judge` column of a row. It never changes a severity, a scope or the verdict. -->

## Requirements

<!-- Implementation phase only: each delta requirement with the grade of osr-verify (MET, PARTIAL, NOT MET, or `not
graded` when osr-verify did not report ok), its evidence, the reason of a grade below MET and the round that graded
it. A MET grade with no evidence reads as NOT MET. PARTIAL and NOT MET each give a ctl-requirement blocker. A retry
grades only the rows below MET and keeps the rest, but no row of a retry that it replaces. A narrow round grades the
rows that a changed file touches and the rows below MET, and keeps the rest. -->

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|

## Post-merge proofs

<!-- Implementation phase only, and only for a change with a `## Post-merge` group in tasks.md: one row for each proof
task. The merge writes the task, the requirements and the reviewed command. After the change lands,
`review_merge.py proof` writes the command that ran, its exit code and the commit. The archive gate asks for exit code 0
of the current command of each proof task. -->

| task | requirements | reviewed | ran | exit | commit |
|---|---|---|---|---|---|

## Coverage matrix

<!-- added: the round whose osr-verify graded the row. A retry or a narrow round replaces the rows of the
scenarios it grades. A retry keeps no row of a retry that it replaces. -->

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

## Verification runs

<!-- One line per run: - exit <code>: `<command>` (round <n>). The round is the one that recorded the run, and a retry
keeps it for a run that it carries. A narrow round carries no run. An older record names no round. -->

## Dropped

## Lens notes

## Ledger

<!-- Every row of every round of both phases. disposition: fixed | accepted | deferred | refuted | duplicate, set only
by `review_merge.py triage`, or resolved, set only by the merge when a round that read the change no longer raises
a fixed row (a check round closes only the ctl-spec rows). fixed_after: the latest round when triage recorded fixed. override: `operator override` on a closed blocker. consequence: as in Findings. judge: the latest flag of the judge on
the row, advice only. -->

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Reviewed files

<!-- Implementation phase only: each file of the change and each file under the change root at the reviewed head, with
its content: the blob id, `absent` for a removed file, or `sha256:<hex>` for the change's tasks.md with its marks
cleared. The change's review.md is not listed. The archive gate takes this content as the reviewed content of each
file, and the content at the reviewed head for a covered file that the table does not list. A file outside the change
root that the change edits also has `patch`, a hash of its added, removed and file mode lines from the merge base. The
cell is empty for a file of the change directory, for openspec/review.json and for a binary file. -->

| path | content | patch |
|---|---|---|

## Plan review (<date>)
