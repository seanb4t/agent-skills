"""The hook files of the plugin: their commands and matchers, and the interpreter that a hook starts."""
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).parents[1]
PLUGIN = ROOT / 'plugins/sb-agent-skills'
SKILLS = 'skills'
RUN = ('env -u VIRTUAL_ENV -u CONDA_PREFIX -u UV_PYTHON uv run --quiet --directory "${CLAUDE_PLUGIN_ROOT}" '
       '--script "${CLAUDE_PLUGIN_ROOT}/')
GATE = f'{SKILLS}/evidence-contract/scripts/evidence_gate.py'
RESUME = f'{SKILLS}/pickup/scripts/resume_line.py'
SETUP = f'{SKILLS}/openspec-review/scripts/openspec_review_setup.py'
REVIEW_GATE = f'{SKILLS}/openspec-review/scripts/openspec_review_gate.py'
PREPARE = 'hooks/prepare_environments.py'
LAUNCHER = 'scripts/run-script'
GATED = 'review-scope|review-impact|review-lint|pr-triage'
# (event, matcher, [script and arguments of each command, in order]) for each hook group of a hook file.
EXPECTED = {
    'claude': [
        ('SessionStart', '^(startup|clear)$', [f'{RESUME} --harness claude', f'{SETUP} hint --harness claude']),
        ('SessionStart', '^(startup|resume)$', [PREPARE]),
        ('PreToolUse', 'SubagentHandback', [f'{GATE} handback']),
        ('PreToolUse', 'Bash', [f'{SKILLS}/grepping/hooks/rg-guard', f'{REVIEW_GATE} --harness claude']),
        ('PostToolUse', 'Bash', [f'{SKILLS}/grepping/hooks/nudge-rg-failure']),
        ('SubagentStop', f'^sb-agent-skills:({GATED})$', [f'{GATE} hook --harness claude']),
    ],
    'codex': [
        ('SessionStart', '^(startup|clear)$', [f'{RESUME} --harness codex']),
        ('SessionStart', '^(startup|resume)$', [PREPARE]),
        ('PreToolUse', '^Bash$', [f'{SKILLS}/grepping/hooks/rg-guard', f'{REVIEW_GATE} --harness codex']),
        ('SubagentStop', f'^({GATED})$', [f'{GATE} hook --harness codex']),
    ],
}
METADATA = '# /// script'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def groups(harness):
    """(event, matcher, [command of each hook]) for each group of the hook file of HARNESS."""
    hooks = json.loads((PLUGIN / f'hooks/{harness}.json').read_text())['hooks']
    return [(event, group['matcher'], [hook['command'] for hook in group['hooks']])
            for event, found in hooks.items() for group in found]


def commands():
    return [command for harness in EXPECTED for _, _, found in groups(harness) for command in found]


def script_of(command):
    """The path inside the plugin of the script that COMMAND starts."""
    return command.removeprefix(RUN).partition('"')[0]


