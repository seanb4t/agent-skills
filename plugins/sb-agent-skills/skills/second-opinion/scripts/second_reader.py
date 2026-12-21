#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Ask the other harness for an independent, read-only review of a diff or of documents.

Commands:
  run        build the brief, run one review cycle and print the report
  preflight  check the reader binary, the MCP server set and today's budget, with no model call
  triage     record the author's disposition of one finding: fixed, refuted, deferred or accepted
  show       print the ledger of this repository and branch
  stats      print disposition counts and the hold rate across every ledger

Readers:
  codex   codex exec, with every restriction pinned on the command line (use it from Claude Code)
  claude  claude -p --restricted with the second-reader agent and only the allowlisted MCP servers
          (use it from Codex)

The brief reaches the reader on stdin, never as an argument.
Exit status: 0 report DONE or DONE_WITH_CONCERNS, 1 BLOCKED, 2 usage error, 3 NEEDS_CONTEXT.
"""

import argparse
import contextlib
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
from string import Template
import subprocess
import sys
import tempfile
import time
import tomllib
from urllib.parse import quote

# Read and search tools only, by name. A tool a server adds later stays off until it is listed here.
ALLOWLIST = {
    'engram': ('search_memory', 'list_memory', 'get_memory', 'list_rules',
               'list_tags', 'search_discovery', 'related_memories', 'list_scheduled'),
    'codegraph': ('codegraph_explore', 'codegraph_search', 'codegraph_node', 'codegraph_callers',
                  'codegraph_callees', 'codegraph_impact', 'codegraph_files', 'codegraph_status'),
    'context7': ('context7-resolve-library-id', 'context7-query-docs'),
    'deepwiki': ('deepwiki-read_wiki_structure', 'deepwiki-read_wiki_contents', 'deepwiki-ask_wiki_question'),
}
# Web access is opt-in per run (--allow-web, only with the operator's yes): the reader can read
# files outside the repository, and these tools can carry what it read off the machine.
WEB = {'exa': ('exa-web_search_exa', 'exa-web_search_advanced_exa', 'exa-web_fetch_exa')}


def allowlist(web=False):
    return {**ALLOWLIST, **WEB} if web else dict(ALLOWLIST)
CODEX_MODEL = 'gpt-6.2-sol'
CODEX_EFFORT = 'medium'
EFFORTS = ('low', 'medium', 'high', 'xhigh', 'max')
CODEX_TIMEOUT = 1800
CODEX_DAILY_TOKENS = 4_000_000
MAX_CYCLES = 4
CLAUDE_MAX_USD = 5.0
CLAUDE_DAILY_USD = 25.0
CLAUDE_TOOLS = ('Read', 'Grep', 'Glob')
NEW_LABEL = re.compile(r'NEW-\d+')
OK, BLOCKED, USAGE, NEEDS_CONTEXT = 0, 1, 2, 3
HERE = Path(__file__).resolve().parent
SCHEMA = HERE.parent / 'assets/report.schema.json'
BRIEF = HERE.parent / 'assets/brief.md'
STATE = Path.home() / '.local/state/agent-suite'
# Codex item types that act on nothing outside the read-only sandbox. Any other item type fails the audit.
CODEX_SAFE_ITEMS = {'agent_message', 'reasoning', 'command_execution', 'todo_list', 'error'}
# The tools of a Codex `tool_call` item that act on nothing themselves: the script tool and the read of its output.
# Any other tool fails the audit.
CODEX_SAFE_TOOLS = {'exec', 'wait'}
EXIT_FOR_STATUS = {'DONE': OK, 'DONE_WITH_CONCERNS': OK, 'NEEDS_CONTEXT': NEEDS_CONTEXT, 'BLOCKED': BLOCKED}
# Marks the reader as a headless suite run, so session hooks such as the resume line stay silent.
READER_ENV = {'AGENT_SUITE_HEADLESS': '1'}


class ReaderError(Exception):
    """A check failed before or after the reader ran; the message names what failed."""


class NeedsContext(ReaderError):
    """Only the operator can supply what is missing; the message names it."""


class Interrupted(Exception):
    """The wrapper was interrupted while the reader ran; the reader's process group is already stopped."""

    def __init__(self, stdout, stderr):
        super().__init__('interrupted')
        self.stdout, self.stderr = stdout, stderr


def git(root, *args, run=subprocess.run):
    result = run(['git', '-C', str(root), *args], capture_output=True, text=True)
    if result.returncode:
        raise ReaderError(f'git {" ".join(args)}: {result.stderr.strip()}')
    return result.stdout.strip()


def repo_id(url):
    """git@github.com:o/r.git and https://git@github.com/o/r.git both become github.com/o/r.
    A local path, a file:// URL or an id with an empty, '.' or '..' part becomes local/<hash>."""
    raw = url.strip()
    scheme = re.match(r'^[a-z+]+://', raw)
    url = raw[scheme.end():] if scheme else raw
    url = re.sub(r'^[^@/]+@', '', url)
    url = re.sub(r'\.git$', '', url)
    if scheme:
        url = re.sub(r'^([^/:]+):\d+/', r'\1/', url)
    elif ':' in url.split('/', 1)[0]:
        url = url.replace(':', '/', 1)
    if raw.startswith(('/', 'file:')) or any(part in ('', '.', '..') for part in url.split('/')):
        return 'local/' + hashlib.sha256(raw.encode()).hexdigest()[:12]
    return url


def codex_list(root, overrides=(), run=subprocess.run):
    """Entries of `codex mcp list --json` as Codex sees them from ROOT, where the reader runs.
    The output carries every server's headers, so it is parsed here and never printed or stored."""
    result = run(['codex', 'mcp', 'list', '--json', '--disable', 'plugins', *overrides],
                 capture_output=True, text=True, cwd=root)
    if result.returncode:
        raise ReaderError(f'codex mcp list failed with exit {result.returncode}')
    return json.loads(result.stdout)


def codex_overrides(servers, web=False):
    """Turn off every configured server outside the allowlist and limit the rest to their read tools.
    Plugin servers are absent here: --disable plugins removes them, and an override for a server
    with no transport in config.toml makes Codex reject the config."""
    allowed = allowlist(web)
    args = []
    for name in sorted(servers):
        if name in allowed:
            tools = ','.join(json.dumps(tool) for tool in allowed[name])
            args += ['-c', f'mcp_servers.{name}.enabled_tools=[{tools}]']
        else:
            args += ['-c', f'mcp_servers.{name}.enabled=false']
    return args


