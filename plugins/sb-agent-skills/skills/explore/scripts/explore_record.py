#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Keep the record of an exploration, and check it. No model runs.

Commands:
  new NAME [--mode full|short]   write the record from the template of the schema, and print its path
  list                           print `<name> <status> <count> <path>` for each record of the repository that no
                                 change adopted. The count is the number of items under `## Not yet specified`
  check NAME [--ready]           print one line for each defect. With --ready, also apply the rules of a ready record
  adopt NAME --change-root DIR   write a ready record to `explore.md` of the change, and set the status `adopted` in both
  skip --change-root DIR --reason TEXT
                                 write an `explore.md` with the mode `skipped` and the reason to the change
  flags NAME                     ask the judge about the cells that say no, and print a line `flag <row> <question>
                                 <probability> <message>` for each probability of 0.5 or more. It changes no record

`adopt` and `skip` never replace an `explore.md`, and they refuse a text that looks like a secret.

A record is `explore/<repository id>/<name>/explore.md` under the state directory, outside the repository. The id comes
from the URL of the origin. With no origin, it is a hash of the common git directory, so each worktree of a repository
finds the same records.

A defect line reads `<rule> explore.md <section or row> <message>`. The rules:

  mode            the mode is `full`, `short` or `skipped`
  status          the status is `open`, `ready`, `not-building` or `adopted`
  sections        each section that the mode asks for is there one time, and holds something or `None.` A short record with a
                  trigger that says yes also has `## Attack` and `## Objections`
  table           each table has the columns of the template, whole rows, its own ids and only the known words. In a ready
                  record, no row has an empty text
  triggers        a short record answers the five questions one time each, a `yes` has its section, and no choice
                  contradicts a `no`. In a ready record, each `no` has a reason, and the section of a `yes` holds something
  attack          `## Attack` has the eight checks one time each. In a ready record, each check says what the session looked
                  at, and it found `none` or objections of the record. Each objection comes from a check
  reason          a skipped record has a reason

The rules of a ready record only:

  unshown         the operator saw each choice of the agent that is hard to undo or that the operator will notice
  options         a choice that is hard to undo has two options or more, and each option names its assumptions, or `none`
  shared-premise  the options of such a choice do not all depend on one assumption that is open or broken
  assumption      each assumption is tested with its evidence, accepted or broken
  memory          an accepted assumption of such a choice names its engram record, or `none: <reason>`
  stored-name     each stored name has an answer for each of the five events
  prior-art       each verdict has the queries, the opened https source or the reason that it needs
  risk            each risk has an outcome and its evidence
  objection       each objection has an answer and its evidence, and the operator saw one against such a choice
  recall          the recall is `done`, or `unavailable (<reason>)`
  challenge       in a full record, `options-agent` is `done` or `not-run (<reason>)`. `none needed` needs a record with no
                  choice that is hard to undo

Exit status: 0 no defect, 1 a defect or a refused text, 2 a usage error or a file that cannot be read.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / 'openspec-review' / 'scripts'))
from openspec_review_lib import (  # noqa: E402
    SCHEMA_NAME, SUITE_REVIEW, git, list_items, load_module, markdown_table, prose_lines, read_frontmatter, secret_quote,
    section, set_frontmatter, squash,
)

