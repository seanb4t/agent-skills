# Design

## Context

`outdated()` in `openspec_review_setup.py` collects one text for each outdated part of the setup, and `status` and the hook print these texts. The skill `openspec-review-setup` edits `openspec/config.yaml` by hand. The history of the old setup skill holds two entries, with one wording each. One names `/sb:openspec-review`. The other names no skill and says that the gate is in the plugin `sb`. The first version of the setup in this plugin wrote the first entry with the same wording and the name `/sb-agent-skills:openspec-review`.

## Goals / Non-Goals

**Goals:**

- A repository gets out of the old state with one run of the setup skill.
- A change for issue #94 merges with no conflict in `old_files()`.

**Non-Goals:**

- A general tool that renames skills in any file.

## Decisions

### D1: A fixed list of the names that moved

`MOVED` holds the fifteen names. The pattern is `/sb:` or `$sb:`, then one of them, then no letter, digit, `_` or `-`.

The other choice was to read the names from the `skills/` directory of the plugin. That list also holds `explore`, which never had the old prefix. It grows, and a later skill can have the name of a skill that the plugin `sb` still owns.

### D2: The message holds the names of the list only

`old_names()` returns the names of `MOVED` that the file holds, in the order of `MOVED`. So no text of the file reaches the message, as the docstring of `old_files()` asks. `outdated()` adds one text at its end.

The search covers the whole text of the file, with `context` and the comments, because an agent reads all of it.

### D3: A script makes the replacement

The command `rename-skills` changes the text of the file, and the skill runs it. A test can then prove each form of an entry, and an agent does not have to find each name. The other edits of the skill stay edits by hand.

The command works on the bytes of the file, and it does not parse and write YAML, because a YAML writer loses the comments and the line breaks of the repository. It writes a new file that takes the place of the old one, so a failed run leaves the old file. The new file has a random name and must not exist before, because a fixed name lets a repository plant a link to a file outside. It refuses a link out of the repository, which starts at the git root, because the diff that the operator reads does not show a change there.

### D4: An old entry counts only as a whole list item

An old entry is a list item whose whole text is the old wording. It is plain, in quotes, or a block text with the header `>` or `|` and an optional `-` or `+`. Its line breaks do not count, and a comment can follow it on the same line or on the next one. In a block text, a line with the indent of the text is text and no comment. The name of the skill can be the old or the new one. If the item holds more text, the repository changed it, so only the name changes. The entry for the archive follows the same rule.

The command puts the current entry on one line. Both current entries are valid in each of these forms.

### D5: The skill runs the command first, and looks for duplicates

Then it adds the entry for the implementation review, and the one for the archive. If the file has an entry that asks for the same in other words, the skill adds none. If the setup ran between the move and this change, the file can hold two wordings of one entry, and the command makes them equal. The skill then deletes the second one. This is a step of the skill and not of the command, because a deletion in a text with comments needs a look at the place.

## Degraded behavior

The change reads and writes one local file. It needs no engram, codegraph or GitHub, and no site value. Both the script and the skill work the same way in Claude Code and in Codex.

## Risks / Trade-offs

- [A text that tells the history, such as "this was `/sb:wrap` before", gets the new name too] → The operator reads the diff before the commit.
- [The plugin `sb` gets a new skill with one of the fifteen names] → The list is one constant, and the name leaves it.

## Requirement map

| Requirement | Decision |
|---|---|
| A command replaces the old skill names of a configuration | D1, D3, D4 |
| A repository adopts the schema with one skill run | D3, D5 |
| The session asks about an outdated setup | D1, D2 |

## Reuse

- `old_names()` follows `has_actions()` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`, which also reads the text of the configuration.
- The output of `rename-skills` follows `install_schema()` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`, with the words `replaced:` and `present:`.
- The root comes from `find_root()` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The tests of the script use the class `SetupQuestionTests` of `tests/test_openspec_review.py`. The proof of the skill is a third recorded run next to `tests/fixtures/openspec-review/setup-run/default/config.before.yaml`.

## Invariants

- I1: The message of the hook holds no text of the configuration other than a name of `MOVED`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: `test_a_text_next_to_an_old_name_is_not_in_the_message` in `tests/test_openspec_review.py`.
- I2: `rename-skills` never changes a name that the plugin `sb` still owns. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: `test_rename_skills_leaves_a_name_that_did_not_move` in `tests/test_openspec_review.py`.
- I3: After `rename-skills`, `status` reports no old name. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: `test_rename_skills_replaces_each_form_of_an_old_entry` in `tests/test_openspec_review.py`.

## Not covered

- A name with no `/` or `$` before it, such as `sb:openspec-review`. No agent runs it as a command.
- A configuration in which only the old entry for the archive is left, or the old wording with the new name. `status` does not report it, because it names no moved skill by its old name. The setup skill still replaces it.
- An old entry in any other YAML form than D4 names. Examples are a digit or a comment in the block header, an empty first line, the dash alone on its line, an anchor, a tag, and a list in brackets. Only the name changes, and the entry still runs the right skill.
- The exact old wording on a line with a dash inside a longer text of the repository. The text can be plain, in quotes or a block text. The command reads no YAML, so it takes that line for an entry and writes the current wording there. The rest of the text stays. The same holds for a block text that is only the old wording in quotes.
- An old name in double quotes that a backslash at the end of a line cuts in two. YAML allows it, but no configuration is known to have it.
- An old name in another file, such as `AGENTS.md` or an artifact of a change. The setup owns only the configuration.
- A name in capital letters.
