---
verdict: changes-requested
phase: plan
reviewed_at: 2026-12-17T03:12:55+00:00
head: 0f22fcc6f21f8b32714ad9de858cbc93ef398968
round: 1
next_id: 15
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

- osr-plan-approach: Does openspec-review-setup add the context line about the explore skill on each run, or only with --with-context? The current skill text and the modified requirement leave context unchanged by default, and the proposal says the setup adds it.

## Intent

| item | source | requirements |
|---|---|---|
| expand the explore portion of openspec with a more robust grilling/eval/investigation approach, from grillme, superpowers brainstorming and other best of breed skills | goal | The check names each defect of a record; The mode of a record decides its sections; The operator sees each choice that matters; The options of a hard choice do not share an open assumption; Each risk and each objection has an answer; A record lives outside the repository until a change adopts it; A later session finds the open records |
| it missed even suggesting an intermediate id | goal | Each stored name has an answer for five events; The triggers of a short record add its sections |
| a general real search (not training data recall) for solutions in OSS or literature/blogs | goal | The record shows the search for existing solutions |
| an adversarial push from a fresh context | goal | The attacker returns objections and guesses; The options agent does not learn the design; The agents can change nothing; A full record says whether each challenge ran; A script writes the brief of each agent |
| the debate with isolated sub-agents | goal | A debate starts from a fixed motion; An opening states its claims and its weak point; A rebuttal answers each opposing claim; The session decides each disputed claim by evidence |
| the agents need a goal and a defined output, a grading sheet or a debate format, and understanding | goal | A script writes the brief of each agent; Each output shows that the agent understood the task; The options agent returns comparable options; A malformed output goes back one time; A score cites the claims that support it; The script computes the ruling; The arbiter does not learn the recommended side |
| where can/should we include the judge | goal | The judge only adds a flag; The questions to the judge have limits; The judge orders the claims to recheck |
| Don't forget we can leverage claude-code capabilities too, like intra-agent messaging | goal | none |
| we have engram as well | goal | Each assumption has an outcome and is kept for later changes; The record says whether recall ran |
| further extending openspec's custom schemas | goal | The proposal waits for the exploration; A plan holds its exploration record |
| openspec lifecycle rules/hooks | goal | A repository adopts the schema with one skill run |
| lighter weight changes | goal | The mode of a record decides its sections; The triggers of a short record add its sections; A skipped exploration names its reason |
| a session start hook if the version of openspec setup in the repo needs updating | goal | The session asks about an outdated setup; The session line offers the step once per session |
| ask the user with the tool whether to update, put it in their face, and record the decision in the negative for that session | goal | The session asks about an outdated setup; A no holds for the session |
| A new skill, `sb-agent-skills:explore`, runs the conversation before a proposal. It settles the reason first, finds facts itself, and asks the operator only for decisions, in small rounds with a recommendation. | what-changes | task 7.1 |
| A record, `explore.md`, holds what the exploration found: the choices and who made them, the assumptions, the stored names, the search for existing solutions, the risks, the objections and what is still open. A session can stop and a later one can go on from the record. | what-changes | A record lives outside the repository until a change adopts it; A later session finds the open records; The mode of a record decides its sections; A change adopts a ready record |
| A script checks the record. It refuses a record that is not ready, for example one with a choice that the operator never saw, or one where each option rests on the same open assumption. | what-changes | The check names each defect of a record; The operator sees each choice that matters; The options of a hard choice do not share an open assumption; Each assumption has an outcome and is kept for later changes; Each stored name has an answer for five events; Each risk and each objection has an answer |
| The search for existing solutions is a real search. The record names the queries and the opened sources, and it says `not-searched` when no search ran. | what-changes | The record shows the search for existing solutions |
| Four read-only agents work in a fresh context, each with one goal and one output form. One proposes options without knowledge of the design. One attacks the record. One argues a side of a debate, and one scores the debate. | what-changes | The agents can change nothing; The options agent does not learn the design; The options agent returns comparable options; The attacker returns objections and guesses; An opening states its claims and its weak point; A score cites the claims that support it |
| A script writes the brief of each agent, checks each output, and computes the ruling of a debate from the scores. | what-changes | A script writes the brief of each agent; Each output shows that the agent understood the task; A malformed output goes back one time; A debate starts from a fixed motion; A rebuttal answers each opposing claim; The session decides each disputed claim by evidence; The arbiter does not learn the recommended side; The script computes the ruling |
| The optional judge can add a flag to a choice, to a set of options or to a debate claim. It can never remove one. | what-changes | The judge only adds a flag; The questions to the judge have limits; The judge orders the claims to recheck |
| The skill reads earlier decisions and assumptions from engram, and proposes the new ones for engram, so that a change months later meets them again. | what-changes | Each assumption has an outcome and is kept for later changes; The record says whether recall ran |
| **BREAKING**: `spec_check.py` refuses a change with no `explore.md`. The file is an adopted record, or a short note that the exploration was skipped and why. | what-changes | A plan holds its exploration record; A skipped exploration names its reason |
| The schema `spec-driven-reviewed` gets a first artifact, `explore`, and `proposal` requires it. OpenSpec then shows the proposal as blocked until `explore.md` exists, and the propose command of OpenSpec meets the `explore` instruction first. That instruction runs the short form of the skill when a change has no record. | what-changes | The proposal waits for the exploration |
| The short form is light. It holds the problem, the choices, the assumptions and five yes-or-no questions about risk. Only a yes adds a section, and the short form starts no agent. | what-changes | The mode of a record decides its sections; The triggers of a short record add its sections |
| `openspec-review-setup` adds two lifecycle actions of OpenSpec to a repository. The first runs the exploration before a change is created, and the second puts the record into the new change. | what-changes | A repository adopts the schema with one skill run |
| When the OpenSpec setup of a repository is out of date, the session asks the operator at its start, with the question tool, whether to update it. A no is recorded, and that session does not ask again. | what-changes | The session asks about an outdated setup; A no holds for the session; The session line offers the step once per session |
| A repository can add its own explore rules under `rules.explore` of `openspec/config.yaml`, for example a question that each exploration of that product must answer. This repository adds its rules. | what-changes | task 7.1; task 7.4 |
| The `clarify` instruction tells the author to read the record first. | what-changes | task 5.1 |
| `openspec-review-setup` adds one line about the skill to the `context` of a repository, because the explore command of OpenSpec reads that field and has no guidance field of its own. | what-changes | task 7.3 |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-approach | blocker | in-change | The goal asks to use the messages between agents of Claude Code. Only D11 and the skill text carry this. No requirement states it, and the read check of task 7.1 does not state it. | .openspec.yaml > goal — "Don't forget we can leverage claude-code capabilities too, like intra-agent messaging, and we have engram" | Add to the read check of task 7.1 that the session learns to send a failed output, the rebuttal and a question of the operator to the finished agent with SendMessage, as D11 says. |  |  | unmet-requirement |
| R-2 | plan-approach | blocker | in-change | The proposal and task 7.3 make the setup add a context line about the skill. The modified requirement allows no such line: by default the diff holds only the schema line, the guidance entries and the lifecycle block, and with --with-context it holds two paragraphs. The current skill text keeps context unchanged without --with-context. | proposal.md > What Changes — "`openspec-review-setup` adds one line about the skill to the `context` of a repository" | Decide the mode of the context line, then write it into the requirement text and into the THEN of Fresh repository or of Context on request, and name that mode in the read check of task 7.3. |  | severity? should-fix 0.69 | unmet-requirement |
| R-3 | plan-approach | should-fix | in-change | D3 says repo_id() of suite_review.py gives the id and hashes the common git directory with no origin. repo_id() takes a URL only, and the suite review hashes the worktree top level, so each worktree gets its own id. | design.md > D3: The record stays outside the repository until the change exists — "With no origin, the id is a hash of the common git directory, so all worktrees of a repository share it." | State in D3 that explore_record.py calls repo_id() only on the origin URL, and with no origin hashes the path of `git rev-parse --git-common-dir` itself, because plan() of suite_review.py hashes the top level. |  |  | wrong-behaviour |
| R-4 | plan-approach | should-fix | in-change | Step 3 of the migration writes the lifecycle actions and the context line into openspec/config.yaml of each repository. The rollback reverts the merge and reinstalls the schema only, so the auto action change.create.before still tells the agent to run a skill that no longer exists. | design.md > Migration Plan — "Rollback: revert the merge commit, and run `install-schema` again." | Add a rollback step: in each repository that ran the setup, remove the two lifecycle actions and the context line from openspec/config.yaml. |  |  | wrong-behaviour |
| R-5 | plan-edges | should-fix | in-change | The reason that `skip` writes does not read back: set_frontmatter uses the value as a regex replacement. A probe crashed on a backslash, injected `mode: full` through a line break and cut `see issue #12` to `see issue`. | specs/explore-record/spec.md > Requirement: A skipped exploration names its reason — "`explore_record.py skip` SHALL write `explore.md` with the mode `skipped` and the given reason to a change root." | In task 2.3, refuse a reason that holds a line break, and write the reason so that read_frontmatter returns it unchanged: quote it, and pass the replacement as a function, not as a template string. Add `test_skip_reason_reads_back`, run with the reasons `C:\\new`, `regex \\d`, `ends with \\`, `fix #12` and `a\\nmode: full`. It asserts that read_frontmatter gives back the same reason and `mode: skipped`, or that skip exits 2 and writes nothing. |  | severity? blocker 0.64 | wrong-behaviour |
| R-6 | plan-edges | should-fix | in-change | Task 4.1 names no assertion about which questions `flags` asks. The THEN of "A low answer" says no notice question goes out for a row with `notice: yes`, and no planned test inspects the questions. | specs/explore-record/spec.md > Scenario: A low answer — "the command asks nothing about notice for that row, and `check --ready` still names it" | In task 4.1, have the stub judge record each question with its row. Add a test with one row `notice: yes, shown: no` and one row `notice: no`. Assert that the stub got the notice question for the second row only, and that `check --ready` still names the first with `unshown`. |  |  | unmet-requirement |
| R-7 | plan-edges | should-fix | in-change | The secret check of `adopt` refuses a ready record that cites a commit permalink or a gist. secret_quote() matched the 40-hex commit id of a GitHub blob link and the 32-hex id of a gist URL in a probe. | specs/explore-record/spec.md > Scenario: Words that are no secret — "a ready record names a row key and a page token, and cites an `https` source of 120 characters" | In task 2.3, add a test where a `sources` cell of `## Prior art` holds `https://github.com/o/r/blob/<40 hex>/src/log.py#L10` and assert that `adopt` writes the file. To pass it, blank the hex runs inside an https link before the search, as COMMIT_ID blanks a commit id. Keep the GitHub-token test that asserts exit 1. |  |  | wrong-behaviour |
| R-8 | plan-edges | should-fix | in-change | A section that holds only the HTML comment of the template is not empty to section(). The `sections` rule can then pass a record that `new` wrote and nobody filled, because the planned test uses a heading with no text. | specs/explore-record/spec.md > Requirement: The mode of a record decides its sections — "A section with nothing in it SHALL hold `None.`" | In task 2.1, strip comments before the `sections` rule, as spec_check.py does. Add a test where `## Parts` and `## Not yet specified` hold only the comment of the template, and assert that `check` exits 1 and names both sections with the rule `sections`. |  |  | wrong-behaviour |
| R-9 | plan-edges | should-fix | in-change | No planned test has a `## Triggers` table with a row missing, a row twice or an unknown trigger. A short record with no `stores` row then needs no `## Stored names`, which is the fault that motivates the change. | specs/explore-record/spec.md > Requirement: The triggers of a short record add its sections — "`## Triggers` SHALL answer five questions with `yes` or `no`: `stores`, `adds`, `hard`, `visible` and `breaks`." | In task 2.1, add tests for a short record with the `stores` row deleted, with `stores` once `yes` and once `no`, and with an extra row `size`. Assert that `check` exits 1 with the rule `triggers` and names the trigger each time. |  |  | wrong-behaviour |
| R-10 | plan-edges | should-fix | in-change | No task enforces the three modes. The plan check applies ready rules to `full` or `short` and a reason check to `skipped`. A record with `mode: light`, `mode: Full` or no `mode` key meets no branch, and no task tests one. | specs/explore-record/spec.md > Requirement: The mode of a record decides its sections — "A record SHALL have the mode `full`, `short` or `skipped`." | In task 2.1, make `check` give a defect for a missing or unknown mode. In task 5.2, add tests with `mode: light` and with no `mode` key, and assert that spec_check.py exits 1 and names `explore.md` and the rule `explore`. |  |  | wrong-behaviour |
| R-11 | plan-edges | should-fix | in-change | The ruling depends on integer weights and scores, and nothing refuses others. Weights 110 and -10 add up to 100. A probe parsed NaN through balanced_objects() and `true` passed 1..5. A score of 3.5 breaks integer totals. | design.md > D12: The debate has five files, and the script does the arithmetic — "The script computes with integers: the sum of weight times score, compared with the margin times 100." | In task 3.2, refuse a weight that is not an int of 1 or more (and not a bool). Test the weights [110, -10] and [33.5, 33.5, 33]. In task 3.3, refuse a score that is not an int, and test 3.5, `true` and `NaN`. Each case asserts exit 1 and names the criterion. |  |  | wrong-behaviour |
| R-12 | plan-edges | should-fix | in-change | The no-fence scenario needs all five roles, but its covering task 3.1 builds only `options` and `attacker`. Tasks 3.2 and 3.3 add opening, rebuttal and arbiter, and they do not cover this requirement. | specs/explore-agents/spec.md > Scenario: A JSON object with no fence — "the command reads the object, for each of the five roles" | In tasks 3.2 and 3.3, add a `check-output` test for `opening`, `rebuttal` and `arbiter` with an unfenced object and with a `restated` that leaves out one constraint id. Add "Each output shows that the agent understood the task" to their Covers lines. |  |  | unmet-requirement |
| R-13 | plan-edges | should-fix | in-change | Task 1.2 makes the tool-list tests fail only for `Write` and engram tools. The THEN also forbids `Edit`, `NotebookEdit`, `Bash` and `Agent`, and fixes the arbiter list to `Read`. An entry with `Bash` passes the planned tests. | specs/explore-agents/spec.md > Scenario: The rendered agents — "none holds `Write`, `Edit`, `NotebookEdit`, `Bash`, `Agent` or an engram tool, and each has `omitClaudeMd: true`" | In task 1.2, assert that each rendered tool list is a subset of one allowlist: `Read`, `Grep`, `Glob`, `WebSearch`, `WebFetch` and the read-only search tools of D9. Assert that the arbiter list equals `[Read]`. Make the test fail when an entry holds `Edit`, `Bash`, `Agent` or `Task`. |  |  | false-test |
| R-14 | plan-edges | should-fix | in-change | The masking of a state sent to the judge has no planned test. ask_judge() sends the state it gets as it is, so only `flags` masks, and task 4.1 checks only the threshold, the limit and I2. | specs/explore-record/spec.md > Requirement: The questions to the judge have limits — "SHALL mask each line that the secret pattern of the suite matches before it sends a state." | In task 4.1, give the stub judge a log of each state it reads. Add a test where the row of a choice holds `ghp_` and a 40-character token. Assert that no logged state holds the token and that the masked line is in its place. |  |  | wrong-behaviour |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 0f22fcc6f21f8b32714ad9de858cbc93ef398968 | fd547919b471b7d03df12e7bdf5f99f39919f3c6e5db009222a59d7d5728a92b | ea6e375bfbb8 | changes-requested | 14 | 0 | 0 | 0 |  |

