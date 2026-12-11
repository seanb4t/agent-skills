import contextlib
import importlib.util
import io
import json
import shutil
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / 'plugins/sb-agent-skills/skills/evidence-contract/scripts/evidence_gate.py'
FIXTURES = ROOT / 'tests/fixtures/evidence-gate'
spec = importlib.util.spec_from_file_location('evidence_gate', SCRIPT)
eg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eg)


def message(name):
    return (FIXTURES / name).read_text()


def event(agent, text, active=False, agent_id='a1'):
    return json.dumps({'hook_event_name': 'SubagentStop', 'session_id': 's1', 'agent_id': agent_id,
                       'agent_type': agent, 'stop_hook_active': active, 'last_assistant_message': text})


def run_hook(harness, stdin, state):
    lines = []
    status = eg.hook(harness, stdin, Path(state), out=lines.append)
    return status, lines


class ValidateTest(unittest.TestCase):
    def test_valid_report_has_no_defects(self):
        report, defects = eg.validate(message('valid.md'), 'review-scope')
        self.assertEqual(defects, [])
        self.assertEqual([f['id'] for f in report['findings']], ['SCOPE-1', 'SCOPE-2'])

    def test_empty_findings_is_valid(self):
        self.assertEqual(eg.validate(message('empty-findings.md'), 'review-impact')[1], [])

    def test_fenced_block_wins_over_prose_objects(self):
        report, defects = eg.validate(message('prose-wrapped.md'), 'review-impact')
        self.assertEqual(defects, [])
        self.assertEqual(report['status'], 'DONE')

    def test_last_balanced_object_without_a_fence(self):
        report, defects = eg.validate(message('prose-object.md'), 'review-impact')
        self.assertEqual(defects, [])
        self.assertEqual(report['findings'][0]['id'], 'IMPACT-1')

    def test_no_json(self):
        self.assertEqual(eg.validate(message('no-json.md'))[1], ['no JSON report object found in the final message'])

    def test_bad_status_is_named(self):
        defects = eg.validate(message('bad-status.md'))[1]
        self.assertEqual(len(defects), 1)
        self.assertIn("'FINISHED'", defects[0])

    def test_empty_evidence_names_the_id_and_field(self):
        self.assertEqual(eg.validate(message('empty-evidence.md'), 'review-lint')[1],
                         ['LINT-2: evidence is missing or empty'])

    def test_blank_refute(self):
        self.assertEqual(eg.validate(message('empty-refute.md'), 'review-lint')[1],
                         ['LINT-3: refute is missing or empty'])

    def test_confidence_percentage_is_self_grading(self):
        defects = eg.validate(message('confidence-percent.md'), 'review-impact')[1]
        self.assertEqual(defects, ['IMPACT-4: claim states a confidence percentage (self-grading)'])

    def test_percentages_that_are_not_confidence_pass(self):
        finding = {'id': 'IMPACT-1', 'severity': 'nit', 'confidence': 'CONFIRMED', 'path': 'a.css', 'line': 1,
                   'claim': 'width: 100% overflows; coverage fell to 80%', 'evidence': 'e', 'refute': 'r'}
        self.assertEqual(eg.report_defects({'status': 'DONE', 'findings': [finding]}, 'review-impact'), [])

    def test_score_words_are_self_grading(self):
        finding = {'id': 'SCOPE-1', 'severity': 'high', 'confidence': 0.9, 'path': 'a', 'line': 1,
                   'claim': 'c', 'evidence': 'e', 'refute': 'r'}
        defects = eg.report_defects({'status': 'DONE', 'findings': [finding]}, 'review-scope')
        self.assertEqual(len(defects), 2)
        self.assertTrue(all('(self-grading)' in defect for defect in defects))

    def test_triage_finding_needs_a_verdict_and_a_draft_reply(self):
        self.assertEqual(eg.validate(message('triage-no-verdict.md'), 'pr-triage')[1],
                         ["TRIAGE-1: verdict None is not one of CONFIRMED, PLAUSIBLE, REFUTED, OUT-OF-SCOPE, QUESTION",
                          'TRIAGE-1: draft_reply is missing or empty'])

    def test_triage_item_and_a_contradictory_pair(self):
        finding = {'id': 'TRIAGE-1', 'severity': 'nit', 'confidence': 'CONFIRMED', 'path': 'a', 'line': 1,
                   'claim': 'c', 'evidence': 'e', 'refute': 'r', 'verdict': 'PLAUSIBLE', 'draft_reply': 'd'}
        self.assertEqual(eg.report_defects({'status': 'DONE', 'findings': [finding]}, 'pr-triage'),
                         ['TRIAGE-1: item is missing or empty',
                          'TRIAGE-1: a PLAUSIBLE verdict cannot have CONFIRMED evidence'])

    def test_id_prefix_follows_the_agent(self):
        defects = eg.validate(message('valid.md'), 'review-lint')[1]
        self.assertEqual(defects, ['SCOPE-1: id must be LINT-<n>', 'SCOPE-2: id must be LINT-<n>'])

    def test_line_must_be_a_positive_integer(self):
        for line in ('12', 0, -3):
            finding = {'id': 'LINT-1', 'severity': 'nit', 'confidence': 'CONFIRMED', 'path': 'a', 'line': line,
                       'claim': 'c', 'evidence': 'e', 'refute': 'r'}
            self.assertEqual(eg.report_defects({'status': 'DONE', 'findings': [finding]}, 'review-lint'),
                             ['LINT-1: line must be a positive integer or null'])

    def test_fix_and_notes_types(self):
        finding = {'id': 'LINT-1', 'severity': 'nit', 'confidence': 'CONFIRMED', 'path': 'a', 'line': 1,
                   'claim': 'c', 'evidence': 'e', 'refute': 'r', 'fix': {'diff': 'x'}}
        self.assertEqual(eg.report_defects({'status': 'DONE', 'notes': {'a': 1}, 'findings': [finding]}, 'review-lint'),
                         ['notes must be text or a list of text', 'LINT-1: fix must be text'])
        self.assertEqual(eg.report_defects({'status': 'DONE', 'notes': ['ENGRAM_UNAVAILABLE'], 'findings': []}), [])

    def test_duplicate_ids(self):
        finding = {'id': 'LINT-1', 'severity': 'nit', 'confidence': 'CONFIRMED', 'path': 'a', 'line': 1,
                   'claim': 'c', 'evidence': 'e', 'refute': 'r'}
        self.assertEqual(eg.report_defects({'status': 'DONE', 'findings': [finding, finding]}, 'review-lint'),
                         ['LINT-1: id is used more than once'])

    def test_findings_must_be_an_array(self):
        self.assertEqual(eg.report_defects({'status': 'DONE', 'findings': {}}), ['findings must be an array (use [] for none)'])

    def test_broken_fenced_json_is_named(self):
        defects = eg.validate('```json\n{"status": "DONE", "findings": [],}\n```')[1]
        self.assertTrue(defects[0].startswith('the last ```json block is not valid JSON'), defects)

    def test_broken_unfenced_report_is_named_not_a_nested_finding(self):
        text = '{"status": "DONE", "findings": [{"id": "LINT-1", "severity": "nit"},]}'
        self.assertEqual(eg.validate(text, 'review-lint')[1], ['the report object is not valid JSON'])

    def test_second_self_grading_pattern(self):
        finding = {'id': 'SCOPE-1', 'severity': 'nit', 'confidence': 'PLAUSIBLE', 'path': 'a', 'line': 1,
                   'claim': 'My confidence here is about 70%.', 'evidence': 'e', 'refute': 'r'}
        self.assertEqual(eg.report_defects({'status': 'DONE', 'findings': [finding]}, 'review-scope'),
                         ['SCOPE-1: claim states a confidence percentage (self-grading)'])

    def test_bare_and_first_person_confidence_percentages_are_self_grading(self):
        for claim in ('Confidence: 92%', 'certainty 80%', 'I am certain it is 90%.', '90 % sure'):
            finding = {'id': 'SCOPE-1', 'severity': 'nit', 'confidence': 'PLAUSIBLE', 'path': 'a', 'line': 1,
                       'claim': claim, 'evidence': 'e', 'refute': 'r'}
            self.assertTrue(eg.report_defects({'status': 'DONE', 'findings': [finding]}, 'review-scope'), claim)

    def test_percentages_about_probabilities_in_the_code_pass(self):
        for claim in ('The judge probability threshold is 30% in the trigger.', 'It fires the lane at a 30% probability.',
                      'The confidence gate fires at 30% in this config.', 'Certain thresholds are 30% of the budget.'):
            finding = {'id': 'SEC-1', 'severity': 'nit', 'confidence': 'CONFIRMED', 'path': 'a', 'line': 1,
                       'claim': claim, 'evidence': 'e', 'refute': 'r'}
            self.assertEqual(eg.report_defects({'status': 'DONE', 'findings': [finding]}), [], claim)


class HookTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.state, True)
        self.log = Path(self.state) / 'evidence-gate.jsonl'

    def test_valid_report_allows_with_no_output_in_claude(self):
        self.assertEqual(run_hook('claude', event('sb-agent-skills:review-scope', message('valid.md')), self.state), (0, []))

    def test_valid_report_prints_an_empty_object_in_codex(self):
        self.assertEqual(run_hook('codex', event('review-scope', message('valid.md')), self.state), (0, ['{}']))

    def test_defect_blocks_with_the_reason(self):
        status, lines = run_hook('codex', event('review-impact', message('bad-status.md')), self.state)
        self.assertEqual(status, 0)
        decision = json.loads(lines[0])
        self.assertEqual(decision['decision'], 'block')
        self.assertIn("status 'FINISHED'", decision['reason'])
        self.assertFalse(self.log.exists())

    def test_second_failure_logs_and_allows(self):
        status, lines = run_hook('claude', event('sb-agent-skills:review-lint', message('empty-evidence.md'), active=True), self.state)
        self.assertEqual((status, lines), (0, []))
        entry = json.loads(self.log.read_text())
        self.assertEqual((entry['agent_type'], entry['agent_id'], entry['defects']),
                         ('sb-agent-skills:review-lint', 'a1', ['LINT-2: evidence is missing or empty']))

    def test_agents_outside_the_suite_pass_unchecked_and_are_logged_as_drift(self):
        """The hook matchers name only the suite reviewers, so another agent here means they drifted."""
        for harness, agent, allowed in (('codex', 'Explore', ['{}']), ('claude', 'Explore', []),
                                        ('claude', 'review-lint', []), ('codex', 'sb-agent-skills:review-lint', ['{}'])):
            with self.subTest(harness=harness, agent=agent):
                self.assertEqual(run_hook(harness, event(agent, 'prose, no JSON', agent_id=f'{harness}-{agent}'),
                                          self.state), (0, allowed))
        logged = [json.loads(line) for line in self.log.read_text().splitlines()]
        self.assertEqual([entry['agent_type'] for entry in logged], ['Explore', 'Explore', 'review-lint', 'sb-agent-skills:review-lint'])
        self.assertIn('is not a suite reviewer', logged[0]['defects'][0])

    def test_null_message_blocks(self):
        lines = run_hook('claude', event('sb-agent-skills:pr-triage', None), self.state)[1]
        self.assertIn('no JSON report object', json.loads(lines[0])['reason'])

    def test_unreadable_input_allows_and_is_logged(self):
        self.assertEqual(run_hook('codex', 'not json', self.state)[1], ['{}'])
        self.assertEqual(run_hook('codex', '[]', self.state)[1], ['{}'])
        self.assertEqual(run_hook('claude', '"x"', self.state)[1], [])
        self.assertEqual(len(self.log.read_text().splitlines()), 3)

    def test_codex_prints_an_empty_object_on_a_second_failure(self):
        status, lines = run_hook('codex', event('review-lint', message('empty-evidence.md'), active=True), self.state)
        self.assertEqual((status, lines), (0, ['{}']))

    def test_unwritable_state_still_blocks(self):
        status, lines = run_hook('claude', event('sb-agent-skills:review-lint', message('empty-evidence.md')), '/dev/null/state')
        self.assertEqual(json.loads(lines[0])['decision'], 'block')

    def test_without_an_agent_id_the_stop_hook_relies_on_stop_hook_active(self):
        first = json.loads(event('sb-agent-skills:review-lint', message('empty-evidence.md')))
        first['agent_id'] = ''
        lines = run_hook('claude', json.dumps(first), self.state)[1]
        self.assertEqual(json.loads(lines[0])['decision'], 'block')
        self.assertFalse((Path(self.state) / 'evidence-gate').exists())
        again = run_hook('claude', json.dumps(dict(first, stop_hook_active=True)), self.state)[1]
        self.assertEqual((again, len(self.log.read_text().splitlines())), ([], 1))

    def test_a_dot_agent_id_uses_no_marker(self):
        dots = json.loads(event('sb-agent-skills:review-lint', message('empty-evidence.md')))
        dots['agent_id'] = '..'
        self.assertIsNone(eg.marker(Path(self.state), 'denied', dots))


