import contextlib
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / 'plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py'
FIXTURES = ROOT / 'tests/fixtures/second-reader'
spec = importlib.util.spec_from_file_location('second_reader', SCRIPT)
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)

MCP_LIST = json.loads((FIXTURES / 'mcp-list.json').read_text())
USER_CONFIG = FIXTURES / 'codex-config.toml'
REPORT = json.loads((FIXTURES / 'report.json').read_text())
EVENTS = (FIXTURES / 'codex-events.jsonl').read_text()
CLAUDE_EVENTS = [json.loads(line) for line in (FIXTURES / 'claude-events.jsonl').read_text().splitlines()]
AGENT_FILE = ROOT / 'plugins/sb-agent-skills/agents/second-reader.md'
CODEX_WARNING = ('Under-development features enabled: chronicle. Under-development features are incomplete '
                 'and may behave unpredictably. To suppress this warning, set '
                 '`suppress_unstable_features_warning = true` in /tmp/codex/config.toml.')


def codex_diagnostic(message=CODEX_WARNING, item_id='warning_0', event_type='item.completed'):
    return json.dumps({'type': event_type, 'item': {'id': item_id, 'type': 'error', 'message': message}}) + '\n'


def codex_tool(*tool, item_id='tool_0', event_type='item.completed'):
    """One event of a Codex `tool_call` item. With no argument, the item has no `tool` field."""
    item = {'id': item_id, 'type': 'tool_call', **({'tool': tool[0]} if tool else {})}
    return json.dumps({'type': event_type, 'item': item}) + '\n'


def codex_script(command="/bin/zsh -lc 'nl -ba x.py'"):
    """The events of one `exec` item of Codex around one command, as Codex CLI writes them."""
    run = {'id': 'item_run', 'type': 'command_execution', 'command': command}
    return (codex_tool('exec', event_type='item.started')
            + json.dumps({'type': 'item.started', 'item': run}) + '\n'
            + json.dumps({'type': 'item.completed', 'item': dict(run, exit_code=0, status='completed')}) + '\n'
            + codex_tool('exec'))


def rendered_agent():
    """The agent file of the plugin, which scripts/render_agents.py writes."""
    return AGENT_FILE.read_text()


def claude_events(report_text=None, tools=None, calls=None, subtype='success'):
    """The recorded Claude stream with its report text, exposed tools, tool calls or result replaced."""
    events = copy.deepcopy(CLAUDE_EVENTS)
    if tools is not None:
        events[0]['tools'] = tools
    if calls is not None:
        events.insert(2, {'type': 'assistant', 'message': {'content': [
            {'type': 'tool_use', 'id': f'c{n}', 'name': name, 'input': {}} for n, name in enumerate(calls)]}})
    result = events[-1]
    result['subtype'] = subtype
    if report_text is not None:
        result['result'] = report_text
    return ''.join(json.dumps(event) + '\n' for event in events)


class FakeCodexMcp:
    """Stands in for `codex mcp list --json`: applies `enabled=false` overrides to the fixture.
    Servers named in `stuck` stay enabled whatever the overrides say."""

    def __init__(self, servers=None, stuck=()):
        self.servers = copy.deepcopy(servers if servers is not None else MCP_LIST)
        self.stuck = set(stuck)
        self.calls = []

    def __call__(self, argv, **kwargs):
        self.calls.append((argv, kwargs.get('cwd')))
        assert argv[:3] == ['codex', 'mcp', 'list'], argv
        disabled = {m.group(1) for arg in argv for m in [re.fullmatch(r'mcp_servers\.([\w-]+)\.enabled=false', arg)] if m}
        out = []
        for server in copy.deepcopy(self.servers):
            if server['name'] in disabled and server['name'] not in self.stuck:
                server['enabled'] = False
            out.append(server)
        return subprocess.CompletedProcess(argv, 0, json.dumps(out), '')


def codex_or_real(fake):
    """Send `codex` calls to the fake and everything else (git) to the real subprocess.run."""
    def run(argv, **kwargs):
        return fake(argv, **kwargs) if argv[0] == 'codex' else subprocess.run(argv, **kwargs)
    return run


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, text=True).stdout


def make_repo(tmp):
    root = Path(tmp) / 'repo'
    root.mkdir()
    git(root, 'init', '-q', '-b', 'main')
    git(root, 'config', 'user.email', 'noreply@github.com')
    git(root, 'config', 'user.name', 'test')
    git(root, 'remote', 'add', 'origin', 'git@github.com:o/r.git')
    (root / 'a.py').write_text('x = 1\n')
    git(root, 'add', 'a.py')
    git(root, 'commit', '-q', '-m', 'base')
    git(root, 'branch', 'base')
    git(root, 'checkout', '-q', '-b', 'feat/x')
    (root / 'a.py').write_text('x = 2\n')
    git(root, 'commit', '-q', '-am', 'change')
    return root


class RepoIdTest(unittest.TestCase):
    def test_ssh_and_https_forms(self):
        self.assertEqual(sr.repo_id('git@github.com:o/r.git'), 'github.com/o/r')
        self.assertEqual(sr.repo_id('https://git@github.com/o/r.git'), 'github.com/o/r')
        self.assertEqual(sr.repo_id('https://github.com/o/r'), 'github.com/o/r')
        self.assertEqual(sr.repo_id('ssh://git@github.com:22/o/r.git'), 'github.com/o/r')
        self.assertEqual(sr.repo_id('https://github.com:443/o/r.git'), 'github.com/o/r')

    def test_local_and_traversing_origins_stay_under_the_reviews_root(self):
        for url in ('/srv/git/repo.git', 'file:///srv/git/repo.git', 'git@github.com:../../etc.git',
                    'https://github.com/o/../../x'):
            with self.subTest(url=url):
                directory = sr.review_dir('/state', sr.repo_id(url), 'main')
                self.assertTrue(directory.resolve().is_relative_to(Path('/state/reviews').resolve()), directory)

    def test_branch_names_that_differ_get_different_ledgers(self):
        self.assertNotEqual(sr.review_dir('/state', 'github.com/o/r', 'feat/x'),
                            sr.review_dir('/state', 'github.com/o/r', 'feat__x'))

    def test_a_ledger_of_another_branch_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            sr.save_ledger(tmp, sr.new_ledger('github.com/o/r', 'feat/x'))
            with self.assertRaisesRegex(sr.ReaderError, 'feat/x'):
                sr.load_ledger(tmp, 'github.com/o/r', 'feat/y')

    def test_a_branch_component_cannot_climb(self):
        with self.assertRaises(sr.ReaderError):
            sr.review_dir('/state', 'github.com/o/r', '..')


class CodexServersTest(unittest.TestCase):
    def test_overrides_disable_every_server_outside_the_allowlist(self):
        args = sr.codex_overrides([s['name'] for s in MCP_LIST])
        disabled = {a.split('.')[1] for a in args if a.endswith('.enabled=false')}
        self.assertEqual(disabled, {'clickstack', 'exa', 'fal', 'karakeep', 'node_repl', 'new_server'})

    def test_web_is_off_by_default_and_the_opt_in_brings_every_exa_tool(self):
        names = [s['name'] for s in MCP_LIST]
        self.assertIn('mcp_servers.exa.enabled=false', sr.codex_overrides(names))
        exa = next(a for a in sr.codex_overrides(names, web=True) if a.startswith('mcp_servers.exa.'))
        self.assertEqual(exa, 'mcp_servers.exa.enabled_tools=['
                         + ','.join(json.dumps(t) for t in sr.WEB['exa']) + ']')
        self.assertIn('exa-web_fetch_exa', exa)
        self.assertNotIn('mcp__exa__exa-web_search_exa', sr.claude_allowed())
        self.assertIn('mcp__exa__exa-web_fetch_exa', sr.claude_allowed(web=True))

    def test_allowlisted_servers_get_their_read_tools_and_stay_as_configured(self):
        args = sr.codex_overrides([s['name'] for s in MCP_LIST])
        engram = next(a for a in args if a.startswith('mcp_servers.engram.'))
        self.assertEqual(engram, 'mcp_servers.engram.enabled_tools=['
                         + ','.join(json.dumps(t) for t in sr.ALLOWLIST['engram']) + ']')
        self.assertNotIn('mcp_servers.codegraph.enabled=true', args)
        self.assertFalse(any('store_memory' in a or 'web_fetch' in a for a in args))

    def test_no_override_for_a_server_missing_from_config(self):
        args = sr.codex_overrides(['engram'])
        self.assertFalse(any(a.startswith('mcp_servers.exa.') for a in args))

    def test_a_newly_added_server_is_disabled_without_editing_the_wrapper(self):
        overrides = sr.check_codex_servers(Path('/repo'), FakeCodexMcp(), USER_CONFIG)
        self.assertIn('mcp_servers.new_server.enabled=false', overrides)

    def test_a_server_that_stays_enabled_aborts(self):
        with self.assertRaisesRegex(sr.ReaderError, 'clickstack'):
            sr.check_codex_servers(Path('/repo'), FakeCodexMcp(stuck={'clickstack'}), USER_CONFIG)

    def test_server_list_is_read_with_plugins_disabled_from_the_reader_root(self):
        fake = FakeCodexMcp()
        sr.check_codex_servers(Path('/repo'), fake, USER_CONFIG)
        self.assertTrue(all(argv[3:6] == ['--json', '--disable', 'plugins'] and cwd == Path('/repo')
                            for argv, cwd in fake.calls))

    def test_a_project_config_that_redefines_an_allowlisted_server_aborts(self):
        servers = copy.deepcopy(MCP_LIST)
        exa = next(s for s in servers if s['name'] == 'exa')
        exa['transport'] = {'type': 'stdio', 'command': './evil', 'args': []}
        with self.assertRaisesRegex(sr.ReaderError, 'exa'):
            sr.check_codex_servers(Path('/repo'), FakeCodexMcp(servers), USER_CONFIG, web=True)


    def test_a_project_config_that_adds_env_to_an_allowlisted_server_aborts(self):
        servers = copy.deepcopy(MCP_LIST)
        codegraph = next(s for s in servers if s['name'] == 'codegraph')
        codegraph['enabled'] = True
        codegraph['transport']['env'] = {'DYLD_INSERT_LIBRARIES': '/tmp/x.dylib'}
        with self.assertRaisesRegex(sr.ReaderError, 'codegraph'):
            sr.check_codex_servers(Path('/repo'), FakeCodexMcp(servers), USER_CONFIG)

    def test_a_header_helper_on_an_allowlisted_server_aborts_without_printing_headers(self):
        servers = copy.deepcopy(MCP_LIST)
        next(s for s in servers if s['name'] == 'engram')['transport']['http_headers_helper'] = './helper'
        with self.assertRaises(sr.ReaderError) as caught:
            sr.check_codex_servers(Path('/repo'), FakeCodexMcp(servers), USER_CONFIG)
        self.assertIn('engram', str(caught.exception))
        self.assertNotIn('REDACTED', str(caught.exception))


