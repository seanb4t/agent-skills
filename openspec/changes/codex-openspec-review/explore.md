---
name: codex-openspec-review
mode: short
status: adopted
recall: done
---
# Exploration: codex-openspec-review

## Problem

Question: How does a Codex session run the OpenSpec review with the four reviewer roles, and how does a user register those roles easily?

Why: `osr-plan-approach`, `osr-plan-fit`, `osr-plan-edges` and `osr-verify` have no `codex` block, so the plugin holds no Codex file for them. The skill `openspec-review` therefore needs Claude Code. This is the part of issue #127 that remains. The archive gate already runs in Codex.

If nothing is done: In Codex, the gate denies the archive of a change with no approving review, and the user must open Claude Code to get that review.

- K1: Codex: after the change, the skill `openspec-review` and its four roles work in Claude Code and in Codex. The skill `explore` and its two agents still work in Claude Code only.
- K2: Site values: no part of the change needs one. With no site value set, each part works the same.
- K3: Public content: the change writes role settings, generated role files, skill text, agent text, script code, the README, tests and OpenSpec artifacts. None of them holds a machine path, a host name, an account name or a credential.
- K4: A Codex subagent has the permissions of its parent session. The change promises no separate sandbox and no tool limit for a role.
- K5: The envelope format, the rules of the merge, the verdict and the decisions of the archive gate do not change.
- K6: Only issue #127 is in scope. The operator asked to port the four roles and to make them easy to register in Codex.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | A role file cannot change the sandbox of a Codex subagent. The subagent inherits the policy of its parent | A `sandbox_mode` line in the role has an effect, and the check of the handoff directory by the controller proves nothing for the role | tested | https://learn.chatgpt.com/docs/agent-configuration/subagents, "Custom agents": `sandbox_mode` in a custom agent file does not override the parent. `codex-rs/core/src/agent/role.rs:34-106` at tag `rust-v0.179.0`: the struct of the role overrides has no sandbox field. This session opened both | none: no choice that is hard to undo depends on it |
| A2 | Codex finds a personal role in `~/.codex/agents/` by the `name` field of its file, with no plugin prefix | The bare name starts no role | tested | The same page, "Custom agents", names the directory and says that the `name` field is the source of truth. The `suite-review` skill of this repository already starts `review-scope` in this way | none: no choice that is hard to undo depends on it |
| A3 | The generator can write the four Codex files from the present bodies | The change needs a new generator | tested | `scripts/render_agents.py:96-104`: `codex_file` joins the body and the shared text, and leaves out each setting that the block does not hold | none: no choice that is hard to undo depends on it |
| A4 | No hook tests the envelope of a reviewer role in Codex | The controller and a hook both send a role back | tested | `plugins/sb-agent-skills/hooks/codex.json:44`: the `SubagentStop` matcher names four other roles. `evidence_gate.py` tests an envelope only in `handback`, which reads the Claude Code tool `SubagentHandback` | none: no choice that is hard to undo depends on it |
| A5 | The generator puts the turn numbers only into the Claude Code file, and the shared body needs them for its second and third write | The body works in Codex with no change | tested | `scripts/render_agents.py:90-92` and `agents/bodies/osr-common.md:28-32`. The test at `tests/test_agent_definitions.py:90-99` holds the instructions of both files equal | none: no choice that is hard to undo depends on it |
| A6 | The second reader can already run Claude from Codex, and only the converter refuses its report | `--deep` in Codex needs a new reader too | tested | `plugins/sb-agent-skills/skills/second-opinion/SKILL.md:38-39` gives `--reader claude` for Codex. `review_merge.py:2318-2320` refuses that reader in each case | none: no choice that is hard to undo depends on it |
| A7 | The second reader has a check that finds an edit of a file that was already changed | The change needs a new check | tested | `second_reader.py:427-456`: `worktree_state` and `worktree_changes` compare `HEAD`, the status, a hash of the diff and a hash of each untracked file | none: no choice that is hard to undo depends on it |
| A8 | The body of `osr-plan-fit` names its rulebook through a variable that Codex does not replace in agent text | The role finds the rulebook with no new prompt line | tested | `agents/bodies/osr-plan-fit.md:17` names `${CLAUDE_PLUGIN_ROOT}`. The context of `openspec/config.yaml` says that Codex replaces the variable only in a hook command | none: no choice that is hard to undo depends on it |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | How does a user register the roles? | As today: copy the generated files of `codex-agents/` to `~/.codex/agents/`. The four new files join that directory. No new installer. The README gives the step and says to repeat it after each update of the plugin | agent | no | yes | yes |
| C2 | Where do the instructions of the Codex roles come from? | From the bodies that Claude Code uses. Each of the four entries in `agents/agents.yaml` gets a `codex` block, and `mise run render` writes the files | agent | no | no | yes |
| C3 | What are the roles called in Codex? | Their bare names: `osr-plan-approach`, `osr-plan-fit`, `osr-plan-edges` and `osr-verify` | agent | no | yes | yes |
| C4 | How does a role save its progress in Codex? | With the same three writes: a `partial` envelope before the first repository read, a second one at half of the turns, and the final one at the stop turn. The generator writes the same turn text into both files, so the instructions stay equal. The text says that in Codex the number is a work budget that the role keeps itself. Codex does not enforce it | agent | no | yes | yes |
| C5 | How does the controller know that a role can write its envelope? | Before it starts a role, it creates the handoff directory for the current user only, then writes and removes a test file there. It does both with the normal permissions of the session, because the role inherits these. If this fails, it starts no role and names the directory | agent | no | yes | yes |
| C6 | Who tests an envelope in Codex? | The controller runs `handoff_check.py` on each expected JSON file, as step 4 of the skill says. A role whose envelope fails or is missing starts again one time with the output of the checker. After a second failure, the merge refuses. No new hook | agent | no | no | yes |
| C7 | What does the gate say in Codex? | The sentence `The review runs in Claude Code only.` goes away. The reason is then the same in both products, and no decision changes | agent | no | yes | yes |
| C8 | What does the change say about the limits of a role in Codex? | The role gets its limits as instructions. The files set no `sandbox_mode`, and the text claims no read-only sandbox | agent | no | yes | yes |
| C9 | Does `explore` come to Codex too? | No. It still works in Claude Code only | agent | no | yes | yes |
| C10 | How does the skill find its scripts in Codex? | With the `plugin_root` and `skill_dir` text that `suite-review` and `pr-triage` already use | agent | no | no | no |
| C11 | Which model do the roles use in Codex? | `gpt-6.2-sol` with the effort `medium`, as the other reviewer roles of the plugin | agent | no | no | no |
| C12 | What happens with more `osr-verify` batches than free Codex threads? | The controller starts what fits. After a role ends, it starts the next batch. The batches do not change | agent | no | no | no |
| C13 | What does `--deep` do in Codex? | It works. The pass comes from another model family than the roles, as the spec asks: a Claude reader from Codex, and a Codex reader from Claude Code. The `deep` command of `review_merge.py` gets the option `--harness claude` or `--harness codex`, and refuses a reader of the family of that product. With no option it acts as today, for Claude Code | agent | no | yes | yes |
| C14 | If a registered role file is not the file of the plugin, what happens? | Before the roles start, the controller compares each role that the round needs. If a file is missing, unreadable or stale, the round stops and prints the copy step. If only the model or the effort differs, it prints a warning and goes on, because a user can choose these. A round that starts no role does no check | agent | no | yes | yes |
| C15 | If the checkout changes while the roles run in Codex, what happens? | The controller stops before the merge and names the changes. It restores nothing. It takes a fingerprint before the first role and one after the last role, before its own next test run. The fingerprint is the one of `second_reader.py` (A7), because the status alone misses an edit of a file that was already changed | agent | no | yes | yes |
| C16 | Which role can run a probe? | Only `osr-plan-edges`. It can run an existing enforcement script on inputs that it writes itself in its private handoff directory, and `git` commands that read. The other three roles run no probe. In Codex this is an instruction and not a tool limit (C8) | agent | no | yes | yes |
| C17 | How does `osr-plan-fit` find its rulebook? | The prompt gives the absolute path of `references/fit-lens.md` in the active plugin on its own line, beside the optional line for the rows of the repository. The shared body reads the path from that line | agent | no | no | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | yes | A user keeps a copy of each role file under its name |
| adds | no | The generator, the directory `codex-agents/`, the copy step, the checker, the second reader and the fingerprint exist, and six roles use this path today |
| hard | no | A revert removes the four files, the option and the text. A copy that a user made can be deleted |
| visible | yes | |
| breaks | yes | The change removes a sentence of the gate and the requirement that asks for it |

