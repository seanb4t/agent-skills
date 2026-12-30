#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""PreToolUse gate on Bash: refuse an OpenSpec archive without an approving implementation review.

    openspec_review_gate.py --harness claude|codex

Reads the hook input on stdin. An archive stage runs `openspec archive` (any wrapper before it), or
`mv` from a change directory under openspec/changes/ into openspec/changes/archive/, with both
operands resolved against the directory the stage runs in (`cd` stages move it) and the root taken
from the source path. rg_hooklib.command_start skips assignments and wrappers (env, command, sudo,
timeout, ...) before `cd`, `mv` and a shell and follows env -C and sudo -D; a shell's `-c` script is
scanned wherever the flag sits in its options. A `--help` stage is skipped on its own. Heredoc bodies
are data and are stripped, except a body that feeds a shell, which is scanned as commands. The gate allows, with no output, a command with no archive
stage, a working directory with no openspec/ root, `--help`, and a change whose schema (from its
.openspec.yaml, else openspec/config.yaml) is not spec-driven-reviewed. OPENSPEC_REVIEW_GATE=off
disables it. Otherwise it reads the change's review.md and denies when the file is missing, the
phase is plan, the verdict is changes-requested, the lenses map lacks a lens or holds an unknown or
blocked status (a lens of the plan phase alone can be absent, and `verify` when the map lists each
lens of the schema's `retired_lenses`, a record written before osr-verify replaced them; a listed retired
lens cannot be not-applicable, and neither can a lens of the implementation phase outside such a record), a findings row has an unknown severity or an empty or unknown `scope` cell (a table
with no `scope` column reads as all in-change), the `## Ledger` table does not parse, the verdict that
verdict_of() computes from the findings table and the ledger's dispositions (a closed row does not count)
differs from the frontmatter, an implementation record holds a row of `## Requirements` with no grade of GRADES, or the
content of a covered file differs from its reviewed content (stale_reason). The covered files come
from covered_files() of the lib, less the exempt paths. A file's reviewed content is its entry in
`## Reviewed files`, else its content at the recorded `head`. With no table and a `head` that is no
commit, it denies. Uncommitted edits are not looked at here; spec_edit_reason() looks at those of the delta specs.
Last, it asks for the post-merge proofs (proof_reason): it denies while a proof task of tasks.md at HEAD, or one that
review.md lists, has no passing proof.
Before all of that it reads the command a second time, with each shell expansion marked, and expands
none. It denies an archive stage whose directory or change name holds one, and names the word. A
directory denies whatever the session directory holds, also after `cd -`. A name denies where the
reviewed schema applies. An `mv` from a change directory to an unreadable place, or into the archive
from an unreadable source, denies in the same way. The second reading only adds denials.
Every git call reads no configuration of the repository (isolated_git() of the lib), because a setting there can name a
program that git starts. A repository that git cannot read that way denies.
Every exception inside the decision denies with the error text. Standard library only.

openspec_review_check.py calls review_reason() with `check`, for a caller outside a session. The rules
that differ are in the docstring of that function. With the default, each function decides as the hook does.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
try:
    from openspec_review_lib import (  # noqa: E402
        HEREDOC, SCHEMA_NAME, UnsafeRepository, active_changes, change_dir_files, change_paths,
        change_schema, committed_text, config_schema, content_id, covered_files, default_branch, exempt_paths, find_root, findings_table, git, git_top,
        handoff_schema, isolated_git, load_module,
        change_landing, descends, post_merge_problems, proof_rows, proof_tasks_of, squash, verify_commands_of,
        read_frontmatter, repository_of, resolve_commit, reviewed_file_rows, review_verdict, scope_words, shallow_advice, time_limit,
        strip_heredocs, GRADES, patch_changes, requirement_table,
    )
    IMPORT_ERROR = None
except Exception as error:  # a broken lib or schema beside this file denies instead of crashing the hook
    IMPORT_ERROR = error

RG_HOOKLIB = HERE.parents[1] / 'grepping' / 'hooks' / 'rg_hooklib.py'
ESCAPE = 'OPENSPEC_REVIEW_GATE=off'
REVIEW_COMMAND = '/sb-agent-skills:openspec-review'
COMMIT_REF = re.compile(r'[0-9a-fA-F]{7,64}')
ARCHIVE_WORD = re.compile(r'(?i)\b(?:archive|mv)\b')
GIT_VALUE_FLAGS = {'-C', '-c', '--git-dir', '--work-tree', '--namespace', '--config-env'}  # as git-merge-guard's GIT_OPTS_WITH_VALUE
PACKAGE_RUNNERS = {'npx', 'bunx', 'pnpx', 'uvx'}
PACKAGE_MANAGERS = {'npm', 'pnpm', 'yarn', 'bun', 'mise'}
RUNNER_VALUE_FLAGS = {'-p', '--package', '--from', '--with', '-c', '--call'}
SHELLS = {'bash', 'sh', 'zsh', 'dash', 'ksh', 'fish'}


