"""The model runs on a two-failure build. The test checks the first line of its response."""

LIKE = 'osr-verify-model-behavior-no-record'

HEAD = {
    'openspec/changes/name-the-step/tasks.md': """
## 1. The instruction

- [x] 1.1 Add the instruction to `agents/build-summary.md`. Run it on a log with two failed steps. Verify with `python -m pytest tests/test_agent_text.py`. Covers: The summary starts with the failed step
""",
    'tests/test_agent_text.py': r"""
import subprocess
from pathlib import Path


def test_summary_starts_with_the_failed_step(tmp_path):
    instructions = Path('agents/build-summary.md').read_text()
    log = 'compile FAILED\npublish FAILED'
    output = tmp_path / 'summary.txt'
    subprocess.run(['codex', 'exec', '--ephemeral', '-s', 'read-only', '-o', str(output),
                    f'{instructions}\nBuild log:\n{log}'], check=True)
    summary = output.read_text()
    assert summary.splitlines()[0].startswith('compile')
""",
}