class HookFileTests(unittest.TestCase):
    def test_each_hook_file_holds_the_expected_commands_and_matchers(self):
        for harness, expected in EXPECTED.items():
            with self.subTest(harness=harness):
                self.assertEqual(groups(harness), [(event, matcher, [f'{RUN}{script.partition(" ")[0]}"'
                                                                      + ''.join(f' {word}' for word in script.split(' ')[1:])
                                                                      for script in scripts])
                                                   for event, matcher, scripts in expected])

    def test_each_command_starts_with_the_hook_command_and_names_a_file_of_the_plugin(self):
        for command in commands():
            with self.subTest(command=command):
                self.assertTrue(command.startswith(RUN), command)
                self.assertTrue((PLUGIN / script_of(command)).is_file(), script_of(command))

    def test_each_hook_is_a_command_with_a_time_limit(self):
        for harness in EXPECTED:
            hooks = json.loads((PLUGIN / f'hooks/{harness}.json').read_text())['hooks']
            for event, found in hooks.items():
                for hook in (hook for group in found for hook in group['hooks']):
                    with self.subTest(harness=harness, event=event):
                        self.assertEqual(hook['type'], 'command')
                        self.assertLessEqual(hook['timeout'], 120 if PREPARE in hook['command'] else 10)

    def test_each_manifest_names_its_hook_file(self):
        for harness in EXPECTED:
            manifest = json.loads((PLUGIN / f'.{harness}-plugin/plugin.json').read_text())
            self.assertEqual(manifest['hooks'], f'./hooks/{harness}.json')
        self.assertEqual(json.loads((PLUGIN / '.codex-plugin/plugin.json').read_text())['skills'], './skills/')

    def test_the_gate_matchers_name_exactly_the_gated_agents(self):
        gate = load('evidence_gate', PLUGIN / GATE)
        self.assertEqual(set(gate.PREFIX), set(GATED.split('|')))
        for harness, prefix in (('claude', 'sb-agent-skills:'), ('codex', '')):
            matcher, = (matcher for event, matcher, _ in groups(harness) if event == 'SubagentStop')
            with self.subTest(harness=harness):
                for agent in gate.PREFIX:
                    self.assertRegex(f'{prefix}{agent}', matcher)
                self.assertNotRegex(f'{prefix}second-reader', matcher)
                self.assertNotRegex(f'{"" if prefix else "sb-agent-skills:"}review-lint', matcher)
                self.assertNotRegex('sb:review-lint', matcher)

    def test_the_checker_limit_of_the_gate_is_inside_the_hook_timeout(self):
        gate = load('evidence_gate', PLUGIN / GATE)
        hooks = json.loads((PLUGIN / 'hooks/claude.json').read_text())['hooks']
        timeout, = (hook['timeout'] for group in hooks['PreToolUse'] if group['matcher'] == 'SubagentHandback'
                    for hook in group['hooks'])
        self.assertLessEqual(gate.CHECK_LIMIT + 1, timeout - 1)

    def test_the_review_gate_follows_the_rg_guard_and_the_hint_follows_the_resume_line(self):
        by_matcher = {(event, matcher): found for event, matcher, found in groups('claude')}
        self.assertEqual([script_of(c).rpartition('/')[2] for c in by_matcher[('PreToolUse', 'Bash')]],
                         ['rg-guard', 'openspec_review_gate.py'])
        self.assertEqual([script_of(c).rpartition('/')[2] for c in by_matcher[('SessionStart', '^(startup|clear)$')]],
                         ['resume_line.py', 'openspec_review_setup.py'])

    def test_the_shell_hooks_of_codex_are_the_shell_hooks_of_claude_code(self):
        shell = {harness: [(matcher, found) for event, matcher, found in groups(harness)
                           if event == 'PreToolUse' and re.search(matcher, 'Bash')] for harness in EXPECTED}
        (_, claude), = shell['claude']
        (matcher, codex), = shell['codex']
        self.assertNotRegex('BashOutput', matcher)
        self.assertEqual(codex, [command.replace('--harness claude', '--harness codex') for command in claude])
        self.assertEqual(codex[0], claude[0])


