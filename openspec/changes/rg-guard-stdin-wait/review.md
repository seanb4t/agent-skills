---
verdict: changes-requested
phase: implementation
plan: skipped
reviewed_at: 2026-12-30T16:30:23+00:00
head: 7313979b74cd60bb3795abbb7ac26926725b7c6d
round: 4
next_id: 18
lenses:
  spec-lint: not-applicable
  plan-approach: not-applicable
  plan-fit: not-applicable
  plan-edges: not-applicable
  verify: ok
  second-opinion: not-applicable
---
# Review

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-14 | verify | blocker | in-change | ver-1: The `\|&` case passes without the `\|&` handling: its text holds no input mark, so the left_open check allows the search whether or not the reader sees the pipe. No other case covers `\|&`.; ver-2: The case of a line break after a pipe passes without the branch that keeps the pipe over the line break: its text holds no input mark, so the left_open check allows the search anyway. No other case covers that branch. | tests/test_grepping_rg_guard.py:163 — ""producer \|& rg foo"," | ver-1: Move the case to ALLOWED_AFTER_HEREDOC, or write it as `producer \|& rg foo -`, so that only the pipe handling allows it.; ver-2: Move the case to ALLOWED_AFTER_HEREDOC, or write it as `producer \|\\n rg foo -`, so that only the line-break branch allows it. |  |  | false-test |
| R-15 | verify | blocker | in-change | The `command -v rg` case passes without the `command -v` check: the call has no argument after `rg`, so the check for a missing pattern returns None first. Without the check, `command -v rg jq` after a here-document would be denied, and no test shows it. | tests/test_grepping_rg_guard.py:187 — ""command -v rg"," | Change the case to `command -v rg jq`, which only the `command -v` check allows. |  |  | false-test |
| R-16 | verify | blocker | in-change | the requirement 'The rg guard denies a search that would wait on standard input' is PARTIAL: The grade is below MET for a missing test, not for the code. The scenario `A search that the guard does not read` names a substitution, and no test has an `rg` call in one. Add `x=$(rg foo)`, `echo "$(rg foo)"` and a backquoted form to ALLOWED_AFTER_HEREDOC. | review > requirement — "The rg guard denies a search that would wait on standard input" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-17 | verify | blocker | in-change | the requirement 'The grepping skill states how to keep rg from waiting' is PARTIAL: The text at head states all that the requirement asks. The proof does not: the only run for it passes when the version alone, or one probe alone, is in the reference, and nothing checks the rule in SKILL.md. Make the verification of task 2.1 fail when the SKILL.md rule, the version or either probe is missing. | review > requirement — "The grepping skill states how to keep rg from waiting" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | check | a7af227673dbc6bef6fe25e6ceef0b44f08f629a | 4a52c1ac51628bc721c5d9fd34e9cc307041e63291c98e46ef63b5c99191391d | 6a69c9e73d90 | changes-requested | 7 | 0 | 0 | 0 |  |
| 2 | plan | check | 6146239ebc75db001e9e2ffbbbf6d957c21f5065 | 9d107e63af92c018d1167917d3c371947c1978ba9d756922064f57d4fc6c3c9a | 6a69c9e73d90 | changes-requested | 2 | 0 | 0 | 7 |  |
| 3 | plan | check | 8e1757725221f0e4f3598cc0c9958559ad805431 | f7e4fdb4fc784b0cda23b031a8f7cbceb1c63bd7f3249dfb8a81e26292085a10 | 6a69c9e73d90 | changes-requested | 4 | 0 | 0 | 2 |  |
| 4 | implementation | pass | 7313979b74cd60bb3795abbb7ac26926725b7c6d | 187cca7b3007ff6fe5f9a80b592351a888fdc4eecf199a1f1b2904b32a5f18f9 | 6a69c9e73d90 | changes-requested | 4 | 0 | 0 | 4 |  |

## Judge

