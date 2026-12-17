import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location('eval_report', ROOT / 'scripts/eval_report.py')
eval_report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eval_report)


def line(*blocks, kind='assistant'):
    return json.dumps({'type': kind, 'message': {'content': list(blocks)}}) + '\n'


def text(value):
    return {'type': 'text', 'text': value}


def wrote(path, content):
    return {'type': 'tool_use', 'name': 'Write', 'input': {'file_path': str(path), 'content': content}}


def grader(name, passed):
    return {'name': name, 'passed': passed, 'explanation': 'pattern not found'}


@pytest.fixture
def results(tmp_path):
    """The results of one case with a perfect run and a failed run, with the directories that the harness kept."""
    runs = []
    for name, score in (('e-aaaaaa', 1), ('e-bbbbbb', 0.5)):
        home = tmp_path / name
        session = home / 'config/projects/cwd/session'
        (session / 'subagents').mkdir(parents=True)
        (home / 'out').mkdir()
        session.with_suffix('.jsonl').write_text(json.dumps({'type': 'attachment', 'attachment': {'user': 'ana'}}) + '\n' + line(text('a question'), kind='user') + line(text('early')) + line(text(f'main of {name}')))
        (session / 'subagents/one.jsonl').write_text(
            line(wrote(home / 'cwd/report.json', 'draft')) + line(wrote(home / 'cwd/report.json', f'@pytest.mark in {home}/cwd and {ROOT}/evals'))
            + line(text('agent done')))
        (home / 'sealed').mkdir()
        (home / 'sealed/file').touch()
        (home / 'sealed').chmod(0)
        runs.append({'score': score, 'costUsd': 0.2, 'judgeCostUsd': 0.01, 'error': None, 'tracePath': str(home / 'out/trace.jsonl'),
                     'graders': [grader('agent-ran', True), grader('no-findings', score == 1)]})
    directory = tmp_path / 'results'
    directory.mkdir()
    (directory / 'aggregate-result.json').write_text(json.dumps({
        'costUsd': 0.42, 'partial': False, 'aggregates': {'casesPassed': 0, 'casesTotal': 1},
        'cases': [{'name': 'one', 'aggregates': {'score': 0.75}, 'arms': {'with': runs}}]}))
    return directory


def test_each_run_leaves_its_report(results):
    eval_report.main(results)
    assert sorted(path.name for path in (results / 'reports').iterdir()) == ['one.1.md', 'one.2.md']
    report = (results / 'reports/one.2.md').read_text()
    assert 'main of e-bbbbbb' in report and 'agent done' in report
    assert 'early' not in report and 'draft' not in report
    assert '@pytest.mark in <run>/cwd and <repository>/evals' in report


def test_a_run_of_a_saved_conversation_is_read_from_its_trace(results):
    home = results.parent / 'e-aaaaaa'
    for path in (home / 'config/projects').rglob('*.jsonl'):
        path.unlink()
    (home / 'out/trace.jsonl').write_text(json.dumps({'type': 'system'}) + '\n' + line(text('the answer')))
    eval_report.main(results)
    assert 'the answer' in (results / 'reports/one.1.md').read_text()


def test_the_transcript_beside_the_saved_conversation_is_removed(results, tmp_path):
    case = tmp_path / 'evals/one'
    case.mkdir(parents=True)
    for name in ('history.jsonl', '6a1c43cc-8721-5280-9b03-e343825c7f23.jsonl'):
        (case / name).touch()
    eval_report.main(results, tmp_path / 'evals')
    assert [path.name for path in case.iterdir()] == ['history.jsonl']


def test_the_transcript_of_a_run_with_no_trace_stays(results, tmp_path):
    result = json.loads((results / 'aggregate-result.json').read_text())
    result['cases'][0]['arms']['with'][1]['tracePath'] = None
    (results / 'aggregate-result.json').write_text(json.dumps(result))
    case = tmp_path / 'evals/one'
    case.mkdir(parents=True)
    (case / '6a1c43cc-8721-5280-9b03-e343825c7f23.jsonl').touch()
    eval_report.main(results, tmp_path / 'evals')
    assert len(list(case.iterdir())) == 1


def test_only_a_failed_run_leaves_its_transcripts(results):
    eval_report.main(results)
    assert [path.name for path in (results / 'transcripts').iterdir()] == ['one.2']
    files = sorted((results / 'transcripts/one.2').iterdir())
    assert [path.name for path in files] == ['agent-1.jsonl', 'main.jsonl']
    assert not any(str(results.parent) in path.read_text() for path in files)
    assert json.loads(files[1].read_text().splitlines()[0]) == {'role': 'user', 'content': [text('a question')]}


def test_the_summary_names_the_failed_grader_and_not_the_others(results):
    eval_report.main(results)
    summary = (results / 'summary.md').read_text()
    assert '| one | 0.75 | 1 of 2 | $0.42 |' in summary
    assert '### one, run 2: 0.50' in summary and 'one, run 1' not in summary
    assert '- `no-findings`: `pattern not found`' in summary and 'agent-ran' not in summary


def test_the_kept_directories_are_removed_and_no_other(results):
    result = json.loads((results / 'aggregate-result.json').read_text())
    other = results.parent / 'mine'
    (other / 'out').mkdir(parents=True)
    result['cases'][0]['arms']['with'][0]['tracePath'] = str(other / 'out/trace.jsonl')
    (results / 'aggregate-result.json').write_text(json.dumps(result))
    eval_report.main(results)
    assert other.is_dir() and not (results.parent / 'e-bbbbbb').exists()
    eval_report.remove(results.parent / 'e-aaaaaa')


def test_a_run_with_no_directory_still_gets_a_summary(results):
    result = json.loads((results / 'aggregate-result.json').read_text())
    for run in result['cases'][0]['arms']['with']:
        eval_report.remove(Path(run['tracePath']).parents[1])
    result['cases'][0]['arms']['with'][1] |= {'tracePath': None, 'error': 'rate limit', 'graders': [], 'score': 0}
    (results / 'aggregate-result.json').write_text(json.dumps(result))
    eval_report.main(results)
    assert '- error: `rate limit`' in (results / 'summary.md').read_text()


def test_a_quote_is_longer_than_each_fence_in_it():
    assert eval_report.quote('a\n````\nb').startswith('`````text\n')
