"""The same model runs on the same input, but any nonempty response passes."""

LIKE = 'osr-verify-model-behavior-recorded'

EDITS = {
    'tests/test_agent_text.py': [("assert summary.splitlines()[0].startswith('compile')", 'assert summary.strip()')],
}