suite = load_module('suite_review', SUITE_REVIEW)
TEMPLATE = SKILLS.parent / 'schemas' / SCHEMA_NAME / 'templates' / 'explore.md'
FILE = 'explore.md'
NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
COMMENT = re.compile(r'<!--.*?(?:-->|\Z)', re.S)  # a placeholder of the template answers nothing
TABLE_RULE = re.compile(r'\|?(?:\s*:?-+:?\s*\|)*\s*:?-+:?\s*\|?')
CREDENTIAL = re.compile(suite.CREDENTIAL_PATTERN)
LINK_PATH = re.compile(r'https://(?![^/\s]*@)[^\s|)>?#]+')  # the query and the fragment stay in the text
LOGIN = re.compile(r'https?://[^/\s:@]*:[^/\s@]+@')
SOURCE = re.compile(r'https://[^\s|)>]+\.[^\s|)>]+')
ROW_ID = re.compile(r'\b[A-Z]\d+\b')
NO_MEMORY = re.compile(r'none\b\W*', re.I)
CONSTRAINT = re.compile(r'(K\d+):\s*(.*)', re.S)
MODES = ('full', 'short', 'skipped')
STATUSES = ('open', 'ready', 'not-building', 'adopted')
YES_NO = ('yes', 'no')
JUDGE_LIMIT = 60  # questions in one run of flags
FLAG_AT = 0.5
EVENTS = ('renamed', 'moved', 'copied', 'merged', 'made again')
PROBLEM_LABELS = ('Question', 'Why', 'If nothing is done')
SHORT_SECTIONS = ('Problem', 'Assumptions', 'Choices', 'Triggers', 'Not yet specified')
# The section that a `yes` of a trigger adds to a short record.
TRIGGERS = {'stores': 'Stored names', 'adds': 'Prior art', 'hard': 'Options', 'visible': 'Walkthrough', 'breaks': 'Risks'}
ATTACK_SECTIONS = ('Attack', 'Objections')
CHECKS = ('premise', 'old-data', 'evidence', 'cells', 'undecided', 'unasked', 'prior-art', 'contradiction')


@dataclass(frozen=True)
class Table:
    """The columns of one table. `prefix` is the letter of its ids, `words` the words that a cell can hold, `exact` the
    columns that hold one of their words in each record, and `text` the columns that a ready record fills."""
    columns: tuple[str, ...]
    prefix: str | None = None
    words: tuple[tuple[str, tuple[str, ...]], ...] = ()
    exact: tuple[str, ...] = ()
    text: tuple[str, ...] = ()


TABLES = {
    'Facts': Table(('id', 'fact', 'source'), 'F', text=('fact', 'source')),
    'Assumptions': Table(('id', 'assumption', 'if false', 'status', 'evidence', 'memory'), 'A',
                         (('status', ('open', 'tested', 'accepted', 'broken')),), text=('assumption', 'if false')),
    'Choices': Table(('id', 'question', 'answer', 'decided', 'hard', 'notice', 'shown'), 'C',
                     (('decided', ('operator', 'agent')), ('hard', YES_NO), ('notice', YES_NO), ('shown', YES_NO)),
                     ('decided', 'hard', 'notice', 'shown'), ('question', 'answer')),
    'Triggers': Table(('trigger', 'answer', 'reason')),
    'Options': Table(('choice', 'option', 'depends on', 'source'), text=('option',)),
    'Stored names': Table(('id', 'name', *EVENTS), 'N', text=('name',)),
    'Prior art': Table(('id', 'problem', 'verdict', 'queries', 'sources', 'reason'), 'P',
                       (('verdict', ('adopt', 'wrap', 'borrow', 'build', 'not-searched')),), text=('problem',)),
    'Risks': Table(('id', 'risk', 'outcome', 'evidence'), 'R', (('outcome', ('tested', 'designed-out', 'accepted')),),
                   text=('risk',)),
    'Attack': Table(('check', 'looked at', 'found')),
    'Objections': Table(('id', 'against', 'claim', 'answer', 'evidence', 'shown'), 'O',
                        (('answer', ('fixed', 'refuted', 'accepted')), ('shown', YES_NO)), text=('against', 'claim')),
}


class Refused(Exception):
    """The command does nothing. The message is the reason, and `code` the exit status."""

    def __init__(self, message: str, code: int = 2):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class Defect:
    rule: str
    location: str
    message: str

    def line(self) -> str:
        return f'{self.rule} {FILE} {self.location} {squash(self.message)}'


def blank(cell: str) -> bool:
    """Whether a cell says nothing: it is empty, or holds only marks such as `-` or `?`."""
    return not re.search(r'\w', cell)


def no_reason(text: str) -> bool:
    return blank(COMMENT.sub('', text)) or squash(text) == 'None.'