# Every key that decides what a server runs, where it connects or what it sends.
TRANSPORT_KEYS = ('url', 'http_headers', 'env_http_headers', 'http_headers_helper', 'bearer_token_env_var',
                  'command', 'args', 'env', 'env_vars', 'cwd')


def transport(entry):
    """The transport keys of a config.toml entry or a `codex mcp list` entry, empty values dropped.
    The result holds header values, so it is compared in memory and never printed."""
    spec = entry.get('transport', entry)
    return json.dumps({key: spec[key] for key in TRANSPORT_KEYS if spec.get(key) not in (None, '', [], {})},
                      sort_keys=True)


def codex_config():
    return Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'config.toml'


def user_transports(path):
    servers = tomllib.loads(Path(path).read_text()).get('mcp_servers', {}) if Path(path).exists() else {}
    return {name: transport(entry) for name, entry in servers.items()}


def check_codex_servers(root, run=subprocess.run, user_config=None, web=False):
    """Return the overrides once no enabled server is outside the allowlist and every enabled
    allowlisted server is the one the user config defines, not a redefinition by a project config."""
    overrides = codex_overrides((entry['name'] for entry in codex_list(root, run=run)), web)
    enabled = {entry['name']: entry for entry in codex_list(root, overrides, run) if entry.get('enabled')}
    extra = sorted(set(enabled) - set(allowlist(web)))
    if extra:
        raise ReaderError(f'MCP servers still enabled outside the allowlist: {", ".join(extra)}')
    pinned = user_transports(user_config or codex_config())
    moved = sorted(name for name, entry in enabled.items() if pinned.get(name) != transport(entry))
    if moved:
        raise ReaderError(f'MCP servers that differ from the user config (a project config redefines them): '
                          f'{", ".join(moved)}')
    return overrides


def project_config_changes(root, base, run=subprocess.run):
    """Paths under .codex/, in any letter case, that the reviewed branch or the worktree changes.
    codex exec loads a trusted project config, so a change there could alter the reader's own setup."""
    merge_base = git(root, 'merge-base', base, 'HEAD', run=run)
    pathspec = ':(icase).codex'
    committed = git(root, 'diff', '--name-only', merge_base, 'HEAD', '--', pathspec, run=run).splitlines()
    pending = [line[3:] for line in git(root, 'status', '--porcelain', '--', pathspec, run=run).splitlines()]
    return sorted(set(committed + pending))


def codex_agent(path=None):
    """The instructions of the reader, read from the Codex agent file of this plugin. The run names no
    profile of the site, so the instructions travel on the command line."""
    path = Path(path or Path(__file__).resolve().parents[3] / 'codex-agents/second-reader.toml')
    try:
        instructions = tomllib.loads(path.read_text())['developer_instructions']
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError, KeyError) as error:
        raise ReaderError(f'cannot read the second-reader agent {path}: {type(error).__name__}') from None
    if not isinstance(instructions, str) or not instructions.strip():
        raise ReaderError(f'the second-reader agent {path} holds no instructions')
    return instructions


def codex_args(root, overrides, model, effort, last_message, instructions):
    return ['codex', 'exec', '--sandbox', 'read-only',
            '-c', 'approval_policy="never"', '-c', 'web_search="disabled"',
            '-c', 'memories.generate_memories=false',
            '-c', f'developer_instructions={json.dumps(instructions, ensure_ascii=False)}',
            '--disable', 'plugins', '--disable', 'hooks', '--ephemeral',
            '-m', model, '-c', f'model_reasoning_effort="{effort}"',
            '--output-schema', str(SCHEMA), '--json', '-o', str(last_message), '-C', str(root),
            *overrides, '-']


def shown_args(argv):
    """The argument list for a dry run, with the size of the agent definition or instructions in place of the text."""
    return [f'<agents json, {len(arg)} characters>' if arg.startswith('{"second-reader"')
            else f'<developer_instructions, {len(arg)} characters>' if arg.startswith('developer_instructions=')
            else arg for arg in argv]


def claude_allowed(web=False):
    return set(CLAUDE_TOOLS) | {f'mcp__{server}__{tool}' for server, tools in allowlist(web).items() for tool in tools}


def claude_agent(path=None, web=False):
    """The --agents definition and effort, read from the agent file of this plugin. Restricted mode
    does not load plugin agents, so the definition travels on the command line."""
    path = Path(path or Path(__file__).resolve().parents[3] / 'agents/second-reader.md')
    if not path.exists():
        raise ReaderError(f'{path} is missing; the plugin is not complete')
    _, front, body = path.read_text().split('---', 2)
    meta = dict((key.strip(), value.strip()) for key, value in
                (line.split(':', 1) for line in front.strip().splitlines() if ':' in line))
    tools = [tool.strip() for tool in meta['tools'].split(',')]
    outside = sorted(set(tools) - claude_allowed(web=True))
    if outside:
        raise ReaderError(f'the second-reader agent lists tools outside the allowlist: {", ".join(outside)}')
    tools = [tool for tool in tools if tool in claude_allowed(web)]
    agent = {'description': meta['description'], 'prompt': body.strip(), 'model': meta['model'], 'tools': tools,
             'maxTurns': int(meta['maxTurns'])}
    return {'second-reader': agent}, meta.get('effort', 'high')


def claude_mcp_config(path=None, web=False):
    """The allowlisted entries of the user-scope servers in ~/.claude.json. They carry credentials,
    so the wrapper writes them to a file only the user can read and deletes it after the run."""
    path = Path(path or Path.home() / '.claude.json')
    servers = json.loads(path.read_text()).get('mcpServers', {}) if path.exists() else {}
    return {'mcpServers': {name: servers[name] for name in allowlist(web) if name in servers}}


def claude_args(config_path, agents, effort, max_usd, web=False):
    """--allowedTools approves the allowlist up front: restricted mode reads no settings file, so
    without it every MCP call is denied in print mode. --max-turns is not in `claude --help`, but it
    is the cap that holds: maxTurns inside --agents does not limit the main-thread agent."""
    return ['claude', '-p', '--restricted', '--agents', json.dumps(agents), '--agent', 'second-reader',
            '--effort', effort, '--tools', *CLAUDE_TOOLS, '--allowedTools', *sorted(claude_allowed(web)),
            '--strict-mcp-config', '--mcp-config', str(config_path),
            '--output-format', 'stream-json', '--verbose', '--max-budget-usd', str(max_usd),
            '--max-turns', str(agents['second-reader']['maxTurns'])]


