#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Check a suite reviewer's final report against the evidence contract.

Commands:
  hook --harness claude|codex   read a SubagentStop hook input on stdin; block a failing stop, log a
                                failure after the run was sent back, and let the agent stop
  handback [--agent NAME]       read a Claude PreToolUse input for SubagentHandback, the tool that
                                carries a subagent's report; deny a failing handback, log a failure
                                after the run was sent back, and let it through. Without --agent the
                                agent comes from agent_type, which must carry the sb-agent-skills: prefix; a
                                handback from any other agent passes unchecked and unlogged. For a
                                lens agent of the OpenSpec review (sb-agent-skills:osr-<lens>) the hook tests the
                                envelope that the report names on its `File:` line, with
                                handoff_check.py in a separate process, and sends the lens back once
                                with the checker lines. A `prior:` line of the prompt file reaches the
                                checker as --prior
  check FILE                    check a saved final message (FILE or - for stdin)

The two hooks share one send-back: a run is sent back at most once in all, and logged at most once.
A run is keyed by its agent id; without one the stop hook relies on stop_hook_active alone.
The report is the last fenced json block of the message, else its last JSON object with a status or
findings key. Agents outside the suite pass the hook unchecked. Exit status of check: 0 valid,
1 defects, 2 usage error or an unreadable file.
"""

import argparse
import contextlib
from datetime import datetime, timezone
import json
from pathlib import Path
import os
import re
import subprocess
import sys

PREFIX = {'review-scope': 'SCOPE', 'review-impact': 'IMPACT', 'review-lint': 'LINT', 'pr-triage': 'TRIAGE'}
STATUSES = ('DONE', 'DONE_WITH_CONCERNS', 'NEEDS_CONTEXT', 'BLOCKED')
SEVERITIES = ('blocker', 'major', 'minor', 'nit')
CONFIDENCES = ('CONFIRMED', 'PLAUSIBLE')
VERDICTS = ('CONFIRMED', 'PLAUSIBLE', 'REFUTED', 'OUT-OF-SCOPE', 'QUESTION')
TEXT_FIELDS = ('id', 'claim', 'evidence', 'refute')
STATE = Path.home() / '.local/state/agent-suite'
LOG_NAME = 'evidence-gate.jsonl'
FENCE = re.compile(r'```json[ \t]*\n(.*?)\n[ \t]*```', re.S)
PERCENT = r'\d{1,3}(?:\.\d+)?\s?%'
# A percentage tied to the reviewer's own certainty: "90% sure", "Confidence: 92%", or "my confidence here is 70%".
# A sentence about a threshold in the code ("the confidence gate fires at 30%") passes.
SELF_GRADE = re.compile(
    rf'{PERCENT}\s*(?:confiden|sure|certain|likel)'
    rf'|(?:confiden|certain)\w*\W{{0,3}}{PERCENT}'
    rf'|\b(?:my|our|i|we)\b[^.%]{{0,40}}?(?:confiden|certain)\w*\W{{0,3}}(?:\w+\W+){{0,3}}{PERCENT}', re.I)
# The lens agents of the OpenSpec review write an envelope file and hand back a summary that names it.
REVIEW_SCRIPTS = Path(__file__).resolve().parents[2] / 'openspec-review' / 'scripts'
HANDOFF_CHECK = REVIEW_SCRIPTS / 'handoff_check.py'
LENS_SCHEMA = REVIEW_SCRIPTS / 'review_handoff_schema.json'
CHECK_LIMIT = 8  # seconds for the checker process, inside the 10 seconds of the hook entry
FILE_LINE = re.compile(r'^[ \t]*File:[ \t]*(.*)$', re.M)
STATUS_LINE = re.compile(r'^[ \t]*[*_]*Status:[*_]*[ \t]*(.*?)[ \t]*$', re.M)
PROMPT_LINE = re.compile(r'^(phase|change root|head|prior):[ \t]*(.*?)[ \t]*$', re.M)
PROBLEM_LINE = re.compile(r'^[a-z][a-z-]*: ')
SHAPE = ('{"status": "DONE|DONE_WITH_CONCERNS|NEEDS_CONTEXT|BLOCKED", "findings": [{"id": "<PREFIX>-1", '
         '"severity": "blocker|major|minor|nit", "confidence": "CONFIRMED|PLAUSIBLE", "path": "...", "line": 1, '
         '"claim": "...", "evidence": "...", "refute": "..."}]}')


def balanced_objects(text):
    """Every JSON object in the text that is not inside another one, in order."""
    decoder = json.JSONDecoder()
    found, index = [], text.find('{')
    while index >= 0:
        try:
            value, end = decoder.raw_decode(text, index)
        except json.JSONDecodeError:
            index = text.find('{', index + 1)
            continue
        if isinstance(value, dict):
            found.append(value)
        index = text.find('{', end)
    return found


def extract(message):
    """Return (report, defect): the report object, or None and why none was found."""
    message = message or ''
    fenced = FENCE.findall(message)
    if fenced:
        try:
            value = json.loads(fenced[-1])
        except json.JSONDecodeError as error:
            return None, f'the last ```json block is not valid JSON: {error}'
        if not isinstance(value, dict):
            return None, 'the last ```json block is not a JSON object'
        return value, None
    objects = [o for o in balanced_objects(message) if 'status' in o or 'findings' in o]
    if objects:
        return objects[-1], None
    if re.search(r'\{\s*"(?:status|findings)"', message):
        return None, 'the report object is not valid JSON'
    return None, 'no JSON report object found in the final message'



def finding_defects(finding, where, agent):
    if not isinstance(finding, dict):
        return [f'{where}: a finding must be a JSON object']
    name = finding.get('id') if isinstance(finding.get('id'), str) and finding.get('id') else where
    defects = []
    for key in TEXT_FIELDS:
        value = finding.get(key)
        if not isinstance(value, str) or not value.strip():
            defects.append(f'{name}: {key} is missing or empty')
    if not isinstance(finding.get('path'), str) or not finding['path'].strip():
        defects.append(f'{name}: path is missing')
    if finding.get('severity') not in SEVERITIES:
        defects.append(f'{name}: severity {finding.get("severity")!r} is not one of {", ".join(SEVERITIES)}'
                       ' (self-grading)')
    if finding.get('confidence') not in CONFIDENCES:
        defects.append(f'{name}: confidence {finding.get("confidence")!r} is not CONFIRMED or PLAUSIBLE'
                       ' (self-grading)')
    line = finding.get('line')
    if line is not None and (isinstance(line, bool) or not isinstance(line, int) or line < 1):
        defects.append(f'{name}: line must be a positive integer or null')
    if finding.get('fix') is not None and not isinstance(finding.get('fix'), str):
        defects.append(f'{name}: fix must be text')
    for key, value in finding.items():
        if isinstance(value, str) and SELF_GRADE.search(value):
            defects.append(f'{name}: {key} states a confidence percentage (self-grading)')
    prefix = PREFIX.get(agent)
    if prefix and isinstance(finding.get('id'), str) and not re.fullmatch(rf'{prefix}-\d+', finding['id']):
        defects.append(f'{name}: id must be {prefix}-<n>')
    if agent == 'pr-triage':
        if not isinstance(finding.get('item'), str) or not finding.get('item', '').strip():
            defects.append(f'{name}: item is missing or empty')
        if finding.get('verdict') not in VERDICTS:
            defects.append(f'{name}: verdict {finding.get("verdict")!r} is not one of {", ".join(VERDICTS)}')
        if not isinstance(finding.get('draft_reply'), str) or not finding['draft_reply'].strip():
            defects.append(f'{name}: draft_reply is missing or empty')
        if finding.get('verdict') == 'PLAUSIBLE' and finding.get('confidence') == 'CONFIRMED':
            defects.append(f'{name}: a PLAUSIBLE verdict cannot have CONFIRMED evidence')
    return defects


def report_defects(report, agent=None):
    if not isinstance(report, dict):
        return ['the report must be a JSON object']
    defects = []
    notes = report.get('notes')
    if notes is not None and not isinstance(notes, str) and not (
            isinstance(notes, list) and all(isinstance(note, str) for note in notes)):
        defects.append('notes must be text or a list of text')
    if report.get('status') not in STATUSES:
        defects.append(f'status {report.get("status")!r} is not one of {", ".join(STATUSES)}')
    findings = report.get('findings')
    if not isinstance(findings, list):
        return defects + ['findings must be an array (use [] for none)']
    ids = [finding.get('id') for finding in findings if isinstance(finding, dict)]
    defects += [f'{dup}: id is used more than once' for dup in sorted({i for i in ids if ids.count(i) > 1 and i})]
    for index, finding in enumerate(findings):
        defects += finding_defects(finding, f'findings[{index}]', agent)
    return defects


def validate(message, agent=None):
    """Return (report, defects) for a final message."""
    report, defect = extract(message)
    if defect:
        return None, [defect]
    return report, report_defects(report, agent)


def block_reason(agent, defects):
    lines = [f'Evidence gate: your final report fails the evidence contract ({agent}).']
    lines += [f'- {defect}' for defect in defects]
    lines.append(f'Fix each defect and end with one JSON object in a ```json block: {SHAPE}')
    return '\n'.join(lines)


class LensSchemaError(Exception):
    """The review's envelope schema, which holds the lens names, cannot be read."""