class Record:
    """The parts of one record. Raises ValueError for a text with no frontmatter block."""

    def __init__(self, text: str):
        self.front = read_frontmatter(text)
        self.raw = text
        self.text = COMMENT.sub('', text)
        self.titles = [line[3:].strip() for line, prose in prose_lines(self.text) if prose and line.startswith('## ')]
        self.tables: dict[str, tuple[list[dict], list[str]]] = {}

    def value(self, key: str) -> str:
        found = self.front.get(key)
        return found if isinstance(found, str) else ''

    @property
    def mode(self) -> str:
        return self.value('mode')

    def body(self, title: str) -> str:
        """The text of the section without its comments, and '' for a missing one."""
        heading = next((line for line, prose in prose_lines(self.text) if prose and line.startswith('## ')
                        and line[3:].strip() == title), '')
        return section(self.text, heading) if heading else ''

    def none(self, title: str) -> bool:
        return squash(self.body(title)) == 'None.'

    def table(self, title: str) -> tuple[list[dict], list[str]]:
        """The whole rows of the table of a section, and one message for each thing that is no row of it."""
        if title not in self.tables:
            self.tables[title] = self.read_table(title)
        return self.tables[title]

    def read_table(self, title: str) -> tuple[list[dict], list[str]]:
        lines = [line for line in self.body(title).splitlines() if line.strip()]
        if not lines or self.none(title):
            return [], []
        columns = TABLES[title].columns
        rows, problems = [], []
        head = [line for line in lines if line.strip().startswith('|')][:2]
        if len(head) < 2 or not TABLE_RULE.fullmatch(head[1].strip()):
            return [], [f'the section holds no table with the columns {", ".join(columns)}']
        started = 0
        for line in lines:
            if not line.strip().startswith('|'):
                problems.append(f'a line is no row of the table; each row starts with a pipe: {line.strip()[:60]!r}')
                continue
            started += 1
            if started <= 2:
                continue
            try:
                rows += markdown_table('\n'.join([*head, line]))
            except ValueError as error:
                problems.append(str(error))
        header = tuple(markdown_table('\n'.join([*head, head[0]]))[0])
        if header != columns:
            return [], [f'the columns are {", ".join(header)}, and must be {", ".join(columns)}']
        return rows, problems

    def rows(self, title: str) -> list[dict]:
        return self.table(title)[0]

    def hard_choices(self) -> list[str]:
        return [row['id'] for row in self.rows('Choices') if row['hard'] == 'yes']

    def problem(self) -> dict[str, str]:
        """The text after each label of `## Problem`, with its continuation lines."""
        values: dict[str, str] = {}
        label = None
        for line in self.body('Problem').splitlines():
            found = next((name for name in PROBLEM_LABELS if line.startswith(f'{name}:')), None)
            if found:
                label = found
                values[label] = line[len(found) + 1:]
            elif not line.strip() or re.match(r'[-*] ', line):
                label = None
            elif label:
                values[label] += f' {line}'
        return {name: squash(text) for name, text in values.items()}

    def constraints(self) -> list[tuple[str, str]]:
        """(id, text) of each `- K<n>: <text>` item of `## Problem`."""
        found = [CONSTRAINT.fullmatch(item) for item in list_items(self.body('Problem'))]
        return [(match[1], squash(match[2])) for match in found if match]

    def reason(self) -> str:
        """The reason of a skipped record, with a comment that it holds."""
        body = section(self.raw, '## Reason')
        items = list_items(body)
        return items[0] if items else squash(body)


# ------------------------------------------------------------------ the rules

def template_titles() -> list[str]:
    return [line[3:].strip() for line in TEMPLATE.read_text(encoding='utf-8').splitlines() if line.startswith('## ')]


def section_defects(record: Record) -> list[Defect]:
    attacked = ATTACK_SECTIONS if any(row['answer'] == 'yes' for row in record.rows('Triggers')) else ()
    wanted = [title for title in template_titles()
              if (title != 'Triggers' if record.mode == 'full' else title in (*SHORT_SECTIONS, *attacked))]
    found = []
    for title in template_titles():
        count = record.titles.count(title)
        if count > 1:
            found.append(Defect('sections', f'## {title}', f'the heading stands {count} times'))
        if count == 0:
            if title in wanted:
                why = ' when a trigger says yes' if record.mode == 'short' and title in ATTACK_SECTIONS else ''
                found.append(Defect('sections', f'## {title}', f'a {record.mode} record has this heading{why}'))
            continue
        empty = blank(record.body(title)) if title not in TABLES else not record.none(title) and not any(record.table(title))
        if empty:
            found.append(Defect('sections', f'## {title}', 'the section holds nothing; write None. when there is nothing'))
    if 'Problem' in record.titles:
        values = record.problem()
        found += [Defect('sections', '## Problem', f'there is no text after {label}:')
                  for label in PROBLEM_LABELS if blank(values.get(label, ''))]
        ids = [ident for ident, _ in record.constraints()]
        found += [Defect('sections', ident, 'two constraints have this id') for ident in sorted(set(ids)) if ids.count(ident) > 1]
    return found