judge: 4 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The rg guard denies a search that would wait on standard input | PARTIAL | plugins/sb-agent-skills/skills/grepping/hooks/rg_stdin.py:443 — "return StdinSearch(text, f"{text} .")"; plugins/sb-agent-skills/skills/grepping/hooks/rg_stdin.py:306 — "if current.words and not depth and not piped:"; plugins/sb-agent-skills/skills/grepping/hooks/rg-guard:99 — "for search in stdin_searches(command):"; tests/test_grepping_rg_guard.py:212 — "self.assertIn(f"`{correction}`", reason)"; tests/test_grepping_rg_guard.py:221 — "self.assertIsNone(deny_reason(run_hook("rg-guard", command, env=self.env)))" | The grade is below MET for a missing test, not for the code. The scenario `A search that the guard does not read` names a substitution, and no test has an `rg` call in one. Add `x=$(rg foo)`, `echo "$(rg foo)"` and a backquoted form to ALLOWED_AFTER_HEREDOC. | 4 |
| The grepping skill states how to keep rg from waiting | PARTIAL | plugins/sb-agent-skills/skills/grepping/SKILL.md:51 — "**Always give `rg` a path**, `.` for the current directory, unless a pipe or a redirect feeds it."; plugins/sb-agent-skills/skills/grepping/references/ripgrep.md:36 — "document, observed in version 2.1.358: a command gets `/dev/null` as standard input, unless its text"; plugins/sb-agent-skills/skills/grepping/references/ripgrep.md:46 — "python3 -c 'import os, stat; print("open" if stat.S_ISSOCK(os.fstat(0).st_mode) else "closed")' # <<x"; tasks.md > 2. The skill text — "Verify with `rg -c 'os.fstat\\(0\\)\|2\\.1\\.358' plugins/sb-agent-skills/skills/grepping/references/ripgrep.md`" | The text at head states all that the requirement asks. The proof does not: the only run for it passes when the version alone, or one probe alone, is in the reference, and nothing checks the rule in SKILL.md. Make the verification of task 2.1 fail when the SKILL.md rule, the version or either probe is missing. | 4 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| A search with no path after a here-document | [{"file":"tests/test_grepping_rg_guard.py","test":"RgGuardStdinTest::test_denies_a_search_that_waits_on_standard_input"}] | covered | pass | 4 |
| A search with no path and nothing that leaves the input open | [{"file":"tests/test_grepping_rg_guard.py","test":"RgGuardStdinTest::test_allows_a_search_that_ends"}] | covered | pass | 4 |
| A dash as the path | [{"file":"tests/test_grepping_rg_guard.py","test":"RgGuardStdinTest::test_denies_a_search_that_waits_on_standard_input"}] | covered | pass | 4 |
| A search that has its input | [{"file":"tests/test_grepping_rg_guard.py","test":"RgGuardStdinTest::test_allows_a_search_that_ends"}] | covered | pass | 4 |
| A search that the guard does not read | [{"file":"tests/test_grepping_rg_guard.py","test":"RgGuardStdinTest::test_allows_a_search_that_ends"}] | partial | pass | 4 |
| The skill text | [{"command":"rg -c 'os.fstat\\\\(0\\\\)\|2\\\\.1\\\\.358' plugins/sb-agent-skills/skills/grepping/references/ripgrep.md"}] | partial | pass | 4 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_grepping_rg_guard.py` (round 4)
- exit 0: `rg -c 'os.fstat\(0\)|2\.1\.358' plugins/sb-agent-skills/skills/grepping/references/ripgrep.md` (round 4)
- exit 0: `mise run check` (round 4)
- exit 0: `mise run test tests/test_grepping_rg_guard.py::RgGuardStdinTest::test_denies_a_search_that_waits_on_standard_input` (round 4)
- exit 0: `mise run test tests/test_grepping_rg_guard.py::RgGuardStdinTest::test_allows_a_search_that_ends` (round 4)

## Dropped

None.

## Lens notes

- verify: unlisted-edge: `wc -l<notes; rg foo` holds an input redirect with no blank before `<`, and the guard allows it. The pattern in the Context of design.md needs a separator there, so the code follows the design.
- verify: The Context of design.md says that the mark is `<<` before a word or a quote. The code needs a word character after the quote, so `cat <<< "$x"; rg foo` is allowed, and a test asserts that.
- verify: unlisted-edge: `rg -rn foo` after a here-document gets two corrections in one reason: `rg -n foo`, and `rg -rn foo .`, which the guard itself denies.
- verify: In `cmd \| { rg foo; }` the pipe also keeps the search allowed, so that case alone does not prove the group check. The function, loop and subshell cases do.
- verify: rg_hooklib.py is not in diff-files.txt, so I2 holds. The tests start each hook with subprocess.run and rely on no other wait.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"design-sections design.md ## Requirement map design.md has no ## Requirement map heading"] | resolved | resolved in round 2 from fixed 6146239ebc75db001e9e2ffbbbf6d957c21f5065 | 1 |  |  | spec_check.py: design-sections design.md ## Requirement map design.md has no ## Requirement map heading |
| R-2 | 1 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"design-sections design.md ## Reuse design.md has no ## Reuse heading"] | resolved | resolved in round 2 from fixed 6146239ebc75db001e9e2ffbbbf6d957c21f5065 | 1 |  |  | spec_check.py: design-sections design.md ## Reuse design.md has no ## Reuse heading |
| R-3 | 1 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"design-sections design.md ## Invariants design.md has no ## Invariants heading"] | resolved | resolved in round 2 from fixed 6146239ebc75db001e9e2ffbbbf6d957c21f5065 | 1 |  |  | spec_check.py: design-sections design.md ## Invariants design.md has no ## Invariants heading |
| R-4 | 1 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"design-sections design.md ## Not covered design.md has no ## Not covered heading"] | resolved | resolved in round 2 from fixed 6146239ebc75db001e9e2ffbbbf6d957c21f5065 | 1 |  |  | spec_check.py: design-sections design.md ## Not covered design.md has no ## Not covered heading |
| R-5 | 1 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"verify tasks.md 1.1 the task holds no `Verify with` and a backticked command, and no read check"] | resolved | resolved in round 2 from fixed 6146239ebc75db001e9e2ffbbbf6d957c21f5065 | 1 |  |  | spec_check.py: verify tasks.md 1.1 the task holds no `Verify with` and a backticked command, and no read check |
| R-6 | 1 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"verify tasks.md 2.1 the task holds no `Verify with` and a backticked command, and no read check"] | resolved | resolved in round 2 from fixed 6146239ebc75db001e9e2ffbbbf6d957c21f5065 | 1 |  |  | spec_check.py: verify tasks.md 2.1 the task holds no `Verify with` and a backticked command, and no read check |
| R-7 | 1 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"verify tasks.md 3.1 the task holds no `Verify with` and a backticked command, and no read check"] | resolved | resolved in round 2 from fixed 6146239ebc75db001e9e2ffbbbf6d957c21f5065 | 1 |  |  | spec_check.py: verify tasks.md 3.1 the task holds no `Verify with` and a backticked command, and no read check |
| R-8 | 2 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"unmapped design.md \\"The rg guard denies a search that would wait on standard input\\" the map line names no decision D<n>"] | resolved | resolved in round 3 from fixed 3743dbe79c7c78844c36a0f7ced28ce27e594d49 | 2 |  |  | spec_check.py: unmapped design.md "The rg guard denies a search that would wait on standard input" the map line names no decision D<n> |
| R-9 | 2 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"unmapped design.md \\"The grepping skill states how to keep rg from waiting\\" the map line names no decision D<n>"] | resolved | resolved in round 3 from fixed 3743dbe79c7c78844c36a0f7ced28ce27e594d49 | 2 |  |  | spec_check.py: unmapped design.md "The grepping skill states how to keep rg from waiting" the map line names no decision D<n> |
| R-10 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"unmapped design.md \\"The rg guard denies a search that would wait on standard input\\" D1 has no ### D1 heading"] | resolved | resolved in round 4 from fixed 38a7b213ab95dc2dd9be285fedca78ae47188249 | 3 |  |  | spec_check.py: unmapped design.md "The rg guard denies a search that would wait on standard input" D1 has no ### D1 heading |
| R-11 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"unmapped design.md \\"The rg guard denies a search that would wait on standard input\\" D2 has no ### D2 heading"] | resolved | resolved in round 4 from fixed 38a7b213ab95dc2dd9be285fedca78ae47188249 | 3 |  |  | spec_check.py: unmapped design.md "The rg guard denies a search that would wait on standard input" D2 has no ### D2 heading |
| R-12 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"unmapped design.md \\"The rg guard denies a search that would wait on standard input\\" D3 has no ### D3 heading"] | resolved | resolved in round 4 from fixed 38a7b213ab95dc2dd9be285fedca78ae47188249 | 3 |  |  | spec_check.py: unmapped design.md "The rg guard denies a search that would wait on standard input" D3 has no ### D3 heading |
| R-13 | 3 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","spec-check"],"unmapped design.md \\"The grepping skill states how to keep rg from waiting\\" D1 has no ### D1 heading"] | resolved | resolved in round 4 from fixed 38a7b213ab95dc2dd9be285fedca78ae47188249 | 3 |  |  | spec_check.py: unmapped design.md "The grepping skill states how to keep rg from waiting" D1 has no ### D1 heading |
| R-14 | 4 | 4 | blocker | in-change | false-test | ["path","tests/test_grepping_rg_guard.py",163] | fixed | 6dcb1fc3fa04fa85e0d950c805d33f546e54ce78 | 4 |  |  | ver-1: The `\|&` case passes without the `\|&` handling: its text holds no input mark, so the left_open check allows the search whether or not the reader sees the pipe. No other case covers `\|&`.; ver-2: The case of a line break after a pipe passes without the branch that keeps the pipe over the line break: its text holds no input mark, so the left_open check allows the search anyway. No other case covers that branch. |
| R-15 | 4 | 4 | blocker | in-change | false-test | ["path","tests/test_grepping_rg_guard.py",187] | fixed | 6dcb1fc3fa04fa85e0d950c805d33f546e54ce78 | 4 |  |  | The `command -v rg` case passes without the `command -v` check: the call has no argument after `rg`, so the check for a missing pattern returns None first. Without the check, `command -v rg jq` after a here-document would be denied, and no test shows it. |
| R-16 | 4 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The rg guard denies a search that would wait on standard input"] | fixed | 6dcb1fc3fa04fa85e0d950c805d33f546e54ce78 | 4 |  |  | the requirement 'The rg guard denies a search that would wait on standard input' is PARTIAL: The grade is below MET for a missing test, not for the code. The scenario `A search that the guard does not read` names a substitution, and no test has an `rg` call in one. Add `x=$(rg foo)`, `echo "$(rg foo)"` and a backquoted form to ALLOWED_AFTER_HEREDOC. |
| R-17 | 4 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The grepping skill states how to keep rg from waiting"] | fixed | 6dcb1fc3fa04fa85e0d950c805d33f546e54ce78 | 4 |  |  | the requirement 'The grepping skill states how to keep rg from waiting' is PARTIAL: The text at head states all that the requirement asks. The proof does not: the only run for it passes when the version alone, or one probe alone, is in the reference, and nothing checks the rule in SKILL.md. Make the verification of task 2.1 fail when the SKILL.md rule, the version or either probe is missing. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/rg-guard-stdin-wait/.openspec.yaml | a43d708cf10c5002af45e21a9bf8c6050657543c |  |
| openspec/changes/rg-guard-stdin-wait/clarify.md | 364a427dc67bd96e2b3ae8e4dadf427df32d9498 |  |
| openspec/changes/rg-guard-stdin-wait/design.md | 862f95cdd53ecb4fc8862843aaa97149dee3d6e7 |  |
| openspec/changes/rg-guard-stdin-wait/explore.md | 19139cfba9ef37c77e6e30ff2f23f857b53ec4b2 |  |
| openspec/changes/rg-guard-stdin-wait/proposal.md | 42e481bc8c31ba9a508b390049e11d76575be1c0 |  |
| openspec/changes/rg-guard-stdin-wait/specs/grepping/spec.md | c41308735916b2ac44574a95994393b20325dcf8 |  |
| openspec/changes/rg-guard-stdin-wait/tasks.md | sha256:efccfd16aa088865e0486e448b308ff55fc992c0e12846b2500eb0406c02c780 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/grepping/SKILL.md | b95f07bf07cf1f11254895b9619c21242f32b1c6 | sha256:4ebdc6e6542a18cc2f858780f5d249df92de3374929164c40f69fa204e317ef7 |
| plugins/sb-agent-skills/skills/grepping/hooks/rg-guard | b0c68f1f225bde06c3de84be002ad219f805f77c | sha256:b86d32f2a05df6192786689c57bb6c9448d0c35267ebcf863a61f67bc6a0e611 |
| plugins/sb-agent-skills/skills/grepping/hooks/rg_stdin.py | 1cb6a633902d48b1b03ebcde037429b8af054b93 | sha256:6dee97bf607edc1002bdb40531cdf41ed70e1f83e45bd6920293ea45fa74abb0 |
| plugins/sb-agent-skills/skills/grepping/references/ripgrep.md | 68da4f8ab9ccbadb04e95a9acb55e8c3dffe15bd | sha256:78fcb1c78a2b920e4694e9eca11b10e04eb7442244da227ebf69275d40cc19e3 |
| tests/test_grepping_rg_guard.py | 145d8bea2d34c7b88b1a5556cd7da86ff4540bb2 | sha256:cb37c98bed5c2bad0cfda19412d6f574968af966822f11b4312526b4a3489560 |

## Plan review (2026-12-30)

Verdict changes-requested at head 8e1757725221f0e4f3598cc0c9958559ad805431.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-10 | spec-lint | blocker | in-change | spec_check.py: unmapped design.md "The rg guard denies a search that would wait on standard input" D1 has no ### D1 heading | review > spec-check — "unmapped design.md "The rg guard denies a search that would wait on standard input" D1 has no ### D1 heading" | fix the artifact so that the rule unmapped passes |  |  | unmet-requirement |
| R-11 | spec-lint | blocker | in-change | spec_check.py: unmapped design.md "The rg guard denies a search that would wait on standard input" D2 has no ### D2 heading | review > spec-check — "unmapped design.md "The rg guard denies a search that would wait on standard input" D2 has no ### D2 heading" | fix the artifact so that the rule unmapped passes |  |  | unmet-requirement |
| R-12 | spec-lint | blocker | in-change | spec_check.py: unmapped design.md "The rg guard denies a search that would wait on standard input" D3 has no ### D3 heading | review > spec-check — "unmapped design.md "The rg guard denies a search that would wait on standard input" D3 has no ### D3 heading" | fix the artifact so that the rule unmapped passes |  |  | unmet-requirement |
| R-13 | spec-lint | blocker | in-change | spec_check.py: unmapped design.md "The grepping skill states how to keep rg from waiting" D1 has no ### D1 heading | review > spec-check — "unmapped design.md "The grepping skill states how to keep rg from waiting" D1 has no ### D1 heading" | fix the artifact so that the rule unmapped passes |  |  | unmet-requirement |

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
