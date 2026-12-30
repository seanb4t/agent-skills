"""Find an rg search that would wait on the standard input of the shell tool.

rg reads standard input when it gets no path and standard input is a pipe, a socket or a file. A shell tool
can leave it an open socket that nothing feeds or closes, and then the call never ends.

The reader is narrow on purpose, because a wrong denial costs more than a miss. It reports only a simple
command at the top level of the command text, and it reports nothing at all for text that it cannot read.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from rg_hooklib import command_start

# What Claude Code does, observed in version 2.1.358: it gives a command /dev/null as standard input, unless
# the command text holds an input redirect or a here-document mark. It reads the raw text, so a mark in quotes
# or in a comment counts. references/ripgrep.md of the skill gives the command that probes this again.
_INPUT_MARK = re.compile(r"(?:^|[\s;&|])<(?![<(])\s*\S")
_HEREDOC_MARK = re.compile(r"""<<-?\s*(?:\\?\w|['"]\w)""")
_SHIFT = re.compile(r"\d\s*<<\s*\d|\$\(\(.*<<.*\)\)")


def _left_open(command: str) -> bool:
    """Whether the shell tool leaves standard input open for COMMAND."""
    heredoc = _HEREDOC_MARK.search(command) and not _SHIFT.search(command)
    return bool(heredoc or _INPUT_MARK.search(command))


_OPERATORS = (
    ";;&", "&>>", "<<<", "<<-", ";;", ";&", "&&", "||", "|&", "&>", "<<", "<&", "<>", ">>", ">&", ">|",
    "<", ">", ";", "&", "|", "(", ")",
)
_INPUT_REDIRECTS = {"<", "<<", "<<-", "<<<", "<&", "<>"}
_REDIRECTS = _INPUT_REDIRECTS | {"&>>", "&>", ">>", ">&", ">|", ">"}
_OPENERS = {"{", "if", "for", "while", "until", "case", "select"}
_CLOSERS = {"}", "fi", "done", "esac"}
# Words after which the next word is still a command word.
_KEEPS_COMMAND_POSITION = {"!", "time", "then", "else", "elif", "do", "if", "while", "until", "{", ")"}

# The flags of `rg --help`. A search with a flag that is not here is left alone, because the reader cannot
# know whether the next word is its value or a path.
_VALUE_SHORT = set("eEfmjgGdtTABCMr")
_SWITCH_SHORT = set("zsFivxUPSawL.ubnN0opqHIcl")
_VALUE_LONG = {
    "regexp", "file", "pre", "pre-glob", "dfa-size-limit", "encoding", "engine", "max-bytes", "max-count",
    "regex-size-limit", "threads", "glob", "glob-not", "iglob", "ignore-file", "max-depth", "max-filesize",
    "type", "type-not", "type-add", "type-clear", "after-context", "before-context", "color", "colors",
    "context", "context-separator", "field-context-separator", "field-match-separator", "hostname-bin",
    "hyperlink-format", "max-columns", "path-separator", "replace", "sort", "sortr",
}
_SWITCH_LONG = {
    "search-zip", "case-sensitive", "crlf", "fixed-strings", "ignore-case", "invert-match", "line-regexp",
    "mmap", "multiline", "multiline-dotall", "no-unicode", "null-data", "pcre2", "smart-case",
    "stop-on-nonmatch", "text", "word-regexp", "auto-hybrid-regex", "no-pcre2-unicode", "binary", "follow",
    "glob-case-insensitive", "hidden", "ignore-file-case-insensitive", "no-ignore", "no-ignore-dot",
    "no-ignore-exclude", "no-ignore-files", "no-ignore-global", "no-ignore-parent", "no-ignore-vcs",
    "no-require-git", "one-file-system", "unrestricted", "block-buffered", "byte-offset", "column", "heading",
    "include-zero", "line-buffered", "line-number", "no-line-number", "max-columns-preview", "null",
    "only-matching", "passthru", "pretty", "quiet", "trim", "vimgrep", "with-filename", "no-filename",
    "sort-files", "count", "count-matches", "files-with-matches", "files-without-match", "json", "debug",
    "no-ignore-messages", "no-messages", "stats", "trace", "no-config", "no-heading", "no-column",
    "no-mmap", "no-follow", "no-hidden",
}


class _Unreadable(Exception):
    """The text holds something that this reader does not follow."""


@dataclass
class _Token:
    kind: str  # "word" or "op"
    start: int
    end: int
    value: str
    quoted: bool = False
    splits: bool = False  # can become no word, one word or many


@dataclass
class _Command:
    words: list[_Token] = field(default_factory=list)
    redirects: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class StdinSearch:
    """One rg call that would wait. CORRECTED is None when no mechanical correction exists."""

    text: str
    corrected: str | None


def _closing(command: str, start: int, opener: str, closer: str) -> int:
    """The index after the closer of the group that opens before START."""
    depth = 1
    i = start
    heredocs: list[tuple[str, bool]] = []
    while i < len(command):
        char = command[i]
        if char == "\n" and heredocs:
            i = _skip_heredocs(command, i + 1, heredocs)
            continue
        if char == "\\":
            i += 2
            continue
        if char == "'":
            end = command.find("'", i + 1)
            if end < 0:
                raise _Unreadable
            i = end + 1
            continue
        if char == '"':
            i = _double_quoted(command, i + 1)[0]
            continue
        if char == "`":
            i = _backquoted(command, i + 1)
            continue
        if char == "#" and opener == "(" and command[i - 1] in " \t\n;(|&":
            end = command.find("\n", i)
            if end < 0:
                raise _Unreadable
            i = end
            continue
        if opener == "(" and command.startswith("<<<", i):
            i += 3
            continue
        if opener == "(" and command.startswith("<<", i):
            strip_tabs = command.startswith("<<-", i)
            i += 3 if strip_tabs else 2
            while i < len(command) and command[i] in " \t":
                i += 1
            delimiter = _word(command, i)
            heredocs.append((delimiter.value, strip_tabs))
            i = delimiter.end
            continue
        if char == opener:
            depth += 1
        elif char == closer:
            depth -= 1
            if not depth:
                return i + 1
        i += 1
    raise _Unreadable


def _backquoted(command: str, start: int) -> int:
    i = start
    while i < len(command):
        if command[i] == "\\":
            i += 2
            continue
        if command[i] == "`":
            return i + 1
        i += 1
    raise _Unreadable


def _double_quoted(command: str, start: int) -> tuple[int, str, bool]:
    """(index after the closing quote, value, whether the text can become more than one word)."""
    value: list[str] = []
    splits = False
    i = start
    while i < len(command):
        char = command[i]
        if char == '"':
            return i + 1, "".join(value), splits
        if char == "\\" and i + 1 < len(command):
            following = command[i + 1]
            if following != "\n":
                value.append(following if following in '$`"\\' else char + following)
            i += 2
            continue
        if char == "`":
            end = _backquoted(command, i + 1)
        elif command.startswith("$(", i):
            end = _closing(command, i + 2, "(", ")")
        elif command.startswith("${", i):
            end = _closing(command, i + 2, "{", "}")
        else:
            end = i + 1
        if command.startswith(("$@", "${@", "${!"), i) or "[@]" in command[i:end]:
            splits = True
        value.append(command[i:end])
        i = end
    raise _Unreadable


def _word(command: str, start: int) -> _Token:
    value: list[str] = []
    quoted = splits = False
    i = start
    while i < len(command):
        char = command[i]
        if command.startswith(("<(", ">("), i):
            end = _closing(command, i + 2, "(", ")")
            value.append(command[i:end])
            i = end
            continue
        if char in " \t\n;&|()<>":
            break
        if char == "\\":
            if command[i + 1 : i + 2] != "\n":
                value.append(command[i + 1 : i + 2])
                quoted = True
            i += 2
        elif char == "'" or command.startswith("$'", i):
            ansi = char == "$"
            i += 2 if ansi else 1
            end = i
            while end < len(command) and command[end] != "'":
                end += 2 if ansi and command[end] == "\\" else 1
            if end >= len(command):
                raise _Unreadable
            value.append(command[i:end])
            quoted = True
            i = end + 1
        elif char == '"':
            i, text, inner_splits = _double_quoted(command, i + 1)
            value.append(text)
            quoted = True
            splits = splits or inner_splits
        else:
            if char == "`":
                end = _backquoted(command, i + 1)
            elif command.startswith("$(", i):
                end = _closing(command, i + 2, "(", ")")
            elif command.startswith("${", i):
                end = _closing(command, i + 2, "{", "}")
            else:
                end = i + 1
            if char in "$`*?[" or (char == "{" and "}" in command[i + 2 :].split(" ", 1)[0]):
                splits = True
            value.append(command[i:end])
            i = end
    return _Token("word", start, i, "".join(value), quoted, splits)


def _skip_heredocs(command: str, start: int, pending: list[tuple[str, bool]]) -> int:
    """The index after the bodies of the here-documents that start on the line that ends before START."""
    i = start
    for delimiter, strip_tabs in pending:
        while i < len(command):
            end = command.find("\n", i)
            end = len(command) if end < 0 else end
            line = command[i:end]
            i = end + 1
            if (line.lstrip("\t") if strip_tabs else line) == delimiter:
                break
    pending.clear()
    return min(i, len(command))


def _tokens(command: str) -> list[_Token]:
    tokens: list[_Token] = []
    heredocs: list[tuple[str, bool]] = []
    awaiting: str | None = None  # the here-document operator that still needs its delimiter
    i = 0
    while i < len(command):
        char = command[i]
        if char in " \t":
            i += 1
        elif command.startswith("\\\n", i):
            i += 2
        elif char == "#":
            end = command.find("\n", i)
            i = len(command) if end < 0 else end
        elif char == "\n":
            tokens.append(_Token("op", i, i + 1, "\n"))
            i = _skip_heredocs(command, i + 1, heredocs)
        else:
            operator = next((op for op in _OPERATORS if command.startswith(op, i)), None)
            if operator and not command.startswith(("<(", ">("), i):
                tokens.append(_Token("op", i, i + len(operator), operator))
                awaiting = operator if operator in ("<<", "<<-") else None
                i += len(operator)
                continue
            token = _word(command, i)
            if token.end == i:
                raise _Unreadable
            tokens.append(token)
            i = token.end
            if awaiting:
                heredocs.append((token.value, awaiting == "<<-"))
                awaiting = None
    return tokens


def _unfed_commands(command: str) -> list[_Command]:
    """The simple commands at the top level that get the standard input of the shell."""
    tokens = _tokens(command)
    found: list[_Command] = []
    pending: list[_Command] = []  # of the current and-or list; `&` gives all of them /dev/null
    current = _Command()
    depth = 0
    piped = False
    index = 0

    def finish() -> None:
        nonlocal current
        if [w.value for w in current.words] == ["exec"] and _INPUT_REDIRECTS & set(current.redirects):
            raise _Unreadable  # `exec < file` feeds every later command
        if current.words and not depth and not piped:
            pending.append(current)
        current = _Command()

    while index < len(tokens):
        token = tokens[index]
        value = token.value
        if token.kind == "word":
            following = tokens[index + 1] if index + 1 < len(tokens) else None
            is_descriptor = (
                following is not None and following.value in _REDIRECTS and following.start == token.end
                and (value.isdigit() or (value.startswith("{") and value.endswith("}")))
            )
            if is_descriptor:
                pass
            elif not token.quoted and all(w.value in _KEEPS_COMMAND_POSITION for w in current.words):
                if value in _OPENERS:
                    if value == "case":
                        raise _Unreadable  # its patterns end in a `)` that opens nothing
                    depth += 1
                    current = _Command()
                elif value in _CLOSERS:
                    depth -= 1
                    current = _Command([token])
                elif value == "function" or value == "coproc":
                    raise _Unreadable
                else:
                    current.words.append(token)
                    if value == "[[":  # `<`, `&&` and `(` are not shell operators here
                        while index + 1 < len(tokens) and tokens[index].value != "]]":
                            index += 1
            else:
                current.words.append(token)
        elif value in _REDIRECTS:
            current.redirects.append(value)
            if index + 1 >= len(tokens) or tokens[index + 1].kind != "word":
                raise _Unreadable
            index += 1
        elif value == "(":
            if current.words:  # `name()` defines a function
                if current.words[-1].value == "rg":
                    raise _Unreadable
                current = _Command()
            depth += 1
        elif value == ")":
            finish()
            depth -= 1
            current = _Command([token])
        elif value in (";;", ";&", ";;&"):
            raise _Unreadable  # only a `case` has these
        elif value == "\n" and not current.words and not current.redirects:
            pass  # a blank line, or the line break after `|`, `&&` or `||`
        else:
            finish()
            if value in ("|", "|&"):
                piped = True
            else:
                piped = False
                if not depth and value != "&&" and value != "||":
                    if value != "&":
                        found.extend(pending)
                    pending.clear()
        if depth < 0:
            raise _Unreadable
        index += 1
    finish()
    if depth:
        raise _Unreadable
    return found + pending


def _search(command: str, simple: _Command, left_open: bool) -> StdinSearch | None:
    words = [token.value for token in simple.words]
    values = list(words)
    index, _ = command_start(values)
    if index is None or len(values) != len(words) or os.path.basename(values[index]) != "rg":
        return None
    prefix = values[:index]
    if any(os.path.basename(word) == "xargs" for word in prefix) or {"command", "-v"} <= set(prefix):
        return None

    positional: list[_Token] = []
    explicit = stdin_patterns = False
    args = iter(simple.words[index + 1 :])
    for token in args:
        if token.splits:
            return None
        arg = token.value
        if arg == "--":
            for rest in args:
                if rest.splits:
                    return None
                positional.append(rest)
            break
        value: _Token | None = None
        if arg.startswith("--"):
            name, equals, attached = arg[2:].partition("=")
            if name in _VALUE_LONG:
                if not equals:
                    value = next(args, None)
                    if value is None or value.splits:
                        return None
                    attached = value.value
            elif name not in _SWITCH_LONG or equals:
                return None
            explicit = explicit or name in ("regexp", "file")
            stdin_patterns = stdin_patterns or (name == "file" and attached == "-")
        elif arg.startswith("-") and arg != "-":
            for k, letter in enumerate(arg[1:], 1):
                if letter in _VALUE_SHORT:
                    attached = arg[k + 1 :]
                    if not attached:
                        value = next(args, None)
                        if value is None or value.splits:
                            return None
                        attached = value.value
                    explicit = explicit or letter in "ef"
                    stdin_patterns = stdin_patterns or (letter == "f" and attached == "-")
                    break
                if letter not in _SWITCH_SHORT:
                    return None
        else:
            positional.append(token)

    paths = positional if explicit else positional[1:]
    if not explicit and not positional:
        return None
    first, last = simple.words[0].start, simple.words[-1].end
    text = command[first:last]
    if stdin_patterns:
        return StdinSearch(text, None)
    dashes = [path for path in paths if path.value == "-"]
    if dashes:
        start, end = dashes[0].start - first, dashes[0].end - first
        return StdinSearch(text, f"{text[:start]}.{text[end:]}")
    if paths or not left_open:  # with /dev/null, rg searches the working directory
        return None
    return StdinSearch(text, f"{text} .")


def stdin_searches(command: str) -> list[StdinSearch]:
    """The rg calls of COMMAND that would wait on standard input. Empty when the reader is not sure."""
    try:
        commands = _unfed_commands(command)
    except (_Unreadable, RecursionError):
        return []
    left_open = _left_open(command)
    searches = (_search(command, simple, left_open) for simple in commands
                if not _INPUT_REDIRECTS & set(simple.redirects))
    return [search for search in searches if search]