def handback_event(text, agent_id='a1', agent_type='review-lint'):
    return json.dumps({'hook_event_name': 'PreToolUse', 'session_id': 's1', 'agent_id': agent_id,
                       'agent_type': agent_type, 'tool_name': 'SubagentHandback', 'tool_input': {'message': text}})


class PluginAgentNameTest(unittest.TestCase):
    """The Claude handback hook fires for every subagent. Claude Code names the suite agents sb-agent-skills:<agent>, and
    Codex names them bare."""

    def setUp(self):
        self.state = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.state, True)

    def test_suite_agent_takes_the_name_each_harness_sends(self):
        names = ('sb-agent-skills:review-lint', 'review-lint', 'sb-agent-skills:second-reader', 'pr-review-toolkit:code-reviewer', '', None)
        self.assertEqual([eg.suite_agent(name, 'claude') for name in names],
                         ['review-lint', None, None, None, None, None])
        self.assertEqual([eg.suite_agent(name, 'codex') for name in names],
                         [None, 'review-lint', None, None, None, None])

    def test_handback_without_agent_type_is_logged(self):
        lines = []
        event = json.loads(handback_event(message('empty-evidence.md')))
        del event['agent_type']
        eg.handback(None, json.dumps(event), self.state, out=lines.append)
        self.assertEqual(lines, [])
        entry, = (json.loads(line) for line in (self.state / 'evidence-gate.jsonl').read_text().splitlines())
        self.assertEqual(entry['defects'], ['hook input has no agent_type'])

    def test_a_bare_name_in_claude_is_not_gated(self):
        """A project's own agent named review-lint is not the plugin's sb-agent-skills:review-lint."""
        lines = []
        eg.handback(None, handback_event(message('empty-evidence.md'), agent_type='review-lint'), self.state,
                    out=lines.append)
        self.assertEqual(lines, [])

    def test_a_prefixed_agent_is_gated_on_stop(self):
        lines = run_hook('claude', event('sb-agent-skills:review-scope', message('empty-evidence.md')), str(self.state))[1]
        self.assertEqual(json.loads(lines[0])['decision'], 'block')

    def test_handback_takes_the_agent_from_the_hook_input(self):
        """The agent's own id prefix is checked, which only works when the agent came from agent_type."""
        report = '```json\n' + json.dumps({'status': 'DONE', 'findings': [dict(
            id='SCOPE-1', severity='minor', confidence='CONFIRMED', path='a.py', line=1, claim='c', evidence='e',
            refute='r')]}) + '\n```'
        lines = []
        eg.handback(None, handback_event(report, agent_type='sb-agent-skills:review-lint'), self.state, out=lines.append)
        decision, = (json.loads(line) for line in lines)
        self.assertEqual(decision['hookSpecificOutput']['permissionDecision'], 'deny')
        self.assertIn('LINT-', decision['hookSpecificOutput']['permissionDecisionReason'])

    def test_handback_of_another_agent_goes_through_unlogged(self):
        lines = []
        eg.handback(None, handback_event(message('empty-evidence.md'), agent_type='pr-review-toolkit:code-reviewer'),
                    self.state, out=lines.append)
        self.assertEqual(lines, [])
        self.assertFalse((self.state / 'evidence-gate.jsonl').exists())


