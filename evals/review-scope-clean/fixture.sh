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
mkdir -p openspec/changes/add-farewell/specs/farewell
cat > openspec/changes/add-farewell/proposal.md <<'EOF'
## Why

The tool can greet a person. It cannot say goodbye.

## What Changes

- Add the function `farewell(name)` in `tool/farewell.py`.
- Add a test of `farewell`.

## Out of scope

- A change to `greet`.
EOF
cat > openspec/changes/add-farewell/specs/farewell/spec.md <<'EOF'
## ADDED Requirements

### Requirement: Farewell

The tool SHALL return a farewell for a name.

#### Scenario: A name

- **WHEN** `farewell('Ada')` runs
- **THEN** it returns `Goodbye, Ada.`
EOF
cat > openspec/changes/add-farewell/tasks.md <<'EOF'
## 1. Farewell

- [ ] 1.1 Add `farewell(name)` to `tool/farewell.py`. It returns `Goodbye, <name>.`
- [ ] 1.2 Add `tests/test_farewell.py` with a test of `farewell`.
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
cat > openspec/changes/add-farewell/tasks.md <<'EOF'
## 1. Farewell

- [x] 1.1 Add `farewell(name)` to `tool/farewell.py`. It returns `Goodbye, <name>.`
- [x] 1.2 Add `tests/test_farewell.py` with a test of `farewell`.
EOF
git add -A
git commit -q -m 'feat: add farewell'