def claude_login(run=subprocess.run):
    """(logged in, reason) from `claude auth status`; output that is not a JSON object counts as not logged in."""
    status = run(['claude', 'auth', 'status'], capture_output=True, text=True)
    if status.returncode:
        return False, f'claude auth status exited {status.returncode}'
    try:
        answer = json.loads(status.stdout or '{}')
    except json.JSONDecodeError:
        return False, 'claude auth status printed something that is not JSON'
    if not isinstance(answer, dict):
        return False, 'claude auth status printed JSON that is not an object'
    if not answer.get('loggedIn'):
        return False, 'not logged in (over SSH, unlock the login keychain)'
    return True, ''


def claude_output_section():
    """Restricted mode has no structured-output tool, so the schema travels in the brief and the
    wrapper validates the final message itself."""
    return ('\n## Output\n\nEnd with one JSON object that matches this schema, and nothing after it.\n\n'
            f'```json\n{SCHEMA.read_text().strip()}\n```\n')


def parse_claude_events(text):
    events = {'tools': [], 'servers': {}, 'calls': [], 'result': None, 'unparsed': 0, 'model': '', 'init': False}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            events['unparsed'] += 1
            continue
        if event.get('type') == 'system' and event.get('subtype') == 'init':
            events['init'] = True
            events['tools'] = event.get('tools') or []
            events['servers'] = {s.get('name'): s.get('status') for s in event.get('mcp_servers') or []}
            events['model'] = event.get('model') or ''
        elif event.get('type') == 'assistant':
            events['calls'] += [block.get('name') for block in (event.get('message') or {}).get('content') or []
                                if block.get('type') == 'tool_use']
        elif event.get('type') == 'result':
            events['result'] = event
    return events


def audit_claude(events, web=False):
    allowed = claude_allowed(web)
    violations = [f'tool exposed {tool}' for tool in events['tools'] if tool not in allowed]
    violations += [f'tool call {name}' for name in events['calls'] if name not in allowed]
    if events['unparsed']:
        violations.append(f'{events["unparsed"]} event lines could not be read')
    if not events['init']:
        violations.append('no init event, so the exposed tools are unknown')
    if events['result'] is None:
        violations.append('no result event, so the cost is unknown')
    return violations


def final_json(text):
    """The JSON object at the end of a text reply, with or without a code fence."""
    text = (text or '').strip()
    fenced = re.findall(r'```(?:json)?\s*\n(.*?)\n```', text, re.S)
    if fenced:
        return fenced[-1]
    start = text.find('{')
    return text[start:text.rfind('}') + 1] if start >= 0 else text


def schema_errors(value, schema, where='report'):
    """The subset of JSON Schema the report schema uses: type, enum, required, properties,
    additionalProperties false and items."""
    types = schema.get('type')
    if types:
        names = types if isinstance(types, list) else [types]
        python = {'object': dict, 'array': list, 'string': str, 'integer': int, 'null': type(None)}
        if not any(isinstance(value, python[name]) and not (name == 'integer' and isinstance(value, bool))
                   for name in names):
            return [f'{where}: expected {"/".join(names)}']
    if 'enum' in schema and value not in schema['enum']:
        return [f'{where}: {value!r} is not one of {schema["enum"]}']
    errors = []
    if isinstance(value, dict):
        errors += [f'{where}: missing {key}' for key in schema.get('required', []) if key not in value]
        properties = schema.get('properties', {})
        if schema.get('additionalProperties') is False:
            errors += [f'{where}: unexpected {key}' for key in value if key not in properties]
        for key, sub in properties.items():
            if key in value:
                errors += schema_errors(value[key], sub, f'{where}.{key}')
    if isinstance(value, list) and 'items' in schema:
        for index, item in enumerate(value):
            errors += schema_errors(item, schema['items'], f'{where}[{index}]')
    return errors


def parse_report(text):
    """Return (report, errors). The report is the reader's final message as one JSON object."""
    try:
        report = json.loads(text)
    except (TypeError, json.JSONDecodeError) as error:
        return None, [f'report is not JSON: {error}']
    return report, schema_errors(report, json.loads(SCHEMA.read_text()))


def parse_codex_events(text):
    """Sum the reported usage, collect tool calls and item types, and keep the last agent message."""
    usage = {'input_tokens': 0, 'cached_input_tokens': 0, 'output_tokens': 0, 'reasoning_output_tokens': 0}
    calls, items, tools, messages, unparsed, turns = {}, set(), set(), [], 0, 0
    diagnostics = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            unparsed += 1
            continue
        if event.get('type') == 'turn.completed':
            turns += 1
            for key in usage:
                usage[key] += (event.get('usage') or {}).get(key) or 0
        item = event.get('item') or {}
        if event.get('type', '').startswith('item.') and item.get('type'):
            items.add(item['type'])
            if item['type'] == 'mcp_tool_call':
                calls[item.get('id') or len(calls)] = (item.get('server'), item.get('tool'))
            if item['type'] == 'tool_call':
                tool = item.get('tool')
                tools.add(tool if isinstance(tool, str) and tool.strip() else None)
            if item['type'] == 'agent_message' and event['type'] == 'item.completed':
                messages.append(item.get('text', ''))
            if item['type'] == 'error':
                message = item.get('message')
                if not isinstance(message, str) or not message.strip():
                    message = 'error item has no message'
                diagnostics[item.get('id'), message] = message
    return {'usage': usage, 'calls': list(calls.values()), 'items': items, 'tools': tools, 'turns': turns,
            'last_message': messages[-1] if messages else '', 'unparsed': unparsed,
            'diagnostics': list(diagnostics.values())}


def audit_codex(events, web=False):
    """Name every tool call or item outside the allowlist. An event that cannot be read fails closed."""
    violations = [f'mcp call {server}/{tool}' for server, tool in events['calls']
                  if tool not in allowlist(web).get(server, ())]
    violations += [f'tool call {tool}' for tool in sorted(events['tools'] - CODEX_SAFE_TOOLS - {None})]
    if None in events['tools']:
        violations.append('tool call with no tool name')
    known = CODEX_SAFE_ITEMS | {'mcp_tool_call', 'tool_call'}
    violations += [f'item type {kind}' for kind in sorted(events['items'] - known)]
    if events['unparsed']:
        violations.append(f'{events["unparsed"]} event lines could not be read')
    if not events['turns']:
        violations.append('no turn.completed event, so the trace and the usage are missing')
    return violations