def lens_agent(agent_type, harness):
    """The lens agent of the OpenSpec review that an agent_type names (`osr-<lens>`), or None. The names follow
    suite_agent: sb-agent-skills:<agent> in Claude Code, bare in Codex. The lenses come from the review's envelope schema;
    LensSchemaError when it cannot be read, so an `osr-` handback that cannot be tested is logged, not waved through."""
    agent_type = plugin_agent(agent_type, harness)
    if agent_type is None or not agent_type.startswith('osr-'):
        return None
    try:
        lenses = json.loads(LENS_SCHEMA.read_text())['lenses']
        known = agent_type.removeprefix('osr-') in lenses
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise LensSchemaError(f'the lens schema {LENS_SCHEMA} cannot be read: {type(exc).__name__}: {exc}') from exc
    return agent_type if known else None


def stated_statuses(message):
    """The word of each `Status:` line of a report, in order, lower-cased, without backticks, asterisks,
    underscores or trailing punctuation."""
    return [word.strip('`*_ ').rstrip('.,;:!').strip('`*_ ').lower() for word in STATUS_LINE.findall(message)]


def lens_envelope(agent, message):
    """Return (path, defects, passes) for the envelope a lens report names on its last `File:` line.

    `passes` is True for a report with `Status: blocked` whose last File line holds no absolute path (no line,
    an empty one, `none`, `-`, a relative path): a lens that stops that way has no envelope to name. Otherwise
    a missing line, a relative path, an absent file and a file of another agent are defects."""
    message = message if isinstance(message, str) else ''
    named = [match.strip(' \t`') for match in FILE_LINE.findall(message)]
    if not named or not named[-1] or not Path(named[-1]).is_absolute():
        if 'blocked' in stated_statuses(message):
            return None, [], True
        if not named:
            return None, ['the report has no `File:` line; name the absolute path of the envelope on one'], False
        return None, [f'the `File:` line holds {named[-1]!r}; it must hold the absolute path of the envelope'], False
    path = Path(named[-1])
    if not path.is_file():
        return path, [f'the envelope file does not exist: {path}'], False
    if path.name != f'{agent}.json' and not (agent == VERIFY_AGENT and VERIFY_BATCH.match(path.name)):
        return path, [f'the envelope file is {path.name}; {agent} writes {agent}.json'], False
    return path, [], False