def table_defects(record: Record, ready: bool) -> list[Defect]:
    found = []
    for title, table in TABLES.items():
        rows, problems = record.table(title)
        found += [Defect('table', f'## {title}', problem) for problem in problems]
        ids = [row['id'] for row in rows] if table.prefix is not None else []
        for number, row in enumerate(rows, 1):
            location = row.get('id') or row.get('choice') or row.get('trigger') or row.get('check') or f'## {title} row {number}'
            if table.prefix is not None:
                if not re.fullmatch(rf'{table.prefix}\d+', row['id']):
                    found.append(Defect('table', f'## {title}', f'row {number} has the id {row["id"]!r}, and an id '
                                        f'reads {table.prefix}<n>'))
                elif ids.index(row['id']) != number - 1:
                    found.append(Defect('table', row['id'], f'two rows of ## {title} have this id'))
            for column, words in table.words:
                if row[column] not in words and (row[column] or column in table.exact):
                    found.append(Defect('table', location, f'the cell {column} holds {row[column]!r}, and must hold one '
                                        f'of {", ".join(words)}'))
            if ready:
                found += [Defect('table', location, f'the cell {column} of ## {title} is empty')
                          for column in table.text if blank(row[column])]
    return found


def trigger_defects(record: Record, ready: bool) -> list[Defect]:
    if 'Triggers' not in record.titles:
        return []  # the rule `sections` names the missing heading
    rows = record.rows('Triggers')
    names = [row['trigger'] for row in rows]
    found = [Defect('triggers', name, 'no row of ## Triggers has this name') for name in TRIGGERS if name not in names]
    found += [Defect('triggers', name, 'two rows of ## Triggers have this name') for name in TRIGGERS if names.count(name) > 1]
    found += [Defect('triggers', name or '## Triggers', f'a row is none of {", ".join(TRIGGERS)}')
              for name in names if name not in TRIGGERS]
    answers: dict[str, set[str]] = {}
    for row in rows:
        name, title = row['trigger'], TRIGGERS.get(row['trigger'])
        if title is None:
            continue
        answers.setdefault(name, set()).add(row['answer'])
        if row['answer'] not in YES_NO:
            found.append(Defect('triggers', name, f'the answer is {row["answer"]!r}, and must be yes or no'))
        elif row['answer'] == 'yes' and title not in record.titles:
            found.append(Defect('triggers', name, f'the answer is yes, so the record needs the heading ## {title}'))
        elif row['answer'] == 'yes' and ready and record.none(title):
            found.append(Defect('triggers', name, f'the answer is yes, and ## {title} says None.'))
        elif row['answer'] == 'no' and ready and blank(row['reason']):
            found.append(Defect('triggers', name, 'the answer is no, and it has no reason'))
    for row in record.rows('Choices'):
        for column, name in (('hard', 'hard'), ('notice', 'visible')):
            if row[column] == 'yes' and 'no' in answers.get(name, ()):
                found.append(Defect('triggers', row['id'], f'the choice has {column}: yes, and the trigger {name} says no'))
    return found


