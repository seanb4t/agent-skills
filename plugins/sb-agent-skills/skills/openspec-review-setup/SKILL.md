---
name: openspec-review-setup
description: Adopt the agent-driven OpenSpec review step in the current repository. It makes sure that the spec-driven-reviewed schema resolves on this machine, then sets that schema and two guidance entries in openspec/config.yaml. With --with-context it also records the repository's one-test commands and library rows. Use when the operator runs /sb-agent-skills:openspec-review-setup or $sb-agent-skills:openspec-review-setup, or when the session line offers it. The operator can also say "add the review step", "switch OpenSpec to the reviewed schema" or "gate archive on a review".
---

# OpenSpec review setup

This skill adopts the review step that `sb-agent-skills:openspec-review` runs. The step
is built once, in this plugin. A repository needs one schema line and
two guidance entries. Everything here is idempotent (safe to run twice).

Never edit the files that `openspec update` writes: the `opsx` commands
and the `openspec-*` skills. The schema and `config.yaml` carry the review
rules, and both survive `openspec update`.

## 1. The schema on this machine

Run `openspec schema which spec-driven-reviewed`. If it prints
`Source: user`, go to step 2. Otherwise run:

```bash
${CLAUDE_PLUGIN_ROOT}/scripts/run-script ${CLAUDE_PLUGIN_ROOT}/skills/openspec-review/scripts/openspec_review_setup.py install-schema
```

It copies the plugin's schema into the OpenSpec user directory
(`$XDG_DATA_HOME` or `~/.local/share`, then `openspec/schemas/`). It prints
`installed:` for a new copy, `replaced:` for a copy or a link that differs
from the plugin's schema, and `present:` for an equal copy. Run
`openspec schema which spec-driven-reviewed` again and make sure that it
prints `Source: user`.

## 2. The repository

Read `openspec/config.yaml`. Make these edits by hand, and no other:

1. Set `schema: spec-driven-reviewed`. If the file says
   `schema: spec-driven-reviewed` already, say so and skip to step 3.
2. Under `operations.apply.guidance`, add one entry:
   `After the last task outside the post-merge group, and before the change merges, run /sb-agent-skills:openspec-review <change> implementation and treat changes-requested as a blocker`.
   If the file lacks `operations:` or `apply:`, create them.
3. Under `operations.archive.guidance`, add one entry:
   `Archive only with an implementation-phase review.md whose verdict is not changes-requested; the gate of the plugin refuses otherwise`.

Then run `openspec validate` and make sure that it passes.

Changes in flight keep their schema. A change whose `.openspec.yaml` says
`schema: spec-driven` stays on it, and `openspec status` reports it so. To
move one change, set `schema: spec-driven-reviewed` in its
`.openspec.yaml`. Its apply then needs a `review.md`.

## 3. With `--with-context`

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

Without `--with-context`, the `context` field stays as it was.

## 4. Report

Print the three facts: the schema source, the `git diff --stat` of
`openspec/config.yaml`, and the `openspec validate` result. Do not commit.
The operator reviews the diff and commits it.