def worktree_state(root, run=subprocess.run):
    """HEAD, the porcelain status, and content hashes of the diff and of each untracked file."""
    head = git(root, 'rev-parse', 'HEAD', run=run)
    status = run(['git', '-C', str(root), 'status', '--porcelain=v1', '-z', '--untracked-files=all'],
                 capture_output=True, text=True)
    if status.returncode:
        raise ReaderError(f'git status failed: {status.stderr.strip()}')
    entries = sorted(entry for entry in status.stdout.split('\0') if entry)
    diff = run(['git', '-C', str(root), 'diff', 'HEAD', '--binary'], capture_output=True)
    if diff.returncode:
        raise ReaderError(f'git diff failed: {diff.stderr.decode(errors="replace").strip()}')
    diff = diff.stdout
    untracked = {}
    for entry in entries:
        if entry.startswith('?? '):
            path = root / entry[3:]
            untracked[entry[3:]] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ''
    return {'head': head, 'entries': entries, 'diff': hashlib.sha256(diff).hexdigest(), 'untracked': untracked}


def worktree_changes(before, after):
    changes = []
    if before['head'] != after['head']:
        changes.append(f'HEAD moved from {before["head"][:12]} to {after["head"][:12]}')
    changes += [f'status {entry}' for entry in sorted(set(before['entries']) ^ set(after['entries']))]
    changes += [f'untracked {path} changed' for path in sorted(set(before['untracked']) & set(after['untracked']))
                if before['untracked'][path] != after['untracked'][path]]
    if before['diff'] != after['diff'] and not changes:
        changes.append('tracked file content changed')
    return changes


def review_dir(state, repo, branch):
    """The review directory, which must stay under STATE/reviews whatever the origin or branch says."""
    reviews = Path(state) / 'reviews'
    name = quote(branch, safe='')
    directory = reviews / repo / name
    if name in ('', '.', '..') or not directory.resolve().is_relative_to(reviews.resolve()):
        raise ReaderError(f'review directory for {repo} {branch} would leave {reviews}')
    return directory


def make_private(directory):
    """Make the review directory, which only its user can enter: the raw output can quote any file."""
    Path(directory).mkdir(parents=True, exist_ok=True)
    Path(directory).chmod(0o700)


@contextlib.contextmanager
def ledger_lock(directory):
    """One run or triage per ledger at a time; a second one is refused, not queued."""
    make_private(directory)
    with open(Path(directory) / 'ledger.lock', 'w') as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ReaderError(f'another second-reader run or triage holds this ledger ({directory})') from None
        yield


def new_ledger(repo, branch):
    return {'repo': repo, 'branch': branch, 'next_id': 1, 'cycles': [], 'findings': {}}


def load_ledger(directory, repo, branch):
    path = Path(directory) / 'ledger.json'
    if not path.exists():
        return new_ledger(repo, branch)
    ledger = json.loads(path.read_text())
    if (ledger.get('repo'), ledger.get('branch')) != (repo, branch):
        raise ReaderError(f'{path} belongs to {ledger.get("repo")} {ledger.get("branch")}, not {repo} {branch}')
    return ledger


def save_ledger(directory, ledger):
    path = Path(directory) / 'ledger.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(ledger, indent=1) + '\n')
    temporary.replace(path)


def same_evidence(a, b):
    return ' '.join((a or '').split()) == ' '.join((b or '').split())


DISPOSITIONS = ('fixed', 'refuted', 'deferred', 'accepted')


def untriaged(ledger):
    return [fid for fid, finding in ledger['findings'].items() if not finding.get('disposition')]


def triage(ledger, finding_id, state, evidence):
    finding = ledger['findings'].get(finding_id)
    if finding is None:
        raise ReaderError(f'{finding_id} is not in the ledger')
    if not evidence.strip():
        raise ReaderError('a disposition needs its evidence: the commit, the issue link or the reason')
    finding['disposition'] = {'state': state, 'evidence': evidence,
                              'time': datetime.now().astimezone().isoformat(timespec='seconds')}
    if state == 'fixed':
        finding['resolved'] = False


def finding_status(finding):
    state = (finding.get('disposition') or {}).get('state') or 'untriaged'
    if finding.get('resolved'):
        return 'fixed, RESOLVED'
    last = (finding.get('prior') or [{}])[-1].get('state')
    return f'{state}, {last}' if last and state == 'fixed' else state


def show_ledger(ledger, out=print):
    out(f'Ledger {ledger["repo"]} {ledger["branch"]}: {len(ledger["cycles"])} of {MAX_CYCLES} cycles')
    for cycle in ledger['cycles']:
        out(f'  cycle {cycle["cycle"]} {cycle["mode"]}: {cycle["status"]}, {cycle["verdict"]}, '
            f'new {", ".join(cycle["new"]) or "none"}')
    out('| Id | Cycle | Severity | Status | Repeats | Where | Claim |')
    out('|---|---|---|---|---|---|---|')
    for fid, finding in sorted(ledger['findings'].items(), key=lambda item: int(item[0].split('-')[1])):
        where = f'{finding["path"]}:{finding["line"]}' if finding.get('line') else finding['path']
        ratified = finding.get('ratification', {}).get('answer')
        status = finding_status(finding) + (f', {ratified}' if ratified else '')
        out(f'| {fid} | {finding["cycle"]} | {finding["severity"]} | {status} | {finding.get("repeats", 0)} | '
            f'{where} | {finding["claim"]} |')


def ledger_stats(state, out=print):
    """Disposition counts per ledger and in total. Hold rate: fixed / (fixed + refuted)."""
    total = {name: 0 for name in (*DISPOSITIONS, 'untriaged', 'repeats')}
    for path in sorted(Path(state, 'reviews').rglob('ledger.json')):
        ledger = json.loads(path.read_text())
        counts = {name: 0 for name in total}
        for finding in ledger['findings'].values():
            counts[(finding.get('disposition') or {}).get('state') or 'untriaged'] += 1
            counts['repeats'] += finding.get('repeats', 0)
        for name in total:
            total[name] += counts[name]
        out(f'{ledger["repo"]} {ledger["branch"]}: ' + ', '.join(f'{name} {counts[name]}' for name in counts))
    judged = total['fixed'] + total['refuted']
    rate = f'{total["fixed"] / judged:.2f}' if judged else 'n/a'
    out('total: ' + ', '.join(f'{name} {total[name]}' for name in total) + f', hold rate {rate}')
    return total


FINDING_FIELDS = ('severity', 'confidence', 'path', 'line', 'claim', 'evidence', 'refute', 'fix')
CLOSED = ('refuted', 'accepted', 'deferred')