VERIFY_AGENT = 'osr-verify'
VERIFY_BATCH = re.compile(r'^osr-verify-[1-9][0-9]*\.json$')  # the envelope of verify batch k, osr-verify-<k>.json


def envelope_status(path):
    """The `status` field of the envelope at PATH, or None when the file is no JSON object."""
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError, RecursionError):
        return None
    return data.get('status') if isinstance(data, dict) else None


def lens_defects(agent, message):
    """Return (defects, untestable, path) for a lens report: the defects of its envelope, or the reason the
    gate cannot test it. The checker runs as a separate process on the hook's own interpreter, so this script
    needs no dependency. The checker's contract: exit 0, exit 1 with `<rule>: <detail>` lines on stdout, or
    exit 2 with an `unreadable:` line on stderr, or exit 3 with an `unreadable-prior:` line on stderr when the
    controller's prior file is unreadable, which leaves the envelope untested. Any other result is uv's own
    failure, not the envelope's. A report that says `Status: ok` over an envelope that still has
    `status: partial` is a defect, because the lens skipped its final write."""
    path, defects, passes = lens_envelope(agent, message)
    if defects or passes:
        return defects, None, path
    stated = stated_statuses(message)
    if stated and stated[-1] == 'ok' and envelope_status(path) == 'partial':
        return ['status: the report says `Status: ok`, but the envelope still has `status: partial`; '
                'write the final envelope'], None, path
    prompt = path.parent / 'prompts' / f'{path.stem if VERIFY_BATCH.match(path.name) else agent}.txt'
    try:
        lines = dict(PROMPT_LINE.findall(prompt.read_text()))
    except OSError:
        if VERIFY_BATCH.match(path.name):
            return [f'the envelope file is {path.name}, but {prompt} is absent: write the envelope that your '
                    '`verify batch:` line names, or `osr-verify.json` without one'], None, path
        return [], f'{prompt} is absent, so the envelope of {agent} was not tested', path
    absent = [key for key in ('phase', 'change root', 'head') if not lines.get(key)]
    if absent:
        return [], f'{prompt} has no {", ".join(absent)} line, so the envelope of {agent} was not tested', path
    uv = os.environ.get('UV')
    if not uv:
        return [], f'UV is not set, so the envelope of {agent} was not tested', path
    command = [uv, 'run', '--quiet', '--no-managed-python', '--python', sys.executable, '--script', str(HANDOFF_CHECK),
               str(path), '--change-root', lines['change root'], '--expect-change', Path(lines['change root']).name,
               '--expect-phase', lines['phase'], '--expect-head', lines['head']]
    if lines.get('prior'):
        command += ['--prior', lines['prior']]
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=CHECK_LIMIT)
    except (OSError, subprocess.TimeoutExpired) as error:
        return [], f'the checker did not run for {agent} ({type(error).__name__})', path
    if done.returncode == 0:
        return [], None, path
    problems = [line for line in done.stdout.splitlines() if PROBLEM_LINE.match(line)]
    if done.returncode == 1 and problems:
        return problems, None, path
    unreadable_prior = [line for line in done.stderr.splitlines() if line.startswith('unreadable-prior:')]
    if done.returncode == 3 and unreadable_prior:
        return [], f'{unreadable_prior[0]}, so the envelope of {agent} was not tested', path
    unreadable = [line for line in done.stderr.splitlines() if line.startswith('unreadable:')]
    if done.returncode == 2 and unreadable:
        return unreadable, None, path
    return [], f'the checker exited {done.returncode} with no problem line for {agent}', path


