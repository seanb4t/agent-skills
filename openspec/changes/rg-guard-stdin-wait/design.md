## Context

See proposal.md. `rg` 16.0.0, observed: with no path it reads standard input when that is a pipe, a socket
or a file, and searches the directory for `/dev/null`, a terminal or closed input.

Observed assumption, Claude Code 2.1.358: a command of the Bash tool gets `/dev/null` as standard input,
unless its text holds an input redirect or a here-document mark. A background call does the same. Claude
Code does not document this. The patterns that match each probe are
`(?:^|[\s;&|])<(?![<(])\s*\S` and `<<` before a word or a quote, without an arithmetic shift.

## Goals / Non-Goals

**Goals:** deny the searches that hang, with few denials of searches that work.
**Non-Goals:** a full shell parser.

## Decisions

- **Deny only where the input stays open.** The other choice was to deny each search with no path that
  nothing pipes or redirects into. On 4,200 commands with `rg` from local sessions it denied 193 more
  commands, and 182 of them had `/dev/null` and showed no hang. This rule denied 12 more, with the same
  9 commands that hung.
- **A new module, `rg_stdin.py`.** `rg_hooklib.py` also serves the archive gate, and its stage splitter
  does not know comments, here-documents or compound commands. The new reader uses only `command_start`.
- **Report only a top-level simple command.** Whether something feeds a group or a loop depends on the
  whole construct, so the reader leaves it.

## Degraded behavior

The hook uses no engram, codegraph or GitHub. Text that the reader cannot follow gives no denial.

## Risks / Trade-offs

- [Claude Code changes the behavior] → The guard misses. It does not start to deny a search that works.
  The reference of the skill gives the probe.
- [Codex gives `/dev/null` or a terminal, by the DeepWiki answer on openai/codex; not tested] → In Codex a
  denial of a search with no path can stop a call that would have ended. The corrected command does the
  same search.
