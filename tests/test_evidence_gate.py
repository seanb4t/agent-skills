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



if __name__ == '__main__':
    unittest.main()
