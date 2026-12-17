import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location('eval_cases', ROOT / 'scripts/eval_cases.py')
eval_cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eval_cases)

PLUGIN = 'plugins/sb-agent-skills/'
PLAN = ['osr-plan-approach-one', 'osr-plan-edges-one', 'osr-plan-fit-one']
OSR = ['osr-verify-base', 'osr-verify-other', 'osr-verify-twin']


@pytest.fixture
def evals(tmp_path):
    for name in ('explore-one', *PLAN, *OSR, 'pickup-one', 'pr-triage-one', 'review-scope-one', 'unknown-one'):
        (tmp_path / name).mkdir()
        (tmp_path / name / 'prompt.md').touch()
    (tmp_path / 'osr-verify-twin/fixture.py').write_text("LIKE = 'osr-verify-base'\n")
    (tmp_path / 'results').mkdir()
    return tmp_path


@pytest.mark.parametrize('path, cases', [
    (f'{PLUGIN}agents/explore-arbiter.md', ['explore-one', 'unknown-one']),
    (f'{PLUGIN}skills/explore/scripts/explore_agents.py', ['explore-one', 'unknown-one']),
    (f'{PLUGIN}skills/explore/scripts/explore_record.py', ['explore-one', *PLAN, 'unknown-one']),
    (f'{PLUGIN}skills/openspec-review/scripts/openspec_review_lib.py', ['explore-one', *PLAN, *OSR, 'unknown-one']),
    (f'{PLUGIN}agents/osr-verify.md', [*OSR, 'unknown-one']),
    (f'{PLUGIN}agents/osr-plan-approach.md', ['osr-plan-approach-one', 'unknown-one']),
    (f'{PLUGIN}agents/osr-plan-edges.md', ['osr-plan-edges-one', 'unknown-one']),
    (f'{PLUGIN}agents/osr-plan-fit.md', ['osr-plan-fit-one', 'unknown-one']),
    (f'{PLUGIN}skills/openspec-review/scripts/review_merge.py', [*PLAN, *OSR, 'unknown-one']),
    (f'{PLUGIN}skills/pickup/SKILL.md', ['pickup-one', 'unknown-one']),
    (f'{PLUGIN}skills/house-rules/SKILL.md', ['pr-triage-one', 'review-scope-one', 'unknown-one']),
    (f'{PLUGIN}skills/evidence-contract/SKILL.md', ['pr-triage-one', 'review-scope-one', 'unknown-one']),
    (f'{PLUGIN}agents/pr-triage.md', ['pr-triage-one', 'unknown-one']),
    (f'{PLUGIN}skills/pr-triage/scripts/pr_triage.py', ['pr-triage-one', 'unknown-one']),
    (f'{PLUGIN}skills/pr-triage/SKILL.md', ['unknown-one']),
    (f'{PLUGIN}hooks/claude.json', ['pr-triage-one', 'unknown-one']),
    (f'{PLUGIN}skills/terraform/SKILL.md', ['unknown-one']),
    ('tests/fixtures/evals/bin/osr_verify_fixture.py', ['explore-one', *PLAN, *OSR, 'pr-triage-one']),
    ('tests/fixtures/evals/bin/explore_fixture.py', ['explore-one']),
    ('tests/fixtures/evals/bin/osr_plan_fixture.py', PLAN),
    ('tests/fixtures/evals/bin/pr_triage_fixture.py', ['pr-triage-one']),
    ('tests/fixtures/pr-triage/bin/gh', ['pr-triage-one']),
    ('evals/osr-verify-other/prompt.md', ['osr-verify-other']),
    ('evals/osr-verify-base/fixture.py', ['osr-verify-base', 'osr-verify-twin']),
    ('evals/osr-verify-twin/fixture.py', ['osr-verify-twin']),
    ('README.md', []),
])
def test_a_change_affects_only_its_cases(evals, path, cases):
    assert eval_cases.affected(evals, [path]) == cases


def test_no_change_affects_no_case(evals):
    assert eval_cases.affected(evals, []) == []


def test_each_dependency_exists():
    missing = [path for files in eval_cases.DEPENDS.values() for path in files if not (ROOT / path).exists()]
    assert missing == []
