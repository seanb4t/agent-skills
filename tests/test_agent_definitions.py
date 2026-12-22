"""Each agent is defined once in agents/agents.yaml, and scripts/render_agents.py writes both agent files from it."""
import importlib.util
from pathlib import Path
import tomllib
import unittest

import yaml

ROOT = Path(__file__).parents[1]
DATA = ROOT / 'agents/agents.yaml'
BODIES = ROOT / 'agents/bodies'
spec = importlib.util.spec_from_file_location('render_agents', ROOT / 'scripts/render_agents.py')
render = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render)
CLAUDE_ONLY = {'tools', 'skills', 'maxTurns', 'color', 'effort', 'omitClaudeMd', 'hooks'}
CODEX_ONLY = {'sandbox_mode', 'features', 'model_reasoning_effort', 'developer_instructions'}


def agents():
    return yaml.safe_load(DATA.read_text())['agents']


def claude(name):
    _, front, body = (render.CLAUDE_DIR / f'{name}.md').read_text().split('---\n', 2)
    return yaml.safe_load(front), body.removeprefix('\n')


def codex(name):
    return tomllib.loads((render.CODEX_DIR / f'{name}.toml').read_text())


class DataTests(unittest.TestCase):
    def test_each_block_holds_only_keys_the_generator_writes(self):
        for name, entry in agents().items():
            with self.subTest(agent=name):
                self.assertLessEqual(set(entry), render.ENTRY_KEYS)
                self.assertLessEqual(set(entry.get('claude', {})), set(render.CLAUDE_KEYS))
                self.assertLessEqual(set(entry.get('codex', {})), set(render.CODEX_KEYS))
                self.assertTrue((BODIES / entry['body']).is_file())
                if 'shared' in entry:
                    self.assertTrue((BODIES / entry['shared']).is_file())

    def test_the_numbers_of_agent_files(self):
        shared = {'devops-code-reviewer', 'osr-plan-approach', 'osr-plan-edges', 'osr-plan-fit', 'osr-verify',
                  'pr-triage', 'review-impact', 'review-lint', 'review-scope', 'second-reader'}
        claude_only = {'explore-arbiter', 'explore-debater', 'fable-security-reviewer'}
        expected = {render.CLAUDE_DIR / f'{name}.md' for name in shared | claude_only}
        expected.update(render.CODEX_DIR / f'{name}.toml' for name in shared)
        self.assertEqual(set(render.expected(render.load())), expected)

    def test_one_description_change_reaches_both_files(self):
        data = agents()
        description = 'Compare the changed files with the requested scope.'
        data['review-scope']['description'] = description
        files = render.expected(self.load(data))
        front = files[render.CLAUDE_DIR / 'review-scope.md'].split('---\n', 2)[1]
        self.assertEqual(yaml.safe_load(front)['description'], description)
        self.assertEqual(tomllib.loads(files[render.CODEX_DIR / 'review-scope.toml'])['description'], description)

    def test_a_key_that_the_generator_does_not_know_is_refused(self):
        for block in ('claude', 'codex'):
            with self.subTest(block=block), self.assertRaisesRegex(render.DataError, "review-lint: the keys \\['hooks'\\]"):
                data = agents()
                data['review-lint'][block]['hooks'] = {}
                self.load(data)

    def test_an_entry_with_no_block_is_refused(self):
        data = agents()
        del data['review-lint']['claude'], data['review-lint']['codex']
        with self.assertRaisesRegex(render.DataError, 'review-lint: the entry has no claude block and no codex block'):
            self.load(data)

    def test_a_body_that_is_missing_is_refused(self):
        data = agents()
        data['review-lint']['body'] = 'no-such-body.md'
        with self.assertRaisesRegex(render.DataError, 'review-lint: .*no-such-body.md cannot be read'):
            self.load(data)

    def load(self, data):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'agents.yaml'
            path.write_text(yaml.safe_dump({'agents': data}))
            return render.load(path, BODIES)