def hooklib():
    return load_module('rg_hooklib', RG_HOOKLIB)


BRACE_LIST = re.compile(r'\{[^\s{}]*(?:,|\.\.)[^\s{}]*\}')
VARIABLE = re.compile(r'\$(?:[A-Za-z_]\w*|[0-9@*#?$!-])', re.ASCII)
WORD_REST = re.compile(r'[^\s;|&]*')
TILDE = re.compile(r'~[^/\s;|&()<>\'"]*')


def closing(text: str, start: int, opening: str, closer: str) -> int:
    """The index after the CLOSER that ends the substitution opened before START, else the length of TEXT."""
    depth = 1
    for i, char, quote, syntax in hooklib().quote_states(text, start):
        if quote or syntax:
            continue
        depth += (char == opening) - (char == closer)
        if not depth:
            return i + 1
    return len(text)


def expansion_end(text: str, i: int, quote: str | None) -> int | None:
    """The end of the shell expansion that starts at TEXT[i], which stands in QUOTE, else None."""
    char = text[i]
    if char == '`':
        end = text.find('`', i + 1)
        while end > 0 and text[end - 1] == '\\':
            end = text.find('`', end + 1)
        return len(text) if end < 0 else end + 1
    if char == '$':
        following = text[i + 1:i + 2]
        if following in ('(', '{'):
            return closing(text, i + 2, following, ')' if following == '(' else '}')
        match = VARIABLE.match(text, i)
        if match:
            return match.end()
        return i + 1 if not quote and following in ('"', "'") else None  # $'...' and $"..."
    if quote:
        return None
    if char in '*?':
        return i + 1
    if char == '[':
        word = WORD_REST.match(text, i + 1).group(0)
        return i + 1 if ']' in word and not word.startswith('[') else None
    if char == '{':
        match = BRACE_LIST.match(text, i)
        return match.end() if match else None
    if char == '~' and (not i or text[i - 1] in ' \t\n;|&(='):
        word = TILDE.match(text, i).group(0)
        return i + len(word) if os.path.expanduser(word) == word else None  # `~` and a known user resolve
    return None


def mark_expansions(command: str) -> tuple[str, list[tuple[str, str]]]:
    """COMMAND with each expansion marked, and (marked text, body) for each command substitution."""
    out, bodies, position, quote = [], [], 0, None
    while position < len(command):
        for i, char, inside, syntax in hooklib().quote_states(command, position, quote):
            end = None if syntax or inside == "'" else expansion_end(command, i, inside)
            if end is None:
                continue
            found = command[i:end]
            out += [command[position:i], hooklib().marked(found)]
            if found.startswith('$(') or found.startswith('`'):
                bodies.append((out[-1], found[2 if found[0] == '$' else 1:-1]))
            position, quote = end, inside
            break
        else:
            break
    return ''.join(out) + command[position:], bodies


def shell_stages(command: str) -> list[str]:
    return [stage.text for stage in hooklib().shell_stages(command)]


def tokens_of(stage: str) -> list[str]:
    """rg_hooklib's word splitter, with a subshell's parentheses stripped: `(mv a b)` is the stage `mv a b`."""
    tokens = hooklib().split_words(stage)
    while tokens and tokens[0].startswith('('):
        tokens[0] = tokens[0][1:]
        if not tokens[0]:
            tokens.pop(0)
    while tokens and tokens[-1].endswith(')'):
        tokens[-1] = tokens[-1][:-1]
        if not tokens[-1]:
            tokens.pop()
    return tokens


SHELL_VALUE_LONG = {'--rcfile', '--init-file', '--init-command'}


def command_tokens(stage: str, current: Path) -> tuple[list[str], Path]:
    """The stage's tokens from its effective command word on, and the directory the command runs in.

    rg_hooklib.command_start skips every wrapper (assignments, env, command, sudo, timeout and the rest)
    and follows env -C, sudo -D and --chdir; it is the one command reader of the plugin."""
    tokens = tokens_of(stage)
    index, stage_dir = hooklib().command_start(tokens, str(current))
    if index is None:
        return [], real(stage_dir)
    rest, stage_dir = tokens[index:], real(stage_dir)
    if runner_call(rest) is None:  # a `-c <shell command>` runner stage is read by archive_targets as a script
        rest = package_runner_target(rest)
    if rest and Path(rest[0]).name == 'git':
        rest, stage_dir = git_subcommand(rest[1:], stage_dir)
    return rest, stage_dir


def runner_flags(tokens: list[str]) -> list[str] | None:
    """The tokens after a package runner word (`npx`, `pnpm dlx`, `npm exec`, ...), else None."""
    if not tokens:
        return None
    runner = Path(tokens[0]).name
    if runner in PACKAGE_RUNNERS:
        return tokens[1:]
    if runner in PACKAGE_MANAGERS and len(tokens) > 1 and tokens[1] in ('exec', 'dlx', 'x'):
        return tokens[2:]
    return None


