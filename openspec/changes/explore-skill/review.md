---
verdict: approve
phase: plan
reviewed_at: 2026-12-17T11:27:26+00:00
head: 853ef3b03c22c5bf4710b6ae7caf9017feade803
round: 2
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

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 0f22fcc6f21f8b32714ad9de858cbc93ef398968 | fd547919b471b7d03df12e7bdf5f99f39919f3c6e5db009222a59d7d5728a92b | ea6e375bfbb8 | changes-requested | 14 | 0 | 0 | 0 |  |
| 2 | plan | check | 853ef3b03c22c5bf4710b6ae7caf9017feade803 | 1e154344e95a183a2b3b5db2451578cfeb0e904455788620653cea96fa4bd4b1 | e5c1190729e7 | approve | 0 | 0 | 0 | 0 |  |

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
| openspec/changes/explore-skill/clarify.md | 57e2b922a800f77532f3ea869b599fac3f912396 |  |
| openspec/changes/explore-skill/design.md | 418fa5a17379e74ec15cb24f02fd4fe9002001ee |  |
| openspec/changes/explore-skill/proposal.md | 570943a3af7a1159b667cfecc5b965bd31feae50 |  |
| openspec/changes/explore-skill/specs/explore-agents/spec.md | 120516f739a0bc400dc1027238769aba629c954a |  |
| openspec/changes/explore-skill/specs/explore-record/spec.md | 4ab15ee6d85013c36cd97c3805f843d9759a25de |  |
| openspec/changes/explore-skill/specs/openspec-review-setup/spec.md | 791dbe90cb2ad3dd95cae0bdce31509498224760 |  |
| openspec/changes/explore-skill/specs/spec-contract/spec.md | 42bf9e72f36937f8d75dd386bba24d9aeae3cc69 |  |
| openspec/changes/explore-skill/tasks.md | sha256:356d72e195cefece7993ad5697c655efefdc92b23b9415804e80173ad430cabb |  |