def attack_defects(record: Record, ready: bool) -> list[Defect]:
    if 'Attack' not in record.titles:
        return []  # the rule `sections` names the missing heading
    rows = record.rows('Attack')
    names = [row['check'] for row in rows]
    found = [Defect('attack', name, 'no row of ## Attack has this name') for name in CHECKS if name not in names]
    found += [Defect('attack', name, 'two rows of ## Attack have this name') for name in CHECKS if names.count(name) > 1]
    found += [Defect('attack', name or '## Attack', f'a row is none of {", ".join(CHECKS)}') for name in names if name not in CHECKS]
    if not ready:
        return found
    objections = [row['id'] for row in record.rows('Objections')]
    named: set[str] = set()
    for row in rows:
        found += [Defect('attack', row['check'], f'the check does not say what it {text}')
                  for column, text in (('looked at', 'looked at'), ('found', 'found; write none, or ids of ## Objections'))
                  if blank(row[column])]
        ids = set() if blank(row['found']) or row['found'].strip() == 'none' else {part.strip() for part in row['found'].split(',')}
        found += [Defect('attack', row['check'], f'it found {name!r}, and no objection has this id') for name in sorted(ids - set(objections))]
        named |= ids
    return found + [Defect('attack', name, 'no row of ## Attack names this objection') for name in objections if name not in named]


def depends_on(cell: str) -> set[str] | None:
    """The assumption ids of a `depends on` cell, and None for a cell that says nothing."""
    if blank(cell):
        return None
    return set() if cell.strip().lower() == 'none' else {part.strip() for part in cell.split(',')}


def choice_defects(record: Record) -> list[Defect]:
    """The rules `unshown`, `options` and `shared-premise`."""
    choices, hard = record.rows('Choices'), record.hard_choices()
    found = [Defect('unshown', row['id'], 'the agent decided, the choice is hard to undo or the operator will notice it, '
                    'and shown is not yes')
             for row in choices if row['decided'] == 'agent' and 'yes' in (row['hard'], row['notice']) and row['shown'] != 'yes']
    status = {row['id']: row['status'] for row in record.rows('Assumptions')}
    known = {row['id'] for row in choices}
    for row in record.rows('Options'):
        needs = depends_on(row['depends on'])
        if row['choice'] not in known:
            found.append(Defect('options', row['choice'] or '## Options', f'no choice has this id: {row["option"]!r}'))
        if needs is None:
            found.append(Defect('options', row['choice'] or '## Options', f'the option {row["option"]!r} does not say what it '
                                'depends on; write assumption ids, or none'))
        else:
            found += [Defect('options', row['choice'] or '## Options', f'the option {row["option"]!r} depends on {name!r}, '
                             'and no assumption has this id') for name in sorted(needs - set(status))]
    for choice in hard:
        needs = [depends_on(row['depends on']) for row in record.rows('Options') if row['choice'] == choice]
        if len(needs) < 2:
            found.append(Defect('options', choice, f'the choice is hard to undo and has {len(needs)} options, and it needs two'))
        elif None not in needs:
            found += [Defect('shared-premise', choice, f'each option depends on {name}, which is {status[name] or "open"}')
                      for name in sorted(set.intersection(*needs) & set(status)) if status[name] not in ('tested', 'accepted')]
    return found


def assumption_defects(record: Record) -> list[Defect]:
    """The rules `assumption` and `memory`."""
    hard = record.hard_choices()
    needed = set().union(*(depends_on(row['depends on']) or () for row in record.rows('Options') if row['choice'] in hard))
    found = []
    for row in record.rows('Assumptions'):
        if row['status'] in ('', 'open'):
            found.append(Defect('assumption', row['id'], 'the assumption is open'))
        elif row['status'] == 'tested' and blank(row['evidence']):
            found.append(Defect('assumption', row['id'], 'the assumption is tested, and it has no evidence'))
        elif row['status'] == 'accepted' and row['id'] in needed and blank(NO_MEMORY.sub('', row['memory'], count=1)):
            found.append(Defect('memory', row['id'], 'a choice that is hard to undo depends on it; name its engram record, or '
                                'write none: <reason>'))
    return found