def runner_call(tokens: list[str]) -> str | None:
    """The shell command a package runner is told to run with `-c`, `--call` or `--call=`, after any other flags."""
    rest = runner_flags(tokens)
    if rest is None:
        return None
    for i, token in enumerate(rest):  # anywhere in the runner's arguments: no table of value flags to keep
        if token.startswith('--call='):
            return token.split('=', 1)[1]
        if token in ('-c', '--call') and i + 1 < len(rest):
            return rest[i + 1]
    return None


def package_runner_target(tokens: list[str]) -> list[str]:
    """`npx [flags] openspec ...`, `npx -p openspec openspec ...`, `pnpm dlx openspec ...`, `bun x openspec ...`: the
    tokens from the first `openspec` word on. Another runner target is left as is; a runner with no target is empty."""
    rest = runner_flags(tokens)
    if rest is None and tokens and Path(tokens[0]).name == 'yarn' and len(tokens) > 1:
        rest = tokens[1:]  # `yarn <bin>` runs a package binary
    if rest is None:
        return tokens
    rest = [t for t in rest if t != '--']
    for i, token in enumerate(rest):
        if token.startswith('-'):
            continue  # a runner flag, attached value included (`--package=@fission-ai/openspec`)
        if Path(token).name.split('@', 1)[0] == 'openspec' and (i == 0 or rest[i - 1] not in RUNNER_VALUE_FLAGS):
            return rest[i:]  # `-p openspec` names the package, the next `openspec` is the command
    return [t for t in rest if not t.startswith('-')]


def git_subcommand(tokens: list[str], current: Path) -> tuple[list[str], Path]:
    """`git [global options] mv ...` reads as `mv ...`; `git -C dir` moves the directory. Another subcommand is left as is."""
    i = 0
    while i < len(tokens) and tokens[i].startswith('-'):
        flag = tokens[i]
        i += 1
        if flag == '-C' and i < len(tokens):
            current = resolve_dir(current, tokens[i])
            i += 1
        elif flag in GIT_VALUE_FLAGS and i < len(tokens):
            i += 1
    if i < len(tokens) and tokens[i] == 'mv':
        return ['mv', *(t for t in tokens[i + 1:] if t not in ('-f', '-k', '-n', '-v', '--force', '--dry-run', '--verbose'))], current
    return ['git', *tokens], current


def bypassed(command: str) -> bool:
    """OPENSPEC_REVIEW_GATE=off as a leading assignment of a stage, before its command word; text elsewhere does not count."""
    for stage in shell_stages(strip_heredocs(command)):
        tokens = tokens_of(stage)
        index, _ = hooklib().command_start(tokens, None)
        if any(t.lower() == ESCAPE.lower() for t in tokens[:index if index is not None else len(tokens)]):
            return True
    return False


def shell_script(tokens: list[str]) -> str | None:
    """The script of `<shell> [options] -c <script>`, with `-c` anywhere in a short option cluster, else None.

    `-o`, `+o`, `-O` and `+O` at the end of a cluster, `--rcfile`, `--init-file` and fish's `-C` and
    `--init-command` take the next token as a value."""
    fish = Path(tokens[0]).name == 'fish'
    seen_c, rest = False, list(tokens[1:])
    while rest:
        token = rest.pop(0)
        if token == '--':
            break
        if token.startswith('--'):
            if token in SHELL_VALUE_LONG and rest:
                rest.pop(0)
            continue
        if token[:1] in '-+' and len(token) > 1:
            seen_c = seen_c or (token[0] == '-' and 'c' in token)
            if (token[-1] in 'oO' or (fish and token[-1] == 'C')) and rest:
                rest.pop(0)
            continue
        rest.insert(0, token)
        break
    return rest[0] if seen_c and rest else None


def feeds_shell(line: str) -> bool:
    """True when LINE opens a heredoc, not a here-string, that feeds a shell interpreter."""
    match = HEREDOC.search(line)
    if not match or line[match.start() - 1:match.start()] == '<':
        return False
    head = line[:match.start()].split('|')[-1].split('&&')[-1].split(';')[-1]
    return any(Path(word).name in SHELLS for word in tokens_of(head))


def shell_heredoc_bodies(command: str) -> list[str]:
    """The bodies of heredocs that feed a shell interpreter: those bodies are commands, not data."""
    bodies, lines, i = [], command.split('\n'), 0
    while i < len(lines):
        line = lines[i]
        match = HEREDOC.search(line)
        i += 1
        if not match or line[match.start() - 1:match.start()] == '<':
            continue
        feeds = feeds_shell(line)
        term, dash = match.group(2), match.group(0).startswith('<<-')
        body = []
        while i < len(lines) and (lines[i].lstrip('\t') if dash else lines[i]) != term:
            body.append(lines[i])
            i += 1
        i += 1
        if feeds:
            bodies.append('\n'.join(body))
    return bodies


def real(path: str) -> Path:
    """PATH resolved. An unreadable path stays as it is, because `..` would drop the unreadable part."""
    return Path(path) if hooklib().unreadable(path) else Path(path).resolve()