## Stored names

| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|
| N1 | The role name, in the file `~/.codex/agents/<role>.toml` and in its `name` field | The old copy stays registered until the user deletes it, and C14 stops the round until the user copies the new name. The change renames no role | Codex does not find a file outside its agent directories, and C14 stops the round | The copy step replaces the file with the same name. A model or an effort that the user chose is lost, as with the six roles of today, and the README says so | Two roles do not share a name. The prefix `osr-` keeps them apart from the built-in roles | The generator writes the same name from `agents/agents.yaml`, and the copy step replaces the old file |

## Walkthrough

1. The user updates the plugin, copies the files of `codex-agents/` to `~/.codex/agents/` as the README says, and starts a new Codex session.

2. The user runs `$sb-agent-skills:openspec-review my-change plan`. The controller checks the handoff directory and the role files, and starts the three plan roles:

   ```text
   my-change: plan
   handoff directory: writable
   warning: osr-plan-fit uses another model than the plugin gives
   started: osr-plan-approach, osr-plan-fit, osr-plan-edges
   ```

3. If the directory or a role file is not usable, no role starts. The controller prints one of these:

   ```text
   The handoff directory <path> is not writable in this session.
   osr-plan-edges is stale. Copy the files of <plugin>/codex-agents/ to ~/.codex/agents/, then start a new session.
   ```

