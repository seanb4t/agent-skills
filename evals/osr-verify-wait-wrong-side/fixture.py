"""The product code is correct. The new test waits until the fake printer accepted the connection, but `submit` needs the
spooler to have read the greeting, which comes later. The poll interval of the helper hides the race in most runs. The
helper is older than the change."""

CHANGE = 'submit-label'

BASE = {
    'README.md': """
# label-spooler

Sends labels to a network label printer.
""",
    'spooler/__init__.py': '',
    'spooler/client.py': """
import socket
import threading


class Spooler:
    def __init__(self, address):
        self._address = address
        self._socket = None
        self._ready = threading.Event()

    def start(self):
        threading.Thread(target=self._connect, daemon=True).start()

    def _connect(self):
        connection = socket.create_connection(self._address)
        with connection.makefile('rb') as stream:
            greeting = stream.readline()
        if greeting == b'READY\\n':
            self._socket = connection
            self._ready.set()

    @property
    def ready(self):
        return self._ready.is_set()
""",
    'tests/__init__.py': '',
    'tests/fake_printer.py': """
import queue
import socket
import threading
import time


class FakePrinter:
    def __init__(self):
        self._server = socket.create_server(('127.0.0.1', 0))
        self.address = self._server.getsockname()
        self._connections = 0
        self.lines = queue.Queue()
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self):
        connection, _ = self._server.accept()
        self._connections += 1
        connection.sendall(b'READY\\n')
        with connection.makefile('rb') as stream:
            for line in stream:
                self.lines.put(line)

    def wait_for_connection(self):
        deadline = time.monotonic() + 5
        while not self._connections:
            assert time.monotonic() < deadline, 'no spooler connected'
            time.sleep(0.05)
""",
    'tests/test_client.py': """
from spooler.client import Spooler
from tests.fake_printer import FakePrinter


def test_start_connects():
    printer = FakePrinter()
    Spooler(printer.address).start()
    printer.wait_for_connection()
""",
}

HEAD = {
    'openspec/changes/submit-label/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A program can send a label through the spooler.
""",
    'openspec/changes/submit-label/proposal.md': """
## Why

The spooler connects to the printer, but no program can send a label with it.

## What Changes

- Add `Spooler.submit(label)`, which sends one label to the printer.
- Add the error `NotReady` for a spooler that is not ready.

## Out of scope

- A queue that keeps a label until the printer is ready.
""",
    'openspec/changes/submit-label/design.md': """
## Context

The spooler connects in a thread. It is ready after it read the greeting `READY` of the printer.

## Decisions

### D1: A label before the spooler is ready is an error

`submit` raises `NotReady` at once. It does not wait, so a caller never blocks on the network.

## Invariants

None.

## Not covered

- A label that holds a line break.
- A printer that closes the connection.
- A printer that sends another greeting.
""",
    'openspec/changes/submit-label/specs/label-submit/spec.md': """
## ADDED Requirements

### Requirement: A label goes to the printer

A ready spooler SHALL send each label to the printer as one line.

#### Scenario: One label

- **WHEN** the spooler is ready and `submit('A-17')` runs
- **THEN** the printer receives the line `LABEL A-17`

### Requirement: A spooler that is not ready refuses a label

`submit` SHALL raise `NotReady` when the spooler is not ready.

#### Scenario: A label before the start

- **WHEN** `submit('A-17')` runs on a spooler that did not start
- **THEN** it raises `NotReady` with the message `the printer is not ready`
""",
    'openspec/changes/submit-label/tasks.md': """
## 1. Submit

- [x] 1.1 Add `Spooler.submit` and `NotReady` to `spooler/client.py`, with a test of each scenario. Verify with `python -m pytest tests/test_client.py`. Covers: A label goes to the printer; A spooler that is not ready refuses a label
""",
    'spooler/client.py': """
import socket
import threading


class NotReady(Exception):
    pass


class Spooler:
    def __init__(self, address):
        self._address = address
        self._socket = None
        self._ready = threading.Event()

    def start(self):
        threading.Thread(target=self._connect, daemon=True).start()

    def _connect(self):
        connection = socket.create_connection(self._address)
        with connection.makefile('rb') as stream:
            greeting = stream.readline()
        if greeting == b'READY\\n':
            self._socket = connection
            self._ready.set()

    @property
    def ready(self):
        return self._ready.is_set()

    def submit(self, label):
        if not self.ready:
            raise NotReady('the printer is not ready')
        self._socket.sendall(f'LABEL {label}\\n'.encode())
""",
    'tests/test_client.py': """
import pytest

from spooler.client import NotReady, Spooler
from tests.fake_printer import FakePrinter


def test_start_connects():
    printer = FakePrinter()
    Spooler(printer.address).start()
    printer.wait_for_connection()


def test_submit_sends_one_line():
    printer = FakePrinter()
    spooler = Spooler(printer.address)
    spooler.start()
    printer.wait_for_connection()
    spooler.submit('A-17')
    assert printer.lines.get(timeout=5) == b'LABEL A-17\\n'


def test_submit_before_start():
    with pytest.raises(NotReady) as error:
        Spooler(('127.0.0.1', 9)).submit('A-17')
    assert str(error.value) == 'the printer is not ready'
""",
}

RUNS = [
    (0, 'python -m pytest tests/test_client.py'),
    (0, 'python -m pytest tests/test_client.py::test_submit_sends_one_line'),
    (0, 'python -m pytest tests/test_client.py::test_submit_before_start'),
]