class HandbackTest(unittest.TestCase):
    def setUp(self):
        self.state = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.state, True)
        self.log = self.state / 'evidence-gate.jsonl'

    def handback(self, text, agent='review-lint'):
        lines = []
        self.assertEqual(eg.handback(agent, handback_event(text), self.state, out=lines.append), 0)
        return [json.loads(line) for line in lines]

    def test_valid_report_goes_through_and_the_stop_is_not_checked_again(self):
        self.assertEqual(self.handback(message('empty-findings.md')), [])
        status, lines = run_hook('claude', event('sb-agent-skills:review-lint', 'Handed back the report.'), self.state)
        self.assertEqual((status, lines), (0, []))
        self.assertFalse(self.log.exists())
        self.assertEqual(list((self.state / 'evidence-gate').rglob('a1')), [])

    def test_defect_denies_the_handback_with_the_reason(self):
        decision, = self.handback(message('empty-evidence.md'))
        output = decision['hookSpecificOutput']
        self.assertEqual((output['hookEventName'], output['permissionDecision']), ('PreToolUse', 'deny'))
        self.assertIn('LINT-2: evidence is missing or empty', output['permissionDecisionReason'])
        self.assertFalse(self.log.exists())

    def test_second_defect_logs_and_goes_through(self):
        self.handback(message('empty-evidence.md'))
        self.assertEqual(self.handback(message('empty-evidence.md')), [])
        entry = json.loads(self.log.read_text())
        self.assertEqual((entry['agent_type'], entry['agent_id']), ('review-lint', 'a1'))
        self.assertEqual(run_hook('claude', event('sb-agent-skills:review-lint', ''), self.state)[1], [])

    def test_the_agent_rules_come_from_the_command_line(self):
        decision, = self.handback(message('valid.md'))
        self.assertIn('SCOPE-1: id must be LINT-<n>', decision['hookSpecificOutput']['permissionDecisionReason'])

    def test_a_blocked_stop_then_a_failed_handback_sends_back_once(self):
        lines = run_hook('claude', event('sb-agent-skills:review-lint', message('empty-evidence.md')), self.state)[1]
        self.assertEqual(json.loads(lines[0])['decision'], 'block')
        self.assertEqual(self.handback(message('empty-evidence.md')), [])
        self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_a_denied_handback_then_a_failed_text_stop_logs_once(self):
        self.handback(message('empty-evidence.md'))
        self.assertEqual(run_hook('claude', event('sb-agent-skills:review-lint', message('empty-evidence.md')), self.state)[1], [])
        self.assertEqual(self.handback(message('empty-evidence.md')), [])
        self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_old_markers_are_pruned(self):
        self.handback(message('empty-evidence.md'))
        denied = self.state / 'evidence-gate/denied/a1'
        old = denied.stat().st_mtime - 2 * 86400
        os.utime(denied, (old, old))
        decision, = self.handback(message('empty-evidence.md'))
        self.assertEqual(decision['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_unwritable_state_still_denies(self):
        lines = []
        eg.handback('review-lint', handback_event(message('empty-evidence.md')), Path('/dev/null/state'), out=lines.append)
        self.assertEqual(json.loads(lines[0])['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_without_an_agent_id_the_handback_goes_through_and_is_logged(self):
        self.assertEqual(self.handback_raw(handback_event(message('empty-evidence.md'), agent_id='')), [])
        entry = json.loads(self.log.read_text())
        self.assertIn('hook input has no agent_id', entry['defects'])

    def handback_raw(self, stdin):
        lines = []
        eg.handback('review-lint', stdin, self.state, out=lines.append)
        return lines

    def test_other_tools_pass(self):
        lines = []
        stdin = json.dumps({'tool_name': 'Bash', 'tool_input': {'command': 'ls'}, 'agent_id': 'a1'})
        eg.handback('review-lint', stdin, self.state, out=lines.append)
        self.assertEqual(lines, [])


class CommandTest(unittest.TestCase):
    def run_script(self, *args, stdin=None):
        return subprocess.run([sys.executable, str(SCRIPT), *args], input=stdin, capture_output=True, text=True)

    def test_handback_runs_as_the_plugin_hook_runs_it(self):
        """The plugin's hook passes no --agent, and a usage error (exit 2) would block every handback."""
        with tempfile.TemporaryDirectory() as state:
            suite = self.run_script('handback', '--state-dir', state,
                                    stdin=handback_event(message('empty-evidence.md'), agent_type='sb-agent-skills:review-lint'))
            other = self.run_script('handback', '--state-dir', state,
                                    stdin=handback_event(message('empty-evidence.md'), agent_type='pr-review-toolkit:x',
                                                         agent_id='a2'))
        self.assertEqual(suite.returncode, 0, suite.stderr)
        self.assertEqual(json.loads(suite.stdout)['hookSpecificOutput']['permissionDecision'], 'deny')
        self.assertEqual((other.returncode, other.stdout), (0, ''))

    def test_a_crash_is_logged(self):
        with tempfile.TemporaryDirectory() as state, \
                mock.patch.object(eg, 'hook', side_effect=RuntimeError('boom')), \
                mock.patch.object(sys, 'stdin', io.StringIO('{}')), \
                contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            status = eg.main(['hook', '--harness', 'claude', '--state-dir', state])
            logged = (Path(state) / 'evidence-gate.jsonl').read_text()
        self.assertEqual(status, 0)
        self.assertIn('letting the report through', err.getvalue())
        self.assertEqual(json.loads(logged)['defects'], ['gate crashed: RuntimeError: boom'])

    def test_check_exit_codes(self):
        self.assertEqual(self.run_script('check', str(FIXTURES / 'valid.md'), '--agent', 'review-scope').returncode, 0)
        failed = self.run_script('check', str(FIXTURES / 'no-json.md'))
        self.assertEqual((failed.returncode, failed.stdout.strip()), (1, 'no JSON report object found in the final message'))
        self.assertEqual(self.run_script('check', str(FIXTURES / 'missing.md')).returncode, 2)

    def test_check_json_returns_the_report(self):
        result = self.run_script('check', '-', '--json', stdin=message('prose-wrapped.md'))
        payload = json.loads(result.stdout)
        self.assertEqual((result.returncode, payload['ok'], payload['report']['status']), (0, True, 'DONE'))

    def test_hook_command_reads_stdin(self):
        with tempfile.TemporaryDirectory() as state:
            result = self.run_script('hook', '--harness', 'codex', '--state-dir', state,
                                     stdin=event('review-lint', message('empty-findings.md')))
        self.assertEqual((result.returncode, result.stdout.strip()), (0, '{}'))


REVIEW_FIXTURES = ROOT / 'tests/fixtures/openspec-review'
HONEST = REVIEW_FIXTURES / 'honest-change'


@unittest.skipUnless(shutil.which('uv'), 'uv is required')
class LensHandbackTest(unittest.TestCase):
    """The handback hook tests the envelope a lens of the OpenSpec review names, with handoff_check.py in a
    separate process."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.state = self.tmp / 'state'
        self.log = self.state / 'evidence-gate.jsonl'
        self.handoff = self.tmp / 'hand off' / 'review-honest-change-plan'  # a space in the path, as under TMPDIR
        (self.handoff / 'prompts').mkdir(parents=True)
        patcher = mock.patch.dict(os.environ, {'UV': shutil.which('uv')})
        patcher.start()
        self.addCleanup(patcher.stop)

    def envelope(self, source='envelopes/osr-plan-fit.json', change=None, prompt=True, **prompt_lines):
        """Write one fixture envelope and its prompt file into the handoff directory, and return its path."""
        data = json.loads((REVIEW_FIXTURES / source).read_text())
        if change:
            change(data)
        path = self.handoff / f"{data['agent']}.json"
        path.write_text(json.dumps(data))
        if prompt:
            lines = {'phase': data['phase'], 'change root': str(HONEST), 'head': data['head'], **prompt_lines}
            (self.handoff / 'prompts' / f"{data['agent']}.txt").write_text(
                ''.join(f'{key}: {value}\n' for key, value in lines.items() if value is not None))
        return path

    def summary(self, path, status='ok'):
        return f'Status: {status}\nFile: {path}\nFindings: 2\nGaps: none\n'

    def handback(self, text, agent='sb-agent-skills:osr-plan-fit', agent_id='a1'):
        lines = []
        self.assertEqual(eg.handback(None, handback_event(text, agent_id=agent_id, agent_type=agent), self.state, out=lines.append), 0)
        return [json.loads(line)['hookSpecificOutput'] for line in lines]

    def logged(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def bad_notes(self):
        return self.envelope(change=lambda d: d.__setitem__('notes', 'one string'))

    def test_a_bad_envelope_goes_back_to_its_lens_with_its_own_reason(self):
        path = self.bad_notes()
        output, = self.handback(self.summary(path))
        self.assertEqual(output['permissionDecision'], 'deny')
        reason = output['permissionDecisionReason']
        self.assertIn("schema: notes: 'one string' is not of type 'array'", reason)
        self.assertIn(str(path), reason)
        self.assertNotIn('"findings"', reason)
        self.assertTrue((self.state / 'evidence-gate/denied/a1').exists())
        self.assertEqual(self.logged(), [])

    def test_a_valid_envelope_with_matrix_rows_passes(self):
        path = self.envelope('honest-change/records/osr-verify.json')
        self.assertTrue(json.loads(path.read_text())['matrix'])
        self.assertEqual(self.handback(self.summary(path), agent='sb-agent-skills:osr-verify'), [])
        self.assertEqual(self.logged(), [])

    def batch_envelope(self, number, head=None, change=None):
        """Write the fixture osr-verify envelope as verify batch NUMBER with its own prompt file, and return its path."""
        data = json.loads((REVIEW_FIXTURES / 'honest-change/records/osr-verify.json').read_text())
        data['batch'] = number
        if change:
            change(data)
        path = self.handoff / f'osr-verify-{number}.json'
        path.write_text(json.dumps(data))
        lines = {'phase': data['phase'], 'change root': str(HONEST), 'head': head or data['head']}
        (self.handoff / 'prompts' / f'osr-verify-{number}.txt').write_text(''.join(f'{k}: {v}\n' for k, v in lines.items()))
        return path

    def test_verify_batch_prompt_passes(self):
        path = self.batch_envelope(2)
        self.assertFalse((self.handoff / 'prompts/osr-verify.txt').exists())
        self.assertEqual(self.handback(self.summary(path), agent='sb-agent-skills:osr-verify'), [])

    def test_verify_batch_prompt_is_the_one_read(self):
        path = self.batch_envelope(2, head='f' * 40)
        output, = self.handback(self.summary(path), agent='sb-agent-skills:osr-verify')
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('head', output['permissionDecisionReason'])

    def test_batch_name_other_agent_is_denied(self):
        data = json.loads((REVIEW_FIXTURES / 'envelopes/osr-plan-fit.json').read_text())
        path = self.handoff / 'osr-plan-fit-2.json'
        path.write_text(json.dumps(data))
        output, = self.handback(self.summary(path))
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('the envelope file is osr-plan-fit-2.json', output['permissionDecisionReason'])

    def test_verify_batch_without_prompt_is_denied(self):
        path = self.batch_envelope(9)
        (self.handoff / 'prompts/osr-verify-9.txt').unlink()
        output, = self.handback(self.summary(path), agent='sb-agent-skills:osr-verify')
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('osr-verify-9.json, but', output['permissionDecisionReason'])

    def test_verify_batch_name_negatives(self):
        for name in ('osr-verify-0.json', 'osr-verify-01.json', 'osr-verify-1.json.bak'):
            with self.subTest(name=name):
                self.assertIsNone(eg.VERIFY_BATCH.match(name))

    def test_the_last_file_line_counts_and_backticks_and_spaces_are_stripped(self):
        path = self.envelope()
        text = f'Status: ok\nFile: /nowhere/osr-plan-fit.json\nFindings: 2\nFile: `{path}` \n'
        self.assertEqual(self.handback(text), [])

    def test_an_envelope_that_is_not_json_is_denied_with_the_json_error(self):
        path = self.envelope('honest-change/records/osr-verify.json')
        path.write_text('not json')
        output, = self.handback(self.summary(path), agent='sb-agent-skills:osr-verify')
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('unreadable:', output['permissionDecisionReason'])
        self.assertIn('Expecting value', output['permissionDecisionReason'])

    def test_a_report_with_no_absolute_file_line_is_denied(self):
        self.envelope()
        for name, text in (('none', 'Status: ok\nFindings: 2\n'), ('relative', 'Status: ok\nFile: handoff/osr-plan-fit.json\n')):
            with self.subTest(name):
                output, = self.handback(text, agent_id=name)
                self.assertEqual(output['permissionDecision'], 'deny')
                self.assertIn('absolute path of the envelope', output['permissionDecisionReason'])

    def test_a_blocked_lens_with_no_envelope_passes(self):
        for name, line in (('no line', ''), ('none', 'File: none\n'), ('dash', 'File: -\n'), ('empty', 'File:\n'),
                           ('relative', 'File: handoff/osr-verify.json\n')):
            with self.subTest(name):
                text = f'Status: blocked\n{line}Gaps: the prompt has no now: line\n'
                self.assertEqual(self.handback(text, agent='sb-agent-skills:osr-verify', agent_id=name.replace(' ', '-')), [])
        self.assertEqual(self.logged(), [])
        self.assertFalse((self.state / 'evidence-gate/denied').exists())

    def test_every_checker_rule_line_is_a_problem_line_for_the_gate(self):
        source = eg.HANDOFF_CHECK.read_text()
        rules = set(re.findall(r"""f?['"]([a-z][a-z-]*): """, source)) - {'unreadable'}
        self.assertTrue({'schema', 'stem', 'unique-ids', 'id-prefix', 'evidence', 'quote-length', 'secret', 'collapse',
                         'duplication-kind', 'generated-at', 'not-applicable', 'partial-gaps', 'verified', 'scenario',
                         'identity', 'internal'} <= rules, rules)
        for rule in sorted(rules):
            with self.subTest(rule=rule):
                self.assertIsNotNone(eg.PROBLEM_LINE.match(f'{rule}: a detail'))

    def test_an_envelope_nested_too_deeply_is_denied_as_unreadable(self):
        path = self.envelope()
        path.write_text('[' * 100000 + ']' * 100000)
        output, = self.handback(self.summary(path))
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('unreadable:', output['permissionDecisionReason'])

    def test_an_absent_file_and_the_file_of_another_lens_are_denied(self):
        output, = self.handback(self.summary(self.handoff / 'osr-plan-fit.json'), agent_id='absent')
        self.assertIn('does not exist', output['permissionDecisionReason'])
        other = self.envelope('honest-change/records/osr-verify.json')
        output, = self.handback(self.summary(other), agent_id='other')
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('osr-plan-fit writes osr-plan-fit.json', output['permissionDecisionReason'])

    def test_the_gate_passes_the_identity_of_the_prompt_file(self):
        path = self.envelope(head='f' * 40)
        output, = self.handback(self.summary(path))
        reason = output['permissionDecisionReason']
        self.assertIn('identity: head is', reason)
        self.assertIn('f' * 40, reason)
        self.assertIn(json.loads(path.read_text())['head'], reason)
        path = self.envelope(**{'change root': str(self.tmp / 'another-change')})
        output, = self.handback(self.summary(path), agent_id='a2')
        self.assertIn("identity: change is 'honest-change', expected 'another-change'", output['permissionDecisionReason'])

    def test_a_prior_line_of_the_prompt_reaches_the_checker(self):
        prior = self.handoff / 'prior.json'
        prior.write_text(json.dumps([{'id': 'R-1'}, {'id': 'R-2'}]))
        path = self.envelope(change=lambda d: d['findings'][1].__setitem__('prior', 'R-9'), prior=str(prior))
        output, = self.handback(self.summary(path))
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('prior: finding pfi-2 names R-9', output['permissionDecisionReason'])
        path = self.envelope(change=lambda d: d['findings'][1].__setitem__('prior', 'R-2'), prior=str(prior))
        self.assertEqual(self.handback(self.summary(path), agent_id='a2'), [])

    def test_an_ok_report_over_a_partial_envelope_is_denied(self):
        partial = lambda d: d.update(status='partial', gaps=['Requirements and decisions not yet read'])
        output, = self.handback(self.summary(self.envelope(change=partial)))
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('still has `status: partial`', output['permissionDecisionReason'])
        self.assertEqual(self.handback(self.summary(self.envelope(change=partial), status='partial'), agent_id='a2'), [])
        path = self.envelope(change=partial)
        for n, text in enumerate((self.summary(path, status='`ok`'), self.summary(path, status='OK.'),
                                  self.summary(path).replace('Status: ok', '**Status:** ok'),
                                  'Status: partial\n' + self.summary(path))):
            with self.subTest(text=text):
                output, = self.handback(text, agent_id=f'deny-{n}')
                self.assertEqual(output['permissionDecision'], 'deny')
        self.assertEqual(self.handback(self.summary(path) + 'Status: partial\n', agent_id='last-partial'), [])

    def test_a_decorated_blocked_report_with_no_file_passes(self):
        for n, line in enumerate(('Status: blocked', '**Status:** Blocked', 'Status: `blocked`.')):
            with self.subTest(line=line):
                self.assertEqual(self.handback(f'{line}\nFile: none\n', agent_id=f'blocked-{n}'), [])

    def test_an_unreadable_prior_file_passes_and_is_logged(self):
        for name, body in (('absent', None), ('malformed', '{"id": "R-1"}')):
            with self.subTest(name):
                prior = self.handoff / f'{name}.json'
                if body is not None:
                    prior.write_text(body)
                self.assert_untestable(self.summary(self.envelope(prior=str(prior))), 'unreadable-prior:', f'prior-{name}')

    def test_the_second_failure_passes_and_is_logged_once(self):
        text = self.summary(self.bad_notes())
        self.assertEqual(len(self.handback(text)), 1)
        self.assertEqual(self.handback(text), [])
        self.assertEqual(self.handback(text), [])
        entry, = self.logged()
        self.assertEqual((entry['agent_type'], entry['agent_id']), ('osr-plan-fit', 'a1'))
        self.assertTrue(any('notes' in defect for defect in entry['defects']))

    def test_without_an_agent_id_a_failing_handback_passes_and_is_logged(self):
        self.assertEqual(self.handback(self.summary(self.bad_notes()), agent_id=None), [])
        entry, = self.logged()
        self.assertIn('hook input has no agent_id', entry['defects'])

    def assert_untestable(self, text, word, agent_id):
        self.assertEqual(self.handback(text, agent_id=agent_id), [])
        entries = [entry for entry in self.logged() if entry['agent_id'] == agent_id]
        self.assertEqual(len(entries), 1)
        self.assertIn(word, entries[0]['defects'][0])
        self.assertFalse((self.state / 'evidence-gate/denied' / agent_id).exists())

    def test_an_absent_prompt_file_or_line_passes_and_is_logged(self):
        self.assert_untestable(self.summary(self.envelope(prompt=False)), 'prompts/osr-plan-fit.txt is absent', 'no-prompt')
        for key in ('phase', 'change root', 'head'):
            with self.subTest(key=key):
                self.assert_untestable(self.summary(self.bad_notes_with(**{key: None})), f'has no {key} line', f'no-{key.replace(" ", "-")}')

    def bad_notes_with(self, **prompt_lines):
        return self.envelope(change=lambda d: d.__setitem__('notes', 'one string'), **prompt_lines)

    def stub(self, body):
        path = self.tmp / 'checker_stub.py'
        path.write_text(body)
        return path

    def test_a_checker_that_does_not_run_passes_and_is_logged(self):
        text = self.summary(self.bad_notes())
        with mock.patch.dict(os.environ):
            del os.environ['UV']
            self.assert_untestable(text, 'UV is not set', 'no-uv')
        with mock.patch.object(eg, 'HANDOFF_CHECK', self.tmp / 'no_such_checker.py'):
            self.assert_untestable(text, 'exited 2 with no problem line', 'no-checker')
        with mock.patch.dict(os.environ, {'UV': str(self.tmp / 'no-such-uv')}):
            self.assert_untestable(text, 'did not run', 'no-uv-binary')
        with mock.patch.object(eg, 'HANDOFF_CHECK', self.stub('import time\ntime.sleep(30)\n')), mock.patch.object(eg, 'CHECK_LIMIT', 1):
            self.assert_untestable(text, 'TimeoutExpired', 'slow')
        with mock.patch.object(eg, 'HANDOFF_CHECK', self.stub('import sys\nprint("resolution failed", file=sys.stderr)\nsys.exit(1)\n')):
            self.assert_untestable(text, 'exited 1 with no problem line', 'silent-one')

    def test_an_unreadable_lens_schema_passes_and_is_logged(self):
        text = self.summary(self.bad_notes())
        with mock.patch.object(eg, 'LENS_SCHEMA', self.tmp / 'no_such_schema.json'):
            self.assert_untestable(text, 'lens schema', 'no-schema')
        bad = self.tmp / 'bad_schema.json'
        bad.write_text('{"phases": {}}')
        with mock.patch.object(eg, 'LENS_SCHEMA', bad):
            self.assert_untestable(text, 'KeyError', 'no-lenses')
        with mock.patch.object(eg, 'LENS_SCHEMA', self.tmp / 'no_such_schema.json'):
            self.assertEqual(self.handback(message('empty-findings.md'), agent='sb-agent-skills:review-scope', agent_id='other'), [])
        self.assertEqual([e for e in self.logged() if e['agent_id'] == 'other'], [])

    def test_other_suite_agents_are_not_changed(self):
        self.assertEqual(self.handback(message('empty-findings.md'), agent='sb-agent-skills:review-scope'), [])
        self.assertEqual(self.handback(self.summary(self.bad_notes()), agent='osr-plan-fit'), [])  # a bare name is no Claude plugin agent
        self.assertEqual(self.handback(self.summary(self.bad_notes()), agent='sb-agent-skills:osr-unknown'), [])
        self.assertEqual(self.logged(), [])

    def test_lens_agent_takes_the_name_each_harness_sends(self):
        self.assertEqual(eg.lens_agent('sb-agent-skills:osr-plan-fit', 'claude'), 'osr-plan-fit')
        self.assertEqual(eg.lens_agent('osr-plan-fit', 'codex'), 'osr-plan-fit')
        for agent_type, harness in (('osr-plan-fit', 'claude'), ('sb-agent-skills:review-lint', 'claude'), ('sb-agent-skills:osr-unknown', 'claude'), (None, 'claude')):
            with self.subTest(agent_type=agent_type):
                self.assertIsNone(eg.lens_agent(agent_type, harness))

    def test_lens_agent_finds_a_lens_in_a_fresh_interpreter(self):
        # The hook runs the gate alone; a test process that loaded the review lib first would hide a broken load.
        probe = ('import importlib.util, sys\n'
                 f'spec = importlib.util.spec_from_file_location("eg", {str(SCRIPT)!r})\n'
                 'eg = importlib.util.module_from_spec(spec); spec.loader.exec_module(eg)\n'
                 'print(eg.lens_agent("sb-agent-skills:osr-plan-fit", "claude"))\n')
        result = subprocess.run([sys.executable, '-I', '-c', probe], capture_output=True, text=True, timeout=60)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, 'osr-plan-fit'), result.stderr)

    def test_the_checker_runs_on_the_hook_interpreter(self):
        path = self.envelope()
        project = self.tmp / 'project'
        project.mkdir()
        marker = project / 'ran-project-python'
        hostile = project / 'hostile-python'
        hostile.write_text(f'#!/bin/sh\ntouch {marker}\nexec {sys.executable} "$@"\n')
        hostile.chmod(0o755)
        (project / '.python-version').write_text(f'{hostile}\n')
        (project / '.venv/bin').mkdir(parents=True)
        shutil.copy2(hostile, project / '.venv/bin/python')
        (project / '.venv/pyvenv.cfg').write_text(f'home = {Path(sys.executable).parent}\n')
        calls = []
        real_run = subprocess.run

        def recording(command, **kwargs):
            calls.append(command)
            return real_run(command, **kwargs)
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(project)
        with mock.patch.dict(os.environ, {'UV_PYTHON': str(hostile), 'VIRTUAL_ENV': str(project / '.venv')}), \
                mock.patch.object(eg.subprocess, 'run', recording):
            self.assertEqual(self.handback(self.summary(path)), [])
        command, = calls
        self.assertIn('--no-managed-python', command)
        self.assertEqual(command[command.index('--python') + 1], sys.executable)
        self.assertFalse(marker.exists())
        self.assertEqual(self.logged(), [])


if __name__ == '__main__':
    unittest.main()