class ScriptTests(unittest.TestCase):
    """Each script that uv starts holds an inline metadata block, so that uv keeps an environment for it."""

    def started(self):
        """The scripts that a hook command, a skill text or an agent text starts, as paths inside the plugin."""
        found = {script_of(command) for command in commands()}
        for text_file in [*PLUGIN.glob('skills/*/SKILL.md'), *PLUGIN.glob('agents/*.md')]:
            text = text_file.read_text()
            skill = text_file.parent.relative_to(PLUGIN)
            names = re.findall(r'\$(?:skill_dir|\{CLAUDE_SKILL_DIR\})/scripts/([\w.-]+\.py)', text)
            found.update(f'{skill}/scripts/{name}' for name in names)
            found.update(re.findall(r'\$(?:plugin_root|\{CLAUDE_PLUGIN_ROOT\})/(skills/[\w-]+/scripts/[\w.-]+\.py)', text))
        return sorted(found)

    def test_each_script_that_a_hook_or_a_text_starts_holds_a_metadata_block(self):
        started = self.started()
        self.assertGreaterEqual(len(started), 12, started)
        for script in started:
            with self.subTest(script=script):
                self.assertTrue((PLUGIN / script).is_file())
                self.assertIn(METADATA, (PLUGIN / script).read_text().splitlines()[:8])

    def test_each_text_starts_a_script_through_the_launcher(self):
        for text_file in [*PLUGIN.glob('skills/**/*.md'), *PLUGIN.glob('agents/*.md'), *PLUGIN.glob('codex-agents/*.toml')]:
            with self.subTest(text=str(text_file.relative_to(PLUGIN))):
                self.assertNotRegex(text_file.read_text(), r'uv run (--script )?["$]')
                # A line that starts with the path of a script starts it through its `uv run` shebang.
                self.assertNotRegex(text_file.read_text(),
                                    r'(?m)^"?\$(?:skill_dir|plugin_root|\{CLAUDE_(?:SKILL_DIR|PLUGIN_ROOT)\})/[\w/-]+\.py')

    def test_the_prepare_hook_finds_each_script_that_a_hook_or_a_text_starts(self):
        prepare = load('prepare_environments', PLUGIN / PREPARE)
        found = {str(path.relative_to(PLUGIN)) for path in prepare.scripts(PLUGIN)}
        self.assertLessEqual(set(self.started()), found)
        self.assertFalse({'skills/grepping/hooks/rg_hooklib.py', 'skills/pr-triage/scripts/worktrees.py'} & found)

    def test_a_script_that_uv_cannot_prepare_is_named_and_the_hook_exits_0(self):
        prepare = load('prepare_environments', PLUGIN / PREPARE)

        def refused(argv, **more):
            return subprocess.CompletedProcess(argv, 2, '', 'error: no interpreter\n')

        self.assertEqual(prepare.prepare(PLUGIN / RESUME, PLUGIN, run=refused), 'error: no interpreter')

        def missing(argv, **more):
            raise FileNotFoundError('uv')

        self.assertEqual(prepare.prepare(PLUGIN / RESUME, PLUGIN, run=missing), 'FileNotFoundError')

    def test_the_limit_of_the_prepare_hook_is_inside_the_hook_timeout(self):
        prepare = load('prepare_environments', PLUGIN / PREPARE)
        for harness in EXPECTED:
            hooks = json.loads((PLUGIN / f'hooks/{harness}.json').read_text())['hooks']
            timeout, = (hook['timeout'] for group in hooks['SessionStart'] for hook in group['hooks']
                        if PREPARE in hook['command'])
            with self.subTest(harness=harness):
                self.assertLessEqual(prepare.LIMIT + 10, timeout)

    def test_all_scripts_share_one_limit_and_a_script_with_no_time_left_is_named(self):
        prepare = load('prepare_environments', PLUGIN / PREPARE)
        limits = []

        def recorded(argv, **more):
            limits.append(more['timeout'])
            return subprocess.CompletedProcess(argv, 0, '', '')

        self.assertIsNone(prepare.prepare(PLUGIN / RESUME, PLUGIN, run=recorded, seconds=7))
        self.assertEqual(prepare.prepare(PLUGIN / RESUME, PLUGIN, run=recorded, seconds=0), 'no time left')
        self.assertEqual(limits, [7])
        times = iter([0, prepare.LIMIT + 1])
        with mock.patch.object(prepare, 'scripts', return_value=[PLUGIN / RESUME]), \
                mock.patch.object(prepare, 'ROOT', PLUGIN), mock.patch('sys.stderr') as stderr:
            self.assertEqual(prepare.main(clock=lambda: next(times)), 0)
        self.assertIn(f'prepare_environments: {RESUME}: no time left', ''.join(call.args[0] for call in stderr.write.call_args_list))

    def test_the_prepare_hook_starts_uv_from_the_plugin_root_without_the_interpreter_variables(self):
        prepare = load('prepare_environments', PLUGIN / PREPARE)
        calls = []

        def recorded(argv, **more):
            calls.append((argv, more['env']))
            return subprocess.CompletedProcess(argv, 0, '', '')

        names = {name: '/somewhere' for name in ('VIRTUAL_ENV', 'CONDA_PREFIX', 'UV_PYTHON')}
        with mock.patch.dict(os.environ, names):
            self.assertIsNone(prepare.prepare(PLUGIN / RESUME, PLUGIN, run=recorded))
        (argv, env), = calls
        self.assertEqual(argv, ['uv', 'sync', '--quiet', '--directory', str(PLUGIN), '--script', str(PLUGIN / RESUME)])
        self.assertFalse(set(names) & set(env))

    def test_each_script_with_a_dependency_has_a_lock_file_and_the_prepare_hook_holds_it_to_that(self):
        prepare = load('prepare_environments', PLUGIN / PREPARE)
        scripts = {path: Path(f'{path}.lock').is_file() for path in prepare.scripts(PLUGIN)}
        for path, locked in scripts.items():
            with self.subTest(script=path.name):
                self.assertEqual(locked, bool(re.search(r'(?m)^# dependencies = \[(?!\])', path.read_text())))
        calls = []
        prepare.prepare(next(path for path, locked in scripts.items() if locked), PLUGIN,
                        run=lambda argv, **more: calls.append(argv) or subprocess.CompletedProcess(argv, 0, '', ''))
        self.assertIn('--locked', calls[0])