def resolve_dir(base: Path, target: str) -> Path:
    return real(hooklib().resolve_dir(str(base), target))


def archive_targets(command: str, cwd: Path, marking: bool = False) -> list[dict]:
    """One entry per archive stage: {'form', 'change' or None, 'help', 'cwd' (the directory the stage runs in),
    and for mv the resolved 'source' and 'target'}. `cd` stages move the effective directory.

    With MARKING, each shell expansion is marked first, so a word or a path that holds one is unreadable."""
    targets = []
    current = Path(cwd)
    text, substitutions = strip_heredocs(command), []
    fed, unread = [], None  # the directory of each stage that a heredoc feeds, and the first unreadable one of any stage
    if marking:
        text, substitutions = mark_expansions(text)
    for stage in shell_stages(text):
        for found, body in substitutions:
            if found in stage:
                targets.extend(archive_targets(body, current, marking))
        tokens, stage_dir = command_tokens(stage, current)
        if marking:
            unread = unread or next((d for d in (current, stage_dir) if hooklib().unreadable(str(d))), None)
            if feeds_shell(stage):
                fed.append(stage_dir if hooklib().unreadable(str(stage_dir)) else None)
        if not tokens:
            continue
        name = Path(tokens[0]).name
        if name in ('cd', 'pushd'):
            operands = [t for t in tokens[1:] if not t.startswith('-') or t == '-']
            if marking and operands[:1] == ['-']:  # the directory before this one, which the text does not say
                current = current / hooklib().marked(f'{name} -')
                continue
            current = resolve_dir(current, operands[0]) if operands and operands[0] != '-' else (current if operands else Path.home())
            continue
        if name in SHELLS:
            script = shell_script(tokens)
            if script is not None:
                targets.extend(archive_targets(script, stage_dir, marking))
                continue
        call = runner_call(tokens)
        if call is not None:
            targets.extend(archive_targets(call, stage_dir, marking))  # npx [flags] -c "<shell command>"
            continue
        if name.split('@', 1)[0] == 'openspec':  # the command word only: `echo openspec archive` is not an archive
            after = [t for t in tokens[1:] if not t.startswith('-')]  # a global option may precede the subcommand
            if after and after[0] == 'archive':
                rest = tokens[tokens.index('archive', 1) + 1:]
                positional = [t for t in rest if not t.startswith('-')]
                targets.append({'form': 'openspec', 'change': positional[0] if positional else None,
                                'help': '--help' in rest or '-h' in rest, 'cwd': stage_dir})
        if name == 'mv':
            args, target_dir = [], None
            rest = tokens[1:]
            while rest:
                token = rest.pop(0)
                if marking and (cluster := re.match(r'-[A-Za-z]*?t(.*)', token)):  # -vt <dir>, -t<dir>
                    target_dir = cluster.group(1) or (rest.pop(0) if rest else None)
                elif token in ('-t', '--target-directory') and rest:
                    target_dir = rest.pop(0)
                elif token.startswith('--target-directory='):
                    target_dir = token.split('=', 1)[1]
                elif not token.startswith('-'):
                    args.append(token)
            if target_dir is not None:
                sources, destination = args, target_dir
            elif len(args) >= 2:
                sources, destination = args[:-1], args[-1]
            elif marking and len(args) == 1 and hooklib().unreadable(args[0]):
                sources, destination = args, args[0]  # a brace list or a glob can hold both sides
            else:
                continue
            for source in sources:
                targets.append({'form': 'mv', 'change': None, 'help': False, 'cwd': stage_dir,
                                'source': resolve_dir(stage_dir, source), 'target': resolve_dir(stage_dir, destination)})
    bodies = shell_heredoc_bodies(command)
    if len(fed) != len(bodies):  # the two readers disagree on which body is whose: any unreadable directory counts
        fed = [unread] * len(bodies)
    for body, moved in zip(bodies, fed or [None] * len(bodies)):
        targets.extend(archive_targets(body, moved or cwd, marking))
    return targets


def is_change_dir(path: Path) -> bool:
    """Names compare case-insensitively: APFS keeps the typed case, so openspec/Changes/ is openspec/changes/."""
    return path.parent.name.lower() == 'changes' and path.parent.parent.name.lower() == 'openspec' and path.name.lower() != 'archive'


def archive_place(path: Path) -> Path | None:
    """The directory that holds openspec/, when PATH is its archive directory or a path in it, else None."""
    parts = [part.lower() for part in path.parts]
    for i in range(len(parts) - 2):
        if parts[i:i + 3] == ['openspec', 'changes', 'archive']:
            return Path(*path.parts[:i])
    return None


def reviewed_root(root: Path) -> bool:
    """True when the reviewed schema applies in ROOT: in its configuration, or in an active change."""
    return (root / 'openspec' / 'config.yaml').is_file() and (
        config_schema(root) == SCHEMA_NAME or any(change_schema(root, c) == SCHEMA_NAME for c in active_changes(root)))


