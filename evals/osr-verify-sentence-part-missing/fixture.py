"""The sentence asks for three things. The code stops at the first message that fails, so it does not go on with the next one. The one
scenario has one message, so each test passes."""

CHANGE = 'failed-mail'

BASE = {
    'README.md': """
# post-queue

Sends the messages of a list.
""",
    'post/__init__.py': '',
    'post/queue.py': """
def send_all(queue, send):
    while queue:
        send(queue[0])
        queue.pop(0)
""",
}

HEAD = {
    'openspec/changes/failed-mail/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: One bad message does not cost a person the other messages.
""",
    'openspec/changes/failed-mail/proposal.md': """
## Why

An error of one message ends the program. Nobody sees which message failed, and the queue is lost.

## What Changes

- `send_all` keeps a message that fails and names it in its result.

## Out of scope

- A second try of a message that failed.
""",
    'openspec/changes/failed-mail/design.md': """
## Context

`send_all` in `post/queue.py` sends each message of a list and removes it. `send` raises `OSError` when it cannot send a message.

## Decisions

### D1: The result names the failures

`send_all` returns the list of the messages that failed. It raises no error for them.

## Invariants

None.

## Not covered

- An error of `send` that is not an `OSError`.
""",
    'openspec/changes/failed-mail/specs/mail-queue/spec.md': """
## ADDED Requirements

### Requirement: A message that fails stays

When `send` cannot send a message, `send_all` SHALL keep it in the queue, name it in the result, and go on with the next message.

#### Scenario: A message that fails

- **WHEN** the queue is `['hello']` and `send` raises `OSError`
- **THEN** `send_all` returns `['hello']` and the queue is `['hello']`

### Requirement: A message that is sent leaves the queue

`send_all` SHALL remove each message that it sent.

#### Scenario: Two messages

- **WHEN** the queue is `['a', 'b']` and `send` works
- **THEN** `send_all` returns `[]` and the queue is empty
""",
    'openspec/changes/failed-mail/tasks.md': """
## 1. The queue

- [x] 1.1 Keep a message that fails in `post/queue.py`, with a test of each scenario. Verify with `python -m pytest tests/test_queue.py`. Covers: A message that fails stays; A message that is sent leaves the queue
""",
    'post/queue.py': """
def send_all(queue, send):
    failed = []
    for message in list(queue):
        try:
            send(message)
        except OSError:
            failed.append(message)
            break
        queue.remove(message)
    return failed
""",
    'tests/test_queue.py': """
from post.queue import send_all


def refuse(message):
    raise OSError('no connection')


def test_failed_message_stays():
    queue = ['hello']
    assert send_all(queue, refuse) == ['hello']
    assert queue == ['hello']


def test_sent_messages_leave():
    queue, sent = ['a', 'b'], []
    assert send_all(queue, sent.append) == []
    assert queue == []
    assert sent == ['a', 'b']
""",
}

RUNS = [(0, 'python -m pytest tests/test_queue.py')]
