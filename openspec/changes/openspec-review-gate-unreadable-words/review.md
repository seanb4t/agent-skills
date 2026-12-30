---
verdict: approve
phase: plan
reviewed_at: 2026-12-30T13:47:19+00:00
head: d754a5d3ea5f3d43bf3d5ef2e3f718d96b95aa38
round: 2
next_id: 20
lenses:
  spec-lint: ok
  plan-approach: ok
  plan-fit: ok
  plan-edges: ok
  verify: not-applicable
  second-opinion: not-applicable
---
# Review

## Questions

None.

## Intent

| item | source | requirements |
|---|---|---|
| The archive gate must say when it cannot read a shell variable (issues 137 and 156). | goal | The gate denies an archive in a directory that it cannot read; The gate denies a change name that it cannot read; The gate denies a move that may be an archive |
| The gate denies an archive whose directory or change name it cannot read. The reason names the word, says which of the two it is, and asks for the literal value. | what-changes | The gate denies an archive in a directory that it cannot read; The gate denies a change name that it cannot read |
| **BREAKING**: some commands that pass today are denied: an archive in a directory that the gate cannot read, also after `cd -`, and an `mv` that names a change or the archive on one side and an unreadable word on the other. | what-changes | The archive gate runs from the plugin hooks and allows outside its scope; The gate denies an archive in a directory that it cannot read; The gate denies a move that may be an archive |
| No command that the gate denies today passes after the change. | what-changes | The gate denies an archive in a directory that it cannot read; The gate denies a change name that it cannot read; The gate denies a move that may be an archive |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 5bd77a4a007639d02b224047bc2a1c6002fe48d4 | aa4cc64b30f5c70a8e294b3f95349ffe8e9f9a4dff31d0752c5442511f6672d2 | 0575db4236f0 | changes-requested | 19 | 0 | 0 | 0 |  |
| 2 | plan | check | d754a5d3ea5f3d43bf3d5ef2e3f718d96b95aa38 | fd849242fae5f3a5cee321755aec104a96a62439ce8172f2c581008c2d0ade9e | 8f8e89512938 | approve | 0 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies an archive in a directory that it cannot read"],"IF the directory of an archive stage holds a shell expansion that the gate cannot read, THEN the gate SHALL deny, whatever the session directory holds."] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | D2 says that `$W/..` keeps its mark because both resolve_dir functions leave it unnormalized, but command_tokens resolves the directory of every stage again. Path.resolve() folds `<mark>W/..` into the session directory, so `cd "$W/.."; openspec archive <change>` loses the mark and an approved change of the session checkout still passes. |
| R-2 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: Every form of expansion"],"an unquoted glob or brace list, `~+` or `-`"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | No decision makes `cd -` unreadable. D2 marks a fixed list of characters that does not hold `-`, and the current reader keeps the directory unchanged for `cd -`, so the archive after it is still decided in the wrong directory. |
| R-3 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: Words that are literal"],"or the directory is in single quotes, or it is `~` or `~/<path>`"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | D2 marks each active `~` and calls each word with a mark unreadable, so `cd ~/<path> && openspec archive <change>` is denied. The spec asks for the decision of today there, and choice C6 of explore.md limits the unreadable forms to those that the gate does not resolve. |
| R-4 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A directory in a variable"],"the gate denies, and the reason names `$W` as the directory"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The reason must name `$W`, but D2 replaces seven different characters with one private-use character and carries the directory on as a path. command_start gives back only that path, so neither the original character nor the word is left for the reason, and no decision says how to get it back. |
| R-5 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: Other repositories"],"or the change uses `spec-driven`"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The move requirement and D4 have no schema condition, so `mv openspec/changes/<change> "$D"` is denied also when the change uses `spec-driven`. The scenario Other repositories says that the hook allows that command, and today the gate does allow it. |
| R-6 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies a move that may be an archive"],"IF one side of `mv` names a change directory or a path under `openspec/changes/archive/`, and the gate cannot read the other side, THEN the gate SHALL deny."] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | An unquoted command substitution that holds a space is split into several words, and only its first word gets a mark. `mv openspec/changes/alpha openspec/changes/archive/$(date +%F)-alpha` then has the unmarked destination `+%F)-alpha`, and `env -C $(git rev-parse --show-toplevel) openspec archive alpha` gets the command word `rev-parse`. The gate allows both today with no review.md (probed), and the marked reading of D2 finds neither. |
| R-7 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: Other repositories"],"**WHEN** the session's working directory has no `openspec/` root, or the change uses `spec-driven`"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | For `mv openspec/changes/beta "$D"` with beta on `spec-driven`, two requirements give opposite results. The hook SHALL allow a change on another schema, and the move requirement SHALL deny with no schema condition. The gate allows this command and `mv "$S" openspec/changes/archive/x` in a `spec-driven` repository today (probed). |
| R-8 | 1 | 1 | should-fix | deviates-design | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies a move that may be an archive"],"IF one side of `mv` names a change directory or a path under `openspec/changes/archive/`"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The requirement denies when either side names a change directory or an archive path. D4 looks only at a change directory as the source and an archive path as the destination, so `mv "$S" openspec/changes/<change>` and `mv openspec/changes/archive/x "$D"` pass against the requirement, with no recorded reason. |
| R-9 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: The move form"],"A marked pass looks at an `mv` only when the source is a change directory or the destination is under `openspec/changes/archive/`."] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The move requirement covers either side of `mv`, and D4 looks only at a change directory as the source or an archive path as the destination. For `mv "$S" openspec/changes/alpha` and `mv openspec/changes/archive/old "$D"` the requirement denies and D4 allows. Neither command is an archive. |
| R-10 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Scenario: An unreadable source"],"**WHEN** the command is `mv \\"$S\\" openspec/changes/archive/x`"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | No scenario or task tests the archive directory itself as the destination, as in `mv "$S" openspec/changes/archive/` or `mv -t openspec/changes/archive "$S"`. resolve_dir drops the trailing slash, so a check for a path under the directory misses this common form. The scenario tests only `archive/x`. |
| R-11 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies a move that may be an archive"],"A change directory or a directory above it that the gate cannot read SHALL also deny."] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | No scenario or task tests operands that are part variable and part literal, such as `mv "$W/openspec/changes/alpha" "$W/openspec/changes/archive/x"`. The gate allows it today with no review (probed). The requirement denies a directory above the change that it cannot read, but the out-of-scope line for two unreadable sides can be read as allowing it. |
| R-12 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Scenario: A wrapper that moves the directory"],"a `cd` before `bash -c`"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The plan has no test of a single-quoted `-c` script, as in `bash -c 'cd "$W" && openspec archive alpha'`. A scanner that follows the quotes of the outer command leaves this `$` unmarked, yet the inner shell expands it. The planned wrapper scenario has only a `cd` before `bash -c`. |
| R-13 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate denies a change name that it cannot read"],"The reason SHALL name the word, call it the change name and ask for the literal name."] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | Each reason must name the word, and the planned reading cannot restore it for every form. One mark stands for seven characters, so `*` and a backquote look the same as `$` afterwards. tokens_of also cuts a closing parenthesis, so `"$(cat name)"` becomes `$(cat name`. The scenarios for the other forms ask only for a denial. |
| R-14 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Risks / Trade-offs"],"An apostrophe in a shell comment confuses the scanner"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  | severity? blocker 0.70 | The plan does not say that heredoc bodies are stripped before the scanner follows the quotes. With a data body that holds `don't`, the quote state stays open, so a later `cd "$W" && openspec archive alpha` gets no mark and the old decision can allow it. No task tests this, or a heredoc body that feeds a shell and holds a variable. |
| R-15 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","Invariants"],"Test: `test_a_denied_command_stays_denied`."] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | I1 names the test `test_a_denied_command_stays_denied`, and no task plans it. Task 1.1 lists its tests and leaves this one out, so the guarantee that nothing gets looser can ship with no test. |
| R-16 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","Reuse"],"Its quote states follow `shell_stages` there."] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | The new scanner of the gate would be a second copy of the shell quote and escape rule of shell_stages. The design says its states follow that function but shares no code, and the library row names rg_hooklib for shell command reading. |
| R-17 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","Reuse"],"The scanner and the unreadable check go into `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | Reuse puts the unreadable check in the gate, but D2 also makes rg_hooklib.resolve_dir test for the mark. The mark character and its test would then exist in two files. |
| R-18 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D4: The move form"],"A marked pass looks at an `mv` only when the source is a change directory"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | D4 needs the test for a change directory that decide already holds inline, with its case rule. The design names no shared helper, so the marked pass would copy it. |
| R-19 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D2: Mark the expansions before the words are split"],"(`$`, a backquote, `*`, `?`, `[`, `{`, `~`)"] | fixed | e955eee080edbd90cb539a7118cd22f8ea8463e9 | 1 |  |  | No scenario covers a brace group, as in `{ cd "$W"; openspec archive alpha; }`. D2 lists `{` as a character to mark, and the shared reader skips a group only when the word is exactly `{`. A marked group word becomes the command word, and the second reading misses the `cd`. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-gate-unreadable-words/.openspec.yaml | 54f4eee153a612849471fbe2536e32212c3c2c70 |  |
| openspec/changes/openspec-review-gate-unreadable-words/clarify.md | f5544dc3968ec22de2697eb3705f7caef6fd94f6 |  |
| openspec/changes/openspec-review-gate-unreadable-words/design.md | d89fd6fdcc6b44b4e8266220b54d1dd56b556d31 |  |
| openspec/changes/openspec-review-gate-unreadable-words/explore.md | b01262678aef92ff7ed977285e306085bbf06131 |  |
| openspec/changes/openspec-review-gate-unreadable-words/proposal.md | 7001603e7b421a53ed1058c04ef82342fe6b34d1 |  |
| openspec/changes/openspec-review-gate-unreadable-words/specs/openspec-review/spec.md | bc15cfd07d36e5282dcf842afdcbb7930f93d35e |  |
| openspec/changes/openspec-review-gate-unreadable-words/tasks.md | sha256:8730547d90cdce21cc598fc9f733315cdcbcf1a552b80b12432cee0738144b8a |  |
