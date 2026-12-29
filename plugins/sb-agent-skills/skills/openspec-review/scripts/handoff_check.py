#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["jsonschema>=4.18"]
# ///
"""Check one lens envelope of the OpenSpec review step.

    handoff_check.py <file> [--change-root <dir>] [--expect-change <name>] [--expect-phase <phase>]
                     [--expect-head <sha>] [--prior <file>]

The file must match review_handoff_schema.json, then the rules JSON Schema cannot state: the file
stem equals `agent`, or is `osr-verify-<k>` for `osr-verify` (stem), a batch envelope holds `batch` equal to `k`
and any other envelope holds no `batch` (batch), finding ids are unique and start with the prefix that the schema's `lenses`
object maps to the agent (id-prefix), every finding has evidence, every quote is at most 200
characters, a duplication finding carries a collapse with two or more replaces and a
`duplication_kind` whose severity the schema's `duplication_kinds` object allows (duplication-kind),
a finding of a category in the schema's `phase_severities` object has a severity its phase allows (phase-severity),
a `blocker` or `should-fix` finding carries `consequence` (consequence), a key that the schema's `agent_rules` object
gives to some agents appears in no other agent's envelope, and an agent with rule severities writes no other severity
(agent-rules), a `blocker` of an `osr-plan-*` agent has an evidence item of the artifact form that cites a delta spec
(`specs/<capability>/spec.md`), proposal.md, clarify.md or .openspec.yaml (plan-blocker-basis), an envelope of a plan
agent holds at most the findings and the questions of the schema's `plan_caps` object (finding-cap), each `intent`
item that names no requirement names one or more tasks or has an `unaddressed` blocker that quotes it, and with
--change-root each requirement an item names is a requirement of the delta specs and each task an item names holds a
read check in tasks.md (intent), and no agent writes a finding of the category `unasked`, which
the merge writes from the intent list (intent),
an `osr-verify` finding of a category in the schema's `verify_categories` object has that category's severity and
consequence, and a test-honesty category cites a test file and line (verify-category), each `requirements` entry names
a requirement once, and with --change-root a requirement of the delta specs (requirements),
every finding has a `scope` (scope), a finding outside `in-change` has a `scope_basis` of the artifact form
that cites proposal.md or design.md (scope-basis), with --change-root that basis heading is a heading of the
cited artifact at any `#` level and its quote is under it with whitespace squashed (scope-basis), the
quote-length and secret rules hold for the basis too, with --prior every `prior` id is the `id` of an entry
of that JSON array (prior), a not-applicable envelope is empty, a partial envelope names at least one gap (partial-gaps),
`generated_at` is an RFC 3339 time with the offset Z or +00:00 (generated-at), a plan-phase row
carries no `verified`, with --change-root every matrix scenario is a `#### Scenario:` heading of the
change's delta specs, the `covered_by` of a row is a list of items of one form each, its `test` names one test,
its task item belongs to a post-merge row alone, and each run number names a line of the verification-runs.txt
beside the envelope (covered-by), and no quote, claim, action, notes or gaps entry, matrix cell or item holds a secret
(secret_quote() in openspec_review_lib: an assignment to a key-like name, a bearer token, a long
base64 or hex run, or a shape from suite_review's credential table; a path, an rg pattern, a long name
with no digit and a Go test function name are not one). Each --expect value given must equal the
envelope's field (identity). A finding or row that is not an object is reported by the schema and
skipped by the rules.

Exit 0 when the envelope passes. Exit 1 with one `<rule>: <detail>` line per problem on standard
output, never a traceback. Exit 2 with an `unreadable:` line on standard error for a usage error or
an unreadable file, such as one that is no JSON or is nested too deeply to read. Exit 3 with an
`unreadable-prior:` line on standard error when the --prior file is absent or is no JSON array of
objects with an id: that file is the controller's, so the envelope is not at fault.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import re
import sys

import jsonschema
from jsonschema.exceptions import best_match

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from openspec_review_lib import (  # noqa: E402
    ENVELOPE_ITEM_FORMS, PLAN_BASIS, NonFiniteNumber, PriorUnreadable, artifact_text, delta_requirements, delta_scenarios, dependency_text, envelope_batch, handoff_schema, heading_line, prior_ids_of,
    quote_present, run_lines, scope_words, secret_quote, squash, strict_loads, task_read_checks,
)

QUOTE_LIMIT = 200
BASIS_ARTIFACTS = ('proposal.md', 'design.md')
PLAN_AGENT = 'osr-plan-'  # the name prefix of the plan agents
MERGE_CATEGORIES = ('unasked',)  # the categories that the merge alone writes
DRIFT_CATEGORIES = ('duplication', 'decision-drift')  # the categories that take the consequence drift
# RFC 3339 date-time in UTC. datetime.fromisoformat also reads week dates, a space separator and -00:00,
# so the pattern decides the form and fromisoformat the calendar.
GENERATED_AT = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)')


def schema_problems(data, schema: dict) -> list[str]:
    validator = jsonschema.Draft202012Validator(schema)
    problems = []
    for error in sorted(validator.iter_errors(data), key=lambda e: [str(p) for p in e.absolute_path]):
        where = '/'.join(str(p) for p in error.absolute_path) or '<root>'
        message = error.message
        if error.validator == 'oneOf' and error.context:
            # The oneOf message echoes the whole item. The error of the form that the item's keys pick says what is wrong.
            instance = error.instance if isinstance(error.instance, dict) else {}
            form = 2 if 'dependency' in instance else 1 if 'artifact' in instance else 0
            closest = best_match([e for e in error.context if e.schema_path[0] == form] or error.context)
            if closest.validator == 'maxLength':
                continue  # the quote-length rule names the finding, and this message would repeat the whole quote
            where = '/'.join([where, *(str(p) for p in closest.relative_path)])
            message = closest.message
        problems.append(f'schema: {where}: {message}')
    return problems


def dicts(value) -> list[dict]:
    """The dict items of a list field; anything else is a schema problem that schema_problems already names."""
    return [item for item in (value if isinstance(value, list) else []) if isinstance(item, dict)]


def strings(value) -> list[str]:
    return [item for item in (value if isinstance(value, list) else []) if isinstance(item, str)]


def text(value) -> str:
    """A string field as text; a value of another type is a schema problem and reads as empty here."""
    return value if isinstance(value, str) else ''


def identity_problems(data: dict, change: str | None = None, phase: str | None = None, head: str | None = None) -> list[str]:
    """One `identity` line per expected value that the envelope does not hold. None means not expected."""
    problems = []
    for field, want in (('change', change), ('phase', phase), ('head', head)):
        if want is not None and data.get(field) != want:
            problems.append(f'identity: {field} is {data.get(field)!r}, expected {want!r}')
    return problems


def generated_at_problem(value) -> str | None:
    if isinstance(value, str) and GENERATED_AT.fullmatch(value):
        try:
            datetime.fromisoformat(value)
            return None
        except ValueError:
            pass
    return f'generated-at: {value!r} is not an RFC 3339 time with the offset Z or +00:00'


def phase_severity_problems(finding: dict, phase, severities: dict) -> list[str]:
    """A finding whose category has severities by phase in the schema, with a severity the phase does not allow."""
    allowed = severities.get(finding.get('category'), {}).get(phase)
    if allowed is None or finding.get('severity') in allowed:
        return []
    return [f'phase-severity: finding {finding.get("id")} of category {finding.get("category")} has severity '
            f'{finding.get("severity")!r} in the {phase} phase, allowed: {", ".join(allowed)}']


CONSEQUENCE_SEVERITIES = ('blocker', 'should-fix')


def agent_rule_problems(data: dict, rules: dict) -> list[str]:
    """The rules of the schema's `agent_rules` object: a key that the object gives to some agents is theirs alone,
    and an agent with `severities` writes only those."""
    agent = text(data.get('agent'))
    owners: dict[str, list[str]] = {}
    for owner, rule in rules.items():
        for key in rule.get('keys', []):
            owners.setdefault(key, []).append(owner)
    problems = []
    for key, names in owners.items():
        if key in data and agent not in names:
            problems.append(f'agent-rules: {agent} writes `{key}`, a key of {", ".join(names)} only')
    allowed = rules.get(agent, {}).get('severities')
    if agent == handoff_schema()['deep']['agent'] and data.get('phase') == 'implementation':
        allowed = rules['osr-verify']['severities']  # the deep pass takes the rules of the phase agent
    if allowed:
        for finding in dicts(data.get('findings')):
            if finding.get('severity') not in allowed:
                problems.append(f'agent-rules: finding {finding.get("id")} of {agent} has severity {finding.get("severity")!r}; '
                                f'{agent} writes only {", ".join(allowed)}, and a remark with no consequence goes to notes')
    return problems


def plan_problems(data: dict, caps: dict, change_root: Path | None) -> list[str]:
    """The rules of a plan agent's envelope: a blocker quotes what it breaks, the caps on findings and questions, and
    the intent list. The merge writes `unasked` from that list, so no agent writes the category."""
    agent = text(data.get('agent'))
    findings = dicts(data.get('findings'))
    problems = []
    for finding in findings:
        if finding.get('category') in MERGE_CATEGORIES:
            problems.append(f'intent: finding {finding.get("id")} has the category {finding["category"]}, which the merge writes '
                            'from the intent list; map the requirement in `intent` instead')
    if not (agent.startswith(PLAN_AGENT) or (agent == handoff_schema()['deep']['agent'] and data.get('phase') == 'plan')):
        return problems
    for finding in findings:
        if finding.get('severity') != 'blocker':
            continue
        cited = [item for item in dicts(finding.get('evidence')) if 'artifact' in item and 'path' not in item]
        if not any(PLAN_BASIS.fullmatch(text(item.get('artifact'))) for item in cited):
            problems.append(f'plan-blocker-basis: blocker {finding.get("id")} of {agent} quotes no line it breaks; cite a delta spec '
                            '(specs/<capability>/spec.md), proposal.md, clarify.md or .openspec.yaml in the artifact form, '
                            'or take the lower severity')
    if len(findings) > caps['findings']:
        problems.append(f'finding-cap: {agent} holds {len(findings)} findings, limit {caps["findings"]}; keep the ones with the '
                        'widest consequence, and leave the rest out')
    asked = strings(data.get('questions'))
    if len(asked) > caps['questions']:
        problems.append(f'finding-cap: {agent} asks {len(asked)} questions, limit {caps["questions"]}; ask only what no file '
                        'or command answers and what changes a behaviour of the change')
    known = set(delta_requirements(change_root)) if change_root is not None else None
    read_tasks = ({check.task for check in task_read_checks(change_root) if check.whole}
                  if change_root is not None else None)
    quotes = [squash(text(item.get('quote'))) for finding in findings if finding.get('category') == 'unaddressed'
              and finding.get('severity') == 'blocker' for item in dicts(finding.get('evidence'))]
    for entry in dicts(data.get('intent')):
        item = squash(text(entry.get('item')))
        names = strings(entry.get('requirements'))
        tasks = strings(entry.get('tasks'))
        bare = [] if read_tasks is None else [number for number in tasks if number not in read_tasks]
        if not names and not any(quote and (quote in item or item in quote) for quote in quotes):
            if not tasks:
                problems.append(f'intent: the {entry.get("source")} item {text(entry.get("item"))[:80]!r} names no requirement and '
                                'no task, and no unaddressed blocker quotes it')
            for number in bare:
                problems.append(f'intent: the item {text(entry.get("item"))[:80]!r} names task {number}, which holds no read check '
                                'in tasks.md, and no unaddressed blocker quotes the item')
        elif names:
            for number in bare:
                problems.append(f'intent: the item {text(entry.get("item"))[:80]!r} names task {number}, which holds no read check '
                                'in tasks.md')
        for name in names:
            if known is not None and name not in known:
                problems.append(f'intent: the requirement {name!r} of the item {text(entry.get("item"))[:80]!r} is no '
                                'requirement of the delta specs')
    return problems


def consequence_problems(finding: dict) -> list[str]:
    """A blocker or should-fix finding needs a consequence, and only a duplication finding takes `drift`: the schema
    checks the word, this rule its presence and its category."""
    if finding.get('severity') in CONSEQUENCE_SEVERITIES and 'consequence' not in finding:
        return [f'consequence: finding {finding.get("id")} is a {finding["severity"]} with no consequence; give one of the '
                'consequence_definitions words, or make it a suggestion']
    if finding.get('consequence') == 'drift' and finding.get('category') not in DRIFT_CATEGORIES:
        return [f'consequence: finding {finding.get("id")} has the consequence drift, which only a duplication or a '
                'decision-drift finding takes']
    return []


def verify_problems(data: dict, categories: dict, change_root: Path | None, secret) -> list[str]:
    """The rules of an osr-verify envelope: each category of VERIFY_CATEGORIES has its severity and consequence, a
    test-honesty finding cites the test by path and line, and each requirement is graded once. With CHANGE_ROOT a
    graded requirement must be one of the delta specs."""
    if text(data.get('agent')) != 'osr-verify':
        return []
    problems = []
    for finding in dicts(data.get('findings')):
        rule = categories.get(finding.get('category'))
        if not rule:
            continue
        fid = finding.get('id')
        if (finding.get('severity'), finding.get('consequence')) != (rule['severity'], rule['consequence']):
            problems.append(f'verify-category: finding {fid} of category {finding["category"]} must be a {rule["severity"]} '
                            f'with consequence {rule["consequence"]}')
        if rule.get('test') and not any('path' in item and 'line' in item for item in dicts(finding.get('evidence'))):
            problems.append(f'verify-category: finding {fid} of category {finding["category"]} must cite the test by path and line')
    names = [text(entry.get('requirement')) for entry in dicts(data.get('requirements'))]
    for name in sorted({name for name in names if names.count(name) > 1}):
        problems.append(f'requirements: the requirement {name!r} is graded {names.count(name)} times')
    known = set(delta_requirements(change_root)) if change_root is not None else None
    for entry in dicts(data.get('requirements')):
        name = text(entry.get('requirement'))
        if known is not None and name not in known:
            problems.append(f'requirements: {name!r} is no ADDED or MODIFIED requirement of the delta specs')
        for number, item in enumerate(dicts(entry.get('evidence'))):
            problems.extend(item_problems(f'requirement {name[:60]!r}', item, secret, 'evidence', number))
        if secret.search(text(entry.get('reason'))):
            problems.append(f'secret: requirement {name[:60]!r} holds a secret-looking string in reason')
    return problems


def duplication_problems(finding: dict, kinds: dict) -> list[str]:
    fid, kind = finding.get('id'), finding.get('duplication_kind')
    if finding.get('category') != 'duplication':
        return [f'duplication-kind: finding {fid} is no duplication finding and carries duplication_kind'] if kind is not None else []
    if not isinstance(kind, str) or kind not in kinds:
        return [f'duplication-kind: duplication finding {fid} needs a duplication_kind, one of {", ".join(kinds)}']
    if finding.get('severity') not in kinds[kind]:
        return [f'duplication-kind: finding {fid} of kind {kind} has severity {finding.get("severity")!r}, allowed: {", ".join(kinds[kind])}']
    return []


def item_problems(fid, item: dict, secret, part: str, number: int | None = None) -> list[str]:
    """The quote-length and secret rules of one evidence item, or of the scope_basis when PART is `scope_basis`."""
    problems = []
    quote = text(item.get('quote'))
    where = f'{part} {number}' if number is not None else part
    if len(quote) > QUOTE_LIMIT:
        problems.append(f'quote-length: finding {fid} {where} quotes {len(quote)} characters, limit {QUOTE_LIMIT}.'
                        ' Quote one part of the sentence, and cut at a clause break')
    if secret.search(quote):
        problems.append(f'secret: finding {fid} quotes a secret-looking string' + (' in scope_basis' if part == 'scope_basis' else ''))
    for field in ('path', 'artifact', 'heading'):
        if secret.search(text(item.get(field))):
            problems.append(f'secret: finding {fid} holds a secret-looking string in {part} {field}')
    if secret.search(dependency_text(text(item.get('dependency')))):
        problems.append(f'secret: finding {fid} holds a secret-looking string in {part} dependency')
    return problems


def scope_problems(finding: dict, change_root: Path | None, secret, scopes: list[str]) -> list[str]:
    """The scope rules: a scope on every finding, and a scope_basis that quotes proposal.md or design.md outside in-change."""
    fid, scope, basis = finding.get('id'), finding.get('scope'), finding.get('scope_basis')
    if 'scope' not in finding:
        return [f'scope: finding {fid} has no scope; write {", ".join(scopes)}']
    if basis is None:
        if scope in scopes and scope != 'in-change':
            return [f'scope-basis: finding {fid} has scope {scope} and no scope_basis;'
                    ' cite the heading of proposal.md or design.md that it goes against']
        return []
    if not isinstance(basis, dict):
        return []  # a schema problem
    problems = item_problems(fid, basis, secret, 'scope_basis')
    artifact = basis.get('artifact')
    if artifact not in BASIS_ARTIFACTS:
        cited = repr(artifact) if 'artifact' in basis else 'no artifact'
        problems.append(f'scope-basis: finding {fid} scope_basis cites {cited}; it must cite proposal.md or design.md'
                        ' with artifact, heading and quote')
        return problems
    if change_root is None or problems:
        return problems
    heading = text(basis.get('heading'))
    body = artifact_text(change_root, artifact)
    if body is None or heading_line(body, heading) is None:
        problems.append(f'scope-basis: finding {fid} scope_basis heading {heading!r} is no heading of {artifact}')
    elif not quote_present(basis, change_root, heading=heading):
        problems.append(f'scope-basis: finding {fid} scope_basis quote is not under the heading {heading!r} of {artifact}')
    return problems


def rule_problems(data: dict, stem: str, change_root: Path | None, secret=None, schema: dict | None = None,
                  prior_ids: set[str] | None = None) -> list[str]:
    secret = secret or secret_quote()
    schema = schema or handoff_schema()
    problems = []
    batch = envelope_batch(stem)
    if data.get('agent') != ('osr-verify' if batch else stem):
        problems.append(f'stem: file stem {stem!r} differs from agent {data.get("agent")!r}')
    if batch and data.get('batch') != batch:
        problems.append(f'batch: {stem}.json must hold batch {batch}, not {data.get("batch")!r}')
    if not batch and 'batch' in data:
        problems.append(f'batch: {stem}.json is no batch envelope, so it holds no batch key')
    findings = dicts(data.get('findings'))
    matrix = dicts(data.get('matrix'))
    ids = [f.get('id') for f in findings if isinstance(f.get('id'), str)]
    for duplicate in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f'unique-ids: finding id {duplicate!r} appears {ids.count(duplicate)} times')
    problems.extend(agent_rule_problems(data, schema['agent_rules']))
    problems.extend(plan_problems(data, schema['plan_caps'], change_root))
    problems.extend(verify_problems(data, schema['verify_categories'], change_root, secret))
    prefix = schema['lenses'].get(text(data.get('agent')).removeprefix('osr-'))
    for finding in findings:
        fid = finding.get('id')
        if prefix and isinstance(fid, str) and fid.rpartition('-')[0] != prefix:
            problems.append(f'id-prefix: finding id {fid!r} does not start with {prefix}-, the prefix of {data.get("agent")}')
        if not finding.get('evidence'):
            problems.append(f'evidence: finding {fid} has no evidence')
        for number, item in enumerate(dicts(finding.get('evidence'))):
            problems.extend(item_problems(fid, item, secret, 'evidence', number))
        for field in ('claim', 'action'):
            if secret.search(text(finding.get(field))):
                problems.append(f'secret: finding {fid} holds a secret-looking string in {field}')
        collapse = finding.get('collapse') if isinstance(finding.get('collapse'), dict) else {}
        for field in ('target', 'location'):
            if secret.search(text(collapse.get(field))):
                problems.append(f'secret: finding {fid} holds a secret-looking string in collapse {field}')
        replaces = strings(collapse.get('replaces'))
        for entry in replaces:
            if secret.search(entry):
                problems.append(f'secret: finding {fid} holds a secret-looking string in collapse replaces')
        if finding.get('category') == 'duplication' and len(replaces) < 2:
            problems.append(f'collapse: duplication finding {fid} needs a collapse with two or more replaces')
        problems.extend(duplication_problems(finding, schema['duplication_kinds']))
        problems.extend(phase_severity_problems(finding, data.get('phase'), schema['phase_severities']))
        problems.extend(consequence_problems(finding))
        problems.extend(scope_problems(finding, change_root, secret, scope_words()))
        if prior_ids is not None and isinstance(finding.get('prior'), str) and finding['prior'] not in prior_ids:
            problems.append(f'prior: finding {fid} names {finding["prior"]}, which the prior file does not hold')
    for field in ('notes', 'gaps'):
        for entry in strings(data.get(field)):
            if secret.search(entry):
                problems.append(f'secret: a {field} entry holds a secret-looking string')
    if secret.search(text(data.get('change'))):  # head is a commit id by definition
        problems.append('secret: change holds a secret-looking string')
    problem = generated_at_problem(data.get('generated_at'))
    if problem:
        problems.append(problem)
    for row in matrix:
        for field in ('scenario', 'reason'):
            if secret.search(text(row.get(field))):
                problems.append(f'secret: matrix row {row.get("scenario")!r} holds a secret-looking string in {field}')
        problems.extend(covered_by_problems(row, secret))
    if data.get('status') == 'not-applicable' and (findings or matrix):
        problems.append('not-applicable: a not-applicable envelope must have no findings and no matrix rows')
    if data.get('status') == 'partial' and not any(gap.strip() for gap in strings(data.get('gaps'))):
        problems.append('partial-gaps: a partial envelope must name at least one gap')
    if data.get('phase') == 'plan':
        for row in matrix:
            if 'verified' in row:
                problems.append(f'verified: plan-phase row {row.get("scenario")!r} carries verified')
    if change_root is not None:
        known = set(delta_scenarios(change_root))
        for row in matrix:
            scenario = row.get('scenario')
            if not isinstance(scenario, str) or scenario not in known:
                problems.append(f'scenario: matrix row {scenario!r} is no heading of the delta specs')
    return problems


ITEM_HELP = ('covered_by is a list of items, such as [{"file": "tests/t.py", "test": "ATests::test_a"}, {"run": 9}]. '
             'An item is {"file"} with an optional "test", {"run": <line of verification-runs.txt>}, or {"task"} in a post-merge row')
IDENTIFIER_START = re.compile(r'[A-Za-z_][\w.:/-]*')
# wider than TEST_FILE of the merge, which reads the text cells of older reviews: a path in a name is no name
SOURCE_FILE = re.compile(r'\S+\.(?:py|go|ts|tsx|js|jsx|mjs|kt|java|rb|sh|bats|rs|c|cc|cpp|cs|swift|php|exs|yaml|yml)\b')


def identifier(text: str) -> bool:
    """Whether TEXT starts with a test identifier: a word with `_`, `::` or an inner `.`, or `test` and then a
    capital, a digit or `_`. A test title of another runner, such as `login and logout`, starts with none."""
    found = IDENTIFIER_START.match(text)
    word = found[0] if found else ''
    return '_' in word or '::' in word or '.' in word.strip('.') or bool(re.match(r'[Tt]est[A-Z0-9_]', word))


def name_problem(name: str) -> str | None:
    """What to write in place of the `test` NAME, or None for a name of one test."""
    name = name.strip()
    outside, count = name, 1
    while count:
        outside, count = re.subn(r'\[[^\[\]]*\]', '', outside)
    parts = [part.strip() for part in re.split(r'[,|+&]|\s(?:and|or)\s', outside)]
    if ';' in name or (len(parts) > 1 and all(identifier(part) for part in parts)):
        return 'write one item for each test'
    if identifier(name) and re.search(r'\[[^\]]*[,|]', name):
        return 'write one item for each case, or name the function without brackets'
    if identifier(name) and re.match(r'[\w.:/-]+(\[.*\])?\s+\(', name):
        return 'name the test alone, and put the note in `reason`'
    if re.match(r'(?i)runs?\s+\d', name):
        return 'write a recorded run as its own item {"run": <line number>}'
    if re.match(SOURCE_FILE.pattern + r'(::|: |$)', name):
        return 'put the path in "file" and the name of the test in "test"'
    return None


def covered_by_problems(row: dict, secret) -> list[str]:
    """The rules of the items of one matrix row."""
    where = f'matrix row {row.get("scenario")!r}'
    covered_by = row.get('covered_by')
    if not isinstance(covered_by, list):
        return [f'covered-by: {where}: {ITEM_HELP}'] + (
            [f'secret: {where} holds a secret-looking string in covered_by'] if secret.search(text(covered_by)) else [])
    problems = []
    for item in covered_by:
        if not isinstance(item, dict) or set(item) not in ENVELOPE_ITEM_FORMS:
            problems.append(f'covered-by: {where}: {ITEM_HELP}')
            continue
        for field in ('file', 'test', 'task'):
            if secret.search(text(item.get(field))):
                problems.append(f'secret: {where} holds a secret-looking string in covered_by {field}')
        file = text(item.get('file'))
        if any(mark in file for mark in ('::', ': ', ';', ',')) or len(SOURCE_FILE.findall(file)) > 1:
            problems.append(f'covered-by: {where}: a "file" holds one path; put the name of a test in "test", '
                            'and write one item for each test')
        wrong = name_problem(text(item.get('test')))
        if wrong:
            problems.append(f'covered-by: {where}: the test {item["test"]!r}: {wrong}')
    tasks = [item for item in covered_by if isinstance(item, dict) and 'task' in item]
    post_merge = row.get('status') == 'post-merge'
    if (post_merge and not (len(covered_by) == 1 and tasks)) or (not post_merge and tasks):
        problems.append(f'covered-by: {where}: a post-merge row holds one {{"task"}} item, and no other row holds one')
    return problems


def run_number_problems(data: dict, runs: Path) -> list[str]:
    """Each `run` item of DATA whose number names no line of the runs file RUNS."""
    numbers = {number for number, _ in run_lines(runs.read_text(errors='replace'))}
    return [f'covered-by: matrix row {row.get("scenario")!r} names line {item["run"]} of {runs.name}, which holds no run'
            for row in dicts(data.get('matrix')) for item in dicts(row.get('covered_by'))
            if isinstance(item.get('run'), int) and item['run'] not in numbers]


def check(path: Path, change_root: Path | None, change: str | None = None, phase: str | None = None,
          head: str | None = None, prior_ids: set[str] | None = None) -> list[str]:
    try:
        data = strict_loads(path.read_text())
    except NonFiniteNumber as error:
        return [f'non-finite: {error}']
    schema = handoff_schema()
    problems = schema_problems(data, schema)
    if not isinstance(data, dict):
        return problems
    try:
        problems += rule_problems(data, path.stem, change_root, schema=schema, prior_ids=prior_ids)
    except Exception as error:  # a rule that meets a shape it did not expect is a problem line, never a traceback
        problems.append(f'internal: a rule failed on this envelope ({type(error).__name__}: {error})')
    runs = path.parent / 'verification-runs.txt'
    if runs.is_file():
        problems += run_number_problems(data, runs)
    return problems + identity_problems(data, change, phase, head)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('file', type=Path)
    parser.add_argument('--change-root', type=Path)
    parser.add_argument('--expect-change')
    parser.add_argument('--expect-phase')
    parser.add_argument('--expect-head')
    parser.add_argument('--prior', type=Path)
    args = parser.parse_args(argv)
    try:
        prior_ids = prior_ids_of(args.prior) if args.prior is not None else None
    except PriorUnreadable as error:
        print(f'unreadable-prior: {args.prior}: {error}', file=sys.stderr)
        return 3
    try:
        problems = check(args.file, args.change_root, args.expect_change, args.expect_phase, args.expect_head, prior_ids)
    except (OSError, ValueError, RecursionError) as error:  # JSON nested too deeply to read is unreadable too
        print(f'unreadable: {args.file}: {type(error).__name__}: {error}', file=sys.stderr)
        return 2
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