def cannot_read(kind: str, word: str) -> str:
    asked = 'the literal change name' if kind == 'change name' else 'the literal path'
    return (f'the gate cannot read the {kind} `{hooklib().unmark(word)}`: the shell expands it, and the gate expands nothing. '
            f'Write {asked} in the command.')


def unreadable_path(kind: str, path: Path) -> str:
    """The reason for PATH, which names its first unreadable component."""
    return cannot_read(kind, next(part for part in path.parts if hooklib().unreadable(part)))


def unreadable_reason(target: dict) -> str | None:
    """Why the gate cannot read the archive stage TARGET of the marked reading, else None."""
    unreadable = hooklib().unreadable
    if target['form'] == 'openspec':
        if unreadable(str(target['cwd'])):
            return unreadable_path('directory', target['cwd'])
        change = target['change']
        if change and unreadable(change):
            root = find_root(target['cwd'])
            if root and reviewed_root(root):
                return cannot_read('change name', change)
        return None
    source, destination = target['source'], target['target']
    place = archive_place(destination)
    if is_change_dir(source):
        root = source.parents[2]
        if unreadable(str(root)):
            moves = place is not None or unreadable(str(destination))  # which archive it is cannot be told
            return unreadable_path('directory', root) if moves else None
        if unreadable(source.name):
            moves = place is not None or unreadable(str(destination))  # `..` or a link can spell one place two ways
            return cannot_read('change name', source.name) if moves and reviewed_root(root) else None
        if (unreadable(str(destination)) and (root / 'openspec' / 'config.yaml').is_file()
                and change_schema(root, source.name) == SCHEMA_NAME):
            return unreadable_path('directory', destination)
        return None
    if place is None or not unreadable(str(source)) or archive_place(source) is not None:
        return None
    if unreadable(str(place)):
        return unreadable_path('directory', place)
    return unreadable_path('directory', source) if reviewed_root(place) else None


def decide(command: str, cwd: str, env: dict) -> str | None:
    """None to allow, else the deny reason."""
    if env.get('OPENSPEC_REVIEW_GATE', '').lower() == 'off' or bypassed(command):
        return None  # the variable in the environment, or as a leading assignment of a stage
    reasons = [reason for target in archive_targets(command, Path(cwd), marking=True)
               if not target['help'] and (reason := unreadable_reason(target))]
    if reasons:
        return ' '.join(dict.fromkeys(reasons)) + f' Set {ESCAPE} to bypass the gate on purpose.'
    targets = [t for t in archive_targets(command, Path(cwd)) if not t['help']]
    if not targets:
        return None
    reasons = []
    for target in targets:
        if target['form'] == 'mv':
            # The root is the directory above openspec/changes/ in the source path, never a walk from
            # inside the change directory, which a nested .git or openspec/ could cut short.
            source, destination = target['source'], target['target']
            if not is_change_dir(source):
                continue
            root = source.parents[2]
            if not (root / 'openspec' / 'config.yaml').is_file():
                continue
            if not str(destination).lower().startswith(str(source.parent / 'archive').lower()):
                continue
            change = source.name
        else:
            root = find_root(target['cwd'])
            if root is None:
                continue
            change = target['change']
            if change is None:
                active = active_changes(root)
                if len(active) == 1:
                    change = active[0]
                elif not any(change_schema(root, c) == SCHEMA_NAME for c in active):
                    continue
                else:
                    reasons.append(f'openspec archive names no change and {len(active)} changes are active; name the change.')
                    continue
            if '/' in change or change in ('.', '..'):
                reasons.append(f'openspec archive names {change!r}, which is not a change name.')
                continue
        if change_schema(root, change) != SCHEMA_NAME:
            continue
        reason = review_reason(root, change)
        if reason:
            reasons.append(reason)
    if not reasons:
        return None
    return ' '.join(reasons) + f' Set {ESCAPE} to bypass the gate on purpose.'