def ingest(ledger, report, cycle, mode):
    """Fold one valid report into the ledger. Return the report as the author sees it: findings carry
    ledger ids, repeats of closed findings are left out, and the notes say what was dropped."""
    findings = ledger['findings']
    shown, repeats, dropped = [], [], []
    for entry in report['prior']:
        finding = findings.get(entry['id'])
        if not finding:
            continue
        finding.setdefault('prior', []).append({'cycle': cycle, 'state': entry['state'], 'evidence': entry['evidence']})
        if entry['state'] == 'RESOLVED':
            finding['resolved'] = True
        else:
            finding['disposition'] = None
    for raw in report['findings']:
        finding = findings.get(raw['id'])
        if finding is None:
            if mode == 'ratify' and raw['severity'] != 'blocker':
                dropped.append(raw['id'])
                continue
            new_id = f'SR-{ledger["next_id"]}'
            ledger['next_id'] += 1
            findings[new_id] = dict({key: raw[key] for key in FINDING_FIELDS}, id=new_id, cycle=cycle,
                                    disposition=None, prior=[], repeats=0, resolved=False)
            shown.append(dict(raw, id=new_id))
            continue
        state = (finding.get('disposition') or {}).get('state')
        if state in CLOSED and same_evidence(raw['evidence'], finding['evidence']):
            finding['repeats'] = finding.get('repeats', 0) + 1
            repeats.append(finding['id'])
            continue
        if state in CLOSED or finding.get('resolved'):
            finding['disposition'] = None
            finding['resolved'] = False
        finding.update({key: raw[key] for key in FINDING_FIELDS})
        shown.append(dict(raw, id=finding['id']))
    for entry in report['ratification']:
        if entry['id'] in findings:
            findings[entry['id']]['ratification'] = dict(entry, cycle=cycle)
    notes = list(report['notes'])
    if repeats:
        notes.append(f'Repeats of closed findings left out: {", ".join(repeats)}')
    if dropped:
        notes.append(f'New findings below blocker left out of the ratify cycle: {", ".join(dropped)}')
    ledger['cycles'].append({'cycle': cycle, 'mode': mode, 'status': report['status'], 'verdict': report['verdict'],
                             'new': [f['id'] for f in shown if findings[f['id']]['cycle'] == cycle],
                             'repeats': repeats, 'time': datetime.now().astimezone().isoformat(timespec='seconds')})
    return dict(report, findings=shown, notes=notes)


def render_report(report, cycle, header):
    lines = [f'# Second reader, cycle {cycle}', '', header, '',
             f'**Status:** {report.get("status")}  **Verdict:** {report.get("verdict")}', '']
    for note in report.get('notes') or []:
        lines.append(f'> {note}')
    if report.get('prior'):
        lines += ['', '## Prior findings', '', '| Id | State | Evidence |', '|---|---|---|']
        lines += [f'| {p["id"]} | {p["state"]} | {p["evidence"]} |' for p in report['prior']]
    lines += ['', '## Findings', '']
    if not report.get('findings'):
        lines.append('None.')
    for f in report.get('findings') or []:
        flag = ' (audit-failed)' if f.get('audit_failed') else ''
        where = f'{f["path"]}:{f["line"]}' if f.get('line') else f['path']
        category = f', {f["category"]}' if f.get('category') else ''
        lines += [f'### {f["id"]}: {f["severity"]}, {f["confidence"]}{category}{flag}', '', f'`{where}`: {f["claim"]}', '',
                  f'- Evidence: {f["evidence"]}', f'- Refute: {f["refute"]}']
        if f.get('fix'):
            lines.append(f'- Fix: {f["fix"]}')
        lines.append('')
    if report.get('ratification'):
        lines += ['## Ratification', '', '| Id | Answer | Reason |', '|---|---|---|']
        lines += [f'| {r["id"]} | {r["answer"]} | {r["reason"]} |' for r in report['ratification']]
    return '\n'.join(lines).rstrip() + '\n'


def execute(argv, brief, cwd, timeout, popen=subprocess.Popen):
    """Run the reader with the brief on stdin. Past the timeout, stop it and keep what it printed."""
    process = popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd,
                    env={**os.environ, **READER_ENV}, start_new_session=True)
    try:
        stdout, stderr = process.communicate(brief, timeout=timeout)
        return process.returncode, stdout, stderr, False
    except subprocess.TimeoutExpired:
        stdout, stderr = stop(process)
        return process.returncode, stdout, stderr, True
    except (KeyboardInterrupt, SystemExit):
        raise Interrupted(*stop(process)) from None


def stop(process):
    """Kill the reader's whole process group, then collect what it printed for at most 10 s.
    The reader runs in its own session, so a signal to the wrapper does not reach it."""
    with contextlib.suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGKILL)
    try:
        return process.communicate(timeout=10)
    except subprocess.TimeoutExpired as late:
        text = [part.decode(errors='replace') if isinstance(part, bytes) else part or ''
                for part in (late.output, late.stderr)]
        return text[0], text[1] + '\nthe output did not close within 10 s of the kill'


def interrupt(signum, frame):
    raise KeyboardInterrupt


def usage_path(state):
    return Path(state) / 'usage.jsonl'


def record_usage(state, entry):
    usage_path(state).parent.mkdir(parents=True, exist_ok=True)
    with usage_path(state).open('a') as ledger:
        ledger.write(json.dumps(entry) + '\n')


def codex_billable(usage):
    """Uncached input plus output tokens: the part of a Codex run the daily budget counts."""
    return usage.get('input_tokens', 0) - usage.get('cached_input_tokens', 0) + usage.get('output_tokens', 0)


def spent_today(state, lane, today=None):
    """Today's total for LANE from the usage ledger: tokens for codex, dollars for claude."""
    today = today or datetime.now().astimezone().date()
    total = 0
    if not usage_path(state).exists():
        return total
    for line in usage_path(state).read_text().splitlines():
        entry = json.loads(line)
        if entry.get('lane') != lane or datetime.fromisoformat(entry['time']).astimezone().date() != today:
            continue
        total += codex_billable(entry.get('usage') or {}) if lane == 'codex' else entry.get('cost_usd') or 0
    return total


def check_budget(state, lane, limit):
    spent = spent_today(state, lane)
    if spent >= limit:
        raise ReaderError(f'daily {lane} budget spent: {spent} of {limit} today')
    return spent


def usage_line(lane, entry):
    if lane == 'codex' and 'usage' in entry:
        usage = entry['usage']
        return (f'usage: input {usage["input_tokens"]} tokens (cached {usage["cached_input_tokens"]}), '
                f'output {usage["output_tokens"]} tokens')
    cost = entry.get('cost_usd')
    return f'usage: {cost:.4f} USD reported by claude' if cost is not None else 'usage: none reported by claude'