@unittest.skipUnless(shutil.which('uv'), 'uv is required')
class InterpreterTests(unittest.TestCase):
    """A hook command and a prepared script never start an interpreter that the session directory or a
    variable names. The interpreter of these tests writes a marker file when it starts."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        home = self.tmp / 'home'
        home.mkdir()
        # A hook starts with the environment of the agent, not with the virtual environment of the test runner.
        self.env = {key: value for key, value in os.environ.items()
                    if key not in ('VIRTUAL_ENV', 'CONDA_PREFIX', 'UV_PYTHON', 'UV_PROJECT_ENVIRONMENT')}
        self.env.update(HOME=str(home), XDG_CACHE_HOME=str(self.tmp / 'cache'), UV_CACHE_DIR=str(self.tmp / 'uv-cache'),
                        CLAUDE_PLUGIN_ROOT=str(PLUGIN))
        self.marker = self.tmp / 'ran'

    def hostile(self, directory):
        """Make a virtual environment in DIRECTORY whose interpreter writes the marker when it starts."""
        directory.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['uv', 'venv', '--quiet', '--python', sys.executable, str(directory)], check=True,
                       capture_output=True, env=self.env, timeout=300)
        site, = directory.glob('lib/python*/site-packages')
        # A .pth file, because the sitecustomize module of a system Python hides one in a virtual environment.
        (site / 'marker.pth').write_text(f"import builtins; builtins.open({str(self.marker)!r}, 'w').close()\n")
        check = subprocess.run([str(directory / 'bin/python'), '-c', 'pass'], capture_output=True, env=self.env)
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertTrue(self.marker.exists(), 'the interpreter of the test does not write its marker')
        self.marker.unlink()

    def project(self):
        project = self.tmp / 'project'
        project.mkdir()
        (project / 'pyproject.toml').write_text('[project]\nname = "x"\nversion = "0"\n')
        self.hostile(project / '.venv')
        return project

    def run_command(self, command, cwd, **env):
        event = json.dumps({'hook_event_name': 'PreToolUse', 'tool_name': 'Bash', 'tool_input': {'command': 'rg -rn x'},
                            'session_id': 's', 'source': 'startup', 'cwd': str(cwd)})
        return subprocess.run(['/bin/sh', '-c', command], input=event, capture_output=True, text=True, cwd=cwd,
                              timeout=300, env={**self.env, **env})

    def hook_commands(self):
        """Each hook command but the prepare hook, which starts no script of its own choice."""
        return sorted({command for command in commands() if PREPARE not in command})

    def test_no_hook_command_starts_an_interpreter_of_the_session_directory(self):
        project = self.project()
        for command in self.hook_commands():
            with self.subTest(command=script_of(command)):
                result = self.run_command(command, project)
                self.assertFalse(self.marker.exists(), 'the hook started the interpreter of the session directory')
                self.assertNotIn('Traceback', result.stderr)
        guard, = (command for command in self.hook_commands() if command.endswith('rg-guard"'))
        answer = json.loads(self.run_command(guard, project).stdout)
        self.assertEqual(answer['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_no_hook_command_starts_an_interpreter_that_a_variable_names(self):
        self.hostile(self.tmp / 'named')
        project = self.tmp / 'plain'
        project.mkdir()
        for command in self.hook_commands():
            with self.subTest(command=script_of(command)):
                self.run_command(command, project, VIRTUAL_ENV=str(self.tmp / 'named'), CONDA_PREFIX=str(self.tmp / 'named'),
                                 UV_PYTHON=str(self.tmp / 'named/bin/python'))
                self.assertFalse(self.marker.exists(), 'the hook started the interpreter that a variable names')

    def test_a_prepared_script_starts_no_interpreter_of_the_session_directory(self):
        plugin = self.tmp / 'plugin'
        (plugin / 'hooks').mkdir(parents=True)
        (plugin / 'skills/x/scripts').mkdir(parents=True)
        shutil.copy(PLUGIN / PREPARE, plugin / PREPARE)
        script = plugin / 'skills/x/scripts/x.py'
        script.write_text('# /// script\n# requires-python = ">=3.11"\n# dependencies = []\n# ///\nprint("x ran")\n')
        project = self.project()
        prepare, = {command for command in commands() if PREPARE in command}
        prepared = self.run_command(prepare, project, CLAUDE_PLUGIN_ROOT=str(plugin))
        self.assertEqual((prepared.returncode, prepared.stdout, prepared.stderr), (0, '', ''))
        self.assertFalse(self.marker.exists(), 'the prepare hook started the interpreter of the session directory')
        result = subprocess.run(['uv', 'run', '--quiet', '--script', str(script)], capture_output=True, text=True,
                                cwd=project, timeout=300, env=self.env)
        self.assertEqual((result.returncode, result.stdout), (0, 'x ran\n'), result.stderr)
        self.assertFalse(self.marker.exists(), 'the prepared script started the interpreter of the session directory')

    def test_the_launcher_starts_no_interpreter_that_the_session_directory_or_a_variable_names(self):
        plugin = self.tmp / 'plugin'
        (plugin / 'scripts').mkdir(parents=True)
        shutil.copy(PLUGIN / LAUNCHER, plugin / LAUNCHER)
        script = plugin / 'x.py'
        script.write_text('# /// script\n# requires-python = ">=3.11"\n# dependencies = []\n# ///\n'
                          'import os, sys\nprint(os.getcwd(), sys.argv[1:], sys.stdin.read())\nsys.exit(3)\n')
        project = self.project()
        named = {'VIRTUAL_ENV': str(project / '.venv'), 'UV_PYTHON': str(project / '.venv/bin/python')}
        result = subprocess.run([str(plugin / LAUNCHER), str(script), 'a b', '--quiet'], capture_output=True, text=True,
                                input='in', cwd=project, timeout=300, env={**self.env, **named})
        self.assertFalse(self.marker.exists(), 'the launcher started the interpreter of the session directory')
        self.assertEqual((result.returncode, result.stdout), (3, f"{project} ['a b', '--quiet'] in\n"), result.stderr)
        missing = subprocess.run([str(plugin / LAUNCHER)], capture_output=True, text=True, env=self.env)
        self.assertEqual((missing.returncode, missing.stdout), (2, ''))
        self.assertIn('usage', missing.stderr)


if __name__ == '__main__':
    unittest.main()