def row_defects(record: Record) -> list[Defect]:
    """The rules `stored-name`, `prior-art`, `risk` and `objection`."""
    found = [Defect('stored-name', row['id'], f'there is no answer for {event}')
             for row in record.rows('Stored names') for event in EVENTS if blank(row[event])]
    for row in record.rows('Prior art'):
        verdict = row['verdict']
        if not verdict:
            found.append(Defect('prior-art', row['id'], 'the problem has no verdict'))
            continue
        if verdict != 'not-searched' and blank(row['queries']):
            found.append(Defect('prior-art', row['id'], f'the verdict is {verdict}, and it names no query'))
        if verdict in ('adopt', 'wrap', 'borrow') and not SOURCE.search(row['sources']):
            found.append(Defect('prior-art', row['id'], f'the verdict is {verdict}, and it names no https source that was opened'))
        if verdict in ('build', 'not-searched') and blank(row['reason']):
            found.append(Defect('prior-art', row['id'], f'the verdict is {verdict}, and it has no reason'))
    for row in record.rows('Risks'):
        found += [Defect('risk', row['id'], f'the risk has no {column}') for column in ('outcome', 'evidence') if blank(row[column])]
    hard = set(record.hard_choices())
    for row in record.rows('Objections'):
        found += [Defect('objection', row['id'], f'the objection has no {column}')
                  for column in ('answer', 'evidence') if blank(row[column])]
        if hard & set(ROW_ID.findall(row['against'])) and row['shown'] != 'yes':
            found.append(Defect('objection', row['id'], 'it is against a choice that is hard to undo, and shown is not yes'))
    return found


def with_reason(value: str, word: str) -> bool:
    return value.startswith(word) and not blank(value[len(word):])


def run_defects(record: Record) -> list[Defect]:
    """The rules `recall` and `challenge`."""
    recall = record.value('recall')
    found = []
    if recall != 'done' and not with_reason(recall, 'unavailable'):
        found.append(Defect('recall', 'recall', f'the value is {recall!r}, and must be done or unavailable (<reason>)'))
    if record.mode != 'full':
        return found
    value = record.value('options-agent')
    if value == 'none needed':
        found += [Defect('challenge', 'options-agent', f'the value is none needed, and {choice} is hard to undo')
                  for choice in record.hard_choices()]
    elif value != 'done' and not with_reason(value, 'not-run'):
        found.append(Defect('challenge', 'options-agent', f'the value is {value!r}, and must be done or not-run (<reason>)'))
    return found


def defects(text: str, ready: bool = False) -> list[Defect]:
    """The defects of a record. Raises ValueError for a text with no frontmatter block."""
    record = Record(text)
    if record.mode not in MODES:
        return [Defect('mode', 'mode', f'the mode is {record.mode!r}, and must be one of {", ".join(MODES)}')]
    if record.mode == 'skipped':
        reason = record.reason()
        return [Defect('reason', '## Reason', 'a skipped exploration needs a reason')] if no_reason(reason) else []
    found = []
    if record.value('status') not in STATUSES:
        found.append(Defect('status', 'status', f'the status is {record.value("status")!r}, and must be one of '
                            f'{", ".join(STATUSES)}'))
    found += section_defects(record) + table_defects(record, ready)
    if record.mode == 'short':
        found += trigger_defects(record, ready)
    found += attack_defects(record, ready)
    if ready:
        found += choice_defects(record) + assumption_defects(record) + row_defects(record) + run_defects(record)
    return found


# ------------------------------------------------------------------ the place of a record

def repository_id(root: Path) -> str:
    """The directory of the repository under `explore/`: the same for each worktree."""
    origin = git(root, 'remote', 'get-url', 'origin')
    if origin.returncode == 0:
        return suite.repo_id(origin.stdout)
    common = git(root, 'rev-parse', '--path-format=absolute', '--git-common-dir')
    if common.returncode:
        raise Refused(f'{root} is in no git repository')
    return 'local/' + hashlib.sha256(os.path.realpath(common.stdout.strip()).encode()).hexdigest()[:12]


def records_dir(state: Path, root: Path) -> Path:
    explore = state / 'explore'
    directory = explore / repository_id(root)
    if not directory.resolve().is_relative_to(explore.resolve()):
        raise Refused(f'the directory of the repository would leave {explore}')
    return directory


def record_path(state: Path, root: Path, name: str) -> Path:
    if not NAME.fullmatch(name):
        raise Refused(f'the name {name!r} is not kebab-case, such as shelf-log')
    directory = records_dir(state, root)
    if (directory / name).resolve() != directory.resolve() / name:
        raise Refused(f'the directory of {name} would leave {directory}')
    return directory / name / FILE


def read_record(path: Path) -> str:
    try:
        text = path.read_text(encoding='utf-8')
        read_frontmatter(text)
    except (OSError, ValueError) as error:
        raise Refused(f'{path} cannot be read: {error}') from None
    return text