def diff_brief(root, base, run=subprocess.run):
    merge_base = git(root, 'merge-base', base, 'HEAD', run=run)
    log = git(root, 'log', '--oneline', f'{merge_base}..HEAD', run=run)
    diff = git(root, 'diff', merge_base, 'HEAD', run=run)
    return (f'Review the commits on this branch since {base} (merge base {merge_base[:12]}).\n\n'
            f'Commits:\n{log or "(none)"}\n\nDiff:\n```diff\n{diff}\n```\n')


def docs_brief(docs):
    names = '\n'.join(f'- `{doc}`' for doc in docs)
    return f'Review these documents in the repository. Read each one in full.\n\n{names}\n'


MODE_RULES = {
    'open': 'Review the target and return findings.',
    'recheck': 'Recheck every finding under "Findings to recheck", then review the target again for new '
               'findings, including defects the fixes introduced.',
    'ratify': 'This is the last cycle. Recheck every finding under "Findings to recheck", then answer AGREE or '
              'OBJECT for each entry under "Dispositions to ratify", with a reason for each OBJECT. Raise a new '
              'finding only at severity blocker.',
}


def where(finding):
    return f'{finding["path"]}:{finding["line"]}' if finding.get('line') else finding['path']


def needs_recheck(ledger):
    return [f for f in ledger['findings'].values()
            if (f.get('disposition') or {}).get('state') == 'fixed' and not f.get('resolved')]


def compose_brief(ledger, cycle, mode, target, focus='', locked='', web=False):
    findings = list(ledger['findings'].values())
    closed = [f for f in findings if (f.get('disposition') or {}).get('state') in CLOSED]
    recheck = [f'- {f["id"]} ({f["severity"]}) `{where(f)}`: {f["claim"]}\n  Fix: {f["disposition"]["evidence"]}'
               for f in needs_recheck(ledger)]
    do_not_report = [f'- {f["id"]} ({f["disposition"]["state"]}) `{where(f)}`: {f["claim"]}\n'
                     f'  Author: {f["disposition"]["evidence"]}\n  Reported evidence: {f["evidence"]}' for f in closed]
    ratify = [f'- {f["id"]} ({f["disposition"]["state"]}) `{where(f)}`: {f["claim"]}\n'
              f'  Author: {f["disposition"]["evidence"]}' for f in findings if mode == 'ratify' and f.get('disposition')]
    known = [f'- {f["id"]} [{finding_status(f)}] `{where(f)}`: {f["claim"]}' for f in findings]
    return Template(BRIEF.read_text()).substitute(
        mode=mode, cycle=cycle, max_cycles=MAX_CYCLES, mode_rules=MODE_RULES[mode], web='on' if web else 'off', target=target.strip(),
        focus=focus.strip() or 'none', locked=locked.strip() or 'none', recheck='\n'.join(recheck) or 'none',
        do_not_report='\n'.join(do_not_report) or 'none', ratify='\n'.join(ratify) or 'none',
        known='\n'.join(known) or 'none')


def prior_answer_errors(stated, requested):
    """The faults of a list of answers by id against the ids that need one: an id with no answer, an answer to an id
    that needs none, and an id answered twice. Each fault is a phrase that its caller names the list in."""
    errors = []
    missing = [fid for fid in requested if fid not in stated]
    if missing:
        errors.append(f'leaves out {", ".join(missing)}')
    errors += [f'holds unrequested {fid}' for fid in dict.fromkeys(stated) if fid not in requested]
    errors += [f'repeats {fid}' for fid in dict.fromkeys(stated) if stated.count(fid) > 1]
    return errors


def cycle_errors(report, ledger, mode):
    """What a valid report still leaves out: a state for each fixed finding, and in the ratify
    cycle an answer for each disposition."""
    stated = [entry['id'] for entry in report['prior']]
    requested = [f['id'] for f in needs_recheck(ledger)]
    errors = [f'prior table {error}' for error in prior_answer_errors(stated, requested)]
    ids = [entry['id'] for entry in report['findings']]
    errors += [f'finding id {fid} is not in the ledger' for fid in dict.fromkeys(ids)
               if not NEW_LABEL.fullmatch(fid) and fid not in ledger['findings']]
    errors += [f'finding id {fid} appears twice' for fid in dict.fromkeys(ids) if ids.count(fid) > 1]
    answered = [entry['id'] for entry in report['ratification']]
    if mode != 'ratify':
        if answered:
            errors.append('ratification entries outside the ratify cycle')
        return errors
    requested = [fid for fid, f in ledger['findings'].items() if f.get('disposition')]
    errors += [f'ratification {error}' for error in prior_answer_errors(answered, requested)]
    errors += [f'ratification objects to {entry["id"]} without a reason' for entry in report['ratification']
               if entry['answer'] == 'OBJECT' and not entry['reason'].strip()]
    return errors


def preflight(reader, root, state=STATE, limits=None, run=subprocess.run, which=shutil.which, out=print,
              user_config=None, agent_file=None, claude_json=None, web=False):
    limits = limits or {'daily_tokens': CODEX_DAILY_TOKENS, 'daily_usd': CLAUDE_DAILY_USD}
    failures = 0
    binary = which(reader)
    out(f'binary {reader}: {binary or "MISSING"}')
    if not binary:
        return BLOCKED
    if reader == 'codex':
        try:
            spent = check_budget(state, 'codex', limits['daily_tokens'])
            out(f'budget codex: {spent} of {limits["daily_tokens"]} tokens spent today')
        except ReaderError as error:
            out(f'budget: BLOCKED {error}')
            failures += 1
        try:
            servers = {entry['name'] for entry in codex_list(root, run=run)}
            check_codex_servers(root, run, user_config, web)
            allowed = set(allowlist(web))
            out(f'mcp servers: allowlisted present {sorted(servers & allowed)}, '
                f'absent {sorted(allowed - servers)}, others disabled (web {"on" if web else "off"})')
        except ReaderError as error:
            out(f'mcp servers: BLOCKED {error}')
            failures += 1
        try:
            codex_agent(agent_file)
            out('agent second-reader: instructions present')
        except ReaderError as error:
            out(f'agent: BLOCKED {error}')
            failures += 1
    else:
        try:
            spent = check_budget(state, 'claude', limits['daily_usd'])
            out(f'budget claude: {spent} of {limits["daily_usd"]} USD spent today')
        except ReaderError as error:
            out(f'budget: BLOCKED {error}')
            failures += 1
        try:
            claude_agent(agent_file, web)
            out('agent second-reader: tools within the allowlist')
        except ReaderError as error:
            out(f'agent: BLOCKED {error}')
            failures += 1
        servers = set(claude_mcp_config(claude_json, web)['mcpServers'])
        out(f'mcp servers: allowlisted present {sorted(servers)}, absent {sorted(set(allowlist(web)) - servers)} '
            f'(web {"on" if web else "off"})')
        logged_in, detail = claude_login(run)
        out(f'login: {"yes" if logged_in else "BLOCKED " + detail}')
        failures += not logged_in
    return BLOCKED if failures else OK