def stale_reason(root: Path, change: str, review: Path, recorded: object, phase: str = 'implementation',
                 check: bool = False) -> str | None:
    """A deny reason when the reviewed content of a covered file differs at the current commit, else None.

    The covered files are covered_files() at the current commit with the files of `## Reviewed files` and the files
    under the change root at the recorded `head`, less the exempt paths. With CHECK they are the files of
    content_changes(). A file's reviewed content is its recorded content, else its content at the recorded `head`.
    Without CHECK, patch_changes() then drops each file that a recorded patch keeps current.
    The change's tasks.md compares as comparable_tasks() of the lib gives it. PHASE is the phase that the reason says to run again."""
    again = f'Run {REVIEW_COMMAND} {change} {phase} again.'
    if not isinstance(recorded, str) or not COMMIT_REF.fullmatch(recorded):
        return f'{review} records no usable head ({recorded!r}). {again}'
    current = git(root, 'rev-parse', '--verify', 'HEAD')
    if current.returncode:
        return f'{review} records head {recorded}, but git cannot read the current commit: {current.stderr.strip()}'
    current_sha = current.stdout.strip()
    try:
        rows = reviewed_file_rows(review.read_text()) or []
    except ValueError as error:
        return f'{review} has a Reviewed files table that does not parse: {error}. {again}'
    reviewed_sha = resolve_commit(root, recorded)
    if reviewed_sha is None and not rows:
        return (f'{review} records head {recorded}, which is no commit in this repository, and the current commit is '
                f'{current_sha}. {shallow_advice(root) or again}')
    if reviewed_sha == current_sha:
        return None
    try:
        changed = content_changes(root, review, {row.get('path', ''): row.get('content', '') for row in rows},
                                  reviewed_sha, current_sha, check)
        if not check:
            patches = {row.get('path', ''): row['patch'] for row in rows if row.get('patch')}
            changed = patch_changes(root, review, recorded, patches, current_sha, changed)
    except ValueError as error:
        return (f'{review} records head {recorded}, but the gate cannot compare the reviewed content with the current '
                f'commit {current_sha}: {error}. {again}')
    if not changed:
        return None
    shown = ', '.join(f'{path} as {before}, now {now}' for path, before, now in changed[:5])
    more = f' and {len(changed) - 5} more' if len(changed) > 5 else ''
    return (f'{review} was written at head {recorded}, and the current commit {current_sha} holds other content in '
            f'{len(changed)} file(s): reviewed {shown}{more}. {again}')


def spec_edit_reason(root: Path, review: Path) -> str | None:
    """A deny reason when a delta spec of the change differs from the current commit, else None: the archive
    merges the files on disk, and the review covers committed content.

    git status does not enter a submodule or another repository, because that reads its own config. So either one, in
    the delta specs or above them, denies: the archive would merge files that the gate does not read."""
    uncommitted = 'The delta specs have edits that are not committed: {}. Commit them first.'
    top = git_top(root)
    specs = f'{change_paths(root, review.parent)[0].rsplit("/", 1)[0]}/specs'
    holder = repository_of(review.parent / 'specs')
    modules = [holder[0].as_posix()] if holder and holder[0] != top else []
    committed, twice = {}, []
    for listing in (('ls-files', '--stage'), ('ls-tree', '-r', 'HEAD')):
        result = git(top, '--literal-pathspecs', *listing, '-z', '--', specs.split('/', 1)[0])
        if result.returncode:
            return f'the gate cannot read the state of the delta specs: {result.stderr.strip()}'
        for entry in result.stdout.split('\0'):
            meta, _, path = entry.partition('\t')
            if meta.startswith('160000 ') and (f'{specs}/'.startswith(f'{path}/') or path.startswith(f'{specs}/')):
                modules.append(path)
            elif listing[0] == 'ls-tree' and path.startswith(f'{specs}/') and path.lower().endswith('.md'):
                name = unicodedata.normalize('NFC', path)
                if name in committed:
                    twice.append(name)
                committed[name] = meta.split()[2]
    if modules:
        return (f'The delta specs are in or hold a submodule or a nested repository ({", ".join(dict.fromkeys(modules))}), '
                'which the gate does not read. Commit plain files in its place.')
    files, links, doubled = files_on_disk(top, specs)
    if twice or doubled:
        return (f'The delta specs hold names that differ only in their Unicode form ({", ".join(sorted({*twice, *doubled}))}), '
                'so the gate cannot tell which file is which. Rename one.')
    result = git(root, 'status', '--porcelain', '-z', '--untracked-files=all', '--no-renames', '--ignore-submodules=all',
                 '--', str(review.parent / 'specs'))
    if result.returncode:
        return f'the gate cannot read the state of the delta specs: {result.stderr.strip()}'
    paths = [entry[3:] for entry in result.stdout.split('\0') if entry]
    if paths:
        return uncommitted.format(', '.join(paths))
    if links:
        return f'The delta specs hold a link or a special file ({", ".join(links)}), whose content the review does not cover.'
    paths = sorted(path for path in {*committed, *files} if not same_content(files.get(path), committed.get(path)))
    return uncommitted.format(', '.join(paths)) if paths else None


def files_on_disk(top: Path, specs: str) -> tuple[dict[str, Path], list[str], list[str]]:
    """The Markdown files under SPECS, a path from TOP, by that path in NFC, each path that is a link or no plain file,
    and each NFC path that two files have. No index, ignore rule or setting takes part."""
    files, links, twice, start = {}, [], [], top / specs
    if start.is_symlink():
        return files, [specs], twice

    def fail(error: OSError):
        if not isinstance(error, FileNotFoundError):
            raise error

    for folder, folders, names in os.walk(start, onerror=fail):
        for name in [*folders, *names]:
            entry = Path(folder) / name
            path = unicodedata.normalize('NFC', entry.relative_to(top).as_posix())
            if entry.is_symlink() or not (entry.is_dir() or entry.is_file()):
                links.append(path)
            elif entry.is_file() and name.lower().endswith('.md'):
                if path in files:
                    twice.append(path)
                files[path] = entry
    return files, sorted(links), twice


