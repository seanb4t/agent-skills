import importlib.util
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

import yaml

ROOT = Path(__file__).parents[1]
# name: (Claude model, effort, maxTurns, Codex model, Codex effort)
AGENTS = {
    'review-lint': ('haiku', 'low', 15, 'gpt-6-luna', 'low'),
    'review-scope': ('opus', 'high', 40, 'gpt-6.1-sol', 'high'),
    'review-impact': ('opus', 'high', 80, 'gpt-6.1-sol', 'high'),
    'pr-triage': ('opus', 'high', 40, 'gpt-6.1-sol', 'high'),
}
EDIT_TOOLS = {'Edit', 'Write', 'NotebookEdit', 'Agent'}
TRIAGE_TOOLS = {'Read', 'Grep', 'Glob',
                *(f'mcp__codegraph__codegraph_{tool}'
                  for tool in ('explore', 'search', 'node', 'callers', 'callees', 'impact', 'files', 'status')),
                *(f'mcp__engram__{tool}'
                  for tool in ('search_memory', 'list_memory', 'get_memory', 'list_rules', 'list_tags',
                               'search_discovery', 'related_memories', 'list_scheduled'))}


class SuiteAgentTemplateTests(unittest.TestCase):
    def lenses(self):
        return [name for name in yaml.safe_load((ROOT / 'agents/agents.yaml').read_text())['agents'] if name.startswith('osr-')]

    def claude(self, name):
        text = (ROOT / f'plugins/sb-agent-skills/agents/{name}.md').read_text()
        _, front, body = text.split('---\n', 2)
        return yaml.safe_load(front), body

    def codex(self, name):
        return tomllib.loads((ROOT / f'plugins/sb-agent-skills/codex-agents/{name}.toml').read_text())

    def test_claude_agents_carry_no_gate_and_no_edit_tools(self):
        for name, (model, effort, turns, _, _) in AGENTS.items():
            with self.subTest(name):
                front, _ = self.claude(name)
                self.assertEqual((front['name'], front['model'], front['effort'], front['maxTurns']),
                                 (name, model, effort, turns))
                tools = {tool.strip() for tool in front['tools'].split(',')}
                self.assertFalse(tools & EDIT_TOOLS, tools & EDIT_TOOLS)
                self.assertEqual(front['skills'], ['sb-agent-skills:house-rules', 'sb-agent-skills:evidence-contract'])
                self.assertNotIn('hooks', front)

    def test_each_lens_file_states_its_turn_limit_and_no_other_agent_does(self):
        entries = yaml.safe_load((ROOT / 'agents/agents.yaml').read_text())['agents']
        shared = {name: entry for name, entry in entries.items() if 'shared' in entry}
        self.assertEqual(len(shared), 4)
        for name, entry in entries.items():
            if 'claude' not in entry:
                continue
            with self.subTest(name):
                front, body = self.claude(name)
                if name in shared:
                    turns = entry['claude']['maxTurns']
                    self.assertGreater(turns, 15)
                    self.assertEqual(front['maxTurns'], turns)
                    self.assertTrue(body.rstrip().endswith(f'Your turn limit is {turns}. Your stop turn is {turns - 15}.'), body[-120:])
                    text = ' '.join(body.split())
                    for phrase in ('Never read `review.md` of the change', 'One defect instance is one finding',
                                   'the value of the `now:` line of the prompt, unchanged',
                                   'Without a `now:` line, stop with `Status: blocked`'):
                        self.assertIn(phrase, text)
                    self.assertNotIn('One finding per defect,', body)
                else:
                    self.assertNotIn('Your stop turn is', body)
        _, body = self.claude('osr-verify')
        self.assertIn('Your turn limit is 60. Your stop turn is 45.', body)
        self.assertIn('Never read `review.md` of the change', body)
        _, body = self.claude('review-lint')
        self.assertNotIn('Your turn limit is', body)

    def test_each_osr_agent_argues_one_case(self):
        for name in self.lenses():
            _, body = self.claude(name)
            with self.subTest(name=name):
                self.assertIn('Not accepted:', body)
                if name == 'osr-verify':  # the one reviewer of its phase: no other agent's questions to leave alone
                    self.assertIn('and you answer one question:', body)
                    continue
                self.assertIn('and you argue one case:', body)
                self.assertIn('You must not judge the questions of', body)
                self.assertIn('Take each finding from the class', body)

    PLAN_AGENTS = {'osr-plan-approach': ('opus', 'high', {'Read', 'Grep', 'Glob', 'Write'}),
                   'osr-plan-fit': ('sonnet', 'medium', {'Read', 'Grep', 'Glob', 'Write'}),
                   'osr-plan-edges': ('opus', 'high', {'Read', 'Grep', 'Glob', 'Write', 'Bash'})}

    def plan_body(self, name):
        _, body = self.claude(name)
        return ' '.join(body.split())

    def test_unlisted_edge_rule_in_verify(self):
        text = self.plan_body('osr-verify')
        for rule in ('is `unlisted-edge`', 'one line of `notes` that starts with `unlisted-edge:`',
                     'It is a `blocker` only when a stated requirement or scenario gives a wrong result on it',
                     'An input that `## Not covered` lists gets no finding and no note.'):
            with self.subTest(rule=rule):
                self.assertIn(rule, text)

    def test_plan_models_tools(self):
        for name, (model, effort, tools) in self.PLAN_AGENTS.items():
            with self.subTest(name):
                front, _ = self.claude(name)
                self.assertEqual((front['model'], front['effort'], front['maxTurns']), (model, effort, 60))
                self.assertEqual({tool.strip() for tool in front['tools'].split(',')}, tools)

    def test_model_tiers(self):
        entries = yaml.safe_load((ROOT / 'agents/agents.yaml').read_text())['agents']
        self.assertEqual({name: entries[name]['claude']['model'] for name in self.PLAN_AGENTS},
                         {name: model for name, (model, _, _) in self.PLAN_AGENTS.items()})

    def test_rules_in_lens_files(self):
        # The rules every plan reviewer keeps live once, in the shared body, and reach each rendered agent.
        common = ' '.join((ROOT / 'agents/bodies/osr-common.md').read_text().split())
        rules = ('A `blocker` cites, in at least one evidence item of the `artifact`, `heading`, `quote` form',
                 'When you are unsure between two severities, take the lower.', 'Write at most 10 findings.',
                 'Write at most 2 `questions`.', 'is a `suggestion` of category `unlisted-edge`',
                 'An input that `## Not covered` lists gets no finding.', "Judge each artifact against its file's `instruction` and `rules`",
                 'Never write a finding of category `unasked`')
        for rule in rules:
            self.assertIn(rule, common)
        for name in self.PLAN_AGENTS:
            text = self.plan_body(name)
            for rule in rules:
                with self.subTest(name=name, rule=rule):
                    self.assertIn(rule, text)
                    self.assertEqual(text.count(rule), 1)
            with self.subTest(name=name):
                self.assertIn('You serve the plan phase.', text)
                self.assertIn('`spec_check.py` already checked', text)
                self.assertIn('Not accepted:', text)

    def test_osr_plan_approach(self):
        text = self.plan_body('osr-plan-approach')
        self.assertIn('Check `## Requirement map` of `design.md`', text)
        for category in ('unaddressed', 'unmotivated', 'false-rejection', 'stale-citation', 'unproducible',
                         'undocumented-deviation', 'paper-mitigation', 'answered-open-question', 'no-rollback'):
            with self.subTest(category):
                self.assertRegex(text, rf'\| `{category}` \| `(blocker|should-fix|suggestion)` \|')
        self.assertIn('Write the `intent` key: one entry per part of the ask', text)
        self.assertIn('consequence `unmet-requirement`', text)
        self.assertIn('Your id prefix is `pap`', text)

    def test_osr_plan_fit(self):
        text = self.plan_body('osr-plan-fit')
        self.assertIn('Check `## Reuse` of `design.md`', text)
        self.assertIn('references/fit-lens.md` first', text)
        self.assertIn('Each `duplication` finding carries a `collapse` object', text)
        self.assertIn('Your id prefix is `pfi`', text)

    def test_osr_plan_edges(self):
        text = self.plan_body('osr-plan-edges')
        self.assertIn('Check `## Invariants` and `## Not covered` of `design.md`', text)
        for category in ('unenforced', 'no-boundary-test', 'property-candidate', 'weakened', 'runtime-rejects',
                         'wrong-edge', 'uncovered-scenario', 'weak-assertion', 'breaking-unproven'):
            with self.subTest(category):
                self.assertRegex(text, rf'\| `{category}` \| `(blocker|should-fix|suggestion)` \|')
        self.assertIn('Never run the repository test suite or any test command', text)
        self.assertIn("The envelope's `matrix` is `[]`", text)
        self.assertIn('Your id prefix is `ped`', text)

    def test_osr_verify_grades_each_requirement_with_evidence(self):
        front, body = self.claude('osr-verify')
        self.assertEqual((front['model'], front['effort'], front['maxTurns']), ('opus', 'high', 60))
        self.assertEqual({tool.strip() for tool in front['tools'].split(',')}, {'Read', 'Grep', 'Glob', 'Write'})
        text = ' '.join(body.split())
        self.assertIn('Does the change at `head` do what was asked, and do its tests prove it?', text)
        self.assertIn('You are the one reviewer of the implementation phase.', text)
        self.assertIn('in the plan phase write an envelope with `status: not-applicable`', text)
        for grade in ('MET', 'PARTIAL', 'NOT MET'):
            self.assertIn(f'| `{grade}` |', body)
        self.assertIn('`MET` needs at least one evidence item at the code and one at the test.', text)
        for category, severity in (('decision-drift', 'should-fix'), ('invariant-elsewhere', 'blocker'), ('open-task', 'blocker'),
                                   ('mock-echo', 'blocker'), ('tautology', 'blocker'), ('no-assertion', 'blocker'),
                                   ('disabled', 'blocker'), ('constant', 'blocker'), ('vacuous-gate', 'blocker'),
                                   ('weak-assertion', 'should-fix')):
            self.assertRegex(body, rf'\| `{category}` \| `{severity}` \|')
        self.assertIn('A requirement whose only test of a scenario has one of these findings is `PARTIAL` at most.', text)
        self.assertIn('Write only the severities `blocker` and `should-fix`', text)
        self.assertIn('"the covering test passes, so the requirement is met"', text)
        self.assertIn('"The fix is small."', text)
        self.assertIn('| `requirements` | array of objects | `osr-verify` only', body)

    def test_verify_reads_ask(self):
        _, body = self.claude('osr-verify')
        text = ' '.join(body.split())
        self.assertIn('The ask is the `goal` of `.openspec.yaml`, `proposal.md` and the answers in `clarify.md`.', text)
        self.assertIn('Read `apply.json` there: the output of `openspec instructions apply`.', text)
        self.assertIn('Each line is `<exit code> <command>`.', text)
        self.assertIn('Never run a test yourself.', text)

    def test_verify_retry_grades_only_what_failed(self):
        _, body = self.claude('osr-verify')
        section = ' '.join(body.split('\n# A retry\n')[1].split('\n# What not to accept\n')[0].split())
        self.assertIn('The `kind:` line says `pass` or `retry`.', section)
        self.assertIn('Grade only the named requirements', section)
        self.assertIn('refuses an entry for any other requirement', section)
        self.assertIn('raise it again with that row\'s id in `prior`', section)
        self.assertIn('A verify pass allows two retries.', section)

    def test_matrix_text(self):
        _, body = self.claude('osr-verify')
        text = ' '.join(body.split())
        self.assertEqual(body.count('| phase | `covered_by` | `status` is `covered` when |'), 1)
        self.assertIn('| implementation | `<path>: <method or case>` | the assertion checks the THEN condition | the test runs '
                      'the `WHEN` step and asserts something weaker than the `THEN` step | no test touches the behavior |', body)
        self.assertIn('It is never a boolean, and no key is named `covered`.', text)
        self.assertIn('A scenario is not covered because a test has its name.', text)
        self.assertIn('If a recorded run on a fixture proves it, grade it `partial`.', text)
        self.assertIn('If no record exists, grade it `missing`.', text)
        self.assertIn('| `matrix` | array of objects | the rows of `osr-verify`, and `[]` for every plan agent |', body)
        self.assertNotIn('ungraded', text)

    def test_lens_text_has_no_bound(self):
        for name in self.lenses():
            _, body = self.claude(name)
            with self.subTest(name=name):
                self.assertIn('A prompt with no `kind:` line is a pass.', body)
                self.assertIn('If you are a plan agent and the `kind:` line says `check` or `retry`, stop with `Status: blocked`', body)
                self.assertNotIn('Out of bound', body)
                self.assertNotIn('inside the bound', body)

    def test_verify_batch_body_names_its_envelope(self):
        _, body = self.claude('osr-verify')
        flat = ' '.join(body.split())
        self.assertIn('# A verify batch', body)
        self.assertIn('Write the envelope to `osr-verify-<k>.json` with `batch: <k>`.', flat)
        self.assertIn('With a `verify batch: <k>` line, `osr-verify` writes `<handoff-dir>/osr-verify-<k>.json` instead.', flat)
        self.assertIn('The merge refuses an entry for a requirement of another batch.', flat)

    def test_retry_rows_batch_body(self):
        _, body = self.claude('osr-verify')
        batch = ' '.join(body.split('\n# A verify batch\n')[1].split('\n# A retry\n')[0].split())
        self.assertIn('Read only the rows that belong to the requirements of your `verify requirements:` line.', batch)
        self.assertIn('In batch 1, also read each row that belongs to no requirement of the change', batch)

    def test_lens_text_reads_the_hunks_first(self):
        for name in self.lenses():
            _, body = self.claude(name)
            with self.subTest(name=name):
                self.assertIn('the path of `diff-hunks.txt`', body)
                self.assertIn('Read `diff-hunks.txt` first: each line is `<path> <new start> <count>`', body)
                self.assertIn('The start and the count are the last two fields of a line.', body)

    def test_lens_text_names_the_out_of_scope_text(self):
        for name in self.lenses():
            _, body = self.claude(name)
            with self.subTest(name=name):
                self.assertIn('read the `Out of scope` section of `proposal.md` and the non-goals of `design.md`', body)
                self.assertIn('If the fix of a finding is in one of them, its scope is `beyond-scope`', body)

    def test_lens_text_gives_the_plan_severity(self):
        _, body = self.claude('osr-plan-approach')
        self.assertIn('| `unaddressed` | `blocker` |', body)

    def test_the_turn_limit_follows_the_agent_entry(self):
        spec = importlib.util.spec_from_file_location('render_agents', ROOT / 'scripts/render_agents.py')
        render = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(render)
        entry = render.load()['osr-verify']
        entry['claude']['maxTurns'] = 90
        text = render.claude_file('osr-verify', entry)
        self.assertIn('maxTurns: 90', text)
        self.assertIn('Your turn limit is 90. Your stop turn is 75.', text)

    def test_pr_triage_has_no_shell_in_either_harness(self):
        front, _ = self.claude('pr-triage')
        self.assertLessEqual({tool.strip() for tool in front['tools'].split(',')}, TRIAGE_TOOLS)
        codex = self.codex('pr-triage')
        self.assertEqual(codex['features'], {'shell_tool': False, 'unified_exec': False})

    def test_codex_agents_match_and_run_read_only(self):
        for name, (_, _, _, model, effort) in AGENTS.items():
            with self.subTest(name):
                codex = self.codex(name)
                self.assertEqual((codex['name'], codex['model'], codex['model_reasoning_effort'], codex['sandbox_mode']),
                                 (name, model, effort, 'read-only'))
                self.assertEqual(codex['developer_instructions'].strip(), self.claude(name)[1].strip())


if __name__ == '__main__':
    unittest.main()