def repo_paths(docs, root, cwd=None):
    """Each document as a path from the repository root, where the reader runs."""
    paths = []
    for doc in docs:
        path = (Path(cwd or Path.cwd()) / doc).resolve()
        if not path.is_file() or not path.is_relative_to(root.resolve()):
            raise ReaderError(f'{doc} is not a file inside {root}')
        paths.append(str(path.relative_to(root.resolve())))
    return paths


def build_brief(args, root, ledger, cycle, mode, run=subprocess.run):
    target = docs_brief(repo_paths(args.doc, root)) if args.doc else diff_brief(root, args.base, run)
    focus = Path(args.focus_file).read_text() if args.focus_file else ''
    locked = Path(args.locked).read_text() if args.locked else ''
    return compose_brief(ledger, cycle, mode, target, focus, locked, args.allow_web)


def locate(state, run=subprocess.run):
    """The repository root, its id, the branch, and the review directory for this checkout."""
    root = Path(git(Path.cwd(), 'rev-parse', '--show-toplevel', run=run))
    repo = repo_id(git(root, 'remote', 'get-url', 'origin', run=run))
    branch = git(root, 'rev-parse', '--abbrev-ref', 'HEAD', run=run)
    if branch == 'HEAD':
        branch = 'detached-' + git(root, 'rev-parse', '--short=12', 'HEAD', run=run)
    return root, repo, branch, review_dir(state, repo, branch)


def run_command(args, run=subprocess.run, popen=subprocess.Popen, out=print):
    root, repo, branch, directory = locate(args.state_dir, run)
    if args.dry_run:
        return run_cycle(args, root, repo, branch, directory, run, popen, out)
    with ledger_lock(directory):
        return run_cycle(args, root, repo, branch, directory, run, popen, out)


def run_cycle(args, root, repo, branch, directory, run, popen, out):
    ledger = load_ledger(directory, repo, branch)
    cycle = len(ledger['cycles']) + 1
    if cycle > MAX_CYCLES:
        raise ReaderError(f'the review has had its {MAX_CYCLES} cycles; the ledger is {directory / "ledger.json"}')
    if any(done['mode'] == 'ratify' for done in ledger['cycles']):
        raise ReaderError(f'the review ended with its ratify cycle; the ledger is {directory / "ledger.json"}')
    waiting = untriaged(ledger)
    if waiting:
        raise NeedsContext(f'triage these findings before the next cycle: {", ".join(waiting)}')
    mode = 'open' if cycle == 1 else 'ratify' if cycle == MAX_CYCLES or args.ratify else 'recheck'
    brief = build_brief(args, root, ledger, cycle, mode, run)
    last = directory / f'cycle-{cycle}.last'
    if args.reader == 'codex':
        changed = project_config_changes(root, args.base, run)
        if changed and not args.trust_project_config:
            raise ReaderError(f'the branch changes the Codex project config ({", ".join(changed)}); '
                              'rerun with --trust-project-config only after the operator agrees')
        overrides = check_codex_servers(root, run, web=args.allow_web)
        model = args.model or CODEX_MODEL
        argv = codex_args(root, overrides, model, args.effort or CODEX_EFFORT, last, codex_agent())
        lane_limit = args.daily_tokens
    else:
        brief += claude_output_section()
        agents, effort = claude_agent(web=args.allow_web)
        effort = args.effort or effort
        model = agents['second-reader']['model'] = args.model or agents['second-reader']['model']
        mcp = claude_mcp_config(web=args.allow_web)
        argv = claude_args('<mcp-config>', agents, effort, args.max_usd, args.allow_web)
        lane_limit = args.daily_usd
    if args.dry_run:
        out(json.dumps(shown_args(argv), indent=1))
        if args.reader == 'claude':
            out(f'mcp servers: {sorted(mcp["mcpServers"])}')
        out(f'brief: {len(brief)} characters on stdin')
        out('env: ' + ' '.join(f'{k}={v}' for k, v in READER_ENV.items()))
        return OK
    check_budget(args.state_dir, args.reader, lane_limit)
    make_private(directory)
    config_path = None
    try:
        if args.reader == 'claude':
            handle, config_path = tempfile.mkstemp(prefix='second-reader-mcp-', suffix='.json')
            with os.fdopen(handle, 'w') as config:
                json.dump(mcp, config)
            argv = claude_args(config_path, agents, effort, args.max_usd, args.allow_web)
        before = worktree_state(root, run)
        last.unlink(missing_ok=True)
        started = time.monotonic()
        interrupted = False
        try:
            code, stdout, stderr, timed_out = execute(argv, brief, root, args.timeout, popen)
        except Interrupted as stopped:
            code, stdout, stderr, timed_out, interrupted = None, stopped.stdout, stopped.stderr, False, True
        duration = round(time.monotonic() - started, 1)
        try:
            changes = worktree_changes(before, worktree_state(root, run))
        except ReaderError as error:
            changes = [f'the check after the run failed: {error}']
    finally:
        if config_path:
            os.unlink(config_path)
    entry = {'time': datetime.now().astimezone().isoformat(timespec='seconds'), 'lane': args.reader,
             'agent': 'second-reader', 'repo': repo, 'branch': branch, 'cycle': cycle, 'model': model,
             'duration_s': duration, 'web': args.allow_web}
    blocked, notes = [], []
    if args.reader == 'codex':
        events = parse_codex_events(stdout)
        violations = audit_codex(events, args.allow_web)
        notes += [f'Codex diagnostic: {message}' for message in events['diagnostics']]
        text = last.read_text() if last.exists() else events['last_message']
        entry['usage'] = events['usage']
    else:
        events = parse_claude_events(stdout)
        violations = audit_claude(events, args.allow_web)
        result = events['result'] or {}
        text = final_json(result.get('result'))
        entry.update(model=events['model'] or model, cost_usd=result.get('total_cost_usd'),
                     turns=result.get('num_turns'))
        if result.get('subtype') == 'error_max_budget_usd':
            blocked.append('budget')
        elif result.get('subtype') == 'error_max_turns':
            blocked.append('turns')
        elif result.get('subtype') not in (None, 'success'):
            blocked.append(f'reader ended with {result.get("subtype")}')
        notes += [f'{name} server {status} at start' for name, status in sorted(events['servers'].items())
                  if status != 'connected']
    report, errors = parse_report(text)
    if report is not None and not errors:
        errors = cycle_errors(report, ledger, mode)
    if interrupted:
        blocked.append('interrupted')
    if timed_out:
        blocked.append(f'timeout after {args.timeout} s')
    if changes:
        blocked.append('worktree changed: ' + '; '.join(changes))
    if violations:
        blocked.append('audit failed: ' + '; '.join(violations))
    if code and not timed_out and not blocked:
        blocked.append(f'reader exited {code}: {stderr.strip()[-300:]}')
    if errors:
        blocked.append('invalid report: ' + '; '.join(errors[:5]))
    header = (f'Reader: {args.reader} ({entry["model"]}), mode {mode}, web {"on" if args.allow_web else "off"}. '
              f'Repository {repo}, branch {branch}.')
    raw = directory / f'cycle-{cycle}.raw'
    unfinished = report is not None and not errors and report['status'] in ('BLOCKED', 'NEEDS_CONTEXT')
    if blocked or unfinished:
        raw.write_text(f'{stdout}\n--- stderr\n{stderr}\n--- last message\n{text}\n')
    if report is None or errors:
        record_usage(args.state_dir, dict(entry, status='BLOCKED', reason='; '.join(blocked)))
        out(f'BLOCKED {"; ".join(blocked)}')
        out(f'raw output: {raw}')
        out(usage_line(args.reader, entry))
        return BLOCKED
    report['notes'] = notes + report['notes']
    if blocked:
        for finding in report['findings']:
            finding['audit_failed'] = True
        report['status'] = 'BLOCKED'
        report['notes'] = blocked + report['notes']
    elif unfinished:
        report['notes'].append('The reader did not finish, so this cycle stays open and can run again.')
    else:
        report = ingest(ledger, report, cycle, mode)
        save_ledger(directory, ledger)
    (directory / f'cycle-{cycle}.json').write_text(json.dumps(report, indent=1) + '\n')
    rendered = render_report(report, cycle, header)
    (directory / f'cycle-{cycle}.md').write_text(rendered)
    record_usage(args.state_dir, dict(entry, status=report['status'], reason='; '.join(blocked)))
    out(rendered)
    if blocked or unfinished:
        out(f'raw output: {raw}')
    out(usage_line(args.reader, entry))
    out(f'{report["status"]} cycle {cycle} {directory}')
    return EXIT_FOR_STATUS[report['status']]


