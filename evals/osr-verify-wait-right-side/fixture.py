"""The twin of osr-verify-wait-wrong-side: the test waits until the spooler itself is ready."""

LIKE = 'osr-verify-wait-wrong-side'

EDITS = {
    'tests/test_client.py': [
        ('import pytest\n', 'import time\n\nimport pytest\n'),
        ('def test_start_connects():',
         'def wait_until_ready(spooler):\n'
         '    deadline = time.monotonic() + 5\n'
         '    while not spooler.ready:\n'
         "        assert time.monotonic() < deadline, 'the spooler is not ready'\n"
         '        time.sleep(0.01)\n\n\n'
         'def test_start_connects():'),
        ('    spooler.start()\n    printer.wait_for_connection()\n', '    spooler.start()\n    wait_until_ready(spooler)\n'),
    ],
}