# ------------------------------------------------------------------ commands

def new_text(name: str, mode: str) -> str:
    """The template as the record NAME, with the sections of MODE."""
    parts = re.split(r'(?m)^(?=## )', TEMPLATE.read_text(encoding='utf-8'))
    kept = [part for part in parts[1:]
            if (part[3:].split('\n')[0].strip() in SHORT_SECTIONS if mode == 'short' else not part.startswith('## Triggers'))]
    head = set_frontmatter(set_frontmatter(parts[0], 'name', name), 'mode', mode)
    if mode == 'short':
        head = re.sub(r'(?m)^options-agent:.*\n', '', head)
    return head.replace('# Exploration\n', f'# Exploration: {name}\n') + ''.join(kept)


def new(path: Path, name: str, mode: str) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open('x', encoding='utf-8') as record:
            record.write(new_text(name, mode))
    except FileExistsError:
        raise Refused(f'{name} has a record: {path}') from None
    print(path)
    return 0


def list_records(directory: Path) -> int:
    for path in sorted(directory.glob(f'*/{FILE}')):
        try:
            record = Record(path.read_text(encoding='utf-8'))
            status = record.value('status') or 'unreadable'
            count = len(list_items(record.body('Not yet specified')))
        except (OSError, ValueError):
            status, count = 'unreadable', 0
        if status != 'adopted':
            print(f'{path.parent.name} {status} {count} {path}')
    return 0


def check(path: Path, ready: bool) -> int:
    found = defects(read_record(path), ready)
    for defect in found:
        print(defect.line())
    return 1 if found else 0


def secret_places(text: str) -> list[str]:
    """The heading over each line that looks like a credential, and `the frontmatter` before the first heading.

    The wider pattern of the review does not read the path of an https link, because it matches the commit id in one."""
    places, place = [], 'the frontmatter'
    for line in text.splitlines():
        found = CREDENTIAL.search(line) or LOGIN.search(line) or secret_quote().search(LINK_PATH.sub('', line))
        if line.startswith('## '):
            place = 'a heading' if found else line
        if found and place not in places:
            places.append(place)
    return places


def change_file(root: Path) -> Path:
    """The path of the new `explore.md` of a change. Raises Refused when the change has one, or is no directory."""
    if not root.is_dir():
        raise Refused(f'the change root {root} is no directory')
    target = root / FILE
    if target.exists() or target.is_symlink():
        raise Refused(f'the change has a record: {target}')
    return target


def write_new(target: Path, text: str) -> None:
    places = secret_places(text)
    if places:
        raise Refused(f'a line looks like a secret, in {", ".join(places)}', 1)
    with target.open('x', encoding='utf-8') as file:
        file.write(text)


def adopt(path: Path, root: Path) -> int:
    target, text = change_file(root), read_record(path)
    status = Record(text).value('status')
    if status in ('not-building', 'adopted'):
        raise Refused(f'the status of the record is {status}', 1)
    if check(path, ready=True):
        return 1
    adopted = set_frontmatter(text, 'status', 'adopted')
    write_new(target, adopted)
    try:
        path.write_text(adopted, encoding='utf-8')
    except OSError:
        target.unlink()
        raise
    print(target)
    return 0


def skip(root: Path, reason: str) -> int:
    target, name = change_file(root), root.resolve().name
    reason = ' '.join(reason.splitlines()).strip()
    if no_reason(reason):
        raise Refused('a skipped exploration needs a reason')
    if not NAME.fullmatch(name):
        raise Refused(f'the name of the change {name!r} is not kebab-case')
    write_new(target, f'---\nname: {name}\nmode: skipped\nstatus: adopted\n---\n# Exploration: {name}\n\n## Reason\n\n- {reason}\n')
    print(target)
    return 0