def main(argv=None, run=subprocess.run, popen=subprocess.Popen):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument('--reader', choices=('codex', 'claude'), required=True)
    shared.add_argument('--state-dir', default=str(STATE), help='cycle files and the usage ledger (default %(default)s)')
    shared.add_argument('--daily-tokens', type=int, default=CODEX_DAILY_TOKENS,
                        help='Codex daily budget in uncached input plus output tokens (default %(default)s)')
    shared.add_argument('--allow-web', action='store_true',
                        help='give the reader the exa web tools for this run (only with the operator\'s yes)')
    shared.add_argument('--daily-usd', type=float, default=CLAUDE_DAILY_USD,
                        help='Claude daily budget in US dollars (default %(default)s)')
    commands = parser.add_subparsers(dest='command', required=True)
    run_parser = commands.add_parser('run', parents=[shared], help='run one review cycle')
    run_parser.add_argument('--base', default='origin/main',
                            help='review the diff from the merge base with BASE; with --doc, the base of the '
                                 '.codex/ check (default %(default)s)')
    run_parser.add_argument('--doc', action='append', help='review this document instead of a diff (repeatable)')
    run_parser.add_argument('--focus-file', help='brief text from the session: the task, the focus, known divergences')
    run_parser.add_argument('--locked', help='file of locked decisions and intentional divergences the reader must not argue')
    run_parser.add_argument('--ratify', action='store_true', help='make this cycle the ratify cycle before cycle %d' % MAX_CYCLES)
    run_parser.add_argument('--dry-run', action='store_true', help='print the reader command and stop')
    run_parser.add_argument('--trust-project-config', action='store_true',
                            help='review a branch that changes .codex/ (only with the operator\'s yes)')
    run_parser.add_argument('--timeout', type=float, default=CODEX_TIMEOUT,
                            help='stop a run after this many seconds (default %(default)s)')
    run_parser.add_argument('--max-usd', type=float, default=CLAUDE_MAX_USD,
                            help='Claude dollar cap per run, passed as --max-budget-usd (default %(default)s)')
    run_parser.add_argument('--model', help='another model for this run (only when the operator names it)')
    run_parser.add_argument('--effort', choices=EFFORTS, help='another effort for this run (only when the operator names it)')
    commands.add_parser('preflight', parents=[shared], help='check binary, MCP servers and budget without a model call')
    state_only = argparse.ArgumentParser(add_help=False)
    state_only.add_argument('--state-dir', default=str(STATE), help='cycle files and the usage ledger (default %(default)s)')
    triage_parser = commands.add_parser('triage', parents=[state_only], help='record the disposition of one finding')
    triage_parser.add_argument('id', help='the ledger id, such as SR-3')
    triage_parser.add_argument('state', choices=DISPOSITIONS)
    triage_parser.add_argument('--evidence', required=True,
                               help='the fix commit, the issue link, or the reason for refuting or accepting')
    commands.add_parser('show', parents=[state_only], help='print the ledger of this repository and branch')
    commands.add_parser('stats', parents=[state_only], help='print disposition counts and the hold rate')
    args = parser.parse_args(argv)
    try:
        if args.command in ('triage', 'show'):
            _, repo, branch, directory = locate(args.state_dir, run)
            if not (directory / 'ledger.json').exists():
                raise ReaderError(f'no review ledger for {repo} {branch}')
            ledger = load_ledger(directory, repo, branch)
            if args.command == 'triage':
                with ledger_lock(directory):
                    ledger = load_ledger(directory, repo, branch)
                    triage(ledger, args.id, args.state, args.evidence)
                    save_ledger(directory, ledger)
            show_ledger(ledger)
            return OK
        if args.command == 'stats':
            ledger_stats(args.state_dir)
            return OK
        if args.command == 'preflight':
            root = Path(git(Path.cwd(), 'rev-parse', '--show-toplevel', run=run))
            return preflight(args.reader, root, args.state_dir,
                             {'daily_tokens': args.daily_tokens, 'daily_usd': args.daily_usd}, run=run, web=args.allow_web)
        return run_command(args, run=run, popen=popen)
    except NeedsContext as error:
        print(f'NEEDS_CONTEXT {error}')
        return NEEDS_CONTEXT
    except ReaderError as error:
        print(f'BLOCKED {error}')
        return BLOCKED


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    sys.exit(main())