def lens_reason(agent, path, defects):
    lines = [f'Envelope gate: the envelope of {agent} fails handoff_check.py.']
    lines += [f'- {defect}' for defect in defects]
    lines.append(f'Write the envelope again{f" at {path}" if path else ""}, then hand back the same summary with its `File:` line.')
    return '\n'.join(lines)


def log_failure(state, harness, event, defects, err=sys.stderr):
    """Append at most one line per agent run, even when both hooks see the failure. Best effort: a
    write that fails is reported on stderr and never changes the verdict."""
    logged = marker(state, 'logged', event)
    if logged and logged.exists():
        return
    entry = {'at': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'harness': harness,
             'agent_type': event.get('agent_type'), 'agent_id': event.get('agent_id'),
             'session_id': event.get('session_id'), 'defects': defects}
    try:
        state.mkdir(parents=True, exist_ok=True)
        with open(state / LOG_NAME, 'a') as log:
            log.write(json.dumps(entry) + '\n')
    except OSError as error:
        print(f'evidence gate: cannot write the log: {error}', file=err)
        return
    touch(logged, err)


MARKERS = ('denied', 'logged', 'handback')
MARKER_DAYS = 1


def marker(state, kind, event):
    """A per-run file under <state dir>/evidence-gate/<kind>/, keyed by the agent id, or None without
    a usable id. `denied` means the run was sent back once, `logged` that its failure is in the log,
    `handback` that the handback hook checked its report."""
    key = re.sub(r'[^A-Za-z0-9_.-]', '_', str(event.get('agent_id') or ''))
    if not key.strip('.'):
        return None
    return state / 'evidence-gate' / kind / key