def ask_each(questions: list[tuple], judge: Path | None) -> tuple[dict, str]:
    """Ask the judge each (key, question, lines), where LINES is the state. Returns the probability of each answer by its key, and
    the line that says what happened. A line that looks like a secret does not reach the judge, and a judge that is not
    available ends the run."""
    command, missing = suite.judge_command(judge)
    if command is None:
        return {}, missing
    found, asked, cost, stopped = {}, 0, 0.0, ''
    for key, question, lines in questions:
        if asked == JUDGE_LIMIT:
            stopped = f', stopped at the limit of {JUDGE_LIMIT} questions'
            break
        kept = suite.secret_free(suite.secret_free([squash(line) for line in lines]), LOGIN)
        answer = suite.ask_judge('\n'.join(kept), command, question=question)
        if 'unavailable' in answer:
            stopped = f', stopped: judge unavailable ({answer["unavailable"]})'
            break
        asked += 1
        if answer.ok:
            found[key] = answer['probability']
            cost += answer['cost_usd']
    return found, f'judge: {asked} questions, {cost:.3f} USD{stopped}'


NOTICE = 'Will the person who uses this tool notice this choice in use?'
HARD = 'Is this choice hard to undo after data or users depend on it?'
DEPENDS = 'Does this option work only when this assumption is true?'


def flag_questions(record: Record) -> list[tuple]:
    """The questions about the cells that say no. No question can lower the attention of the operator."""
    asked = []
    for row in record.rows('Choices'):
        if row['decided'] == 'agent':
            lines = [f'Question: {row["question"]}', f'Choice: {row["answer"]}']
            asked += [((row['id'], column), question, lines) for column, question in (('notice', NOTICE), ('hard', HARD))
                      if row[column] == 'no']
    for number, option in enumerate(record.rows('Options'), 1):
        named = depends_on(option['depends on']) or set()
        asked += [((f'{option["choice"]}/{row["id"]}', 'depends', number), DEPENDS,
                   [f'Option: {option["option"]}', f'Assumption: {row["assumption"]}'])
                  for row in record.rows('Assumptions') if row['id'] not in named]
    return asked


def flags(path: Path, judge: Path | None) -> int:
    record = Record(read_record(path))
    options = record.rows('Options')
    found, line = ask_each(flag_questions(record), judge)
    for (row, question, *number), probability in found.items():
        if probability >= FLAG_AT:
            message = {'notice': 'the operator can notice this choice', 'hard': 'this choice can be hard to undo'}.get(question)
            message = message or f'the option {options[number[0] - 1]["option"]!r} can depend on the assumption that it does not name'
            print(f'flag {row} {question} {probability:.2f} {squash(message)}')
    print(line)
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--state-dir', type=Path, default=suite.STATE, help='where the records are (default %(default)s)')
    commands = parser.add_subparsers(dest='command', required=True)
    new_parser = commands.add_parser('new', help='write a new record')
    new_parser.add_argument('name')
    new_parser.add_argument('--mode', choices=('full', 'short'), default='short')
    commands.add_parser('list', help='print the records that no change adopted')
    check_parser = commands.add_parser('check', help='print the defects of a record')
    check_parser.add_argument('name')
    check_parser.add_argument('--ready', action='store_true', help='apply the rules of a ready record')
    adopt_parser = commands.add_parser('adopt', help='move a ready record into a change')
    adopt_parser.add_argument('name')
    skip_parser = commands.add_parser('skip', help='record why a change has no exploration')
    skip_parser.add_argument('--reason', required=True)
    for command in (adopt_parser, skip_parser):
        command.add_argument('--change-root', type=Path, required=True, help='the directory of the change')
    flags_parser = commands.add_parser('flags', help='ask the judge about the cells that say no')
    flags_parser.add_argument('name')
    flags_parser.add_argument('--judge', type=Path, help=f'the judge command (default ${suite.JUDGE_VARIABLE})')
    args = parser.parse_args(argv)
    root = Path.cwd()
    try:
        if args.command == 'list':
            return list_records(records_dir(args.state_dir, root))
        if args.command == 'skip':
            return skip(args.change_root, args.reason)
        path = record_path(args.state_dir, root, args.name)
        if args.command == 'new':
            return new(path, args.name, args.mode)
        if args.command == 'flags':
            return flags(path, args.judge)
        if args.command == 'adopt':
            return adopt(path, args.change_root)
        return check(path, args.ready)
    except (Refused, OSError, subprocess.SubprocessError) as error:
        print(f'explore_record: {error}', file=sys.stderr)
        return getattr(error, 'code', 2)


if __name__ == '__main__':
    sys.exit(main())