## Judge

judge: 28 questions, 0.001 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Lens notes

- plan-approach: The requirement map gives D9 for 'A full record says whether each challenge ran', but D9 names no frontmatter field. D2 holds options-agent and attacker in the frontmatter, so the requirement is produced, and only the row names the wrong decision.
- plan-approach: D1 names the skills grilling, wayfinder and brainstorming with no source. No copy of them is on this machine, so the citation was not checked.
- plan-edges: I1: No text of the picked answer or of an option is in a brief of the options agent \| enforced at explore_agents.py brief (task 3.1) \| boundary test test_options_brief_holds_no_design, with a fact that names an unpicked option
- plan-edges: I2: An answer of the judge removes no defect or flag and changes no file \| enforced at explore_record.py flags (task 4.1) \| boundary test test_judge_answers_change_no_defect, answers 0.49/0.5 and counts 60/61
- plan-edges: I3: No command writes to a change root unless the record is ready, or skipped with a reason \| enforced at explore_record.py adopt/skip (task 2.3) \| boundary test test_adopt_writes_only_a_ready_record; the permalink edge is ped-2
- plan-edges: I4: The same sheet gives the same ruling, and exchanging the sides exchanges the winner \| enforced at explore_agents.py ruling (task 3.3) \| boundary test test_ruling_is_symmetric with the scenario totals and the margin exactly
- plan-edges: I5: The plan check and `check --ready` give the same defects for one record \| enforced at spec_check.py rule explore (task 5.2) \| boundary test test_explore_rule_prints_the_lines_of_the_record_check; the unknown mode is ped-5
- plan-edges: I6: The session-start hook exits 0 and writes no file for each input \| enforced at openspec_review_setup.py hint, whose catch-all already returns 0 \| boundary test test_setup_question_never_fails_a_start
- plan-edges: I7: The reason that skip writes reads back unchanged, and the mode stays skipped \| enforced at none \| boundary test none (ped-1)
- plan-edges: I8: The mode of a record is full, short or skipped \| enforced at none \| boundary test none (ped-5)
- plan-edges: I9: Weights are positive integers that add up to 100, and scores are integers from 1 to 5 \| enforced at explore_agents.py debate/check-output for sum and range only \| boundary test sum 90 and scores 0/6 only (ped-6)
- plan-edges: I10: A state sent to the judge holds no line that SECRET_LINE matches \| enforced at explore_record.py flags \| boundary test none (ped-9)
- plan-edges: I11: A record name is kebab-case and its path stays under the state directory \| enforced at explore_record.py \| boundary test `..` only
- plan-edges: I12: A decline id holds only letters, digits, - and _ \| enforced at openspec_review_setup.py decline \| boundary test `..` only
- plan-edges: I13: The margin is a decimal from 0.01 to 4.00 with at most two places \| enforced at explore_agents.py debate \| boundary test 0, -0.25, 0.005, 0.01, 0.29, 4, 4.01
- plan-edges: I14: decline deletes records older than 30 days and keeps newer ones \| enforced at openspec_review_setup.py decline \| boundary test none
- plan-edges: I15: The setup skill is idempotent (openspec-review-setup SKILL.md line 10) once it adds the lifecycle block \| enforced at the skill text (model-driven) \| boundary test none
- plan-edges: Probes under probes/ of the handoff directory. frontmatter_probe.py (set_frontmatter + read_frontmatter): a backslash reason raised PatternError, `C:\\new` broke the block, a line break injected `mode: full`, and ` #12` was cut. secret_probe2.py (secret_quote): it matched a GitHub permalink commit id, a gist id and a 32-hex docs id, and missed a plain 112-character URL. objects_probe.py (balanced_objects): it parsed NaN to a float and `true` to a bool that passes 1..5.
- plan-edges: No property-test library is in the repository (no hypothesis in tests/ or the tool config), so I4 symmetry and the I7 round trip are not raised as property-candidate findings.
- plan-edges: Edges beyond the 10-finding cap, all should-fix or suggestion. The I1 test looks only at `## Options` cells and the picked answer, but the requirement also bars text of `## Assumptions`, `## Prior art`, `## Objections` and other choices. The kebab-case name edges (`Shelf-Log`, `-x`, `a--b`, empty) and an empty decline id are untested. The 30-day cleanup of decline has no test. Task 4.1 does not name the scenarios "The judge fails" and "No judge". The count tests do not pass the inner edges (2 and 4 options, 1 and 5 claims, scores 1 and 5). One record with broken frontmatter can fail `list`. `adopt` of a `not-building` or `adopted` record is unspecified. A generatedBy like `2.3.0-beta.1` that raises inside the catch-all hides the whole setup line.
- plan-fit: Every helper named in Reuse exists in the cited file: openspec_review_lib.py, suite_review.py, evidence_gate.py, second_reader.py, openspec_review_setup.py.
- plan-fit: repo_id and STATE exist in several scripts already; the design reuses the suite_review copy and adds none.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",[".openspec.yaml","goal"],"Don't forget we can leverage claude-code capabilities too, like intra-agent messaging, and we have engram"] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The goal asks to use the messages between agents of Claude Code. Only D11 and the skill text carry this. No requirement states it, and the read check of task 7.1 does not state it. |
| R-2 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"`openspec-review-setup` adds one line about the skill to the `context` of a repository"] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  | severity? should-fix 0.69 | The proposal and task 7.3 make the setup add a context line about the skill. The modified requirement allows no such line: by default the diff holds only the schema line, the guidance entries and the lifecycle block, and with --with-context it holds two paragraphs. The current skill text keeps context unchanged without --with-context. |
| R-3 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D3: The record stays outside the repository until the change exists"],"With no origin, the id is a hash of the common git directory, so all worktrees of a repository share it."] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | D3 says repo_id() of suite_review.py gives the id and hashes the common git directory with no origin. repo_id() takes a URL only, and the suite review hashes the worktree top level, so each worktree gets its own id. |
| R-4 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Migration Plan"],"Rollback: revert the merge commit, and run `install-schema` again."] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | Step 3 of the migration writes the lifecycle actions and the context line into openspec/config.yaml of each repository. The rollback reverts the merge and reinstalls the schema only, so the auto action change.create.before still tells the agent to run a skill that no longer exists. |
| R-5 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: A skipped exploration names its reason"],"`explore_record.py skip` SHALL write `explore.md` with the mode `skipped` and the given reason to a change root."] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  | severity? blocker 0.64 | The reason that `skip` writes does not read back: set_frontmatter uses the value as a regex replacement. A probe crashed on a backslash, injected `mode: full` through a line break and cut `see issue #12` to `see issue`. |
| R-6 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/explore-record/spec.md","Scenario: A low answer"],"the command asks nothing about notice for that row, and `check --ready` still names it"] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | Task 4.1 names no assertion about which questions `flags` asks. The THEN of "A low answer" says no notice question goes out for a row with `notice: yes`, and no planned test inspects the questions. |
| R-7 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Scenario: Words that are no secret"],"a ready record names a row key and a page token, and cites an `https` source of 120 characters"] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The secret check of `adopt` refuses a ready record that cites a commit permalink or a gist. secret_quote() matched the 40-hex commit id of a GitHub blob link and the 32-hex id of a gist URL in a probe. |
| R-8 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: The mode of a record decides its sections"],"A section with nothing in it SHALL hold `None.`"] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | A section that holds only the HTML comment of the template is not empty to section(). The `sections` rule can then pass a record that `new` wrote and nobody filled, because the planned test uses a heading with no text. |
| R-9 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: The triggers of a short record add its sections"],"`## Triggers` SHALL answer five questions with `yes` or `no`: `stores`, `adds`, `hard`, `visible` and `breaks`."] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | No planned test has a `## Triggers` table with a row missing, a row twice or an unknown trigger. A short record with no `stores` row then needs no `## Stored names`, which is the fault that motivates the change. |
| R-10 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: The mode of a record decides its sections"],"A record SHALL have the mode `full`, `short` or `skipped`."] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | No task enforces the three modes. The plan check applies ready rules to `full` or `short` and a reason check to `skipped`. A record with `mode: light`, `mode: Full` or no `mode` key meets no branch, and no task tests one. |
| R-11 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D12: The debate has five files, and the script does the arithmetic"],"The script computes with integers: the sum of weight times score, compared with the margin times 100."] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The ruling depends on integer weights and scores, and nothing refuses others. Weights 110 and -10 add up to 100. A probe parsed NaN through balanced_objects() and `true` passed 1..5. A score of 3.5 breaks integer totals. |
| R-12 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/explore-agents/spec.md","Scenario: A JSON object with no fence"],"the command reads the object, for each of the five roles"] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The no-fence scenario needs all five roles, but its covering task 3.1 builds only `options` and `attacker`. Tasks 3.2 and 3.3 add opening, rebuttal and arbiter, and they do not cover this requirement. |
| R-13 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/explore-agents/spec.md","Scenario: The rendered agents"],"none holds `Write`, `Edit`, `NotebookEdit`, `Bash`, `Agent` or an engram tool, and each has `omitClaudeMd: true`"] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | Task 1.2 makes the tool-list tests fail only for `Write` and engram tools. The THEN also forbids `Edit`, `NotebookEdit`, `Bash` and `Agent`, and fixes the arbiter list to `Read`. An entry with `Bash` passes the planned tests. |
| R-14 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: The questions to the judge have limits"],"SHALL mask each line that the secret pattern of the suite matches before it sends a state."] | fixed | 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The masking of a state sent to the judge has no planned test. ask_judge() sends the state it gets as it is, so only `flags` masks, and task 4.1 checks only the threshold, the limit and I2. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/explore-skill/.openspec.yaml | f65d7a46a8ceb1dfbdc9561de65ee649684c434d |  |
| openspec/changes/explore-skill/clarify.md | f5ee026ee2e58c9e0e0765d7c6fe18e1af05df75 |  |
| openspec/changes/explore-skill/design.md | 78714498fd981b60b5efcd8b60885b8e23f1300f |  |
| openspec/changes/explore-skill/proposal.md | 570943a3af7a1159b667cfecc5b965bd31feae50 |  |
| openspec/changes/explore-skill/specs/explore-agents/spec.md | b9947c505c5aa4472ec6e70ab74d7263b32dc314 |  |
| openspec/changes/explore-skill/specs/explore-record/spec.md | eb47eb8836200fda2b7ffee323af82d95fe40656 |  |
| openspec/changes/explore-skill/specs/openspec-review-setup/spec.md | d870958981d2c9913c874612d3f1b02a1aa1e080 |  |
| openspec/changes/explore-skill/specs/spec-contract/spec.md | 8263431919b998550334cd46aa14308a6b8d5cf0 |  |
| openspec/changes/explore-skill/tasks.md | sha256:68a808d05884c248777ee65ca78284c39fe2914d53e1533514d32c31e2a1ff59 |  |