def touch(path, err=sys.stderr):
    """Create a marker, best effort. A marker that cannot be written is reported, never fatal."""
    if path is None:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    except OSError as error:
        print(f'evidence gate: cannot write {path}: {error}', file=err)


def exists(path):
    return bool(path) and path.exists()


def prune(state, now=None):
    now = now or datetime.now(timezone.utc).timestamp()
    for kind in MARKERS:
        for old in (state / 'evidence-gate' / kind).glob('*'):
            with contextlib.suppress(OSError):
                if now - old.stat().st_mtime > MARKER_DAYS * 86400:
                    old.unlink()


def read_event(stdin, state, harness, err):
    """The hook input as a dict, or None (logged) when it is not a JSON object."""
    try:
        event = json.loads(stdin)
    except json.JSONDecodeError as error:
        event, problem = None, f'hook input is not JSON ({error})'
    else:
        problem = None if isinstance(event, dict) else f'hook input is a JSON {type(event).__name__}, not an object'
    if problem:
        print(f'evidence gate: {problem}; letting the report through unchecked', file=err)
        log_failure(state, harness, {}, [problem], err)
        return None
    return event


def plugin_agent(agent_type, harness):
    """The bare name of an agent of this plugin, or None. Claude Code names the plugin's agents sb-agent-skills:<agent>; Codex
    names them bare, from ~/.codex/agents."""
    if not isinstance(agent_type, str):
        return None
    if harness == 'claude':
        return agent_type.removeprefix('sb-agent-skills:') if agent_type.startswith('sb-agent-skills:') else None
    return agent_type


def suite_agent(agent_type, harness):
    """The suite reviewer that an agent_type names, or None."""
    agent_type = plugin_agent(agent_type, harness)
    return agent_type if agent_type in PREFIX else None


def hook(harness, stdin, state, out=print, err=sys.stderr):
    # Codex needs a JSON object on stdout whenever the hook exits 0.
    allow = (lambda: out('{}')) if harness == 'codex' else (lambda: None)
    event = read_event(stdin, state, harness, err)
    if event is None:
        allow()
        return 0
    agent = suite_agent(event.get('agent_type'), harness)
    if agent is None:
        # The hook's matcher names the suite reviewers, so an agent_type it lets through but that names none
        # of them means the matcher and PREFIX have drifted apart.
        log_failure(state, harness, event, [f'agent_type {event.get("agent_type")!r} is not a suite reviewer'], err)
        allow()
        return 0
    prune(state)
    if exists(marker(state, 'handback', event)):
        # The report went through SubagentHandback, which the handback hook already checked.
        for kind in MARKERS:
            with contextlib.suppress(OSError):
                marker(state, kind, event).unlink(missing_ok=True)
        allow()
        return 0
    message = event.get('last_assistant_message')
    _, defects = validate(message if isinstance(message, str) else None, agent)
    if not defects:
        allow()
        return 0
    denied = marker(state, 'denied', event)
    if event.get('stop_hook_active') or exists(denied):
        log_failure(state, harness, event, defects, err)
        allow()
        return 0
    out(json.dumps({'decision': 'block', 'reason': block_reason(agent, defects)}))
    touch(denied, err)
    return 0


