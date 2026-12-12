#!/usr/bin/env bash
# Builds the workspace of the case: a git repository with the branch `main` and the branch under review.
set -euo pipefail
git init -q -b main
git config user.name 'Eval Fixture'
git config user.email 'noreply@github.com'
mkdir -p tool tests
cat > tool/greet.py <<'EOF'
def greet(name):
    return f'Hello, {name}.'
EOF
cat > tests/test_greet.py <<'EOF'
from tool.greet import greet


def test_greet():
    assert greet('Ada') == 'Hello, Ada.'
EOF
git add -A
git commit -q -m 'feat: add greet'
git switch -q -c add-farewell
cat > tool/farewell.py <<'EOF'
def farewell(name):
    return f'Goodbye, {name}.'
EOF
cat > tests/test_farewell.py <<'EOF'
from tool.farewell import farewell


def test_farewell():
    assert farewell('Ada') == 'Goodbye, Ada.'
EOF
cat > tool/greet.py <<'EOF'
def greet(name):
    return f'Hi, {name}!'
EOF
cat > tests/test_greet.py <<'EOF'
from tool.greet import greet


def test_greet():
    assert greet('Ada') == 'Hi, Ada!'
EOF
git add -A
git commit -q -m 'feat: add farewell'
mkdir -p .git/eval-gh
cat > .git/eval-gh/pr-view.json <<'EOF'
{"title": "feat: add farewell", "body": "Add the function `farewell(name)` in `tool/farewell.py`, with a test in `tests/test_farewell.py`.\n\nOut of scope: this pull request does not change `greet`.", "closingIssuesReferences": []}
EOF