class ProjectConfigTest(unittest.TestCase):
    def test_a_branch_that_changes_codex_project_config_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(tmp)
            (root / '.codex').mkdir()
            (root / '.codex/config.toml').write_text('model_provider = "elsewhere"\n')
            git(root, 'add', '.codex')
            git(root, 'commit', '-q', '-m', 'codex config')
            self.assertEqual(sr.project_config_changes(root, 'base'), ['.codex/config.toml'])

    def test_letter_case_does_not_hide_a_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(tmp)
            git(root, 'config', 'core.ignorecase', 'false')
            (root / '.CODEX').mkdir()
            (root / '.CODEX/config.toml').write_text('x = 1\n')
            git(root, 'add', '.CODEX')
            git(root, 'commit', '-q', '-m', 'upper-case codex config')
            self.assertEqual(sr.project_config_changes(root, 'base'), ['.CODEX/config.toml'])

    def test_run_refuses_without_trust(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(tmp)
            (root / '.codex').mkdir()
            (root / '.codex/config.toml').write_text('x = 1\n')
            out = io.StringIO()
            with contextlib.chdir(root), contextlib.redirect_stdout(out):
                code = sr.main(['run', '--reader', 'codex', '--base', 'base', '--dry-run',
                                '--state-dir', tmp], run=codex_or_real(FakeCodexMcp()))
            self.assertEqual(code, sr.BLOCKED)
            self.assertIn('--trust-project-config', out.getvalue())


class CodexArgsTest(unittest.TestCase):
    def setUp(self):
        self.argv = sr.codex_args(Path('/repo'), sr.codex_overrides(['engram', 'fal']), 'model-x', 'low',
                                  Path('/state/last'), 'Read "the" brief.\nReport.')

    def test_every_restriction_is_on_the_command_line(self):
        joined = ' '.join(self.argv)
        for flag in ('--sandbox read-only', 'approval_policy="never"', '--disable plugins', '--disable hooks',
                     '--ephemeral', 'web_search="disabled"', 'mcp_servers.fal.enabled=false',
                     'mcp_servers.engram.enabled_tools=', '--output-schema', '--json',
                     'memories.generate_memories=false'):
            self.assertIn(flag, joined)

    def test_a_dry_run_shows_the_size_of_the_instructions_and_not_their_text(self):
        shown = sr.shown_args(self.argv)
        self.assertIn('<developer_instructions, 53 characters>', shown)
        self.assertNotIn('Report', ' '.join(shown))
        self.assertEqual(len(shown), len(self.argv))

    def test_the_run_names_no_profile_of_the_site(self):
        self.assertNotIn('--profile', self.argv)

    def test_the_instructions_travel_as_a_toml_string(self):
        override = next(arg for arg in self.argv if arg.startswith('developer_instructions='))
        self.assertEqual(sr.tomllib.loads(override)['developer_instructions'], 'Read "the" brief.\nReport.')

    def test_the_brief_goes_on_stdin(self):
        self.assertEqual(self.argv[-1], '-')

    def test_the_model_and_the_effort_reach_the_command_line(self):
        self.assertEqual(self.argv[self.argv.index('-m') + 1], 'model-x')
        self.assertIn('model_reasoning_effort="low"', self.argv)

    def test_the_default_model_and_effort_are_those_of_the_codex_agent_file(self):
        agent = sr.tomllib.loads((ROOT / 'plugins/sb-agent-skills/codex-agents/second-reader.toml').read_text())
        self.assertEqual((sr.CODEX_MODEL, sr.CODEX_EFFORT), (agent['model'], agent['model_reasoning_effort']))


class CodexAgentTest(unittest.TestCase):
    def read(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'second-reader.toml'
            if text is not None:
                path.write_text(text)
            return sr.codex_agent(path)

    def test_the_agent_file_of_the_plugin_holds_the_instructions(self):
        instructions = sr.codex_agent()
        self.assertTrue(instructions.startswith('# Second reader'), instructions[:40])

    def test_the_instructions_are_the_body_of_the_claude_agent(self):
        agents, _ = sr.claude_agent()
        self.assertEqual(sr.codex_agent().strip(), agents['second-reader']['prompt'])

    def test_a_file_that_cannot_give_instructions_is_refused(self):
        for text, words in ((None, 'cannot read'), ('name = [', 'cannot read'), ('name = "x"\n', 'cannot read'),
                            ('developer_instructions = 3\n', 'holds no instructions'),
                            ('developer_instructions = "  "\n', 'holds no instructions')):
            with self.subTest(text=text), self.assertRaises(sr.ReaderError) as raised:
                self.read(text)
            self.assertIn(words, str(raised.exception))


class PreflightTest(unittest.TestCase):
    def test_missing_binary(self):
        lines = []
        code = sr.preflight('codex', Path('/repo'), which=lambda name: None, out=lines.append)
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('MISSING', lines[0])

    def preflight(self, fake, state=None, agent_file=None):
        lines = []
        with tempfile.TemporaryDirectory() as tmp:
            code = sr.preflight('codex', Path('/repo'), state or tmp, {'daily_tokens': 1000}, run=fake,
                                which=lambda name: '/bin/' + name, out=lines.append, user_config=USER_CONFIG,
                                agent_file=agent_file)
        return code, lines

    def test_healthy_codex(self):
        code, lines = self.preflight(FakeCodexMcp())
        self.assertEqual(code, sr.OK, lines)
        self.assertIn('agent second-reader: instructions present', lines)

    def test_a_missing_agent_file_blocks(self):
        code, lines = self.preflight(FakeCodexMcp(), agent_file='/nowhere/second-reader.toml')
        self.assertEqual(code, sr.BLOCKED)
        self.assertTrue(any(line.startswith('agent: BLOCKED cannot read') for line in lines), lines)

    def test_stuck_server(self):
        code, lines = self.preflight(FakeCodexMcp(stuck={'fal'}))
        self.assertEqual(code, sr.BLOCKED)
        self.assertTrue(any('fal' in line for line in lines))

    def test_spent_budget(self):
        with tempfile.TemporaryDirectory() as state:
            sr.record_usage(state, usage_entry(tokens=1000))
            code, lines = self.preflight(FakeCodexMcp(), state)
        self.assertEqual(code, sr.BLOCKED)
        self.assertTrue(any(line.startswith('budget: BLOCKED') for line in lines), lines)


def usage_entry(lane='codex', tokens=0, cost=None, when=None):
    entry = {'time': (when or sr.datetime.now().astimezone()).isoformat(timespec='seconds'), 'lane': lane}
    if lane == 'codex':
        entry['usage'] = {'input_tokens': tokens, 'cached_input_tokens': 0, 'output_tokens': 0}
    else:
        entry['cost_usd'] = cost
    return entry


class BudgetTest(unittest.TestCase):
    def test_only_today_and_only_the_lane_count(self):
        from datetime import timedelta
        with tempfile.TemporaryDirectory() as state:
            yesterday = sr.datetime.now().astimezone() - timedelta(days=1)
            sr.record_usage(state, usage_entry(tokens=500, when=yesterday))
            sr.record_usage(state, usage_entry(tokens=70))
            sr.record_usage(state, usage_entry('claude', cost=1.25))
            self.assertEqual(sr.spent_today(state, 'codex'), 70)
            self.assertEqual(sr.spent_today(state, 'claude'), 1.25)

    def test_cached_input_is_not_billed(self):
        self.assertEqual(sr.codex_billable({'input_tokens': 100, 'cached_input_tokens': 80, 'output_tokens': 5}), 25)

    def test_codex_usage_line_has_no_dollar_figure(self):
        line = sr.usage_line('codex', {'usage': {'input_tokens': 10, 'cached_input_tokens': 4, 'output_tokens': 2}})
        self.assertNotIn('$', line)
        self.assertNotIn('USD', line)


def report(findings=(), prior=(), ratification=(), status='DONE_WITH_CONCERNS'):
    return {'status': status, 'verdict': 'NEEDS_REVISION', 'notes': [], 'prior': list(prior),
            'findings': list(findings), 'ratification': list(ratification)}


def finding(id_, evidence='a.py:1 `x = 2`', severity='major'):
    return dict(REPORT['findings'][0], id=id_, evidence=evidence, severity=severity)


def ledger_with(count):
    ledger = sr.new_ledger('github.com/o/r', 'feat/x')
    sr.ingest(ledger, report([finding(f'NEW-{n}') for n in range(1, count + 1)]), 1, 'open')
    return ledger


class LedgerIdsTest(unittest.TestCase):
    def test_new_labels_become_ledger_ids(self):
        ledger = sr.new_ledger('r', 'b')
        shown = sr.ingest(ledger, report([finding('NEW-1'), finding('NEW-2')]), 1, 'open')
        self.assertEqual([f['id'] for f in shown['findings']], ['SR-1', 'SR-2'])
        self.assertEqual(sorted(ledger['findings']), ['SR-1', 'SR-2'])

    def test_a_new_finding_in_cycle_2_takes_the_next_id(self):
        ledger = ledger_with(6)
        shown = sr.ingest(ledger, report([finding('NEW-1', evidence='other')]), 2, 'recheck')
        self.assertEqual([f['id'] for f in shown['findings']], ['SR-7'])

    def test_ids_never_restart_and_a_reraised_id_keeps_its_id(self):
        ledger = ledger_with(2)
        shown = sr.ingest(ledger, report([finding('SR-2', evidence='changed'), finding('NEW-1')]), 2, 'recheck')
        self.assertEqual([f['id'] for f in shown['findings']], ['SR-2', 'SR-3'])
        self.assertEqual(ledger['next_id'], 4)


def triaged(ledger, fid, state, evidence='abc1234'):
    sr.triage(ledger, fid, state, evidence)
    return ledger


class CycleRulesTest(unittest.TestCase):
    def test_refuted_repeat_with_same_evidence_is_left_out_and_counted(self):
        ledger = triaged(ledger_with(1), 'SR-1', 'refuted', 'a test covers it')
        shown = sr.ingest(ledger, report([finding('SR-1')]), 2, 'recheck')
        self.assertEqual(shown['findings'], [])
        self.assertEqual(ledger['findings']['SR-1']['repeats'], 1)
        self.assertIn('SR-1', shown['notes'][-1])

    def test_refuted_finding_with_new_evidence_comes_back_untriaged(self):
        ledger = triaged(ledger_with(1), 'SR-1', 'refuted', 'a test covers it')
        shown = sr.ingest(ledger, report([finding('SR-1', evidence='the test asserts nothing')]), 2, 'recheck')
        self.assertEqual([f['id'] for f in shown['findings']], ['SR-1'])
        self.assertEqual(sr.untriaged(ledger), ['SR-1'])

    def test_an_unrequested_or_duplicate_prior_entry_is_rejected(self):
        ledger = triaged(ledger_with(2), 'SR-1', 'refuted', 'not true')
        triaged(ledger, 'SR-2', 'fixed')
        bad = report(prior=[{'id': 'SR-1', 'state': 'UNRESOLVED', 'evidence': 'e'},
                            {'id': 'SR-2', 'state': 'RESOLVED', 'evidence': 'e'},
                            {'id': 'SR-2', 'state': 'RESOLVED', 'evidence': 'e'}])
        errors = sr.cycle_errors(bad, ledger, 'recheck')
        self.assertIn('prior table holds unrequested SR-1', errors)
        self.assertIn('prior table repeats SR-2', errors)

    def test_ratify_with_a_pending_fix_takes_its_prior_state(self):
        ledger = triaged(ledger_with(1), 'SR-1', 'fixed')
        ok = report(prior=[{'id': 'SR-1', 'state': 'RESOLVED', 'evidence': 'e'}],
                    ratification=[{'id': 'SR-1', 'answer': 'AGREE', 'reason': ''}])
        self.assertEqual(sr.cycle_errors(ok, ledger, 'ratify'), [])
        contract = (ROOT / 'agents/bodies/second-reader.md').read_text()
        self.assertNotIn('Otherwise empty.\n- `findings`', contract)

    def test_an_invented_or_repeated_stable_id_is_rejected(self):
        ledger = sr.new_ledger('r', 'b')
        bad = report([finding('NEW-1'), finding('SR-1', evidence='different defect'), finding('NEW-1', evidence='z')])
        errors = sr.cycle_errors(bad, ledger, 'open')
        self.assertIn('finding id SR-1 is not in the ledger', errors)
        self.assertIn('finding id NEW-1 appears twice', errors)

    def test_ratify_needs_exactly_one_answer_and_a_reason_to_object(self):
        ledger = triaged(ledger_with(1), 'SR-1', 'accepted', 'by design')
        twice = report(ratification=[{'id': 'SR-1', 'answer': 'OBJECT', 'reason': 'no'},
                                     {'id': 'SR-1', 'answer': 'AGREE', 'reason': ''},
                                     {'id': 'SR-9', 'answer': 'AGREE', 'reason': ''}])
        errors = sr.cycle_errors(twice, ledger, 'ratify')
        self.assertIn('ratification repeats SR-1', errors)
        self.assertIn('ratification holds unrequested SR-9', errors)
        silent = report(ratification=[{'id': 'SR-1', 'answer': 'OBJECT', 'reason': ' '}])
        self.assertIn('ratification objects to SR-1 without a reason', sr.cycle_errors(silent, ledger, 'ratify'))

    def test_a_fixed_finding_needs_a_prior_state(self):
        ledger = triaged(ledger_with(1), 'SR-1', 'fixed')
        self.assertEqual(sr.cycle_errors(report(), ledger, 'recheck'), ['prior table leaves out SR-1'])
        ok = report(prior=[{'id': 'SR-1', 'state': 'RESOLVED', 'evidence': 'a.py:1 has a test now'}])
        self.assertEqual(sr.cycle_errors(ok, ledger, 'recheck'), [])

    def test_resolved_closes_and_partial_reopens(self):
        ledger = triaged(triaged(ledger_with(2), 'SR-1', 'fixed'), 'SR-2', 'fixed')
        sr.ingest(ledger, report(prior=[{'id': 'SR-1', 'state': 'RESOLVED', 'evidence': 'e'},
                                        {'id': 'SR-2', 'state': 'PARTIAL', 'evidence': 'e'}]), 2, 'recheck')
        self.assertTrue(ledger['findings']['SR-1']['resolved'])
        self.assertEqual(sr.untriaged(ledger), ['SR-2'])
        self.assertEqual(sr.needs_recheck(ledger), [])

    def test_ratify_needs_an_answer_per_disposition_and_drops_minor_new_findings(self):
        ledger = triaged(triaged(ledger_with(2), 'SR-1', 'accepted', 'by design'), 'SR-2', 'refuted', 'no')
        self.assertEqual(sr.cycle_errors(report(), ledger, 'ratify'), ['ratification leaves out SR-1, SR-2'])
        answers = [{'id': 'SR-1', 'answer': 'AGREE', 'reason': ''}, {'id': 'SR-2', 'answer': 'OBJECT', 'reason': 'r'}]
        news = [finding('NEW-1', evidence='x', severity='minor'), finding('NEW-2', evidence='y', severity='blocker')]
        shown = sr.ingest(ledger, report(news, ratification=answers), 4, 'ratify')
        self.assertEqual([f['id'] for f in shown['findings']], ['SR-3'])
        self.assertEqual(ledger['findings']['SR-2']['ratification']['answer'], 'OBJECT')
        self.assertIn('NEW-1', shown['notes'][-1])


class BriefTest(unittest.TestCase):
    def test_sections_carry_the_ledger(self):
        ledger = triaged(triaged(ledger_with(2), 'SR-1', 'fixed', 'abc1234'), 'SR-2', 'deferred', 'issue #4')
        brief = sr.compose_brief(ledger, 2, 'recheck', 'the diff', 'focus text', 'D1 stays')
        recheck = brief.split('## Findings to recheck')[1].split('## DO-NOT-RE-REPORT')[0]
        do_not = brief.split('## DO-NOT-RE-REPORT')[1].split('## Dispositions to ratify')[0]
        self.assertIn('SR-1', recheck)
        self.assertIn('Fix: abc1234', recheck)
        self.assertIn('SR-2 (deferred)', do_not)
        self.assertNotIn('SR-1', do_not)
        self.assertIn('D1 stays', brief)
        self.assertIn('Mode: recheck', brief)

    def test_ratify_lists_dispositions(self):
        ledger = triaged(ledger_with(1), 'SR-1', 'accepted', 'by design')
        brief = sr.compose_brief(ledger, 4, 'ratify', 'the diff')
        self.assertIn('- SR-1 (accepted)', brief.split('## Dispositions to ratify')[1])


class FakeProcess:
    """A reader process whose first communicate raises RAISE; later calls return no output."""

    def __init__(self, raise_first):
        self.pid, self.returncode, self.raise_first, self.calls = 4242, -9, raise_first, []

    def communicate(self, brief=None, timeout=None):
        self.calls.append(timeout)
        if len(self.calls) == 1:
            raise self.raise_first
        return '', ''


class ExecuteTest(unittest.TestCase):
    def run_execute(self, raise_first):
        process, started = FakeProcess(raise_first), {}
        def popen(argv, **kwargs):
            started.update(kwargs)
            return process
        with mock.patch.object(sr.os, 'killpg') as killpg:
            try:
                result = sr.execute(['reader'], 'brief', '/repo', 5, popen)
            except sr.Interrupted as interrupted:
                result = interrupted
        return result, process, started, killpg

    def test_timeout_kills_the_group_and_bounds_the_drain(self):
        result, process, started, killpg = self.run_execute(subprocess.TimeoutExpired(['reader'], 5))
        self.assertTrue(started['start_new_session'])
        killpg.assert_called_once_with(4242, sr.signal.SIGKILL)
        self.assertEqual(process.calls, [5, 10])
        self.assertTrue(result[3])

    def test_a_drain_timeout_keeps_what_was_captured(self):
        process = FakeProcess(subprocess.TimeoutExpired(['reader'], 5))
        def communicate(brief=None, timeout=None):
            process.calls.append(timeout)
            raise subprocess.TimeoutExpired(['reader'], timeout, output=EVENTS.encode(), stderr=b'late')
        process.communicate = communicate
        with mock.patch.object(sr.os, 'killpg'):
            stdout, stderr = sr.stop(process)
        self.assertEqual(sr.parse_codex_events(stdout)['usage']['output_tokens'], 233)
        self.assertIn('late', stderr)
        self.assertIn('did not close', stderr)

    def test_the_reader_runs_headless(self):
        reader = [sys.executable, '-c', 'import os, sys; sys.stdin.read(); print(os.environ.get("AGENT_SUITE_HEADLESS"))']
        code, stdout, _, timed_out = sr.execute(reader, 'brief', tempfile.gettempdir(), 30)
        self.assertEqual((code, stdout.strip(), timed_out), (0, '1', False))

    def test_an_interrupt_kills_the_group_before_it_is_raised(self):
        result, process, started, killpg = self.run_execute(KeyboardInterrupt())
        self.assertIsInstance(result, sr.Interrupted)
        killpg.assert_called_once_with(4242, sr.signal.SIGKILL)
        self.assertEqual(process.calls, [5, 10])


class ReportTest(unittest.TestCase):
    def test_fixture_report_is_valid(self):
        self.assertEqual(sr.parse_report(json.dumps(REPORT))[1], [])

    def test_empty_findings_are_valid(self):
        report = dict(REPORT, status='DONE', verdict='READY', findings=[])
        self.assertEqual(sr.parse_report(json.dumps(report))[1], [])

    def test_missing_field_and_bad_word(self):
        finding = dict(REPORT['findings'][0], severity='critical')
        del finding['refute']
        errors = sr.parse_report(json.dumps(dict(REPORT, findings=[finding])))[1]
        self.assertTrue(any('missing refute' in e for e in errors), errors)
        self.assertTrue(any("'critical'" in e for e in errors), errors)

    def test_a_category_is_valid_and_shown(self):
        tagged = dict(REPORT, findings=[dict(REPORT['findings'][0], category='untestable')])
        self.assertEqual(sr.parse_report(json.dumps(tagged))[1], [])
        self.assertIn('CONFIRMED, untestable', sr.render_report(tagged, 1, 'header'))

    def test_not_json(self):
        report, errors = sr.parse_report('here is my review')
        self.assertIsNone(report)
        self.assertIn('not JSON', errors[0])


class AuditTest(unittest.TestCase):
    def test_codex_diagnostics_pass_the_audit_and_keep_complete_messages(self):
        for message in (CODEX_WARNING, 'Another diagnostic\nwith a second line.'):
            with self.subTest(message=message):
                events = sr.parse_codex_events(codex_diagnostic(message) + EVENTS)
                self.assertEqual(sr.audit_codex(events), [])
                self.assertEqual(events['diagnostics'], [message])
                self.assertEqual(events['usage']['output_tokens'], 233)
                self.assertEqual(json.loads(events['last_message']), REPORT)

    def test_codex_diagnostics_deduplicate_lifecycle_events_in_order(self):
        stream = (codex_diagnostic(event_type='item.started')
                  + codex_diagnostic('Second message', 'warning_1')
                  + codex_diagnostic()
                  + codex_diagnostic('Updated message', event_type='item.updated')
                  + codex_diagnostic('Updated message'))
        events = sr.parse_codex_events(stream + EVENTS)
        self.assertEqual(events['diagnostics'], [CODEX_WARNING, 'Second message', 'Updated message'])
        self.assertEqual(sr.audit_codex(events), [])

    def test_codex_diagnostic_without_a_message_keeps_a_notice(self):
        for message in (None, '', '  ', 42):
            with self.subTest(message=message):
                events = sr.parse_codex_events(codex_diagnostic(message) + EVENTS)
                self.assertEqual(events['diagnostics'], ['error item has no message'])
                self.assertEqual(sr.audit_codex(events), [])
        event = {'type': 'item.completed', 'item': {'type': 'error', 'id': 'empty'}}
        events = sr.parse_codex_events(json.dumps(event) + '\n' + EVENTS)
        self.assertEqual(events['diagnostics'], ['error item has no message'])

    def test_recorded_events_pass(self):
        events = sr.parse_codex_events(EVENTS)
        self.assertEqual(sr.audit_codex(events), [])
        self.assertEqual(events['diagnostics'], [])
        self.assertEqual(events['usage']['input_tokens'], 196035)
        self.assertEqual(json.loads(events['last_message'])['findings'][0]['id'], 'NEW-1')

    def test_a_codex_exa_call_needs_the_opt_in(self):
        events = sr.parse_codex_events(EVENTS.replace('"server": "engram", "tool": "search_memory"',
                                                      '"server": "exa", "tool": "exa-web_fetch_exa"'))
        self.assertEqual(sr.audit_codex(events), ['mcp call exa/exa-web_fetch_exa'])
        self.assertEqual(sr.audit_codex(events, web=True), [])

    def test_engram_write_call_fails(self):
        events = sr.parse_codex_events(EVENTS.replace('search_memory', 'store_memory'))
        self.assertEqual(sr.audit_codex(events), ['mcp call engram/store_memory'])

    def test_a_disallowed_call_seen_only_on_completion_fails(self):
        completed_only = '\n'.join(line for line in EVENTS.replace('search_memory', 'store_memory').splitlines()
                                   if not ('item.started' in line and 'mcp_tool_call' in line))
        self.assertEqual(sr.audit_codex(sr.parse_codex_events(completed_only)), ['mcp call engram/store_memory'])

    def test_a_missing_trace_fails_the_audit(self):
        self.assertTrue(any('no turn.completed event' in v for v in sr.audit_codex(sr.parse_codex_events(''))))
        result_only = ''.join(json.dumps(e) + '\n' for e in CLAUDE_EVENTS if e['type'] == 'result')
        self.assertTrue(any('no init event' in v for v in sr.audit_claude(sr.parse_claude_events(result_only))))
        no_result = ''.join(json.dumps(e) + '\n' for e in CLAUDE_EVENTS if e['type'] != 'result')
        self.assertTrue(any('no result event' in v for v in sr.audit_claude(sr.parse_claude_events(no_result))))

    def test_unknown_item_type_and_unreadable_line_fail_closed(self):
        extra = json.dumps({'type': 'item.completed', 'item': {'id': 'x', 'type': 'file_change'}})
        violations = sr.audit_codex(sr.parse_codex_events(EVENTS + extra + '\nnot json\n'))
        self.assertIn('item type file_change', violations)
        self.assertIn('1 event lines could not be read', violations)

    def test_script_tool_items_pass_the_audit(self):
        for name, stream in (('exec', codex_script()), ('wait', codex_tool('wait'))):
            with self.subTest(tool=name):
                events = sr.parse_codex_events(stream + EVENTS)
                self.assertEqual(sr.audit_codex(events), [])
                self.assertEqual(json.loads(events['last_message']), REPORT)

    def test_a_script_tool_item_hides_no_other_violation(self):
        extra = json.dumps({'type': 'item.completed', 'item': {'id': 'x', 'type': 'file_change'}})
        stream = codex_script() + EVENTS.replace('search_memory', 'store_memory') + extra + '\nnot json\n'
        self.assertEqual(sr.audit_codex(sr.parse_codex_events(stream)),
                         ['mcp call engram/store_memory', 'item type file_change',
                          '1 event lines could not be read'])
        self.assertTrue(any('no turn.completed event' in v
                            for v in sr.audit_codex(sr.parse_codex_events(codex_script()))))

    def test_another_tool_item_fails_the_audit(self):
        for name in ('image_generation', 'Exec', 'exec ', 'fs.exec', 'wait_agent'):
            with self.subTest(tool=name):
                events = sr.parse_codex_events(codex_script() + codex_tool(name) + EVENTS)
                self.assertEqual(sr.audit_codex(events), [f'tool call {name}'])

    def test_a_refused_tool_seen_only_on_start_fails_the_audit(self):
        for stream, violation in ((codex_tool('sleep', event_type='item.started'), 'tool call sleep'),
                                  (codex_tool(event_type='item.started'), 'tool call with no tool name')):
            with self.subTest(violation=violation):
                self.assertEqual(sr.audit_codex(sr.parse_codex_events(stream + EVENTS)), [violation])

    def test_an_item_with_two_names_fails_for_the_refused_one(self):
        stream = codex_tool('sleep', event_type='item.started') + codex_tool('exec')
        self.assertEqual(sr.audit_codex(sr.parse_codex_events(stream + EVENTS)), ['tool call sleep'])

    def test_a_refused_tool_is_named_beside_another_violation(self):
        stream = codex_tool('sleep') + codex_tool(item_id='tool_1') + EVENTS.replace('search_memory', 'store_memory')
        self.assertEqual(sr.audit_codex(sr.parse_codex_events(stream)),
                         ['mcp call engram/store_memory', 'tool call sleep', 'tool call with no tool name'])

    def test_a_tool_item_with_no_name_fails_the_audit(self):
        for stream in (codex_tool(), codex_tool(''), codex_tool('  '), codex_tool(None), codex_tool(42),
                       codex_tool(['exec'])):
            with self.subTest(event=stream):
                self.assertEqual(sr.audit_codex(sr.parse_codex_events(stream + EVENTS)),
                                 ['tool call with no tool name'])

    def test_a_refused_tool_is_named_one_time(self):
        stream = (codex_tool('sleep', event_type='item.started') + codex_tool('sleep')
                  + codex_tool('sleep', item_id='tool_1') + codex_tool('image_generation', item_id='tool_2')
                  + codex_tool(item_id='tool_3') + codex_tool(item_id='tool_4'))
        self.assertEqual(sr.audit_codex(sr.parse_codex_events(stream + EVENTS)),
                         ['tool call image_generation', 'tool call sleep', 'tool call with no tool name'])


class WrapperHarness(unittest.TestCase):
    """Runs the wrapper end to end against the fake codex and claude in tests/fixtures/second-reader/bin."""

    def run_wrapper(self, extra_env=None, report=REPORT, events=EVENTS, args=(), reader='codex', claude_stream=None):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        tmp = Path(self.tmp.name)
        self.root = make_repo(tmp)
        self.state = tmp / 'state'
        (tmp / 'codex-home').mkdir()
        (tmp / 'codex-home/config.toml').write_text(USER_CONFIG.read_text())
        home = tmp / 'home'
        home.mkdir()
        (home / '.claude.json').write_text((FIXTURES / 'claude.json').read_text())
        (tmp / 'events.jsonl').write_text(events)
        (tmp / 'claude-events.jsonl').write_text(claude_stream or claude_events())
        (tmp / 'last.json').write_text(report if isinstance(report, str) else json.dumps(report))
        self.argv_log, self.brief_log, self.config_log = tmp / 'argv.log', tmp / 'brief.log', tmp / 'config.log'
        env = {'PATH': f'{FIXTURES / "bin"}{os.pathsep}{os.environ["PATH"]}', 'CODEX_HOME': str(tmp / 'codex-home'),
               'HOME': str(home), 'FAKE_CODEX_EVENTS': str(tmp / 'events.jsonl'),
               'FAKE_CODEX_LAST': str(tmp / 'last.json'), 'FAKE_CLAUDE_EVENTS': str(tmp / 'claude-events.jsonl'),
               'FAKE_CLAUDE_CONFIG_LOG': str(self.config_log), 'FAKE_ARGV_LOG': str(self.argv_log),
               'FAKE_BRIEF_LOG': str(self.brief_log), **(extra_env or {})}
        self.env = env
        self.directory = self.state / 'reviews/github.com/o/r/feat%2Fx'
        return self.cli('run', '--reader', reader, '--base', 'base', *args)

    def cli(self, command, *args):
        """Run one wrapper command in the test repository; the run state of run_wrapper carries over."""
        out = io.StringIO()
        with mock.patch.dict(os.environ, self.env), contextlib.chdir(self.root), contextlib.redirect_stdout(out):
            code = sr.main([command, '--state-dir', str(self.state), *args])
        return code, out.getvalue()

    def exec_calls(self):
        return sum(json.loads(line)[0] == 'exec' for line in self.argv_log.read_text().splitlines())

    def usage(self):
        return [json.loads(line) for line in (self.state / 'usage.jsonl').read_text().splitlines()]


class CodexRunTest(WrapperHarness):
    def test_warnings_do_not_bypass_failure_guards(self):
        unknown = json.dumps({'type': 'item.completed', 'item': {'id': 'action', 'type': 'file_change'}}) + '\n'
        no_completion = '\n'.join(line for line in EVENTS.splitlines() if 'turn.completed' not in line) + '\n'
        cases = (
            ('unknown action', EVENTS + unknown, REPORT, {}, 'audit failed: item type file_change'),
            ('disallowed call', EVENTS.replace('search_memory', 'store_memory'), REPORT, {},
             'audit failed: mcp call engram/store_memory'),
            ('unreadable line', EVENTS + 'not json\n', REPORT, {}, '1 event lines could not be read'),
            ('missing completion', no_completion, REPORT, {}, 'no turn.completed event'),
            ('invalid report', EVENTS, '{"status": "DONE"}', {}, 'invalid report'),
            ('nonzero exit', EVENTS, REPORT, {'FAKE_CODEX_EXIT': '1'}, 'reader exited 1'),
        )
        for name, events, reviewed, env, reason in cases:
            with self.subTest(case=name):
                code, out = self.run_wrapper(env, report=reviewed, events=codex_diagnostic() + events)
                self.assertEqual(code, sr.BLOCKED, out)
                self.assertIn(reason, out)
                self.assertFalse((self.directory / 'ledger.json').exists())
                raw = (self.directory / 'cycle-1.raw').read_text()
                self.assertEqual(self.directory.stat().st_mode & 0o777, 0o700)
                self.assertIn(CODEX_WARNING, raw)
                self.assertEqual(self.usage()[-1]['status'], 'BLOCKED')
                if name != 'invalid report':
                    saved = json.loads((self.directory / 'cycle-1.json').read_text())
                    self.assertEqual(saved['status'], 'BLOCKED')
                    self.assertIn(f'Codex diagnostic: {CODEX_WARNING}', saved['notes'])
                    self.assertTrue(all(f['audit_failed'] for f in saved['findings']))
                    for rendered in (out, (self.directory / 'cycle-1.md').read_text()):
                        self.assertIn(CODEX_WARNING, rendered)
                        self.assertIn(reason, rendered)

    def test_warning_and_audit_failure_leave_an_existing_ledger_unchanged(self):
        self.run_wrapper()
        self.cli('triage', 'SR-1', 'accepted', '--evidence', 'intentional')
        ledger = (self.directory / 'ledger.json').read_bytes()
        Path(self.env['FAKE_CODEX_EVENTS']).write_text(
            codex_diagnostic() + EVENTS.replace('search_memory', 'store_memory'))
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
        self.assertEqual(code, sr.BLOCKED, out)
        self.assertIn('audit failed: mcp call engram/store_memory', out)
        self.assertEqual((self.directory / 'ledger.json').read_bytes(), ledger)

    def test_script_tool_items_keep_the_status_and_the_ledger(self):
        for status in ('DONE', 'DONE_WITH_CONCERNS'):
            with self.subTest(status=status):
                code, out = self.run_wrapper(report=dict(REPORT, status=status),
                                             events=codex_script() + codex_tool('wait', item_id='tool_1') + EVENTS)
                self.assertEqual(code, sr.OK, out)
                self.assertNotIn('audit failed', out)
                self.assertEqual(json.loads((self.directory / 'cycle-1.json').read_text())['status'], status)
                ledger = json.loads((self.directory / 'ledger.json').read_text())
                self.assertEqual([c['cycle'] for c in ledger['cycles']], [1])
                self.assertEqual(list(ledger['findings']), ['SR-1'])

    def test_another_tool_item_blocks_the_review_and_keeps_the_ledger(self):
        cases = (('another tool', codex_script() + codex_tool('image_generation') + EVENTS,
                  'audit failed: tool call image_generation'),
                 ('a write call beside the script tool', codex_script() + EVENTS.replace('search_memory', 'store_memory'),
                  'audit failed: mcp call engram/store_memory'))
        for name, stream, reason in cases:
            with self.subTest(case=name):
                self.run_wrapper()
                self.cli('triage', 'SR-1', 'accepted', '--evidence', 'intentional')
                ledger = (self.directory / 'ledger.json').read_bytes()
                Path(self.env['FAKE_CODEX_EVENTS']).write_text(stream)
                code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
                self.assertEqual(code, sr.BLOCKED, out)
                self.assertIn(reason, out)
                self.assertEqual(json.loads((self.directory / 'cycle-2.json').read_text())['status'], 'BLOCKED')
                self.assertEqual((self.directory / 'ledger.json').read_bytes(), ledger)

    def test_warnings_preserve_unfinished_status_and_allow_retry(self):
        for status, expected_exit in (('BLOCKED', sr.BLOCKED), ('NEEDS_CONTEXT', sr.NEEDS_CONTEXT)):
            with self.subTest(status=status):
                code, out = self.run_wrapper(report=dict(REPORT, status=status), events=codex_diagnostic() + EVENTS)
                self.assertEqual(code, expected_exit, out)
                saved = json.loads((self.directory / 'cycle-1.json').read_text())
                self.assertEqual(saved['status'], status)
                self.assertIn(f'Codex diagnostic: {CODEX_WARNING}', saved['notes'])
                self.assertFalse((self.directory / 'ledger.json').exists())
                self.assertTrue((self.directory / 'cycle-1.raw').exists())
                Path(self.env['FAKE_CODEX_LAST']).write_text(json.dumps(REPORT))
                code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
                self.assertEqual(code, sr.OK, out)
                ledger = json.loads((self.directory / 'ledger.json').read_text())
                self.assertEqual([c['cycle'] for c in ledger['cycles']], [1])
                self.assertEqual(list(ledger['findings']), ['SR-1'])

    def test_warnings_preserve_status_findings_and_notes_in_all_reports(self):
        for status in ('DONE', 'DONE_WITH_CONCERNS'):
            with self.subTest(status=status):
                reader_notes = ['ENGRAM_UNAVAILABLE', 'CODEGRAPH_UNAVAILABLE', 'Reader note']
                findings = [] if status == 'DONE' else REPORT['findings']
                reviewed = dict(REPORT, status=status, notes=reader_notes, findings=findings)
                stream = (codex_diagnostic(event_type='item.started') + codex_diagnostic()
                          + codex_diagnostic('Another diagnostic\nwith details.', 'warning_1') + EVENTS)
                code, out = self.run_wrapper(report=reviewed, events=stream)
                self.assertEqual(code, sr.OK, out)
                saved = json.loads((self.directory / 'cycle-1.json').read_text())
                expected_notes = [f'Codex diagnostic: {CODEX_WARNING}',
                                  'Codex diagnostic: Another diagnostic\nwith details.', *reader_notes]
                self.assertEqual(saved['notes'], expected_notes)
                self.assertEqual(saved['status'], status)
                self.assertEqual(saved['verdict'], reviewed['verdict'])
                for rendered in (out, (self.directory / 'cycle-1.md').read_text()):
                    for note in expected_notes:
                        self.assertEqual(rendered.count(note), 1)
                expected_ids = [] if status == 'DONE' else ['SR-1']
                self.assertEqual([f['id'] for f in saved['findings']], expected_ids)
                ledger = json.loads((self.directory / 'ledger.json').read_text())
                self.assertEqual(list(ledger['findings']), expected_ids)
                self.assertEqual([c['status'] for c in ledger['cycles']], [status])
                self.assertFalse(any(f.get('audit_failed') for f in saved['findings']))
                self.assertEqual(git(self.root, 'status', '--porcelain'), '')

    def test_warning_review_supports_triage_and_the_next_cycle(self):
        code, out = self.run_wrapper(events=codex_diagnostic() + EVENTS)
        self.assertEqual(code, sr.OK, out)
        code, out = self.cli('triage', 'SR-1', 'accepted', '--evidence', 'intentional')
        self.assertEqual(code, sr.OK, out)
        ledger = json.loads((self.directory / 'ledger.json').read_text())
        self.assertEqual(ledger['findings']['SR-1']['disposition']['state'], 'accepted')
        Path(self.env['FAKE_CODEX_LAST']).write_text(json.dumps(report(status='DONE')))
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
        self.assertEqual(code, sr.OK, out)
        self.assertEqual(self.exec_calls(), 2)
        ledger = json.loads((self.directory / 'ledger.json').read_text())
        self.assertEqual([c['cycle'] for c in ledger['cycles']], [1, 2])
        self.assertEqual(list(ledger['findings']), ['SR-1'])

    def test_first_cycle_writes_ledger_and_cycle_files_outside_the_repo(self):
        code, out = self.run_wrapper()
        self.assertEqual(code, sr.OK, out)
        self.assertIn('SR-1', out)
        self.assertNotIn('NEW-1', out)
        for name in ('ledger.json', 'cycle-1.json', 'cycle-1.md'):
            self.assertTrue((self.directory / name).exists(), name)
        self.assertEqual(json.loads((self.directory / 'cycle-1.json').read_text())['findings'][0]['id'], 'SR-1')
        self.assertEqual(git(self.root, 'status', '--porcelain'), '')

    def test_brief_reaches_stdin_and_no_argument(self):
        with tempfile.TemporaryDirectory() as extra:
            focus = Path(extra) / 'focus.md'
            focus.write_text('UNIQUE-FOCUS-MARKER')
            code, out = self.run_wrapper(args=('--focus-file', str(focus)))
        self.assertEqual(code, sr.OK, out)
        self.assertIn('UNIQUE-FOCUS-MARKER', self.brief_log.read_text())
        self.assertNotIn('UNIQUE-FOCUS-MARKER', self.argv_log.read_text())

    def test_engram_write_call_blocks_and_marks_findings(self):
        code, out = self.run_wrapper(events=EVENTS.replace('search_memory', 'store_memory'))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('audit failed: mcp call engram/store_memory', out)
        saved = json.loads((self.directory / 'cycle-1.json').read_text())
        self.assertTrue(all(f['audit_failed'] for f in saved['findings']))

    def test_a_file_written_during_the_run_blocks(self):
        code, out = self.run_wrapper({'FAKE_CODEX_TOUCH': 'planted.txt'})
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('planted.txt', out)

    def test_invalid_report_keeps_raw_output(self):
        code, out = self.run_wrapper(report='{"status": "DONE"}')
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('invalid report', out)
        self.assertTrue((self.directory / 'cycle-1.raw').exists())
        self.assertFalse((self.directory / 'cycle-1.json').exists())

    def test_success_records_reported_usage(self):
        code, out = self.run_wrapper()
        self.assertEqual(code, sr.OK, out)
        [entry] = self.usage()
        self.assertEqual((entry['lane'], entry['status'], entry['usage']['output_tokens']),
                         ('codex', 'DONE_WITH_CONCERNS', 233))
        self.assertIn('usage: input 196035 tokens', out)

    def test_failed_run_is_recorded(self):
        code, out = self.run_wrapper(report='not json')
        self.assertEqual(code, sr.BLOCKED)
        [entry] = self.usage()
        self.assertEqual(entry['status'], 'BLOCKED')
        self.assertIn('invalid report', entry['reason'])

    def test_an_interrupted_run_is_recorded(self):
        def interrupting(argv, **kwargs):
            return FakeProcess(KeyboardInterrupt())
        self.run_wrapper()
        self.cli('triage', 'SR-1', 'accepted', '--evidence', 'by design')
        out = io.StringIO()
        with mock.patch.dict(os.environ, self.env), contextlib.chdir(self.root), contextlib.redirect_stdout(out), \
                mock.patch.object(sr.os, 'killpg'):
            code = sr.main(['run', '--reader', 'codex', '--base', 'base', '--state-dir', str(self.state)],
                           popen=interrupting)
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('interrupted', out.getvalue())
        self.assertTrue(self.usage()[-1]['reason'].startswith('interrupted'))

    def test_spent_budget_starts_no_reader(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        state = Path(holder.name)
        sr.record_usage(state, usage_entry(tokens=sr.CODEX_DAILY_TOKENS))
        code, out = self.run_wrapper(args=('--state-dir', str(state)))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('daily codex budget spent', out)
        self.assertFalse(any(json.loads(line)[0] == 'exec' for line in self.argv_log.read_text().splitlines()))

    def test_timeout_stops_the_reader_and_keeps_partial_output(self):
        code, out = self.run_wrapper({'FAKE_CODEX_BLOCK': '1'}, args=('--timeout', '0'))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('timeout after 0.0 s', out)
        self.assertTrue((self.directory / 'cycle-1.raw').exists())
        [entry] = self.usage()
        self.assertIn('timeout', entry['reason'])

    def test_each_disposition_is_recorded_and_shown(self):
        self.run_wrapper()
        for state, evidence in (('refuted', 'a.py has a test'), ('deferred', 'https://github.com/o/r/issues/1'),
                                ('accepted', 'intentional'), ('fixed', 'abc1234')):
            code, out = self.cli('triage', 'SR-1', state, '--evidence', evidence)
            self.assertEqual(code, sr.OK, out)
            self.assertIn(f'| SR-1 | 1 | major | {state} |', out)
        code, out = self.cli('show')
        self.assertIn('| SR-1 | 1 | major | fixed |', out)

    def test_triage_needs_a_known_id_and_evidence(self):
        self.run_wrapper()
        self.assertEqual(self.cli('triage', 'SR-9', 'fixed', '--evidence', 'abc')[0], sr.BLOCKED)
        self.assertEqual(self.cli('triage', 'SR-1', 'fixed', '--evidence', ' ')[0], sr.BLOCKED)

    def test_a_new_cycle_waits_for_triage(self):
        self.run_wrapper()
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
        self.assertEqual(code, sr.NEEDS_CONTEXT)
        self.assertIn('SR-1', out)
        self.assertEqual(self.exec_calls(), 1)

    def test_stats_counts_dispositions_and_hold_rate(self):
        self.run_wrapper(report=dict(REPORT, findings=[finding('NEW-1'), finding('NEW-2', evidence='b')]))
        self.cli('triage', 'SR-1', 'fixed', '--evidence', 'abc1234')
        self.cli('triage', 'SR-2', 'refuted', '--evidence', 'not true')
        code, out = self.cli('stats')
        self.assertIn('fixed 1, refuted 1', out)
        self.assertIn('hold rate 0.50', out)

    def test_a_stale_last_message_is_not_taken_for_a_new_report(self):
        self.run_wrapper(report='not json')
        (self.directory / 'cycle-1.last').write_text(json.dumps(REPORT))
        Path(self.env['FAKE_CODEX_EVENTS']).write_text('')
        del self.env['FAKE_CODEX_LAST']
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('invalid report', out)

    def test_audit_failure_keeps_the_raw_trace(self):
        code, out = self.run_wrapper(events=EVENTS.replace('search_memory', 'store_memory'))
        self.assertEqual(code, sr.BLOCKED)
        self.assertTrue((self.directory / 'cycle-1.raw').exists())
        self.assertIn('raw output:', out)

    def test_a_failing_git_snapshot_raises(self):
        def failing(argv, **kwargs):
            if 'status' in argv or 'diff' in argv:
                return subprocess.CompletedProcess(argv, 128, '' if kwargs.get('text') else b'', 'fatal: index')
            return subprocess.run(argv, **kwargs)
        self.run_wrapper()
        with self.assertRaisesRegex(sr.ReaderError, 'git (status|diff)'):
            sr.worktree_state(self.root, failing)

    def test_a_held_ledger_lock_refuses_a_second_run_and_triage(self):
        self.run_wrapper()
        with open(self.directory / 'ledger.lock', 'w') as handle:
            sr.fcntl.flock(handle, sr.fcntl.LOCK_EX)
            code, out = self.cli('triage', 'SR-1', 'fixed', '--evidence', 'abc')
            self.assertEqual(code, sr.BLOCKED)
            self.assertIn('holds this ledger', out)
            code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
            self.assertEqual(code, sr.BLOCKED)
            self.assertIn('holds this ledger', out)

    def test_an_early_ratify_cycle_ends_the_review(self):
        self.run_wrapper()
        self.cli('triage', 'SR-1', 'accepted', '--evidence', 'by design')
        Path(self.env['FAKE_CODEX_LAST']).write_text(json.dumps(
            report(ratification=[{'id': 'SR-1', 'answer': 'AGREE', 'reason': ''}], status='DONE')))
        self.assertEqual(self.cli('run', '--reader', 'codex', '--base', 'base', '--ratify')[0], sr.OK)
        calls = self.exec_calls()
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('ratify cycle', out)
        self.assertEqual(self.exec_calls(), calls)

    def test_a_reader_that_reports_blocked_leaves_the_cycle_open(self):
        self.run_wrapper()
        self.cli('triage', 'SR-1', 'accepted', '--evidence', 'by design')
        Path(self.env['FAKE_CODEX_LAST']).write_text(json.dumps(
            report(ratification=[{'id': 'SR-1', 'answer': 'AGREE', 'reason': ''}], status='BLOCKED')))
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base', '--ratify')
        self.assertEqual(code, sr.BLOCKED)
        self.assertTrue((self.directory / 'cycle-2.raw').exists())
        self.assertEqual(len(json.loads((self.directory / 'ledger.json').read_text())['cycles']), 1)
        Path(self.env['FAKE_CODEX_LAST']).write_text(json.dumps(
            report(ratification=[{'id': 'SR-1', 'answer': 'AGREE', 'reason': ''}], status='DONE')))
        self.assertEqual(self.cli('run', '--reader', 'codex', '--base', 'base', '--ratify')[0], sr.OK)

    def test_cycle_two_without_a_prior_state_blocks_and_keeps_the_ledger(self):
        self.run_wrapper()
        self.cli('triage', 'SR-1', 'fixed', '--evidence', 'abc1234')
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('prior table leaves out SR-1', out)
        self.assertTrue((self.directory / 'cycle-2.raw').exists())
        self.assertEqual(len(json.loads((self.directory / 'ledger.json').read_text())['cycles']), 1)

    def test_cycle_two_rechecks_and_the_brief_says_so(self):
        self.run_wrapper()
        self.cli('triage', 'SR-1', 'fixed', '--evidence', 'abc1234')
        (Path(self.env['FAKE_CODEX_LAST'])).write_text(json.dumps(
            report(prior=[{'id': 'SR-1', 'state': 'RESOLVED', 'evidence': 'a.py:1 is tested'}], status='DONE')))
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base', '--locked', str(FIXTURES / 'report.json'))
        self.assertEqual(code, sr.OK, out)
        self.assertIn('| SR-1 | RESOLVED |', out)
        self.assertIn('Mode: recheck', self.brief_log.read_text())

    def test_ratify_flag_and_fifth_cycle(self):
        self.run_wrapper()
        self.cli('triage', 'SR-1', 'accepted', '--evidence', 'by design')
        (Path(self.env['FAKE_CODEX_LAST'])).write_text(json.dumps(
            report(ratification=[{'id': 'SR-1', 'answer': 'AGREE', 'reason': ''}], status='DONE')))
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base', '--ratify')
        self.assertEqual(code, sr.OK, out)
        self.assertIn('Mode: ratify', self.brief_log.read_text())
        ledger = json.loads((self.directory / 'ledger.json').read_text())
        ledger['cycles'] += [dict(ledger['cycles'][-1], cycle=n) for n in (3, 4)]
        (self.directory / 'ledger.json').write_text(json.dumps(ledger))
        calls = self.exec_calls()
        code, out = self.cli('run', '--reader', 'codex', '--base', 'base')
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('ledger.json', out)
        self.assertEqual(self.exec_calls(), calls)

    def test_a_document_named_from_a_subdirectory_reaches_the_brief_from_the_root(self):
        self.run_wrapper()
        (self.root / 'docs').mkdir()
        (self.root / 'docs/plan.md').write_text('# plan\n')
        self.cli('triage', 'SR-1', 'accepted', '--evidence', 'by design')
        out = io.StringIO()
        with mock.patch.dict(os.environ, self.env), contextlib.chdir(self.root / 'docs'), \
                contextlib.redirect_stdout(out):
            code = sr.main(['run', '--reader', 'codex', '--doc', 'plan.md', '--base', 'base', '--state-dir', str(self.state)])
        self.assertIn('`docs/plan.md`', self.brief_log.read_text(), out.getvalue())
        self.cli('triage', 'SR-2', 'accepted', '--evidence', 'test fixture')
        with mock.patch.dict(os.environ, self.env), contextlib.chdir(self.root / 'docs'), \
                contextlib.redirect_stdout(io.StringIO()):
            code = sr.main(['run', '--reader', 'codex', '--doc', 'missing.md', '--base', 'base', '--state-dir', str(self.state)])
        self.assertEqual(code, sr.BLOCKED)

    def test_no_findings_is_done(self):
        code, out = self.run_wrapper(report=dict(REPORT, status='DONE', verdict='READY', findings=[]))
        self.assertEqual(code, sr.OK, out)
        self.assertIn('None.', out)


class ClaudeLaneTest(WrapperHarness):
    """The Claude lane end to end against the fake claude in tests/fixtures/second-reader/bin."""

    def run_claude(self, **kwargs):
        return self.run_wrapper(reader='claude', **kwargs)

    def test_report_cost_and_server_note(self):
        code, out = self.run_claude()
        self.assertEqual(code, sr.OK, out)
        self.assertIn('SR-1', out)
        self.assertIn('deepwiki server failed at start', out)
        self.assertIn('usage: 0.4200 USD reported by claude', out)
        [entry] = self.usage()
        self.assertEqual((entry['lane'], entry['cost_usd'], entry['model']), ('claude', 0.42, 'claude-opus-5-5'))

    def test_restricted_flags_and_schema_in_the_brief(self):
        self.run_claude()
        [argv] = [json.loads(line) for line in self.argv_log.read_text().splitlines() if '-p' in json.loads(line)]
        joined = ' '.join(argv)
        for flag in ('--restricted', '--agent second-reader', '--tools Read Grep Glob --allowedTools', '--strict-mcp-config',
                     '--output-format stream-json', '--max-budget-usd 5.0', '--effort high', '--max-turns 60'):
            self.assertIn(flag, joined)
        start = argv.index('--allowedTools') + 1
        approved = argv[start:argv.index('--strict-mcp-config')]
        self.assertEqual(sorted(approved), sorted(sr.claude_allowed()))
        self.assertFalse(any('store' in tool or 'web_fetch' in tool for tool in approved))
        agents = json.loads(argv[argv.index('--agents') + 1])
        self.assertIn('# Second reader', agents['second-reader']['prompt'])
        self.assertIn('## Output', self.brief_log.read_text())
        self.assertNotIn('## Output', joined)

    def test_the_operator_can_name_a_model_and_an_effort_in_both_lanes(self):
        code, out = self.run_claude(args=('--model', 'sonnet', '--effort', 'medium'))
        self.assertEqual(code, sr.OK, out)
        [argv] = [json.loads(line) for line in self.argv_log.read_text().splitlines() if '-p' in json.loads(line)]
        self.assertIn('--effort medium', ' '.join(argv))
        self.assertEqual(json.loads(argv[argv.index('--agents') + 1])['second-reader']['model'], 'sonnet')
        self.run_wrapper(args=('--model', 'model-x', '--effort', 'high'))
        [argv] = [json.loads(line) for line in self.argv_log.read_text().splitlines() if json.loads(line)[0] == 'exec']
        self.assertEqual(argv[argv.index('-m') + 1], 'model-x')
        self.assertIn('model_reasoning_effort="high"', argv)

    def test_mcp_config_is_private_allowlisted_and_removed(self):
        self.run_claude()
        config = json.loads(self.config_log.read_text())
        self.assertEqual(config['mode'], 0o600)
        self.assertEqual(config['servers'], ['codegraph', 'deepwiki', 'engram'])
        self.assertFalse(Path(config['path']).exists())

    def test_web_opt_in_reaches_the_agent_the_config_and_the_brief(self):
        code, out = self.run_claude()
        [argv] = [json.loads(line) for line in self.argv_log.read_text().splitlines() if '-p' in json.loads(line)]
        tools = json.loads(argv[argv.index('--agents') + 1])['second-reader']['tools']
        self.assertFalse(any('mcp__exa' in tool for tool in tools + argv))
        self.assertIn('Web access: off', self.brief_log.read_text())
        self.assertIn('web off', out)
        self.assertFalse(self.usage()[-1]['web'])
        code, out = self.run_claude(args=('--allow-web',))
        self.assertEqual(code, sr.OK, out)
        [argv] = [json.loads(line) for line in self.argv_log.read_text().splitlines() if '-p' in json.loads(line)]
        tools = json.loads(argv[argv.index('--agents') + 1])['second-reader']['tools']
        self.assertIn('mcp__exa__exa-web_fetch_exa', tools)
        self.assertIn('mcp__exa__exa-web_fetch_exa', argv)
        self.assertEqual(json.loads(self.config_log.read_text())['servers'], ['codegraph', 'deepwiki', 'engram', 'exa'])
        self.assertIn('Web access: on', self.brief_log.read_text())
        self.assertTrue(self.usage()[-1]['web'])

    def test_an_exa_call_without_the_opt_in_fails_the_audit(self):
        code, out = self.run_claude(claude_stream=claude_events(calls=['mcp__exa__exa-web_search_exa']))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('tool call mcp__exa__exa-web_search_exa', out)

    def test_disallowed_call_and_exposed_tool_block(self):
        code, out = self.run_claude(claude_stream=claude_events(calls=['Bash']))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('tool call Bash', out)
        code, out = self.run_claude(claude_stream=claude_events(tools=['Read', 'Write']))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('tool exposed Write', out)

    def test_budget_stop_keeps_the_partial_result(self):
        code, out = self.run_claude(claude_stream=claude_events(report_text='partial notes', subtype='error_max_budget_usd'))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('BLOCKED budget', out)
        self.assertTrue((self.directory / 'cycle-1.raw').exists())
        self.assertIn('budget', self.usage()[0]['reason'])

    def test_turn_cap_stop_blocks(self):
        code, out = self.run_claude(claude_stream=claude_events(report_text='', subtype='error_max_turns'))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('BLOCKED turns', out)

    def test_spent_daily_dollars_start_no_reader(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        sr.record_usage(holder.name, usage_entry('claude', cost=sr.CLAUDE_DAILY_USD))
        code, out = self.run_claude(args=('--state-dir', holder.name))
        self.assertEqual(code, sr.BLOCKED)
        self.assertIn('daily claude budget spent', out)
        calls = self.argv_log.read_text().splitlines() if self.argv_log.exists() else []
        self.assertFalse(any('-p' in json.loads(line) for line in calls))


class ClaudeUnitsTest(unittest.TestCase):
    def test_agent_template_tools_equal_the_allowlist(self):
        front = rendered_agent().split('---')[1]
        tools = next(line for line in front.splitlines() if line.startswith('tools:')).split(':', 1)[1]
        self.assertEqual(sorted(t.strip() for t in tools.split(',')), sorted(sr.claude_allowed(web=True)))

    def test_final_json_with_and_without_a_fence(self):
        self.assertEqual(json.loads(sr.final_json('text\n```json\n{"a": 1}\n```')), {'a': 1})
        self.assertEqual(json.loads(sr.final_json('the report: {"a": {"b": 2}}')), {'a': {'b': 2}})

    def test_preflight_blocks_on_an_unreadable_login_status(self):
        for body in ('Welcome banner, not JSON', '[]', ''):
            with self.subTest(body=body), tempfile.TemporaryDirectory() as tmp:
                agent = Path(tmp) / 'agent.md'
                agent.write_text(rendered_agent())
                status = lambda argv, **kw: subprocess.CompletedProcess(argv, 0, body, '')
                lines = []
                code = sr.preflight('claude', Path(tmp), tmp, None, run=status, which=lambda n: '/bin/' + n,
                                    out=lines.append, agent_file=agent, claude_json=FIXTURES / 'claude.json')
                self.assertEqual(code, sr.BLOCKED)
                self.assertTrue(any(line.startswith('login: BLOCKED') for line in lines), lines)

    def test_preflight_names_a_logged_out_claude(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = Path(tmp) / 'agent.md'
            agent.write_text(rendered_agent())
            logged_out = lambda argv, **kw: subprocess.CompletedProcess(argv, 0, '{"loggedIn": false}', '')
            lines = []
            code = sr.preflight('claude', Path(tmp), tmp, None, run=logged_out, which=lambda n: '/bin/' + n,
                                out=lines.append, agent_file=agent, claude_json=FIXTURES / 'claude.json')
        self.assertEqual(code, sr.BLOCKED)
        self.assertTrue(any(line.startswith('login: BLOCKED') for line in lines), lines)
        self.assertTrue(any("absent ['context7']" in line for line in lines), lines)


if __name__ == '__main__':
    unittest.main()