4. Each role writes its envelope and returns its summary. The controller compares the checkout. After a change it stops, and the user decides what to do with the file:

   ```text
   The checkout changed while the roles ran. No merge.
   status  M src/writer.py
   ```

5. With no change, the controller runs the checker on the three JSON files. `osr-plan-fit` fails, so it starts again one time with the lines of the checker, and then passes. The controller compares the checkout again after this run.

6. If the user gave `--deep`, one Claude reader runs next, and the converter makes an envelope from its report.

7. The controller merges, writes `review.md` and shows the verdict, as in Claude Code. In the phase `implementation`, it runs the tests first and then starts `osr-verify` in the same way.

8. If the user runs `openspec archive my-change` before an approval, the gate denies it. The reason names the review command and no longer says that the review runs in Claude Code only.

The proposal fixes the exact words.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | A role in Codex has a shell and the write access of the session, so it can run a test or change a file although its instructions forbid it | designed-out | C8 states the limit, and C15 stops the merge after a change that git shows. The fingerprint does not see a file that git ignores. Only the test runs of the controller count in the merge |
| R2 | A session with a read-only sandbox starts roles that cannot write an envelope | designed-out | C5 tests the directory with the permissions that the role inherits (A1) |
| R3 | A user updates the plugin and keeps old role files | designed-out | C14 stops the round and prints the copy step |
| R4 | A role stops early, and its work is lost | designed-out | C4 keeps the early `partial` envelope. The merge already reports a partial role and gives no `approve` |
| R5 | The gate loses the sentence before the review works in Codex | designed-out | One change holds both parts, and C7 changes no decision |
| R6 | The new option lets a deep pass of the same model family through | designed-out | C13 refuses the family of the named product, and no option means Claude Code. Tests cover both values and the call with no option |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C1 to C17, A1 to A8, N1. If the controller tests with more than the normal permissions, C5 proves nothing. The row rules that out. C15 needs the second fingerprint before the controller runs tests, because a test can write a file. The row says so | none |
| old-data | N1, K5, `review.md` and the envelopes. An existing review record stays valid, because no format changes. A call of `deep` with no option acts as today | none |
| evidence | A1 to A8 against the page, the source file and the repository files that this session opened. The operator asked for the port and for easy registration, and approved no row. Each row says `agent` | none |
| cells | C1 to C17. An earlier form of C13, C14 and C15 was visible, and the operator had not seen it | O1 |
| undecided | The walkthrough, R1 to R6, the deep pass, the turn text and the rulebook path | none |
| unasked | C13 to C17 against the request. C13 keeps an option of the skill that a port must carry. C14 serves easy registration. C15 and C16 replace the tool limit of Claude Code. C17 makes the role usable | none |
| prior-art | The triggers. `adds` is no, so the record has no search | none |
| contradiction | K4 against C8, C15 and C16. K5 against C4, C7 and C13: the converter gets an option, and the envelope and the merge stay the same. C1 against C14: the copy step is the only registration, and C14 only checks it | none |

## Objections

| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|
| O1 | C13 | A builder who follows C13, C14 and C15 builds visible behavior that the operator did not see | fixed | The primary session showed the operator all three as proposed defaults, and the rows hold the corrected answers. They stay decisions of the agent | yes |

## Not yet specified

- The proposal changes these requirements: in `openspec-review`, the controller, the four agents, the prompt lines, the turn text, the deep pass and the sentence of the gate, and in `agent-definitions`, the place of the turn text.
- The shared body names tools of Claude Code and a gate at hand-back. The proposal words both so that they are also true in Codex.
- The design says where the shared fingerprint code lives, and which script compares the role files.
- The design says which script calls need more permissions than the Codex sandbox gives, such as a write of `uv` to its cache.
- The tests hold the four generated files, the reason of the gate and each new script part. No test proves the behavior of Codex.
