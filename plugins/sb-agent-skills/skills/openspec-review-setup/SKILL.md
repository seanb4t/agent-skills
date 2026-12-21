---
name: openspec-review-setup
description: Adopt the agent-driven OpenSpec review step in the current repository. It makes sure that the spec-driven-reviewed schema resolves on this machine, then sets that schema, two guidance entries and the two lifecycle actions of the exploration in openspec/config.yaml, and it updates the files that an older OpenSpec generated and the skill names from before the move out of the plugin sb. With --with-context it also records the repository's one-test commands and library rows. Use when the operator runs /sb-agent-skills:openspec-review-setup or $sb-agent-skills:openspec-review-setup, or when the session line offers it. The operator can also say "add the review step", "switch OpenSpec to the reviewed schema", "update the OpenSpec setup" or "gate archive on a review".
---

# OpenSpec review setup

This skill adopts the review step that `sb-agent-skills:openspec-review` runs. The step
is built once, in this plugin. A repository needs one schema line, two
guidance entries, two lifecycle actions and one line of context. A lifecycle
action is a text that OpenSpec gives to the agent at one point of its work.
Everything here is idempotent (safe to run twice).

Never edit the files that `openspec update` writes by hand: the `opsx`
commands and the `openspec-*` skills. The schema and `config.yaml` carry the review
rules, and both survive `openspec update`.

## 1. The schema on this machine

Run this in each run of the skill, because the copy on the machine can be
older than the plugin:

Set `plugin_root` to the absolute path of the plugin. In Claude Code, use
`${CLAUDE_PLUGIN_ROOT}`. In Codex, start at the directory of the
`SKILL.md` that Codex loaded and go up two directories. If Codex gives no
skill path, report that it is missing. Use the resolved path in each shell
call.

```bash
"$plugin_root/scripts/run-script" "$plugin_root/skills/openspec-review/scripts/openspec_review_setup.py" install-schema
```

It copies the plugin's schema into the OpenSpec user directory
(`$XDG_DATA_HOME` or `~/.local/share`, then `openspec/schemas/`). It prints
`installed:` for a new copy, `replaced:` for a copy or a link that differs
from the plugin's schema, and `present:` for an equal copy. The copy belongs to
the plugin, so `replaced:` also removes an edit that somebody made in it. Say so
when it prints that word. Then run
`openspec schema which spec-driven-reviewed` and make sure that it prints
`Source: user`.

## 2. The files that OpenSpec generated

The lifecycle actions need the files of OpenSpec 2.3.0 or later.

1. Run `openspec --version`. If it is older than 2.3.0, say so and stop the
   whole run, because an update then writes the old files again. The operator
   updates OpenSpec first.
2. Run `openspec update --dry-run --json`. It writes nothing, and `changes`
   names each file that the update writes.
3. If `failures` holds an entry, show it and stop. If `asks` is `true`, the
   update has a question for a person, so ask the operator to run
   `openspec update` in a terminal, and stop.
4. For the paths inside the repository, run
   `git status --porcelain --ignored -- <each path>`. If a line starts with
   `!!`, git ignores the file and cannot show an edit in it. Name the file, and
   ask the operator before you go on. Each other line is a file with an edit
   that nobody committed, and the update overwrites it. Name the file and stop.
5. A path that starts with `~` or `/` is outside the repository, and other
   projects can use it. If such a path has the action `update` or `delete`, name
   it and ask the operator before you go on.
6. Run `openspec update`.

If `changes` is empty, skip the update. A stop ends the whole run before the
repository changes. Say what the operator must do, and that a new run goes on.

## 3. The repository

First run this in each run of the skill, because the review skills moved from
the plugin `sb` to this plugin, and the file can name them by their old names:

```bash
"$plugin_root/scripts/run-script" "$plugin_root/skills/openspec-review/scripts/openspec_review_setup.py" rename-skills
```

It replaces the guidance entries that an older setup wrote by the entries of
items 2 and 3 below. Everywhere else it changes only the name of a skill that
moved. It prints `replaced:` for each replacement, and `present:` if there is
nothing to replace. The plugin `sb` still owns other skills, so leave each name
that the command left. If the command does not exit 0, show its message and stop.

Then read `openspec/config.yaml`. If the command left two equal entries in one
list, delete the second one.

Do each edit below in each run. If the file has the line or the entry already,
leave it as it is, so that a second run changes nothing. An entry that asks for
the same in other words counts too. For item 2, that is an entry that runs
`/sb-agent-skills:openspec-review <change> implementation` and lets
`changes-requested` stop the work. For item 3, it is an entry that lets the
archive start only with a `review.md` whose verdict is not `changes-requested`.

Make these edits by hand, and no other:

1. Set `schema: spec-driven-reviewed`.
2. Under `operations.apply.guidance`, add one entry:
   `After the last task outside the post-merge group, and before the change merges, run /sb-agent-skills:openspec-review <change> implementation and treat changes-requested as a blocker`.
   If the file lacks `operations:` or `apply:`, create them.
3. Under `operations.archive.guidance`, add one entry:
   `Archive only with an implementation-phase review.md whose verdict is not changes-requested; the gate of the plugin refuses otherwise`.
4. Add the two lifecycle actions. If the file has no `lifecycle:`, add this
   block. If it has one, add only the missing actions and triggers to it:

   ```yaml
   lifecycle:
     actions:
       explore-before-create:
         instructions: In Claude Code, run /sb-agent-skills:explore for this change, if no open or ready record has its name. In another agent, go on.
       explore-adopt:
         instructions: In Claude Code, adopt the ready record of this change into the new change, as /sb-agent-skills:explore says. With no record, go on.
     triggers:
       - on: change.create.before
         action: explore-before-create
         mode: auto
       - on: change.create.completed
         action: explore-adopt
         mode: auto
   ```

5. Add this line to the `context` field, as its own paragraph. If the file has
   no `context:`, create it as a block text (`context: |`). The explore command
   of OpenSpec has no action of its own, and it reads that field:
   `Explore: in Claude Code, /sb-agent-skills:explore runs an exploration and keeps its record.`

Then run `openspec lifecycle actions` and make sure that it lists both actions.
Run `openspec validate --all` and make sure that it passes.

Changes in flight keep their schema. A change whose `.openspec.yaml` says
`schema: spec-driven` stays on it, and `openspec status` reports it so. To
move one change, set `schema: spec-driven-reviewed` in its
`.openspec.yaml`. Its apply then needs a `review.md`.

## 4. With `--with-context`

This step runs only with `--with-context`. Ask once for two things,
and add each as one short paragraph to the `context` field of
`openspec/config.yaml`:

- The one-test commands, one per test runner, in the form
  `<runner>: <command that runs one test by name>`. The review controller
  runs the covering tests with them.
- The library rows for the fit lens, one per dependency source, in the
  form `<domain>: <path> (<symbols>)`. A row given as a Markdown table row
  (`| <path> | <symbols> | <domain> |`) is rewritten into that form.
  Examples of a domain are a version catalog, a shared helper directory
  and a platform feature.

Without `--with-context`, the `context` field gets only the line of step 3.

## 5. Report

Print five facts: the schema source, the files that `openspec update` wrote,
the lines that `rename-skills` printed, the `git diff --stat`, and the result of
`openspec validate --all`. Do not commit. The operator reviews the diff and commits it.
