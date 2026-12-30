# ripgrep (rg) reference

`rg` is the default text-search tool in this skill — every other tool here maps onto it. Companion
to the `grepping` skill; see `grep.md` / `ugrep.md` / `ast-grep.md` for translating from those tools.

## Regex dialect

- rg uses the Rust `regex` crate — **ERE-like**: `|` `+` `?` `*` `{}` `()` are operators, no
  backslash needed. (This is why a grep-habit `\|` *breaks* in rg: there it means a literal pipe.)
- **No** backreferences or lookaround by default. Add `-P` / `--pcre2` for backrefs, lookaround,
  and `\K`.
- `{` and `(` are metacharacters. To match them literally, use `-F` (fixed string) or escape
  (`\{`, `\(`). An unescaped `{` often yields `regex parse error: repetition quantifier...`.
- `\d` `\w` `\s` work (unlike BSD grep's ERE).

## Defaults

Recursive · respects `.gitignore`/`.ignore` · skips hidden files and binaries · **multiline OFF** ·
no pager (don't pass `--no-pager` — that's a git/jj flag).

| Want | Flag |
|------|------|
| Include hidden files | `--hidden` |
| Include `.gitignore`d files | `--no-ignore` |
| Escalate both (+ binaries) | `-u` (= `--no-ignore`) · `-uu` (+`--hidden`) · `-uuu` (+binary) |
| Multiline | `-U` / `--multiline`; `--multiline-dotall` lets `.` span newlines |

## Standard input

`rg PATTERN` with no path searches the current directory only when standard input is `/dev/null`, a
terminal or closed. When it is a pipe, a socket or a file, `rg` searches that in place of the
directory. `rg PATTERN -` and `rg -f -` read standard input in each case. So give `rg` a path, `.`
for the current directory, unless a pipe or a redirect feeds it.

`rg-guard` denies a search that would wait. It rests on one behavior that Claude Code does not
document, observed in version 2.1.358: a command gets `/dev/null` as standard input, unless its text
holds an input redirect (`< file`) or a here-document mark, also in quotes or in a comment. Only then
is the input an open socket, so only then does the guard deny a search with no path. It denies `-`
and `-f -` in each case. The guard reads a simple command at the top level only, so a search inside a
group, a loop, a function or `$( )` passes.

To see whether the behavior still holds, run these two as two commands of the shell tool:

```bash
python3 -c 'import os, stat; print("open" if stat.S_ISSOCK(os.fstat(0).st_mode) else "closed")'
python3 -c 'import os, stat; print("open" if stat.S_ISSOCK(os.fstat(0).st_mode) else "closed")' # <<x
```

Claude Code 2.1.358 prints `closed` for the first and `open` for the second. Another answer means
that the guard is out of date: report it.

## Flag reference

| Purpose | rg |
|---------|-----|
| Case-insensitive / smart / force-sensitive | `-i` / `-S` / `-s` |
| Line numbers | `-n` (default on a tty) |
| Count matches | `-c` |
| Invert match | `-v` |
| Whole word / whole line | `-w` / `-x` |
| Only the matched part | `-o` |
| Files with / without matches | `-l` / `--files-without-match` |
| After / before / around | `-A N` / `-B N` / `-C N` |
| Suppress filename | `-I` (note: `-h` is help, not no-filename) |
| Quiet (exit status only) | `-q` |
| Fixed string (no regex) | `-F` |
| PCRE2 (backrefs, lookaround, `\K`) | `-P` / `--pcre2` |
| Glob include / exclude | `-g GLOB` / `-g '!GLOB'` |
| By file type | `-t go` / `-T go` (negate) · `--type-list` · `--type-add 'name:*.ext'` |
| Replace in output | `-r 'REPL'` — captures are `$1`, **not** `\1` |
| Max matches | `-m N` |
| NUL-separated output (for `xargs -0`) | `-0` / `--null` |
| NUL-separated **input** | `--null-data` (note: `-z` is `--search-zip`) |

## Flags booby-trapped for grep users

| You probably mean | rg reality |
|-------------------|-----------|
| `-r` = recursive | `-r` = `--replace` (consumes the next token as the replacement string) |
| `-R` = recursive | `-R` is not a flag → `unrecognized flag -R` (recursion is default; `-L` follows symlinks) |
| `-E` = extended regex | `-E` = `--encoding` (consumes the next token as an encoding name) |
| `-z` = NUL-separated input | `-z` = `--search-zip`; for NUL input use `--null-data` |
| `--include=` / `--exclude=` | not flags → use `-g GLOB` / `-g '!GLOB'` |
| `--no-pager` | not a flag (that's git/jj); rg has no pager |

Recursion is the default, so the single most common mistake is a reflexive `-r`/`-R`/`-rn`. Drop it.

## File types

`rg --type-list` shows built-ins. Add one inline for an unknown extension:
`rg --type-add 'proto:*.proto' -t proto 'pat'` (or just `rg -g '*.proto' 'pat'`).