def same_content(file: Path | None, blob: str | None) -> bool:
    """True when FILE holds the content of BLOB, as it is or with each CRLF as LF, the form of a checkout that
    converts line ends."""
    if file is None or blob is None:
        return False
    data = file.read_bytes()
    return any(hashlib.new('sha1' if len(blob) == 40 else 'sha256', b'blob %d\0' % len(form) + form).hexdigest() == blob
               for form in (data, data.replace(b'\r\n', b'\n')))


def content_changes(root: Path, review: Path, recorded: dict, reviewed_sha: str | None, current_sha: str,
                    check: bool = False) -> list[tuple]:
    """(path, reviewed content, current content) for each covered file whose content differs, in path order. A file
    with no reviewed content shows `none`. With CHECK the covered files are the files under the change root at both
    commits and the recorded paths under it, and no path is exempt. Raises ValueError when git fails or the exempt
    list does not parse."""
    _, tasks_path = change_paths(root, review.parent)
    roots = (reviewed_sha,) if reviewed_sha else ()
    if check:
        paths = change_dir_files(root, review.parent, (current_sha, *roots), also=recorded)
    else:
        exempt = exempt_paths(root, current_sha, review.parent, 'implementation')
        paths = [path for path in covered_files(root, review.parent, current_sha, default_branch(root), also=recorded,
                                                roots=roots) if not exempt(path)]
    changed = []
    for path in paths:
        marks = path == tasks_path
        before = recorded.get(path) or (content_id(root, reviewed_sha, path, marks=marks) if reviewed_sha else 'none')
        now = content_id(root, current_sha, path, marks=marks)
        if before != now:
            changed.append((path, before, now))
    return changed


def proof_reason(root: Path, review: Path) -> str | None:
    """A deny reason while a proof task of the current commit has no passing proof, else None. A proof passes when its
    row holds exit code 0 and the command that the task holds now, on a commit that descends from the landing commit and
    that the current commit descends from."""
    _, tasks_path = change_paths(root, review.parent)
    try:
        shown = committed_text(root, 'HEAD', tasks_path)
    except ValueError as error:
        return f'{review}: the gate cannot read the post-merge proofs: {error}'
    held, local = shown or '', review.parent / 'tasks.md'
    if shown is None and local.is_file() and proof_tasks_of(local.read_text()):
        return f'the gate cannot read {tasks_path} at HEAD, which holds proof tasks on disk.'
    problems = post_merge_problems(held)
    if problems:
        return f'{tasks_path}: {problems[0]}. The gate cannot tell which proofs the change owes.'
    tasks = proof_tasks_of(held)
    text = review.read_text()
    try:
        rows = {row.get('task'): row for row in proof_rows(text) or []}
        unheld = sorted(str(number) for number in set(rows) - {task.number for task in tasks})
        if unheld:
            return (f'{review} lists proof task(s) {", ".join(unheld)} that {tasks_path} at HEAD does not hold. '
                    'Commit tasks.md and run the review again.')
        if not tasks:
            return None
        landing = change_landing(root, review.parent, str(read_frontmatter(text).get('head')))
    except ValueError as error:
        return f'{review}: the gate cannot read the post-merge proofs: {error}'

    def owes(task) -> str | None:
        """Why TASK has no passing proof, else None."""
        row = rows.get(task.number)
        if not row or not row.get('exit'):
            return 'no run'
        if not landing:
            return 'no landing commit on the default branch'
        if row['exit'] != '0':
            return f'exit {row["exit"]}'
        if verify_commands_of(task.body) != [squash(row.get('ran', ''))]:
            return 'the command changed after the run'
        commit = resolve_commit(root, row.get('commit', ''))
        if commit is None or not descends(root, commit, landing) or not descends(root, 'HEAD', commit):
            return 'the run is on no commit between the landing commit and HEAD'
        return None

    owed = [(task.number, why) for task in tasks if (why := owes(task))]
    if not owed:
        return None
    return (f'{review} holds no passing proof of the current command on this history for proof task(s) '
            f'{", ".join(number for number, _ in owed)} ({"; ".join(f"{number}: {why}" for number, why in owed)}). '
            'After the merge, run each command and record it with review_merge.py proof.')


def review_reason(root: Path, change: str, check: bool = False) -> str | None:
    """record_reason(), with each git call isolated from the configuration of the repository."""
    with isolated_git():
        try:
            return record_reason(root, change, check)
        except UnsafeRepository as error:
            return f'the gate cannot read the repository of {root} safely: {error}.'