def handback(agent, stdin, state, out=print, err=sys.stderr):
    event = read_event(stdin, state, 'claude', err)
    if event is None or event.get('tool_name') not in (None, 'SubagentHandback'):
        return 0
    tool_input = event.get('tool_input') if isinstance(event.get('tool_input'), dict) else {}
    message = tool_input.get('message')
    if agent is None:
        if not event.get('agent_type'):
            log_failure(state, 'claude', event, ['hook input has no agent_type'], err)
            return 0
        try:
            lens = lens_agent(event['agent_type'], 'claude')
        except LensSchemaError as exc:  # the controller still runs the checker on every envelope
            log_failure(state, 'claude', event, [str(exc)], err)
            return 0
        if lens:
            prune(state)
            defects, untestable, path = lens_defects(lens, message)
            event = {**event, 'agent_type': lens}
            if untestable:  # the controller still runs the checker on every envelope
                log_failure(state, 'claude', event, [untestable], err)
                return 0
            return send_back_once(state, event, defects, lens_reason(lens, path, defects), out, err)
        agent = suite_agent(event['agent_type'], 'claude')
        if agent is None:
            return 0
    prune(state)
    _, defects = validate(message if isinstance(message, str) else None, agent)
    event = {'agent_type': agent, **event}
    return send_back_once(state, event, defects, block_reason(agent, defects), out, err)


def send_back_once(state, event, defects, reason, out, err):
    """The bound both kinds of handback share: deny a failing handback once per agent run with `reason`, log a
    second failure and let it through, and mark a handback that went through as checked."""
    denied = marker(state, 'denied', event)
    if defects and denied is None:
        # Without an agent id the send-back cannot be bounded, so the handback goes through, logged.
        log_failure(state, 'claude', event, defects + ['hook input has no agent_id'], err)
        return 0
    if defects and not denied.exists():
        out(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                               'permissionDecisionReason': reason}}))
        touch(denied, err)
        return 0
    if defects:
        log_failure(state, 'claude', event, defects, err)
    touch(marker(state, 'handback', event), err)
    return 0


def check(path, agent, as_json, out=print):
    text = sys.stdin.read() if path == '-' else Path(path).read_text()
    report, defects = validate(text, agent)
    if as_json:
        out(json.dumps({'ok': not defects, 'defects': defects, 'report': report}))
    else:
        for defect in defects:
            out(defect)
    return 1 if defects else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    hook_parser = commands.add_parser('hook', help='run as a SubagentStop hook')
    hook_parser.add_argument('--harness', choices=('claude', 'codex'), required=True)
    hook_parser.add_argument('--state-dir', default=str(STATE), help='where the failure log goes (default %(default)s)')
    handback_parser = commands.add_parser('handback', help='run as a PreToolUse hook on SubagentHandback (Claude)')
    handback_parser.add_argument('--agent', choices=sorted(PREFIX),
                                 help='the suite agent; default: the agent_type of the hook input')
    handback_parser.add_argument('--state-dir', default=str(STATE), help='where the failure log goes (default %(default)s)')
    check_parser = commands.add_parser('check', help='check a saved final message')
    check_parser.add_argument('file', help='the final message, or - for stdin')
    check_parser.add_argument('--agent', choices=sorted(PREFIX), help='also apply this suite agent\'s id and field rules')
    check_parser.add_argument('--json', action='store_true', help='print {"ok", "defects", "report"}')
    args = parser.parse_args(argv)
    if args.command in ('hook', 'handback'):
        harness = getattr(args, 'harness', 'claude')
        try:
            if args.command == 'hook':
                return hook(harness, sys.stdin.read(), Path(args.state_dir))
            return handback(args.agent, sys.stdin.read(), Path(args.state_dir))
        except Exception as error:  # a hook must never wedge the agent
            print(f'evidence gate: {type(error).__name__}: {error}; letting the report through', file=sys.stderr)
            with contextlib.suppress(Exception):
                log_failure(Path(args.state_dir), harness, {}, [f'gate crashed: {type(error).__name__}: {error}'])
            if harness == 'codex':
                print('{}')
            return 0
    try:
        return check(args.file, args.agent, args.json)
    except OSError as error:
        print(f'evidence gate: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