class GeneratedFileTests(unittest.TestCase):
    def test_the_agent_files_are_current(self):
        """It fails when an agent entry or a body changes and render_agents.py did not run."""
        self.assertEqual(render.differences(render.expected(render.load())), [])

    def test_a_stale_file_a_missing_file_and_an_extra_file_are_named(self):
        files = render.expected(render.load())
        lint = render.CLAUDE_DIR / 'review-lint.md'
        files[lint] += 'one more line\n'
        del files[render.CODEX_DIR / 'review-lint.toml']
        files[render.CLAUDE_DIR / 'ghost.md'] = 'a file with no copy on the disk\n'
        self.assertEqual(render.differences(files), ['missing: plugins/sb-agent-skills/agents/ghost.md',
                                                     'stale: plugins/sb-agent-skills/agents/review-lint.md',
                                                     'extra: plugins/sb-agent-skills/codex-agents/review-lint.toml'])

    def test_pairs_carry_the_same_name_description_and_body(self):
        for name, entry in agents().items():
            if 'claude' not in entry or 'codex' not in entry:
                continue
            with self.subTest(agent=name):
                front, body = claude(name)
                other = codex(name)
                self.assertEqual((front['name'], other['name']), (name, name))
                self.assertEqual((front['description'], other['description']), (entry['description'],) * 2)
                self.assertEqual(body.rstrip('\n'), other['developer_instructions'].rstrip('\n'))

    def test_codex_reviewers_share_the_turn_budget(self):
        entries = render.load()
        roles = {'osr-plan-approach', 'osr-plan-fit', 'osr-plan-edges', 'osr-verify'}
        self.assertEqual({p.stem for p in render.CODEX_DIR.glob('osr-*.toml')}, roles)
        for name in roles:
            role = codex(name)
            self.assertEqual((role['model'], role['model_reasoning_effort']), ('gpt-6.2-sol', 'medium'))
            self.assertNotIn('sandbox_mode', role)
            for turns in (60, 90):
                entry = entries[name]
                entry['claude']['maxTurns'] = turns
                body = tomllib.loads(render.codex_file(name, entry))['developer_instructions']
                self.assertEqual(body, render.claude_file(name, entry).split('---\n\n', 1)[1])
                self.assertTrue(body.endswith(f'Your turn limit is {turns}. Your stop turn is {turns - 15}.\n'))
        self.assertEqual(codex('review-scope')['developer_instructions'], entries['review-scope']['body_text'])

    def test_each_file_holds_only_its_own_settings(self):
        for name, entry in agents().items():
            with self.subTest(agent=name):
                if 'claude' in entry:
                    self.assertEqual(set(claude(name)[0]) & CODEX_ONLY, set())
                if 'codex' in entry:
                    self.assertEqual(set(codex(name)) & CLAUDE_ONLY, set())

    def test_claude_settings_come_from_the_block(self):
        for name, entry in agents().items():
            if 'claude' not in entry:
                continue
            with self.subTest(agent=name):
                front, _ = claude(name)
                block = entry['claude']
                if 'tools' in block:
                    self.assertEqual([tool.strip() for tool in front['tools'].split(',')], block['tools'])
                self.assertNotIn('hooks', front)
                for key in set(render.CLAUDE_KEYS) - {'tools'}:
                    self.assertEqual(front.get(key), block.get(key), key)

    def test_codex_settings_come_from_the_block(self):
        for name, entry in agents().items():
            if 'codex' not in entry:
                continue
            with self.subTest(agent=name):
                other = codex(name)
                for key in render.CODEX_KEYS:
                    self.assertEqual(other.get(key), entry['codex'].get(key), key)

    def test_an_agent_with_a_shared_file_states_its_turn_limit_and_its_stop_turn(self):
        for name, entry in agents().items():
            if 'shared' not in entry:
                continue
            with self.subTest(agent=name):
                turns = entry['claude']['maxTurns']
                self.assertTrue(claude(name)[1].endswith(
                    f'\n\nYour turn limit is {turns}. Your stop turn is {turns - render.STOP_MARGIN}.\n'))


if __name__ == '__main__':
    unittest.main()
