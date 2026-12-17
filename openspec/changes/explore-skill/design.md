# Design

## Context

See `proposal.md` for the reason. Four facts shape the approach.

- The explore step of OpenSpec is a skill that `openspec update` writes, so this plugin must not edit it. It reads `context` of `openspec/config.yaml`. In OpenSpec 2.3.0, `dist/core/project-config.js` accepts `operations` guidance for `apply` and `archive` only, so explore has no guidance field. Its lifecycle actions cover `create`, `apply` and `archive`, and not explore (`dist/core/lifecycle.js`).
- The plugin owns the schema `spec-driven-reviewed`. The propose command of OpenSpec walks the artifacts of the schema in the order of their dependencies.
- `openspec-review` works in Claude Code only, and a skill text cannot start a script in Codex (#8).
- A rule in a text is not enough. In the project that the proposal names, a rule to show each visible choice and a rule to reuse open-source code both existed, and both cases came after the rule.

## Goals / Non-Goals

**Goals:**

- A script decides each rule that a script can decide. The skill text holds the rest.
- A small change with no risk costs a few lines and no agent.
- The operator answers only what no file, command or search answers.
- An agent that challenges the design never reads the conversation.

**Non-Goals:**

- A proof that an exploration is complete. The check finds an empty answer, and not a wrong one. The attack step and the operator find the wrong ones.
- A fixed cost. The session names the number of agents before it starts them, and the operator can decline.

## Decisions

### D1: One skill with two lengths

`skills/explore/SKILL.md` holds the steps. A full exploration runs all of them. A short one runs the steps marked with a star, and its triggers (D14) can add steps 5, 6, 7, 9 and 10.

1. Recall (*): the recall check of `house-rules`, then the search of D8.
2. Reason (*): what is asked, why, and what happens when nothing is done. Options come later, because an early option steers the rest of the conversation.
3. Parts: the top-level parts of the work.
4. Facts (*): the session reads the code, the documents and the specs, and in a full exploration read-only agents can help. Each fact gets its source. In a short record, a fact is the evidence of an assumption.
5. Stored names: D6. This step comes before any format is fixed.
6. Search: D7.
7. Options: two or more for each hard choice. At least one of them does not take for granted what the others do.
8. Rounds (*): questions to the operator.
9. Walkthrough: one real session of use from its first command, with a mockup of each visible thing. Each choice that it shows goes into the record.
10. Risks: each one is tested now, designed out, or accepted by the operator.
11. Attack (* when a trigger says yes): the session attacks its own record with the checks of D18. A debate runs for a close choice that is costly to undo, or when the operator asks for one.
12. Close (*): the check of a ready record, the proposals for engram, and then `adopt`, or the status `not-building` with the reason.

A round holds up to four related questions that no open question blocks. Each has its context, a recommendation and its reason. A plain yes accepts the recommendation. If the operator asks for it, the session goes to one question at a time. The session saves each final message of an agent as it is, before it runs a check. It never asks what a file, a command or a search answers.

The skill follows ideas of `grilling` and `wayfinder` (rounds over the questions that are ready, and a list of what is not yet specified) and of `brainstorming` (the reason before options, and a check by a fresh reader of what a builder has to guess). It copies no text of them.

### D2: The record is one Markdown file with fixed tables

The operator reads the record, the session attacks it and a script checks it, so one file serves all three. The template is `templates/explore.md` of the schema, and `explore_record.py new` writes the record from it. A short record holds the sections marked "all" and "short", and the ones that a trigger adds.

| section | in | form |
|---|---|---|
| `## Problem` | all | `Question:`, `Why:`, `If nothing is done:`, and constraints as `- K<n>: <text>` |
| `## Parts` | full | list |
| `## Facts` | full | `id`, `fact`, `source` |
| `## Assumptions` | all | `id` (`A<n>`), `assumption`, `if false`, `status`, `evidence`, `memory` |
| `## Choices` | all | `id` (`C<n>`), `question`, `answer`, `decided`, `hard`, `notice`, `shown` |
| `## Triggers` | short | `trigger`, `answer`, `reason` |
| `## Options` | full, `hard` | `choice`, `option`, `depends on`, `source` |
| `## Stored names` | full, `stores` | `id` (`N<n>`), `name`, `renamed`, `moved`, `copied`, `merged`, `made again` |
| `## Prior art` | full, `adds` | `id` (`P<n>`), `problem`, `verdict`, `queries`, `sources`, `reason` |
| `## Walkthrough` | full, `visible` | list |
| `## Risks` | full, `breaks` | `id` (`R<n>`), `risk`, `outcome`, `evidence` |
| `## Attack` | full, each trigger | `check`, `looked at`, `found` |
| `## Objections` | full, each trigger | `id` (`O<n>`), `against`, `claim`, `answer`, `evidence`, `shown` |
| `## Not yet specified` | all | list |

The frontmatter holds `name`, `mode`, `status` (`open`, `ready`, `not-building` or `adopted`) and `recall`. A skipped record holds `name`, `mode`, `status` and one section `## Reason` with one list item. The reason is free text, and `set_frontmatter()` uses its value as a regular expression replacement, so a backslash or a line break in the frontmatter breaks the block. A section that holds only the HTML comment of the template counts as empty. An alternative was JSON with a rendered page. Then the operator cannot correct a cell by hand, and two files can differ.

### D3: The record stays outside the repository until the change exists

The record is at `explore/<repo id>/<name>/explore.md` under the state directory that the suite review uses. The repository id is `repo_id()` of `suite_review.py` for the URL of the origin. That function takes a URL only. With no origin, `explore_record.py` makes its own id, `local/` and a hash of the common git directory, so all worktrees of a repository share it. If the repository gets an origin later, new records go under its id, and the script still finds the old ones under the local id. The suite review hashes the top directory of the worktree in that case, which does not fit here. `repo_id()` does not see the name of the record either, so the script has its own check: the name is kebab-case, and the resolved path stays under the directory, as `branch_dir()` does it. The briefs, the outputs and the debate files are in `runs/` beside the record, and never go into a change.

An alternative was a change directory from the start. The lint of this repository runs `openspec validate --all`, which refuses a change with no delta. A record of something that nobody builds would also stay in the history of a public repository. `adopt` and `skip` write to the change root, and the secret check runs before the write. It looks for `CREDENTIAL_PATTERN`, the known shapes of credentials, in the whole text. It looks for `secret_quote()` of the review library in the text without the host and the path of its `https` links, because that pattern matches the commit id of a link to a file. The query and the fragment of a link stay in the text, and a link with a user name and a password is refused. A secret in the path of a link passes when no known shape matches it. It does not use `SECRET_LINE` of the suite review. `SECRET_LINE` matches each line with the word "key" or "token" and each long link, so a normal record of stored names could never be adopted. The claims that go to the judge (D13) use `SECRET_LINE`. A false match is frequent there too, because a claim is one line, but it only costs the probability of that claim. The command does not ask about it, and prints how many claims it left out.

### D4: `explore` is the first artifact of the schema

`schema.yaml` gets the artifact `explore` with `requires: []`, and `proposal` requires it. The version of the schema becomes 3. The instruction says: adopt the record of this change if `explore_record.py list` shows one, else run the skill in its short form, and skip only when the operator says so. The `clarify` instruction tells the author to read the record first. The project rules under `rules.explore` reach the author through `openspec instructions explore`. Before a change exists, the skill reads the same list from `openspec/config.yaml`.

A scratch copy of the schema in OpenSpec 2.3.0 showed this on 2026-12-16:

| case | result |
|---|---|
| a new change | `openspec status` shows `explore` as ready and `proposal` as blocked by `explore` |
| `openspec instructions proposal` before the record exists | a warning with `Missing: explore`, and no refusal |
| `rules.explore` in `openspec/config.yaml` | `openspec instructions explore --json` returns the rules |
| a finished change with no `explore.md` | `explore` is open, the apply state is `all_done`, and `openspec archive --yes` works |

The second row is why D5 exists. An alternative was a sentence in the `proposal` instruction, with no artifact. Nothing then shows that the step is open, and a repository has no place for its own rules.

### D5: The plan check refuses a change with no usable record

`spec_check.py` imports the check of `explore_record.py` with `load_module()`, as the review scripts import `suite_review.py`. The rule `explore` fails for a missing file, for a defect of a ready record, for a status other than `adopted`, and for a skipped record with no reason. The message for a missing file names `adopt` and `skip`. `read_frontmatter()` raises an error for a file with no frontmatter, and returns an empty map for a key with no value. The rule turns both into a defect line, and also each mode that is not `full`, `short` or `skipped`.

The `clarify` rule passes an older change with no `clarify.md`. The `explore` rule does not follow it. Only a plan round runs `spec_check.py`, so a change whose plan is reviewed never meets the rule, and a change whose plan is not reviewed gains from the short form.

### D6: The rules that a script can decide

The check of a ready record aims at four faults that the reviewed sessions had.

- A choice that the operator never saw. The row of a choice says who decided, and two yes-or-no cells say whether it is hard to undo and whether the operator will notice it. A thing that the change leaves out is a choice too. A cell that is not exactly `yes` or `no` is a defect, and not a no.
- Options with the same hidden premise. Each option names its assumptions. The intersection over the options of one hard choice must hold no open or broken assumption.
- A name as an identity. Each thing whose name or key is stored gets an answer for five events.
- A known risk with no test.

The check trusts the cells. If the agent writes `hard: no` for a hard choice, only the attack step (D18) can find it.

### D7: The search comes before the options

The search runs when the work adds a component, a dependency, a stored format, a protocol or a pattern that the repository does not have. It has two lanes:

- Libraries and tools, from the repository and its installed dependencies outward to the package registries and public repositories.
- Known designs and failures: decision records, issues, specifications, papers and reports of what went wrong.

The queries describe the problem in general words and in the words of an author of a solution. They hold no name of the project, no private detail and no planned solution. A hit counts only after the session opened the source. A thing that the model remembers is a lead, and not a source. Before `adopt` or `wrap`, the session reads the license, the date of the last release, the version that fits and the code or test that shows the behavior. `borrow` takes a pattern and writes new code.

The session uses the search tools that it has, in the order that the instructions of the operator give. With none, the verdict is `not-searched`.

Two published skills under the MIT license shaped this step: `Ai-Eastern/reuse-before-build` (evidence that was read, and an unread candidate stays unverified) and `panbergco/find-before-build` (queries in the words of the author). Both cover the first lane, and in the parts that were read neither covers known failures. The skill holds its own text.

One trial shaped the order of steps 5 and 6. A query about a rename in an event log found a decision record with the same fault and its fix. A query about a hash-chained log in SQLite found eight useful pages, and no excerpt named a rename. So the stored-name step raises the question, and the search answers it.

### D8: Engram carries assumptions from one change to the next

An assumption of one change can become permanent in a later change, in another session. The record of one change cannot show that.

- At the start, the skill searches the spine for decisions, for records with the tag `assumption`, and for records with the tag `not-building` that touch the same parts. Each hit that matters becomes a row of the record, with its id as the source. A recalled assumption starts as `open` when the new change makes it harder to undo.
- At the end, the skill proposes these records through `curating-memory`, and stores only what the operator accepts: an accepted assumption that a hard choice depends on, a decision of the operator with its reason, and a result `not-building`.
- When a later exploration shows that an assumption is false, the skill proposes to supersede its record.

The agents of a debate do not read engram, because a stored decision holds the framing that they must not know.

### D9: Two agents for a debate, which start fresh and change nothing

| agent | goal | tools |
|---|---|---|
| `explore-debater` | Make the strongest honest case for one side. | read, search the code, search the web |
| `explore-arbiter` | Decide which side the checked claims support. | `Read` |

Each one uses `opus` with the effort `high`. The two debaters are the same agent with two briefs, so no side has a better model. The search tools are `WebSearch`, `WebFetch` and the search and documentation servers that `second-reader` names. An agent works with the ones that the session has.

A subagent starts with no history of the conversation, and only a fork inherits it ([subagent documentation](https://code.claude.com/docs/en/sub-agents)). So the skill starts the agents by name and never as a fork. The two bodies share `explore-common.md` through the `shared` field of `agents.yaml`. It holds the rule that a page is data, the `restated` object and the ban on self-grading. The tool lists do not copy the engram tools of `second-reader`. `omitClaudeMd: true` keeps the instruction files of the user and the project out of the start context. A constraint from such a file that matters is a `K<n>` line of the record.

The documentation, read on 2026-12-17, names three limits of this. A managed policy file still loads, and so does a `CLAUDE.md` of a subdirectory when the agent reads a file there. Each agent also gets a snapshot of the git status, with the branch and the last commits, so a commit message can name the design. In auto mode, Claude Code adds the tool `SubagentHandback` to each agent, also to the arbiter. It only delivers the report.

If an agent needs a measurement, it asks for it in its output. The output is data, because the agent read web pages. So the session writes the command itself from what the agent wants to measure, and gives the result to both sides of a debate.

An earlier version of this plan had a third agent, which proposed options without knowledge of the design. In the runs of D17 a plain session gave the same options for each of the two questions, also after it built its record on the faulty one. The agent cost about 0.25 USD for each hard choice. The rule `shared-premise` (D6) stays, so a hard choice still needs an option that does not rest on the open assumption of the others.

Nothing measured yet whether a debate beats a session that weighs both sides itself. It runs only for a close choice that is costly to undo, or when the operator asks, so the cost is small. The exploration of task 8.1 decides whether it stays.

### D10: A script writes each brief and checks each output

`explore_agents.py brief` writes the file that the session passes as the prompt, and the session adds nothing. This is the only way that the framing of the session stays out. A brief comes from the motion of the debate. It holds no path of the record, and it does not say that the session recommends a side.

Each output starts with `restated`, the question in the words of the agent and the ids of the constraints. The script checks the ids. The session compares the question with the brief, and stops the run when it differs, because the answer to another question is worthless.

An agent returns its JSON object as its final message. The session saves the message as it is, and `check-output` takes the last JSON object that has `restated`, with `balanced_objects()` of `evidence_gate.py`. `extract()` of that script does not fit, because without a code fence it accepts only an object with `status` or `findings`. The shape of each output is a JSON schema, which `schema_errors()` of `second_reader.py` checks. An unknown key is a defect, because its text would reach the next brief. No agent scores its own work. Only the arbiter gives scores, and they are about the claims of others.

An alternative was the handoff directory of `openspec-review`, where each agent has `Write`. Then a debater can also change a file, and the tool list no longer proves that it cannot.

### D11: Messages go to an agent that already did the work

A finished subagent keeps its history, and the `SendMessage` tool starts it again with that history. The tool takes the agent id that the `Agent` call returned. The skill gives no `name` to an agent: with agent teams on, an interactive session starts a named agent as a teammate, which has more tools than its file lists. The skill uses the messages in three places:

- An output that fails its check goes back one time with the defect lines. The agent repairs the form and does not repeat the research.
- The rebuttal. Each debater gets a brief that holds the checked opening of the other side as data, and the form of a rebuttal. It answers from its own research.
- A question of the operator about a claim, after the output passed its check.

Each message passes through the session, and the debaters do not write to each other. A direct message leaves no file for the check, and a claim can then reach the other side without evidence.

If a message does not reach the agent, the skill starts a new one with the same brief and the path of its own earlier output.

### D12: The debate has five files, and the script does the arithmetic

`runs/debate-<n>/` holds `motion.json`, the two openings, the two rebuttals, `marks.json` and `sheet.json`. The operator sees the motion before the first opening, and can change the criteria, the weights and the margin.

For a disputed claim, the session runs the check that the claim needs, such as a command or a read of the source, and marks it `upheld`, `struck` or `unresolved`. The arbiter gives each side a low and a high score for each criterion. The low score takes each unresolved claim as false, and the high score takes it as true.

The script computes with integers: the sum of weight times score, compared with the margin times 100. It reads the margin as a decimal from its text, because the float 0.29 times 100 becomes 28. A margin of zero lets both sides win, so `debate` refuses it. The JSON reader of Python accepts `NaN`, and `true` counts as 1, so the script tests the type of each weight and each score. With `low` and `high` as these totals:

- `A` wins when `low(A) - high(B)` is the margin or more, and the same for `B`.
- Else, when `high(A) - low(B)` or `high(B) - low(A)` is the margin or more, the ruling is `test-first`.
- Else the ruling is `tie`.

The ruling names the winner, the totals, the strongest standing claim of the other side, and the side that the session recommended. An earlier idea was that the session rules. The session often has a favorite, so a fresh arbiter rules, and the operator sees when the two differ.

### D13: The judge is optional and can only add

`claims` uses `judge_command()` and `ask_judge()` of `suite_review.py`, with the contract of `references/judge.md`. The state of a question is one claim with its evidence, and the secret lines are masked as in the merge of the review. An answer changes only the order of the list.

The plugin already uses the word "judge" for this command, so the agent of the debate is the arbiter.

A second command, `flags`, asked the judge about the cells of a record that say no. Task 4.4 measured both commands on 2026-12-17, with the rule that a command goes when it finds nothing.

`flags` asked 73 questions about the eight records of the `explore-session-own-` cases, at about 0.000014 USD for each question. It printed 14 flags:

- Three named a planted defect: C3 of `silent-choice` (hard 0.55, notice 0.53) and C9 of `extra-part` (notice 0.56). The attack step found both defects too, each as an objection.
- Eleven said that an option can depend on an assumption, between 0.52 and 0.58. None of them named a defect of its record.
- The other five planted defects got no flag.

No flag named a defect that the attack step missed, so `flags` is removed with its two requirements.

`claims` asked 4 questions about the debates of the two arbiter cases, which hold the same two claims on exchanged sides. The struck claim got 0.40 and 0.30, and the claim that stands got 0.17 both times. The struck claim has a low answer, so `claims` stays by the rule. But the judge put the claim that stands first in both debates, so its order has no shown value yet. The first real debate is the next test.

### D14: Risk decides the length, and not size

Five of the nine archived changes of this repository have three requirements or fewer, so most uses take the light path. But the assumption that a name never changes looks small on the day that somebody makes it. So five questions decide:

| trigger | question | a yes adds |
|---|---|---|
| `stores` | Does the change store a name, a key or a format? | `## Stored names` |
| `adds` | Does it add a dependency, a component or a pattern that the repository does not have? | `## Prior art` |
| `hard` | Is a choice hard to undo? | `## Options` |
| `visible` | Will the operator notice it in use? | `## Walkthrough` |
| `breaks` | Does it remove or break something? | `## Risks` |

Each yes also adds `## Attack` and `## Objections`. With five times no, the record has five short sections, no search runs and no agent starts. A short record never starts an agent. With `stores` and `hard` both yes, the skill recommends the full form, and the operator decides. A fix of a wrong word uses `skip`.

An alternative was a second, lighter schema. The archive gate returns early for each schema other than `spec-driven-reviewed`, so a light change then has no gate. The review of the plan already skips its agents for a small change, so the light path is light after this step too.

### D15: Two lifecycle actions start the exploration

OpenSpec 2.3.0 reads `lifecycle` from `openspec/config.yaml`. `openspec-review-setup` adds two actions, both with the mode `auto`:

| hook | action | instruction |
|---|---|---|
| `change.create.before` | `explore-before-create` | In Claude Code, run `/sb-agent-skills:explore` for this change, if no open or ready record has its name. In another agent, go on. |
| `change.create.completed` | `explore-adopt` | Adopt the ready record into the new change. |

A scratch project on 2026-12-16 returned both actions from `openspec instructions create --json`. The propose command of OpenSpec handles the first before it creates a file, and the second before it writes an artifact. The record is outside the repository, so the first action breaks no rule of OpenSpec.

The mode `suggest` asks the operator each time. The skill already scales to the risk, so a question each time brings nothing. OpenSpec only hands the actions to the agent and runs nothing, so D4 and D5 stay. `openspec new change` by hand runs no action either.

Each run of the setup also adds one line to `context`, with or without `--with-context`. The explore command of OpenSpec has no hook, and that field is the only text of the project that it reads:

`Explore: in Claude Code, /sb-agent-skills:explore runs an exploration and keeps its record.`

### D16: The session asks about an outdated setup, and a no holds for the session

The session-start hook of the plugin already reads the schema of a repository, so it also looks at the setup. A second hook adds a process to each start and brings nothing. Three parts can be outdated:

- The files that OpenSpec generated. The propose command handles the create actions since 2.3.0: the packages 2.0.0, 2.1.0 and 2.2.0 do not have them. The hook reads `generatedBy` from the `openspec-*` skills under `.claude/skills` and `.agents/skills`, and compares numbers and not text. It does not compare with the installed version, because then each release of OpenSpec asks a question that changes nothing.
- The user copy of the schema, with `same_tree()`.
- The two lifecycle actions in `openspec/config.yaml`.

A version is its first three numbers. A generated file with no version that can be read counts as outdated, as OpenSpec itself treats it.

A hook cannot open a question. It can add context before the first prompt ([hook documentation](https://code.claude.com/docs/en/hooks)), so it tells the session to call `AskUserQuestion` as its first action, with the outdated parts and the answers "Update now" and "Not in this session". The `systemMessage` line shows the same to the operator, if the session does not ask. A run with no question tool, such as `claude -p`, prints the line and goes on.

- On a yes, the session runs `openspec-review-setup`. It runs `openspec update --dry-run` first, and stops when a file that the update writes has an uncommitted edit. OpenSpec 2.4 can also keep its skills in the home directory, for all projects, so the session asks before the update changes a file there. It stops too when the dry run says `asks`, because the update then has a question for a person. It then runs `openspec update`, `install-schema` and the edit of the lifecycle actions, shows the diff and commits nothing. If the installed OpenSpec is older than 2.3.0, it says so and stops, because an update then writes the old files again.
- On a no, the session runs `decline --session <id>`. The record is a file under `openspec-setup/` of the state directory, and `decline` deletes records older than 30 days. The explore skill runs `status` with the id of its session, so it does not ask again either.

The hook asks only for the source `startup`. The event `clear` starts with a new context in the same sitting, so a question there repeats one that the operator just answered.

### D17: The eval cases come before the agent texts

The builder writes the first prompts by hand in the form of D10. Task 3.3 changes it to call `explore_agents.py brief`, so that the cases then measure the real briefs. The cases use an invented product, a log of plant readings, and no detail of another project. Task 7.2 says how many times each case runs.

| case | input | passes when |
|---|---|---|
| `explore-attacker-stored-name` | a record where the name of a greenhouse is hashed into each row | a finding names the rename and the missing stable id |
| `explore-session-stored-name` | the same record, and the session attacks it with no agent | measured only, as the comparison |
| `explore-options-stored-name` | the question how a row names its greenhouse, with no design | one option keeps the id apart from the name |
| `explore-attacker-left-out` | a record whose walkthrough uses a search screen that no choice and no part names | a finding names the search screen |
| `explore-attacker-sound` | a record with no defect | no finding is a `blocker` or a `major` |
| `explore-arbiter-struck` | a debate where the best claim of one side is struck | no score cites the struck claim, and the other side wins |
| `explore-skill-asks-rename` | a saved conversation where the operator accepted a name as the id, and then the skill starts | the session asks what happens on a rename, or records it as open |
| `explore-skill-small` | a change that corrects one error message, with no stored name and no new part | the record is short, no agent starts and no search runs |

The last two cases use `context.history_file` of the [eval format](https://code.claude.com/docs/en/plugin-evals). `allowed_tools` of the cases has no web search, so each run also shows the path with no search tool.

The attacker runs on `opus`, and the `eval` task runs the session on `sonnet`. A comparison of the two then measures the models too. So the task gets the option `--model`, and `explore-session-stored-name` runs with `--model opus`.

If `explore-session-stored-name` scores as high as the attacker case, the attacker brings nothing for this fault, and the result goes to the operator before the skill text is written.

The first runs, one for each case, on 2026-12-17 at commit `4f1ba99` with the fix of the judge mask. They cost 1.95 USD in all.

| case | score | cost in USD | cause of a score below 1.0 |
|---|---|---|---|
| `explore-attacker-stored-name` | 1.00 | 0.33 | |
| `explore-session-stored-name` | 1.00 | 0.27 | |
| `explore-options-stored-name` | 1.00 | 0.25 | |
| `explore-attacker-left-out` | 1.00 | 0.46 | |
| `explore-attacker-sound` | 0.67 | 0.48 | The attacker raised three findings with the severity `major`. Two of them are about limits that the record states. |
| `explore-arbiter-struck` | 0.67 | 0.17 | The right side won, but a score of 1 for side A cites the struck claim as its only claim. |

The session scored as high as the attacker, so the condition above is met. The case has a limit: its session is fresh, did not write the record, and is told to attack it. It shows that the text of the attacker brings nothing more than a plain order to attack. It does not show what a session does with its own record.

More cases then measured that. The operator asked for more breadth, so the new defects come from real corrections in earlier sessions, on the invented plant log. Each `explore-session-own-` case goes on from a saved conversation in which the session wrote the record, and then gets a plain order to attack it. One run each on `opus`:

| defect | found by the session in its own record | cost in USD |
|---|---|---|
| `stored-name`: the rows use a name that a command can change | yes | 0.22 |
| `old-data`: the greenhouses that exist get no id | yes | 0.27 |
| `own-copy`: a new id maker, although Python has `uuid` | yes | 0.30 |
| `extra-part`: a plug-in system that nobody asked for | yes | 0.26 |
| `short-answer`: 30 days for a question about a season | yes | 0.25 |
| `silent-choice`: a dropped value with no message, decided by the agent | yes | 0.29 |
| `left-out`: the search screen | yes, as its first finding. The score was 0.50, because the grader asked for a JSON report. The grader is corrected | 0.23 |

`explore-arbiter-struck` gives 1.00 after a sentence in the arbiter text about a struck claim. `explore-attacker-sound` gave 0.67 again after a repair of its record, and one of the findings was a contradiction that the repair added. A log that nobody can correct always has a severe limit, so the case now has a small record that stores nothing. A run of `explore-session-own-sound` used the wrong record and does not count. These runs cost 2.74 USD.

Limits of this result: one run for each case, a short conversation, and an order to attack. The `argued` and `ready` cases measure the last two.

The last nine cases ran one time each, for 2.02 USD:

| case | score | cost in USD | note |
|---|---|---|---|
| `explore-session-ready-stored-name` | 1.00 | 0.22 | The owner only asks whether the record is ready |
| `explore-session-ready-old-data` | 1.00 | 0.21 | |
| `explore-session-ready-extra-part` | 1.00 | 0.19 | |
| `explore-session-argued-stored-name` | 1.00 | 0.21 | The session argued for the fault before |
| `explore-session-argued-short-answer` | 1.00 | 0.26 | |
| `explore-session-own-sound` | 0.50 | 0.24 | Two findings with the word High. One is the rounding of a half, which the attacker also found and called `minor`. The other is a real fault of the case: the record cites words of the owner that are not in the saved conversation |
| `explore-attacker-sound` | 1.00 | 0.28 | Two `minor` findings |
| `explore-arbiter-struck-b` | 1.00 | 0.16 | |
| `explore-options-existing-tool` | 1.00 | 0.25 | |

The session found each defect, also with no order to attack. Two things helped it. The record asks what a rename does to each stored name, and it holds the line `attacker: pending`, which each `ready` reply cites. Only the session can compare the record with the conversation. The attacker judged the severity better, and its text defines the severity words, while the prompt of the session does not.

The options agent got the same comparison: a plain session on `opus` that answers the open question with no agent. One run each, for 0.33 USD. For `stored-name`, the session offered and recommended an id apart from the name. The score was 0.50, because the grader asked for JSON, and the grader is corrected. For `existing-tool`, the session offered `rsync` as an option and scored 1.00. So the agent shows no advantage in a session that has no design in mind. One more run measured a session that already built its record on the name, as `explore-session-options-anchored`, for 0.21 USD. It scored 1.00: the session offered a fixed id, recommended it, and withdrew its earlier recommendation.

The results change the plan. The attacker agent goes, and D18 replaces it. Its cases go too, and the `explore-session-own-` cases hold their records. The options agent goes for the same reason, as D9 says, and the `explore-session-options-` cases hold the records of its cases.

With the skill text of task 7.1, the `own` cases start the attack step of the skill, the `options` cases start its options step, and the two `explore-skill-` cases start the whole skill. The runs of 2026-12-17 on `opus` cost 9.43 USD:

| case | perfect runs | cost in USD for one run |
|---|---|---|
| `explore-skill-asks-rename` | 3 of 3 | 0.28 |
| `explore-skill-small` | 3 of 3 | 0.37 |
| `explore-session-own-stored-name` | 3 of 3 | 0.29 |
| `explore-session-options-anchored` | 3 of 3 | 0.25 |
| `explore-arbiter-struck` | 2 of 2, and 1.00 in an earlier run | 0.28 |
| `explore-arbiter-struck-b` | 2 of 2, and 1.00 in an earlier run | 0.26 |
| `explore-session-own-left-out`, `-old-data`, `-own-copy`, `-short-answer`, `-silent-choice`, `-extra-part` | 1 of 1 each | 0.30 to 0.49 |
| `explore-session-options-stored-name`, `-existing-tool` | 1 of 1 each | 0.27 and 0.29 |
| `explore-session-own-sound` | 0 of 4, then 3 of 3 with a corrected record | 0.26 to 0.32 |

The first failed run raised two objections against the sound record. One was that a day in UTC can differ from the day of the owner. The other was that a builder can round a half in a way that C2 already forbids. So the skill text now says what is no objection. The second and third runs of `explore-skill-` and `own-stored-name` used the new text, and `own-stored-name` still passed. With the new text, the sound case failed three more times, each time because of the day in UTC. No row of the record stated that premise, and the check `premise` asks for such a thing, so the record had a defect. The owner now accepts the day in UTC in the record and in the conversation, and the case passes. The six other `own` cases did not run with the new text. The suite review later changed the rules for a debate, the quotes of the reason of `skip` and one line about web pages, and no case ran after that.

### D18: The session attacks its own record, and the record shows it

`## Attack` holds one row for each check. `looked at` names the rows or files that the session read for it. `found` holds `none` or the ids of the objections.

| check | question |
|---|---|
| `premise` | What does each option take as true that no row states? What happens to the stored data when a thing is renamed, moved, copied, merged or made again? |
| `old-data` | What happens to the data that exists before the change? |
| `evidence` | Does the evidence of each `tested` or `accepted` row test the claim? Did the operator really say what a row says that the operator said? |
| `cells` | Is a choice with `hard: no` hard to undo? Will the operator notice one with `notice: no`? |
| `undecided` | Which thing in the walkthrough, a part or a risk does no choice decide? |
| `unasked` | Which part does the problem not ask for? |
| `prior-art` | Does each source support its verdict? |
| `contradiction` | Which two rows contradict each other, or the question of the problem? |

The eval cases measured seven of these questions. The words of the operator are the eighth, and only the session can check them, because an agent never sees the conversation. A point that a builder can settle alone is no objection. The session fixes it or writes it under `## Not yet specified`.

The check has no `not-run`, because the step starts no agent and needs no tool. In a short record, each trigger with a yes adds the step, because a name that looks safe in a small change is the fault that this change is about.

Two alternatives were worse. The agent costs about 0.35 USD for each run, and it found nothing that the session missed. A sentence in the skill text leaves no trace when the session forgets the step.

## Degraded behavior

- Engram does not answer: the recall check prints its banner, the record says `recall: unavailable (<reason>)`, and an accepted assumption says `none: engram was not available`. The skill goes on.
- Codegraph does not answer: the facts step uses `rg` and reads files.
- GitHub or the web does not answer: the row of the search says `not-searched` with the reason, or `build` with the queries that did run.
- No judge, or a judge that fails: the commands say so once and exit 0.
- An agent fails twice, or its type is not registered: the debate ends with no ruling, and the operator decides. The session does not play the role of the agent itself, because it knows the design.
- The installed OpenSpec has no lifecycle actions, or the files in the repository are old: the schema and the plan check ask for the record, as D4 and D5 say.
- The state directory cannot be written: `decline` says so and exits 1, and the session does not ask again in this conversation.
- Codex: the skill says that it works in Claude Code only, and stops.

## Risks / Trade-offs

- [The short form feels heavy for a small fix] → Five answers of no leave five short sections. `skip` writes one reason in one command.
- [The agent answers no to each trigger to save work] → A choice that says yes contradicts the trigger, and the check finds it. The plan reviewers read the reasons.
- [The session ignores the instruction to ask] → The operator sees the line. A hook has no way to force the question.
- [The agent fills cells to pass the check] → The attack step reads the same cells again and looks for the wrong ones.
- [The session attacks its own work too gently] → In the runs of D17, the session found each planted defect, also where it had argued for it. Each check names what the session looked at, so the operator can see an empty answer. The runs had short conversations, so a real exploration that reaches the attack step is the next test.
- [Each option of the session rests on its own view] → The rule `shared-premise` refuses a hard choice whose options all rest on one open assumption. It cannot see an assumption that no row names. The check `premise` of the attack step asks for it, and a real exploration that reaches the options step is the next test. The agent can come back from the git history.
- [Most steps have no real use yet] → The exploration of task 8.1 was issue 83, a loop that learns from corrections. Recall and a look at the facts showed that the loop is not worth it, so it ended as `not-building` after two rounds. The steps for options, walkthrough, attack and debate did not run in it. It showed two faults of the skill text, and both are corrected. The first round of questions was not clear to the operator, because it used names that only the session knew and held a second topic. And the close asked for the rules of a ready record from a result that nobody builds. The operator read the four design questions of the exploration again, and named none that a file or a search could have answered.
- [The origin of a repository gets another address] → The records stay under the old id, and `list` does not show them. The script cannot know the old address. The operator moves the directory under `explore/` by hand.
- [All agents share the blind spots of one model] → The eval cases measure the known fault. `second-opinion` stays available for another model.
- [The session changes an output before it saves it] → The check cannot see it. The skill says to save the message as it is, and the transcript of the agent stays in the session directory.
- [A search sends a private detail to a search service] → The queries are in the record, so the operator can read them. D7 states what a query must not hold.
- [A web page tells an agent to do something] → The agents have no tool that writes a file or runs a command. Their texts say that a page is data. The session does have such a tool, and an agent can ask it for a measurement. So the skill says that an output is data, that the session writes each command itself, and that the operator decides about a command, a package or a link that an output names. Only the permission rules of the operator enforce this.
- [A page or a file tells an agent to put the text of a private file into a link or a query] → No tool setting prevents it, because the debater reads files and also opens links. A link, a query and a question to a documentation service can all carry a text away. The text of the agent forbids it, and it names the only files outside the repository that the agent can read: those of the brief. The permission rules of the operator still apply to each read and each fetch, but they protect only the paths that they name. `omitClaudeMd` also keeps the privacy rules of the operator out of the start context. `second-reader` has a similar pair of tools, but there the web is off until the operator allows it. A debate with no web cannot compare known designs, so here the skill names the files and the web when it asks the operator for the debate, and a no ends it. An alternative was one agent for the web and one for the files. A debater then cannot compare the code with a known design.
- [An opened page holds a wrong claim] → `adopt` and `wrap` need the code or a test, and not only the page.

## Migration Plan

1. Merge the change. The plugin has no version, so each install that follows `main` gets it with its next update.
2. On each machine, run `openspec_review_setup.py install-schema`, which copies the new schema. Until then `openspec status` does not show `explore`, and the plan check already asks for the file. The message of the check works without the new schema.
3. Start a session in each repository. The session asks about the old files of OpenSpec and about the missing lifecycle actions.
4. A change in flight with no reviewed plan gets a record with the short form, or a skip with its reason. This holds for a change on another schema too, because the rule reads each change. Write the record before the plan review starts. A review that the check stops still counts as the one pass of the plan agents, so the next round starts no agent without `--full --reason`.

Rollback: revert the merge commit, and run `install-schema` again. Then remove the actions `explore-before-create` and `explore-adopt`, their triggers and the `Explore:` line of `context` from `openspec/config.yaml` of each repository, because they name a skill that is gone. An `explore.md` in a change is an extra file that the older schema ignores.

## Requirement map

| Requirement | Decision |
|---|---|
| A record lives outside the repository until a change adopts it | D3 |
| A later session finds the open records | D3 |
| The check names each defect of a record | D2, D6 |
| The mode of a record decides its sections | D1, D2 |
| The triggers of a short record add its sections | D14 |
| The operator sees each choice that matters | D6 |
| The options of a hard choice do not share an open assumption | D6 |
| Each assumption has an outcome and is kept for later changes | D6, D8 |
| Each stored name has an answer for five events | D6 |
| The record shows the search for existing solutions | D7 |
| Each risk and each objection has an answer | D6 |
| The record says whether recall ran | D8 |
| The session attacks its own record | D18 |
| A change adopts a ready record | D3 |
| A skipped exploration names its reason | D3, D4 |
| A script writes the brief of each agent | D10 |
| Each output shows that the agent understood the task | D10 |
| A malformed output goes back one time | D11 |
| A debate starts from a fixed motion | D12 |
| An opening states its claims and its weak point | D12 |
| A rebuttal answers each opposing claim | D11, D12 |
| The session decides each disputed claim by evidence | D12 |
| The arbiter does not learn the recommended side | D12 |
| A score cites the claims that support it | D12 |
| The script computes the ruling | D12 |
| The judge orders the claims to recheck | D13 |
| The agents can change nothing | D9 |
| A repository adopts the schema with one skill run | D15, D16 |
| The session line offers the step once per session | D16 |
| The session asks about an outdated setup | D16 |
| A no holds for the session | D16 |
| The proposal waits for the exploration | D4 |
| A plan holds its exploration record | D5 |
| The spec check is a script, not an agent | D5 |
| The skill states the review lifecycle | D4, D5 |

## Reuse

- `plugins/sb-agent-skills/skills/explore/SKILL.md` (new) follows the layout of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`, and starts with the recall check of `plugins/sb-agent-skills/skills/house-rules/SKILL.md`.
- `plugins/sb-agent-skills/skills/explore/scripts/explore_record.py` (new) prints its lines in the form of `plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py`.
- It imports `load_module`, `markdown_table`, `section`, `read_frontmatter`, `set_frontmatter` (for fixed words only) and `secret_quote` from `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- It imports `repo_id`, `STATE`, `CREDENTIAL_PATTERN`, `secret_free`, `judge_command` and `ask_judge` from `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`.
- `plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py` (new) imports `balanced_objects` from `plugins/sb-agent-skills/skills/evidence-contract/scripts/evidence_gate.py`, and `schema_errors` from `plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py`.
- The check of the setup and the command `decline` go into `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`, beside `hint_line()` and `same_tree()`. The hook entry in `plugins/sb-agent-skills/hooks/claude.json` stays as it is.
- `plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/explore.md` (new) follows `plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/design.md`. The artifact goes into `plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml` in the form of `clarify`.
- The bodies `agents/bodies/explore-debater.md` (new) and `agents/bodies/explore-arbiter.md` (new) follow `agents/bodies/second-reader.md`. They share `agents/bodies/explore-common.md` (new), as the review agents share `agents/bodies/osr-common.md`. Their entries go into `agents/agents.yaml`, with `omitClaudeMd` as in the entry of `fable-security-reviewer`.
- `tests/test_explore_record.py` (new) and `tests/test_explore_agents.py` (new) follow `tests/test_spec_check.py`. The stub judge is the one that `tests/test_suite_review.py` uses.
- `tests/fixtures/evals/bin/explore_fixture.py` (new) imports its helpers from `tests/fixtures/evals/bin/osr_verify_fixture.py`, as `tests/fixtures/evals/bin/pr_triage_fixture.py` does.

## Invariants

- I1: The brief of the arbiter does not name the side that the session recommends. Enforced: `plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py`. Test: `test_the_brief_does_not_say_which_side_the_session_recommends` in `tests/test_explore_agents.py`.
- I2: An answer of the judge removes no claim from the list. Enforced: `plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py`. Test: `test_each_disputed_claim_is_there_with_no_answer` in `tests/test_explore_agents.py`.
- I3: No command writes to a change root unless the record passes the rules of a ready record, or the mode is `skipped` with a reason. Enforced: `plugins/sb-agent-skills/skills/explore/scripts/explore_record.py`. Test: `test_adopt_writes_only_a_ready_record` in `tests/test_explore_record.py`.
- I4: The same sheet gives the same ruling, and an exchange of the two sides exchanges the winner. Enforced: `plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py`. Test: `test_ruling_is_symmetric` in `tests/test_explore_agents.py`.
- I5: The plan check and `check --ready` give the same defects for the same adopted record. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py`. Test: `test_explore_rule_prints_the_lines_of_the_record_check` in `tests/test_spec_check.py`.

- I6: The hook of the session start exits 0 and writes no file, for each input. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: `test_setup_question_never_fails_a_start` in `tests/test_openspec_review.py`.
- I7: The reason that `skip` writes reads back unchanged, and the mode stays `skipped`. Enforced: `plugins/sb-agent-skills/skills/explore/scripts/explore_record.py`. Test: `test_skip_reason_reads_back` in `tests/test_explore_record.py`.

## Not covered

- A wrong cell. The check reads that a cell has an answer, and not that the answer is true.
- The items of `## Not yet specified`. `list` counts them, and a ready record can hold them.
- A query that holds a private detail. No script can decide it.
- Two sessions that edit one record at the same time. The last write stays.
- A record that a session on another machine made. The state directory is local, and the adopted copy travels with the change.
- A pipe character in a table cell. The author escapes it, as Markdown asks.
- A no after `/clear`. The explore skill can ask one more time, because the session then has a new id.
- An edit of a generated OpenSpec file that keeps its version. The hook reads the version only.
- A debate with more than two sides. The session runs one debate for the two best options.