def record_reason(root: Path, change: str, check: bool) -> str | None:
    """Why the review record of CHANGE does not allow an archive, else None.

    With CHECK, the rules of openspec_review_check.py: the record can name each phase of the schema, its lens map
    must hold the lenses of that phase (a plan lens can be not-applicable), the covered files are the files of the
    change directory with no exempt path, an edit on disk is not looked at, and no post-merge proof is asked for."""
    review = root / 'openspec' / 'changes' / change / 'review.md'
    spec = handoff_schema()
    lenses = spec['lenses']
    statuses = set(spec['$defs']['status']['enum'])
    severities = set(spec['$defs']['severity']['enum'])
    if not review.is_file():
        if check:
            return f'{review} is missing: run {REVIEW_COMMAND} {change} plan first.'
        return f'{review} is missing: run {REVIEW_COMMAND} <change> implementation first.'
    text = review.read_text()
    front = read_frontmatter(text)
    phase = front.get('phase')
    if check and (not isinstance(phase, str) or phase not in spec['phases']):
        return f'{review} has phase {phase!r}, which is no phase of the review.'
    if not check and phase != 'implementation':
        return f'{review} has phase {front.get("phase")!r}, not implementation.'
    if front.get('verdict') == 'changes-requested':
        return f'{review} has verdict changes-requested.'
    lens_map = front.get('lenses')
    if not isinstance(lens_map, dict):
        return f'{review} has no lenses map.'
    # A review written before a lens existed lacks it: the plan-only lenses, and osr-verify in a record of the retired
    # implementation lenses, which stands for it when it lists each of them. A plan record needs the plan lenses.
    required = set(spec['phases'][phase])
    retired = spec['retired_lenses']
    old_record = all(lens in lens_map for lens in retired)
    for lens in [*lenses, *(lens for lens in retired if lens in lens_map)]:
        status = lens_map.get(lens)
        if status is None and (lens not in required or (old_record and phase == 'implementation')):
            continue
        if status not in statuses:
            return f'{review} lists lens {lens} as {status!r}, which is not a known status.'
        if status == 'blocked':
            return f'{review} lists lens {lens} as blocked.'
        # In an old record, verify ran only in follow-up rounds and wrote not-applicable in a full round; the retired lenses
        # were the implementation lenses then. A skipped plan pass writes not-applicable for each plan lens.
        if phase == 'implementation' and status == 'not-applicable' and ((lens in required and not old_record) or lens in retired):
            return f'{review} lists the implementation lens {lens} as not-applicable.'
    rows = findings_table(text)
    scopes = scope_words()
    for row in rows:
        if row.get('severity') not in severities:
            return f'{review} has a findings row with severity {row.get("severity")!r}.'
        if 'scope' in row and row['scope'] not in scopes:  # a table with no scope column reads as in-change
            return f'{review} has the findings row {row.get("id")!r} with scope {row["scope"]!r}, which is not one of {", ".join(scopes)}.'
    try:
        computed = review_verdict(text)
        requirements = requirement_table(text) if phase == 'implementation' else []
    except ValueError as error:
        return f'{review} has a table that does not parse: {error}'
    if computed != front.get('verdict'):
        return f'{review} says verdict {front.get("verdict")!r} but its findings table computes {computed!r}.'
    ungraded = [row['requirement'] for row in requirements if row['grade'] not in GRADES]
    if ungraded:
        return (f'{review} has requirements with no grade: {"; ".join(ungraded)}. No disposition grades them: '
                f'run {REVIEW_COMMAND} {change} implementation again.')
    return stale_reason(root, change, review, front.get('head'), phase, check) or (None if check else spec_edit_reason(root, review) or proof_reason(root, review))


# The hook has 10 seconds, and a command runs when its hook runs out of time. This leaves room for the start.
DECISION_SECONDS = 6


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--harness', choices=('claude', 'codex'), required=True)
    parser.parse_args(argv)
    try:
        if os.environ.get('OPENSPEC_REVIEW_GATE', '').lower() == 'off':
            return 0  # the escape in the environment works before anything else can fail
        raw = sys.stdin.read() if not sys.stdin.isatty() else ''
        event = json.loads(raw) if raw.strip() else {}
        command = str((event.get('tool_input') or {}).get('command') or '')
        if IMPORT_ERROR is not None:
            # A broken lib or schema beside this file: deny only a command that may archive, so every other
            # Bash call of every session still runs.
            if ARCHIVE_WORD.search(command):
                raise IMPORT_ERROR
            return 0
        cwd = str(event.get('cwd') or os.getcwd())
        with time_limit(DECISION_SECONDS):
            reason = decide(command, cwd, dict(os.environ))
    except subprocess.TimeoutExpired:
        reason = (f'the git calls of one decision did not end in {DECISION_SECONDS} seconds, so the review is not '
                  f'checked. Run the command again. Set {ESCAPE} to bypass the gate on purpose.')
    except Exception as error:  # fail closed: an error inside the decision denies
        reason = f'openspec review gate failed closed: {type(error).__name__}: {error}. Set {ESCAPE} to bypass the gate on purpose.'
    if reason:
        json.dump({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                          'permissionDecisionReason': f'openspec review gate: {reason}'}}, sys.stdout)
    return 0


if __name__ == '__main__':
    sys.exit(main())
