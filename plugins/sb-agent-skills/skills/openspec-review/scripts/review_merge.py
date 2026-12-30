#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["jsonschema>=4.18"]
# ///
"""Merge the lens envelopes of an OpenSpec review into review.md, triage its ledger rows, or name the review phase.

An implementation merge also writes `## Post-merge proofs`, one row with no result per proof task of tasks.md, and
adds a ctl-proof blocker for a `post-merge` matrix row that names no proof task of its requirement.

Commands:
  merge <handoff-dir> --change-root <dir> --phase plan|implementation --head <sha> [--runs <file>]
        [--repo-root <dir>] [--base <default branch>] [--full --reason <text>] [--no-judge] [--judge <path>]
        Refuse with exit 2 and no review.md when the handoff directory is missing or empty, an
        agent of the round has no envelope, an envelope names another change, phase or head, an
        envelope fails handoff_check.py (with --prior <handoff-dir>/prior.json when that file
        exists), a `prior` id is not in the ledger, the `## Ledger` of review.md does not parse,
        --full has no --reason of REASON_MIN or more characters, or --runs is missing in the
        implementation phase. Otherwise give the round its kind with round_plan() of the lib: a
        pass starts the agents of the phase, a check (a later plan round) starts none, a
        retry (after a round that asked for a change) starts osr-verify on what failed, and a
        narrow round (after an approval) starts it on what the changed files touch. Re-read
        low-confidence findings, merge findings by `prior` id and by location (a path or a
        dependency file within LINE_SLACK lines, or an artifact heading with the same quote),
        keep every claim and action and the widest scope of a merged row, match the
        verification runs to the coverage matrix, add the controller rows with scope in-change,
        give every row its ledger id, move a repeat of a closed row to `## Repeats`, reopen a
        closed or resolved row, mark a regression of a fixed row, close as resolved each
        fixed row that a round whose agents all report ok does not raise again (a check round
        closes only the ctl-spec rows), compute the verdict with verdict_of() and write
        <change-root>/review.md. In the implementation phase osr-verify grades each delta
        requirement MET, PARTIAL or NOT MET in `## Requirements`: a MET grade with no evidence
        reads as NOT MET, PARTIAL and NOT MET each give a ctl-requirement blocker, and an ok
        envelope that leaves a requirement of the round out is refused. With more than one verify
        batch, the merge joins osr-verify-<k>.json into one envelope (finding ids ver-<k>.<n>, the
        worst status) and refuses osr-verify.json beside them, a missing or extra batch, a grade
        outside its batch, an ok batch that leaves a requirement out and a not-applicable batch.
        A requirement that an incomplete batch did not grade gives a ctl-ungraded row: a should-fix
        in a pass, a blocker in any other round. An open ctl-lens row closes as resolved when its lens
        returns ok. A retry grades only the requirements below MET, replaces the matrix rows of the
        scenarios it grades and the runs of the commands it reruns, and keeps the rest. A retry that
        replaces a retry drops the grades, the matrix rows and the runs of the replaced one, and
        refuses when a run of review.md, of any round, leaves with no new run of its command, if the
        run failed or its command is a `Verify with` command. A failed run is free to leave when a
        new matrix row names another test that ran. After the last retry, RETRY_CAP of them, an
        open blocker that is no ctl-ungraded row makes the merge write `## Escalation`. A retry with no
        requirement below MET is a pass, which carries the live failed runs of earlier rounds, no passed one, and
        needs a run of each `Verify with` command. In the implementation
        phase a narrow round drops the grades and the matrix rows of the requirements it grades, keeps the rest,
        carries no run, and refuses when --runs holds no run of a `Verify with` command of a task
        that is no proof task. A `ctl-lens` row of osr-verify that is older than the narrow round stays
        open until a pass. In the implementation phase the merge
        writes `## Reviewed files` against --base, or the default branch: each file of the change at the head with
        its content id, the change's review.md left out, `absent` for a removed file. In the plan
        phase it writes the same table with each file under the change root at the head, and no
        table when a file of the change is not committed or git cannot list the head. A round is
        its phase, head and artifact digest: a merge with those of the latest round replaces
        it. Then ask the judge, at most JUDGE_CAP questions, whether each lens row's scope and
        severity fit and whether an untagged row repeats a closed row at its place. An answer
        only fills the row's `judge` cell. `## Judge` and stdout get the count, the cost and any
        stop. In the implementation phase the plan review is kept under `## Plan review
        (<date>)`. In the plan phase the merge keeps no coverage matrix (spec_check.py maps the
        scenarios to tasks), keeps one row for findings of two plan agents at one artifact
        heading with one category, writes the questions of the plan agents as `## Questions` and
        the intent list of osr-plan-approach as `## Intent`, and adds an `unasked` should-fix for
        each delta requirement that no intent item names. Both phases add the lines of
        <handoff>/instructions-gaps.txt to the decision cell of the round.
  deep <cycle-N.json> [--harness claude|codex] --handoff <dir> --change-root <dir> --phase plan|implementation --head <sha> [--repo-root <dir>]
        Write <handoff>/osr-second-opinion.json from one sb-agent-skills:second-opinion cycle report, for --deep. Refuse with
        exit 2 when the `Reader:` line of the cycle-N.md beside it does not name the other family for both reader
        and model (the controller defaults to claude), or the cycle did not finish. Map blocker, major, minor and nit to blocker, should-fix,
        suggestion and note (osr-verify's blocker and should-fix alone in the implementation phase), cite the line
        the finding names (the artifact form with the nearest heading in the change), make a plan blocker with no
        basis a should-fix, keep the plan cap, and put what the rules leave out in notes.
  prior --change-root <dir> --handoff <dir> --phase plan|implementation --head <sha> [--runs <file>]
        [--repo-root <dir>] [--base <default branch>] [--full --reason <text>]
        Delete <handoff>/prior.json and the lines of PROMPT_KEYS and the uncommitted line of
        <handoff>/prompts/*.txt. Refuse with exit 2 without --runs in the implementation phase
        (the tests run before osr-verify), when the round starts an agent whose prompts/<agent>.txt is
        absent or has no value for a key of GATE_KEYS, because the hand-back gate cannot test its envelope then,
        and while a blocker, should-fix or suggestion row of the latest round has no disposition
        (an open ctl-lens row of a lens that the round reruns does not count). Otherwise print the kind of the round and why,
        write prior.json, one entry per ledger row ([] with no ledger), and add to each prompt
        file a `kind:` line, the uncommitted line while files of the change are not committed, a
        `diff-hunks.txt: <handoff>/diff-hunks.txt` line, in the implementation phase a
        `verification-runs.txt: <path> (<n> failed)` line, in a retry or a narrow round a `retry requirements:`
        line with the requirements that it grades and a `retry rows:` line with the fixed rows, in
        a narrow round that replaces no round a `changed files:` line, and
        `prior: <path>`. With more than one verify batch (verify_batches() of the lib), move
        osr-verify.txt to osr-verify.base, write osr-verify-<k>.txt per batch with a `verify
        batch: <k>` and a `verify requirements:` line, and print one line per batch; a new
        osr-verify.txt wins over an old osr-verify.base. In the plan phase, run spec_check.py. When the round starts agents and
        the spec check is clean, write `openspec instructions <artifact> --change <name> --json`
        for each of PLAN_ARTIFACTS in the plan phase, or of APPLY_ARTIFACTS in the
        implementation phase, to <handoff>/instructions/<artifact>.json, one line per artifact
        that fails to <handoff>/instructions-gaps.txt, and an `instructions: <dir>` line to each
        prompt file.
  files --change-root <dir> --phase plan|implementation --head <sha> [--repo-root <dir>]
        [--base <default branch>] [--full --reason <text>] [--handoff <dir>]
        List the files of diff-files.txt: the files that differ between the head and its merge
        base with --base. With --handoff, write diff-files.txt and diff-hunks.txt there: one
        `<path> <new start> <count>` line per hunk of those files, `<path> 0 0` for a deleted
        file. Else print the files. The kind of the round goes to stderr.
  decide --change-root <dir> [--repo-root <dir>]
        Print the questions of `## Questions` first, then each open row of the latest round with its
        recommended action, fix, log or none, and the rule that gave it: recommend() of this script.
  triage --change-root <dir> (<id>... <disposition> | --accept-open [--severity <word>] | --defer-open)
        [--evidence <rev or id>] [--reason <text>] [--ticket gh|beads|none] [--repo-root <dir>]
        Record fixed (--evidence <commit>), accepted or deferred (--reason, --ticket), refuted
        (--reason) or duplicate (--evidence <R-id>, a row that `## Findings` lists or that is
        accepted, deferred or refuted) on one or more ledger rows, and recompute the verdict. One command opens one ticket, which lists every row, and records the rows only
        after it exists. --accept-open accepts every open row of the latest round, or only those
        of --severity. --defer-open defers every open row that decide logs, with one ticket
        (--ticket gh|beads).
  proof --change-root <dir> --runs <file> [--repo-root <dir>]
        After the change lands: record each `<exit code> <command>` line of --runs in `## Post-merge proofs`, with
        the current commit, for each proof task that holds the command. Refuse with exit 2 and write nothing when
        review.md lists no proof, the current commit does not descend from the landing commit or is not on the default
        branch, tasks.md is not committed, the file holds no run, or a command is of no proof task.
  phase --base <branch> [--repo-root <dir>]
        Print `implementation` when the files of the change, change_files() of the lib from HEAD
        and <base>, hold a path outside openspec/, else `plan`.
"""

from __future__ import annotations

import argparse
import dataclasses
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from openspec_review_lib import (  # noqa: E402
    CLOSED_DISPOSITIONS, DISPOSITIONS, OVERRIDE, TRIAGE_CLOSED, SUITE_REVIEW, artifact_text, cell, change_dir_rows, change_files, changed_text, current_base, default_branch, diff_names, delta_requirement_blocks, delta_requirements, delta_scenarios, dispositions_of, envelope_batch, verify_batches, VerifyBatch, findings_table,
    handoff_schema, has_not_run, id_number, ledger_rows, ledger_table, load_module, location, location_text, markdown_table, merge_base,
    NOT_GRADED, REQUIREMENT_COLUMNS, requirement_table, PLAN_BASIS, PriorUnreadable, prior_ids_of, quote_present, read_frontmatter, RoundRefused, CHECK, ESCALATED, NARROW, NarrowScope, PASS, RETRY, RETRY_CAP, change_size, content_id, covered_files, git_top, reviewed_file_rows, tasks_of, TEST_FILE, TEST_NAME, SOURCE_SUFFIXES, cell_items, run_lines, EXEMPT_FILE, replace_section, resolve_commit, review_verdict, round_lines, round_plan, rounds_table, same_location,
    scope_words, shown, task_verify_commands, uncommitted, verify_run, strict_loads, PROOF_COLUMNS, covers_of, proof_tasks_of, verify_commands_of, change_paths, change_landing, descends, git, proof_rows, squash, secret_quote, section, set_frontmatter, severity_rank, table_lines, verdict_of, reviewed_files, reviewed_files_table,
    GRADES, UnsafeRepository, documents, isolated_git, patch_changes,
)

LOW_CONFIDENCE = 0.7
QUOTE_CHARS = 200  # the longest quote of a controller row, as of an envelope
ACTION_SEVERITIES = ('blocker', 'should-fix', 'suggestion')  # a row the author triages before the next round
PLAIN_CONSEQUENCE = 'unmet-requirement'  # a controller row's, and a raised row's when no finding or ledger row gives one
REASON_MIN = 10
FIX_CONSEQUENCES = ('wrong-behaviour', 'unmet-requirement')  # the consequences of a should-fix that Decide fixes
JUDGE_SUGGESTION = 'severity? suggestion'  # the one judge flag that changes a recommendation
DEFER_REASON = 'Decide logs these rows: none of them changes the behaviour or meets a requirement of the change'
# The controller row of a row that osr-verify grades: the categories and severities of the coverage lens.
PR_TRIAGE = HERE.parents[1] / 'pr-triage' / 'scripts' / 'pr_triage.py'
REOPENED = re.compile(r'^reopened from (\w+)(?: \(was ([\w-]+)\))?(?:: (.*))?$', re.S)
REGRESSED = re.compile(r'^regressed from fixed (\S+)(?: \(was ([\w-]+)\))?$')
RESOLVED_IN = re.compile(r'^resolved in round (\d+) from fixed (\S+)$')
LENS_RESOLVED = re.compile(r'^resolved in round (\d+): lens (\S+) returned ok$')
LENS_HEADING = ('review', 'lens-status')  # the place of a ctl-lens row: its quote is `<lens> <status>`
GAP_HEADINGS = ('absent-row', 'ungraded')  # the categories of the ctl-absent and ctl-ungraded rows of a partial verify
GAP_RESOLVED = re.compile(r'^resolved in round (\d+): the merge no longer raises it$')


def lens_row_lens(entry: dict) -> str | None:
    """The lens of a ctl-lens row of the ledger, or None for any other row."""
    kind, place, quote = entry['location']
    return quote.rpartition(' ')[0] if kind == 'artifact' and tuple(place) == LENS_HEADING else None


def is_gap_row(entry: dict) -> bool:
    """Whether a ledger row is a ctl-absent or ctl-ungraded row of a partial verify."""
    kind, place, _ = entry['location']
    return kind == 'artifact' and len(place) == 2 and place[0] == 'review' and place[1] in GAP_HEADINGS


def resolve_gap_rows(ledger: list[dict], round_no: int, raised: set[str]) -> list[str]:
    """Close each open ctl-absent and ctl-ungraded row that a round with osr-verify did not raise again (its id is not
    in RAISED). The merge derives these rows from the matrix and the grades of each round, so a row that it no longer
    raises names a gap that is gone. Returns their ids."""
    resolved = []
    for entry in ledger:
        if is_gap_row(entry) and not entry['disposition'] and entry['id'] not in raised:
            entry.update(disposition='resolved', basis=f'resolved in round {round_no}: the merge no longer raises it',
                         override='', last=round_no)
            resolved.append(entry['id'])
    return resolved


def older_lens_rows(ledger: list[dict], since: int) -> list[dict]:
    """A row for each open ctl-lens row of osr-verify that is older than round SINCE, the narrow round that began this
    run. That round and its retries read a part of the change, so they cannot close the gap of an earlier agent."""
    rows = []
    for entry in ledger:
        if lens_row_lens(entry) == VERIFY_LENS and entry['disposition'] == '' and entry['first'] < since:
            action = 'start a pass with --full --reason, or accept the gap in the review'
            row = {'id': 'ctl-lens', 'src': 'ctl-lens', 'lens': VERIFY_LENS, 'lenses': [VERIFY_LENS], 'severity': entry['severity'],
                   'scope': entry['scope'], 'consequence': entry['consequence'], 'category': 'lens-status', 'claim': entry['claim'],
                   'action': action, 'confidence': 1.0, 'parts': [('ctl-lens', entry['claim'], action)],
                   'evidence': [{'artifact': 'review', 'heading': 'lens-status', 'quote': entry['location'][2]}]}
            rows.append(dict(row, places=[location(row)]))
    return rows


def resolve_lens_rows(ledger: list[dict], round_no: int, ran: list[str], incomplete: set[str], raised: set[str]) -> list[str]:
    """Close each open ctl-lens row of a lens that round ROUND_NO ran and that returned ok, so is not in INCOMPLETE. A
    row whose id is in RAISED stays open. Returns their ids."""
    resolved = []
    for entry in ledger:
        lens = lens_row_lens(entry)
        if lens in ran and lens not in incomplete and entry['disposition'] == '' and entry['id'] not in raised:
            entry.update(disposition='resolved', basis=f'resolved in round {round_no}: lens {lens} returned ok',
                         override='', last=round_no)
            resolved.append(entry['id'])
    return resolved
TICKET_BASIS = re.compile(r'^ticket: (\S*); reason: (.*)$', re.S)
SPEC_CHECK = HERE / 'spec_check.py'
SPEC_CHECK_FILE = 'spec-check.txt'  # the failure lines of spec_check.py, which the prior step writes in the plan phase
SPEC_LENS = 'spec-lint'  # the lens of the ctl-spec rows: the script took over from the agent of that name
SPEC_PLACE = ('review', 'spec-check')  # the artifact and heading of a ctl-spec row's location
PLAN_LENS = 'plan-'  # the name prefix of the plan lenses
SPEC_ARTIFACT = re.compile(r'specs/[^/]+/spec\.md')  # a delta spec: each heading is one requirement or scenario
INTENT_LENS = 'plan-approach'  # the lens that writes the intent list
INTENT_PLACE = ('review', 'intent')  # the artifact and heading of an unasked row's location
INSTRUCTIONS_DIR = 'instructions'  # under the handoff: the authoring contract that the plan agents read
INSTRUCTIONS_GAPS = 'instructions-gaps.txt'  # one `<artifact>: <why>` line per artifact whose instructions failed
PLAN_ARTIFACTS = ('proposal', 'clarify', 'specs', 'design', 'tasks')
APPLY_ARTIFACTS = ('apply',)  # the implementation phase: the context files and the tasks of `openspec instructions apply`
VERIFY_LENS = 'verify'  # the one agent of the implementation phase, and the lens of its controller rows
REQUIREMENT_PLACE = ('review', 'requirement')  # the artifact and heading of a ctl-requirement row's location
FAILED_GRADES = ('PARTIAL', 'NOT MET')  # the grades that give a ctl-requirement blocker
GAP_NOTE = 'instructions gap: '  # the start of the part of a round's decision cell that names the instructions gaps
RUN_LINE = re.compile(r'^- exit (\d+): `(.*)`(?: \(round (\d+)\))?$')  # a line of `## Verification runs`; an older record names no round


class Refusal(Exception):
    """A reason not to write review.md. The message says which."""


# ------------------------------------------------------------------ phase

def review_phase(base: str, repo_root: Path) -> str:
    try:
        paths = change_files(repo_root, 'HEAD', base)
    except ValueError as error:
        raise Refusal(str(error)) from None
    return 'implementation' if any(not p.startswith('openspec/') for p in paths) else 'plan'


# ------------------------------------------------------------------ envelopes

def load_envelopes(handoff: Path, change: str, phase: str, head: str, change_root: Path, gated: bool = False,
                   required: bool = True) -> dict[str, dict]:
    """The checked envelopes of HANDOFF by lens. GATED, a round whose spec check failed, takes none, and a round with
    no REQUIRED agent, a check round of the plan phase, can take none."""
    if not handoff.is_dir():
        raise Refusal(f'handoff directory missing: {handoff}')
    files = sorted(handoff.glob('osr-*.json'))
    if gated:
        if files:
            raise Refusal(f'{SPEC_CHECK_FILE} holds failures, so no agent of the round runs, but the handoff holds '
                          f'{", ".join(f.name for f in files)}; remove them and run the merge again')
        return {}
    if not files:
        if not required:
            return {}
        raise Refusal(f'handoff directory empty: {handoff}')
    check = load_module('handoff_check', HERE / 'handoff_check.py')
    prior = handoff / 'prior.json'
    try:
        prior_ids = prior_ids_of(prior) if prior.exists() else None
    except PriorUnreadable as error:
        raise Refusal(f'{prior} is unreadable: {error}') from None
    envelopes: dict[str, dict] = {}
    for file in files:
        try:
            problems = check.check(file, change_root, prior_ids=prior_ids)
        except ValueError as error:  # json.JSONDecodeError is a ValueError
            raise Refusal(f'{file.name} is not valid JSON: {error}') from None
        if problems:
            raise Refusal(f'{file.name} fails handoff_check.py:\n  ' + '\n  '.join(problems))
        data = strict_loads(file.read_text())
        mismatch = check.identity_problems(data, change, phase, head)
        if mismatch:
            raise Refusal(f'{file.name} names another change, phase or head:\n  ' + '\n  '.join(mismatch))
        batch = envelope_batch(file.stem)
        envelopes[f'{VERIFY_LENS}{BATCH_KEY}{batch}' if batch else data['agent'].removeprefix('osr-')] = data
    return envelopes


BATCH_KEY = '#'  # load_envelopes() keys verify batch k as `verify#k` until join_verify() makes one verify envelope
STATUS_ORDER = ('blocked', 'partial', 'ok')  # the worst status first


def join_verify(envelopes: dict[str, dict], handoff: Path, change_root: Path, text: str | None, plan) -> dict[str, dict]:
    """ENVELOPES with the verify batch envelopes joined into one verify envelope. Each batch is held to its batch of
    verify_batches(): refuses a batch prompt with no envelope, a batch envelope with no batch, osr-verify.json beside
    batch envelopes, a requirement graded outside its batch, and an ok envelope that leaves one of its batch out. The
    join takes the union of requirements, matrix, findings, gaps and notes, gives each finding id its batch number,
    takes the worst status and records the incomplete batches. ENVELOPES comes back unchanged when no batch runs."""
    found = {int(key.partition(BATCH_KEY)[2]): env for key, env in envelopes.items() if BATCH_KEY in key}
    prompted = set(batch_prompts(handoff / 'prompts'))
    if not found and not prompted:
        return envelopes
    if found and VERIFY_LENS in envelopes:
        raise Refusal('osr-verify.json sits beside batch envelopes: remove it, or the batch envelopes, and run the merge again')
    for number in sorted(n for n, env in found.items() if env['status'] not in STATUS_ORDER):
        raise Refusal(f"verify batch {number} reports {found[number]['status']}: rerun it, so no review.md was written")
    graded = requirements_of_round(text, plan)
    batches = verify_batches(delta_requirement_blocks(change_root), graded)
    expected = set(range(1, len(batches) + 1)) if len(batches) > 1 else set()
    for number in sorted(set(found) - expected):
        raise Refusal(f'osr-verify-{number}.json has no batch {number} in this round of {len(batches)} batches: '
                      'remove it and run the merge again')
    for number in sorted((expected | prompted) - set(found)):
        raise Refusal(f'verify batch {number} has no envelope osr-verify-{number}.json')
    if not expected:  # a batch prompt with its envelope and a one-batch round were refused above
        return envelopes
    problems = []
    for number, batch in enumerate(batches, 1):
        envelope = found[number]
        stated = [entry['requirement'] for entry in envelope.get('requirements') or []]
        problems += [f"batch {number} grades '{name}', which is not in its batch" for name in stated if name not in batch.requirements]
        if envelope['status'] == 'ok':
            problems += [f"batch {number} is ok and gives '{name}' no grade" for name in batch.requirements if name not in stated]
    if problems:
        raise Refusal('each verify batch must grade the requirements of its batch, so no review.md was written:\n  '
                      + '\n  '.join(problems))
    joined = dict(found[1])
    for key in ('requirements', 'matrix', 'gaps', 'notes'):
        joined[key] = [item for number in sorted(found) for item in found[number].get(key) or []]
    joined['findings'] = [dict(finding, id=batch_finding_id(finding['id'], number))
                          for number in sorted(found) for finding in found[number]['findings']]
    joined['status'] = min((env['status'] for env in found.values()), key=STATUS_ORDER.index)
    joined['incomplete_batches'] = [number for number in sorted(found) if found[number]['status'] != 'ok']
    joined.pop('batch', None)
    rest = {key: env for key, env in envelopes.items() if BATCH_KEY not in key}
    return {**rest, VERIFY_LENS: joined}


def batch_finding_id(ident: str, number: int) -> str:
    """The finding id IDENT of batch NUMBER, with the batch in it: `ver-3` of batch 2 is `ver-2.3`."""
    prefix, _, rest = ident.rpartition('-')
    return f'{prefix}-{number}.{rest}'


def spec_check_lines(handoff: Path, phase: str) -> list[str]:
    """The failure lines of spec_check.py that the prior step wrote, [] for a clean check or the implementation phase.
    Refuses a plan merge with no such file, so no plan round merges without the check."""
    if phase != 'plan':
        return []
    path = handoff / SPEC_CHECK_FILE
    if not path.is_file():
        raise Refusal(f'{path} is missing: run the prior step of the plan phase first, which runs spec_check.py')
    return [line for line in path.read_text().splitlines() if line.strip()]


def spec_rows(lines: list[str]) -> list[dict]:
    """One ctl-spec blocker row for each failure line of spec_check.py."""
    rows = []
    for line in lines:
        rule = line.split(' ', 1)[0]
        row = {'id': 'ctl-spec', 'src': 'ctl-spec', 'lens': SPEC_LENS, 'lenses': [SPEC_LENS], 'severity': 'blocker',
               'scope': 'in-change', 'consequence': PLAIN_CONSEQUENCE, 'category': SPEC_PLACE[1],
               'claim': f'spec_check.py: {line}', 'action': f'fix the artifact so that the rule {rule} passes',
               'confidence': 1.0, 'evidence': [{'artifact': SPEC_PLACE[0], 'heading': SPEC_PLACE[1], 'quote': line[:200]}]}
        row['parts'] = [('ctl-spec', row['claim'], row['action'])]
        row['places'] = [location(row)]
        rows.append(row)
    return rows


def is_spec_row(entry: dict) -> bool:
    """Whether a ledger row is a ctl-spec row, which the merge closes by the script, not osr-verify."""
    place = entry.get('location')
    return bool(place) and place[0] == 'artifact' and tuple(place[1]) == SPEC_PLACE


def resolve_fixed_rows(ledger: list[dict], round_no: int, every: bool, raised: set[str]) -> list[str]:
    """Close each fixed row of LEDGER that round ROUND_NO did not raise again, so its id is not in RAISED: the
    ctl-spec rows that the spec check no longer prints, and with EVERY, a round whose agents all read the change and
    reported ok, every other fixed row too. A row whose fix was recorded after ROUND_NO stays fixed, since a rerun does
    not read that commit. With no fixed_after cell, the fix counts as recorded after a round that raised the row.
    Returns their ids."""
    resolved = []
    for entry in ledger:
        read = entry['fixed_after'] < round_no if entry['fixed_after'] != '' else entry['last'] != round_no
        if (every or is_spec_row(entry)) and entry['disposition'] == 'fixed' and entry['id'] not in raised and read:
            entry.update(disposition='resolved', basis=f"resolved in round {round_no} from fixed {entry['basis']}",
                         override='', last=round_no)
            resolved.append(entry['id'])
    return resolved


def run_spec_check(script: Path, change_root: Path, intent: Path | None = None) -> list[str]:
    """The failure lines of spec_check.py on CHANGE_ROOT. With INTENT, a review.md, it also checks the tasks that the
    `## Intent` table of that file names. Refuses when it cannot read the change."""
    option = ['--intent', str(intent)] if intent else []
    try:
        result = subprocess.run([sys.executable, str(script), str(change_root), *option], capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Refusal(f'spec_check.py did not run: {error}') from None
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    if result.returncode == 0 and not lines:
        return []
    if result.returncode == 1 and lines:
        return lines
    raise Refusal(f'spec_check.py exited {result.returncode}: {(result.stderr or result.stdout).strip()}')


def round_agents(spec: dict, phase: str, kind: str) -> list[str]:
    """The agents of a round: a pass starts the lenses of its phase from `phases`, a later round (a check of the plan
    phase, a retry or a narrow round of the implementation phase) the agents of its phase from `later_rounds`, none in the plan phase."""
    return spec['phases'][phase] if kind == PASS else spec['later_rounds'][phase]


def require_lenses(envelopes: dict[str, dict], phase: str, spec: dict, kind: str = PASS,
                   carried: dict | None = None) -> dict[str, str]:
    """The status of every lens of the schema. Refuses a missing or declined agent of the round, and in a later
    round any other envelope. A pass takes the envelope of the deep lens too, which --deep adds. A later round keeps
    the CARRIED statuses of the latest pass for the agents it does not run; any other agent outside the round is
    not-applicable."""
    required = round_agents(spec, phase, kind)
    deep = spec['deep']['lens']
    where = f'a {kind} round of phase {phase}' if kind != PASS else f'phase {phase}'
    missing = [lens for lens in required if lens not in envelopes]
    if missing:
        raise Refusal(f'required lens envelope missing for {where}: {", ".join(missing)}')
    declined = [lens for lens in required if envelopes[lens]['status'] == 'not-applicable']
    if declined:
        raise Refusal(f'required lens reports not-applicable for {where}: {", ".join(declined)}; rerun it')
    for lens, envelope in envelopes.items():
        if lens in required or (lens == deep and kind == PASS):
            continue
        if kind != PASS:
            runs = f'runs only {", ".join(required)}' if required else 'runs no agent, only spec_check.py'
            raise Refusal(f'a {kind} round of phase {phase} {runs}, but the handoff holds an envelope of {lens}; '
                          'remove it, or run a pass with --full --reason')
        if envelope['status'] != 'not-applicable':
            raise Refusal(f'lens {lens} is outside the {phase} phase but reports {envelope["status"]}')
    statuses = {}
    for lens in spec['lenses']:
        if lens in envelopes:
            statuses[lens] = envelopes[lens]['status']
        elif kind != PASS and lens not in required:
            statuses[lens] = (carried or {}).get(lens, 'not-applicable')
        else:
            statuses[lens] = 'not-applicable'
    return statuses


def carried_matrix(text: str | None) -> list[dict]:
    """The `## Coverage matrix` of review.md as matrix rows. The verified cell is left out: the merge sets it again from
    this round's runs. A table with no `added` column reads as empty cells."""
    rows = markdown_table(section(text, '## Coverage matrix')) if text else []
    return [{'scenario': row['scenario'], 'covered_by': row.get('covered by', ''), 'status': row['status'],
             'added': row.get('added', '')} for row in rows]


def of_replaced_retry(round_cell: str, plan) -> bool:
    """Whether ROUND_CELL, the round of a grade, a matrix row or a run in review.md, names the retry that PLAN replaces."""
    return plan.kind == RETRY and plan.replaced is not None and round_cell == str(plan.number)


def retry_matrix(text: str | None, envelope: dict, change_root: Path, plan) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    """The coverage matrix of PLAN, a retry or a narrow round: the rows of review.md that stay, then the rows of
    ENVELOPE. A row of ENVELOPE counts only when a requirement that the round grades has its scenario. In a narrow
    round each old row of such a scenario leaves, because narrow_scope() puts either each requirement of a scenario
    name in the round or none. In a retry the rules are these. A row of a replaced retry leaves. A
    row names no requirement, so a scenario name of several requirements is ambiguous: the new rows of a name replace
    each old row of that name only when ENVELOPE grades all of its requirements and has a row for each. Otherwise a new
    row replaces one old row with the same test. Also returns the old rows that leave a retry, in two lists that are empty for a narrow round, and then the rows
    of ENVELOPE that do not count. The first list holds each row of a name with one requirement whose new rows all name
    a test, and the second holds the rest. Refuses a review.md whose matrix does not parse."""
    try:
        rows = carried_matrix(text)
    except (ValueError, KeyError) as error:
        raise Refusal(f'{change_root / "review.md"}: the coverage matrix does not parse: {error}') from None
    owners: dict[str, list[str]] = {}
    for block in delta_requirement_blocks(change_root):
        for name in set(block.scenarios):
            owners.setdefault(name, []).append(block.name)
    asked = set(requirements_of_round(text, plan))
    stated = {entry['requirement'] for entry in envelope.get('requirements') or []}
    graded, outside = [], []
    new: dict[str, list[dict]] = {}
    for row in envelope['matrix']:
        if asked.isdisjoint(owners.get(row['scenario'], [])):
            outside.append(row)
        else:
            graded.append(dict(row, added=str(plan.number)))
            new.setdefault(row['scenario'], []).append(row)
    if plan.kind == NARROW:
        return [row for row in rows if asked.isdisjoint(owners.get(row['scenario'], []))] + graded, [], [], outside
    complete = {name for name, found in new.items() if stated.issuperset(owners[name]) and len(found) >= len(owners[name])}
    tested = {name for name in new if len(owners[name]) == 1
              and all(row['status'] in ('covered', 'partial') and row.get('covered_by', '').strip() for row in new[name])}
    tests = {name: [row['covered_by'] for row in found if row.get('covered_by', '').strip()] for name, found in new.items()}
    kept, replaced, lost = [], [], []
    for row in rows:
        name = row['scenario']
        leaves = of_replaced_retry(row['added'], plan) or name in complete
        if not leaves and row['covered_by'] in tests.get(name, []):
            tests[name].remove(row['covered_by'])  # one new row stands for one old row
            leaves = True
        if not leaves:
            kept.append(row)
        else:
            (replaced if name in tested else lost).append(row)
    return kept + graded, replaced, lost, outside


def carried_runs(text: str | None) -> list[tuple[int, str, str]]:
    """The runs of `## Verification runs` in review.md, each with the round that recorded it, or '' without one."""
    body = section(text, '## Verification runs') if text else ''
    return [(int(match[1]), match[2], match[3] or '') for line in body.splitlines()
            if (match := RUN_LINE.match(line.strip()))]


def live_runs(old: list[tuple[int, str]], matrix: list[dict], commands: set[str]) -> list[tuple[int, str]]:
    """The live runs of OLD: each passed run, and each failed run whose command is one of COMMANDS, the
    `Verify with` commands of tasks.md, or that names the test of a row of MATRIX as verify_rows() matches it."""
    return [(code, command) for code, command in old
            if code == 0 or ' '.join(command.split()) in commands
            or any(names_run(row.get('covered_by', ''), (code, command)) for row in matrix)]


def refuse_lost_runs(leaving: list[tuple[int, str]], new: list[tuple[int, str]], matrix: list[dict],
                     replaced: list[dict], commands: set[str]) -> None:
    """Refuse when NEW holds no run of the command of a run of LEAVING, the runs of review.md that a rerun of a retry
    does not carry, and that run failed or its command is one of COMMANDS. A failed run that names the test of a row of REPLACED is free to leave, unless live_runs() finds it
    live in COMMANDS or MATRIX. MATRIX must hold the new matrix and the old rows that left it with no replacement."""
    again = {command for _, command in new}
    failed = [run for run in leaving if run[0] != 0 and run[1] not in again]
    free = [run for run in live_runs(failed, replaced, set()) if run not in live_runs(failed, matrix, commands)]
    lost = [command for code, command in leaving if command not in again
            and (code != 0 and (code, command) not in free or ' '.join(command.split()) in commands)]
    if lost:
        raise Refusal('review.md holds a failed run, or a run of a Verify with command, for each command below, and --runs holds no new run of it, '
                      'so no review.md was written. Run each one again, then merge again:\n  ' + '\n  '.join(lost))


def refuse_missing_runs(change_root: Path, runs: list[tuple[int, str]],
                        why: str = 'a narrow round keeps grades of an earlier round') -> None:
    """Refuse when RUNS holds no run of a `Verify with` command of a task that is no proof task. RUNS comes from
    read_runs() with no filter, because two commands that the filter hides read the same. Only the message is filtered."""
    path = change_root / 'tasks.md'
    tasks = tasks_of(path.read_text(errors='replace')) if path.is_file() else []
    ran = {squash(command) for _, command in runs}
    missing = [f'{filtered(command)} (task {task.number})' for task in tasks if not task.proof
               for command in verify_commands_of(task.body) if command not in ran]
    if missing:
        raise Refusal(f'{why}, so each Verify with command must run again, and --runs holds no run '
                      'of each command below. No review.md was written. Run each one, then merge again:\n  ' + '\n  '.join(missing))


def joined_runs(old: list[tuple[int, str]], new: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """The runs of a retry: OLD with each run of the same command as a run of NEW left out, then NEW."""
    commands = {command for _, command in new}
    return [run for run in old if run[1] not in commands] + new


# ------------------------------------------------------------------ requirements

def failed_requirements(text: str | None, plan) -> list[str]:
    """The requirements that PLAN grades, a retry or a rerun of a narrow round: each row of `## Requirements` whose
    grade is not MET, and in a rerun each row that the replaced round graded, since a rerun grades the same ones."""
    try:
        rows = requirement_table(text)
    except ValueError as error:
        raise Refusal(f'review.md: the Requirements table does not parse: {error}') from None
    return [row['requirement'] for row in rows
            if row['grade'] != 'MET' or (plan.replaced and row['round'] == str(plan.number))]


def requirements_of_round(text: str | None, plan) -> list[str] | None:
    """The requirements that PLAN grades, or None for a pass, which grades each one. A rerun of a narrow round finds no
    changed file, because review.md already holds the content of the head, so it reads them from review.md as a retry."""
    if plan.kind == NARROW and plan.scope is not None:
        return list(plan.scope.requirements)
    return failed_requirements(text, plan) if plan.kind in (RETRY, NARROW) else None


def names_path(cell_text: str, path: str) -> bool:
    """Whether CELL_TEXT, an evidence or `covered by` cell, holds PATH as a whole path: `a/b.py` stands in `a/b.py:12`
    and in `./a/b.py: Class.test`, and not in `x/a/b.py`, `a/b.pyi` or `dependency:a/b.py:12`."""
    return re.search(rf'(?<![\w./:@+~-])(?:\./)?{re.escape(path)}(?![\w/@+~-]|\.\w)', cell_text) is not None


def evidence_places(cell_text: str) -> str:
    """An evidence cell without the quotes of evidence_text(), since a quoted line can mention any file. A quote runs
    from its separator to the last `"; ` before the next separator, and it holds no separator itself."""
    return re.sub(r' — "(?:(?! — ").)*"(?=$|; )', '', cell_text)


def narrow_scope(args, change_root: Path, repo_root: Path, text: str) -> NarrowScope:
    """What a round after an approval grades: the requirements whose evidence, or a test of whose matrix rows, names a
    changed file, those below MET, and those that share a scenario name with one of them. A file changed when its content
    is not the one of `## Reviewed files` of TEXT, or when it differs between the head of the latest round and this one.
    The second rule finds a new file mode, and a file that a requirement names and the change never edited. A recorded
    file that patch_changes() of the lib keeps current, as for the archive gate, did not change. A documentation page
    that no requirement names goes to `unnamed`. With no changed file, CURRENT says whether a round is needed. The reason
    is set, so the round is a pass, when the table or the files of the change cannot be read, when the base misses a
    recorded file, when a file is new, when a file of the change directory changed, when the head of the latest round is
    gone, when no file of the table changed, when git cannot compare the recorded patches, and when no requirement names a changed
    file of the table that is no such page."""
    blocks = delta_requirement_blocks(change_root)
    try:
        rows = reviewed_file_rows(text) or []
        recorded = {row['path']: row['content'] for row in rows}
        patches = {row['path']: row['patch'] for row in rows if row.get('patch')}
        front = read_frontmatter(text)
        grades = {row['requirement']: row for row in requirement_table(text)}
        matrix = carried_matrix(text)
        before = resolve_commit(repo_root, round_lines(text)[-1]['head'])
    except (ValueError, KeyError) as error:
        return NarrowScope(reason=f'review.md does not parse: {error}')
    if not recorded:
        return NarrowScope(reason='review.md holds no record of the reviewed files')
    review, tasks = change_paths(repo_root, change_root)
    folder = review.rsplit('/', 1)[0] + '/'
    try:
        base = base_of(args, repo_root, quiet=True)
        listed = set(change_files(repo_root, args.head, base))
        covered = covered_files(repo_root, change_root, args.head, base, strict=True)
        moved = diff_names(repo_root, before, args.head) if before else []
    except ValueError as error:
        return NarrowScope(reason=f'git cannot list the files of the change: {error}')
    missed = [path for path in recorded if not path.startswith(folder) and path != EXEMPT_FILE and path not in listed]
    if missed:
        return NarrowScope(reason=f'the file list against the base {base} misses the reviewed file {shown(missed[0])}')
    new = [path for path in covered if path not in recorded]
    if new:
        return NarrowScope(reason=f'{shown(new[0])} is new')
    changed = [path for path in recorded if content_id(repo_root, args.head, path, marks=path == tasks) != recorded[path]]
    own = [path for path in changed if path.startswith(folder)]
    if own:
        return NarrowScope(reason=f'{shown(own[0])} of the change directory changed')
    if before is None:
        return NarrowScope(reason='the head of the round before is no commit of this repository')
    top = repo_root.resolve().relative_to(git_top(repo_root)).as_posix()
    places = {name: evidence_places(row['evidence']) for name, row in grades.items()}

    def touched(path: str) -> set[str]:
        """The requirements whose evidence, or a test of whose matrix rows, names PATH."""
        if top != '.' and not path.startswith(f'{top}/'):
            return set()
        cited = path if top == '.' else path.removeprefix(f'{top}/')
        tested = {row['scenario'] for row in matrix if names_path(cell_text(row['covered_by']), cited)}
        return {block.name for block in blocks if not tested.isdisjoint(block.scenarios) or names_path(places.get(block.name, ''), cited)}

    moved = [path for path in moved if path not in changed and not path.startswith(folder)]
    changed += [path for path in moved if path in recorded]
    try:
        with isolated_git():
            triples = [(path, recorded[path], '') for path in changed]
            current_sha = resolve_commit(repo_root, args.head) or args.head
            changed = [path for path, _, _ in patch_changes(repo_root, change_root / 'review.md', str(front.get('head')),
                                                             patches, current_sha, triples)]
    except (ValueError, UnsafeRepository) as error:
        return NarrowScope(reason=f'git cannot compare the recorded patches: {error}')
    if not changed:
        lenses = front.get('lenses') if isinstance(front.get('lenses'), dict) else {}
        path = getattr(args, 'runs', None)  # the files step takes no runs, and it must not refuse what prior planned
        current = (path is not None and all(row['grade'] in GRADES for row in grades.values()) and lenses.get(VERIFY_LENS) == 'ok'
                   and not any(code for code, _ in read_runs(Path(path), secrets=False)))
        return NarrowScope(reason='no reviewed file changed', current=current)
    changed += [path for path in moved if path not in recorded and touched(path)]
    asked: set[str] = set()
    unnamed = []
    for path in changed:
        names = touched(path)
        if names:
            asked |= names
        elif documents(repo_root, change_root, args.head, [path]):
            unnamed.append(path)
        else:
            return NarrowScope(reason=f'no requirement names the changed file {shown(path)}')
    asked |= {block.name for block in blocks if grades.get(block.name, {}).get('grade') != 'MET'}
    while True:
        shared = {name for block in blocks if block.name in asked for name in block.scenarios}
        more = {block.name for block in blocks if not shared.isdisjoint(block.scenarios)} - asked
        if not more:
            break
        asked |= more
    names = list(dict.fromkeys(block.name for block in blocks))
    return NarrowScope(tuple(name for name in names if name in asked), tuple(map(shown, changed)), len(names),
                       unnamed=tuple(map(shown, unnamed)))


def graded_requirements(envelope: dict, change_root: Path, text: str | None, plan) -> list[dict]:
    """The rows of `## Requirements` after this round: one per delta requirement, in spec order. A pass takes every
    grade from ENVELOPE; a narrow round takes the grades of its requirements and keeps the rows of review.md for the
    others alone; a retry takes the grades of the requirements that failed and keeps the rows of review.md for
    the rest, but no row of a retry that it replaces. A MET grade with no evidence becomes NOT MET. An envelope that is
    not ok may leave a requirement out, which reads as `not graded`, or in a retry keeps its row of review.md. Refuses
    an ok envelope that leaves out a requirement of the round, and an entry for a requirement outside it."""
    names = delta_requirements(change_root)
    asked = names if plan.kind == PASS else requirements_of_round(text, plan)
    kind = 'narrow round' if plan.kind == NARROW else plan.kind
    entries = envelope.get('requirements') or []
    stated = [entry['requirement'] for entry in entries]
    problems = []
    if envelope['status'] == 'ok':
        problems += [f"the requirement '{name}' has no grade" for name in asked if name not in stated]
    problems += [f"the requirement '{name}' is not one that this {kind} grades" for name in stated if name not in asked]
    if problems:
        raise Refusal(f'osr-verify must grade each requirement of the {kind} once, so no review.md was written:\n  '
                      + '\n  '.join(problems))
    graded = {}
    for entry in entries:
        grade, reason = entry['grade'], entry.get('reason', '')
        if grade == 'MET' and not entry['evidence']:
            grade, reason = 'NOT MET', 'graded MET with no evidence'
        graded[entry['requirement']] = {'requirement': entry['requirement'], 'grade': grade, 'reason': reason,
                                        'evidence': '; '.join(evidence_text(item) for item in entry['evidence']),
                                        'round': str(plan.number)}
    stays = (lambda row: row['requirement'] not in asked) if plan.kind == NARROW else \
        (lambda row: not of_replaced_retry(row['round'], plan))
    kept = {row['requirement']: row for row in requirement_table(text) if stays(row)} if plan.kind != PASS else {}
    blank = {'grade': NOT_GRADED, 'evidence': '', 'reason': f"osr-verify reported {envelope['status']}", 'round': str(plan.number)}
    return [graded.get(name) or kept.get(name) or dict(blank, requirement=name) for name in names]


def requirement_rows(table: list[dict]) -> list[dict]:
    """One ctl-requirement blocker for each requirement graded PARTIAL or NOT MET. Its quote is the requirement's name,
    so location() keys it by the requirement and the next round finds it again."""
    rows = []
    for entry in table:
        if entry['grade'] not in FAILED_GRADES:
            continue
        claim = f"the requirement '{entry['requirement']}' is {entry['grade']}" + (f": {entry['reason']}" if entry['reason'] else '')
        action = 'change the code or the test so that the requirement is met, or change the delta spec'
        row = {'id': 'ctl-requirement', 'src': 'ctl-requirement', 'lens': VERIFY_LENS, 'lenses': [VERIFY_LENS],
               'severity': 'blocker', 'scope': 'in-change', 'consequence': 'unmet-requirement', 'category': REQUIREMENT_PLACE[1],
               'claim': claim, 'action': action, 'confidence': 1.0, 'parts': [('ctl-requirement', claim, action)],
               'evidence': [{'artifact': REQUIREMENT_PLACE[0], 'heading': REQUIREMENT_PLACE[1], 'quote': entry['requirement'][:200]}]}
        row['places'] = [location(row)]
        rows.append(row)
    return rows


def proof_row_findings(rows: list[dict]) -> list[dict]:
    """One ctl-proof blocker for each row of ROWS, as unproven_rows() gives them."""
    found = []
    for entry in rows:
        claim = f"the post-merge row '{entry['scenario']}' names no proof task that covers its requirement"
        action = 'name the proof task that proves the scenario, add one, or test the scenario before the merge'
        row = {'id': 'ctl-proof', 'src': 'ctl-proof', 'lens': VERIFY_LENS, 'lenses': [VERIFY_LENS], 'severity': 'blocker',
               'scope': 'in-change', 'consequence': 'unmet-requirement', 'category': 'proof-row', 'claim': claim,
               'action': action, 'confidence': 1.0, 'parts': [('ctl-proof', claim, action)],
               'evidence': [{'artifact': 'review', 'heading': 'proof-row', 'quote': entry['scenario'][:200]}]}
        row['places'] = [location(row)]
        found.append(row)
    return found


def requirement_lines(table: list[dict]) -> list[str]:
    return table_lines(REQUIREMENT_COLUMNS, table) if table else ['None.']


def escalation_lines(rows: list[dict], plan) -> list[str]:
    """`## Escalation` after the last retry: each blocker of ROWS, the open rows of the round, that is no ctl-ungraded
    row. [] when there is none, and after each other round."""
    blockers = [row for row in rows if row['severity'] == 'blocker' and row['src'] != 'ctl-ungraded']
    if plan.kind != RETRY or plan.attempt <= RETRY_CAP or not blockers:
        return []
    failed = [f"- {row['id']}: {cell(row['claim'])}" for row in blockers]
    return [f'Round {plan.number} is retry {RETRY_CAP} of {RETRY_CAP}, and these still fail:', '', *failed, '',
            'For each one, decide whether the spec, the code or the test is wrong. Change the delta spec, which starts a new '
            'pass, or fix the code or the test and run a pass with --full --reason.']


# ------------------------------------------------------------------ findings

def reread(envelopes: dict[str, dict], change_root: Path, repo_root: Path) -> tuple[list[dict], list[dict]]:
    """Every finding with its lens, split into kept and dropped. The drop happens before the merge."""
    kept, dropped = [], []
    for lens, envelope in envelopes.items():
        for finding in envelope['findings']:
            row = dict(finding, lens=lens, lenses=[lens], src=finding['id'], parts=[(finding['id'], finding['claim'], finding['action'])])
            if finding['confidence'] < LOW_CONFIDENCE and not quote_present(finding['evidence'][0], change_root, repo_root):
                dropped.append(row)
            else:
                kept.append(row)
    return kept, dropped


def joined(parts: list[tuple], index: int) -> str:
    """Every distinct claim (index 1) or action (index 2) of a row. One finding gives its text alone; a merged
    row gives each text after the ids that hold it, as `inv-1, fit-2: <text>; inv-3: <text>`."""
    if len(parts) == 1:
        return parts[0][index]
    by_text: dict[str, list[str]] = {}
    for part in parts:
        by_text.setdefault(part[index], []).append(part[0])
    return '; '.join(f"{', '.join(ids)}: {text}" for text, ids in by_text.items())


def absorb(target: dict, row: dict) -> None:
    """Fold ROW into TARGET: the highest severity with its consequence, the widest scope with its basis, every lens,
    claim, action and place. At one severity the first consequence stays."""
    width = {word: rank for rank, word in enumerate(scope_words())}  # rank 0, in-change, is the widest
    rank = severity_rank()
    if rank[row['severity']] < rank[target['severity']] or (row['severity'] == target['severity'] and not target.get('consequence')):
        target['consequence'] = row.get('consequence', '')
    target['severity'] = higher(target['severity'], row['severity'])
    if width[row['scope']] < width[target['scope']]:
        target['scope'] = row['scope']
        target['scope_basis'] = row.get('scope_basis')
    target['lenses'] = sorted(set(target['lenses'] + row['lenses']))
    target['parts'] = target['parts'] + row['parts']
    target['places'] = target['places'] + row['places']
    target['src'] = f"{target['src']}+{row['src']}"
    target['prior'] = target.get('prior') or row.get('prior')
    target['claim'], target['action'] = joined(target['parts'], 1), joined(target['parts'], 2)


def distance(place: tuple, other: tuple) -> tuple:
    """How far OTHER is from PLACE, then the line of OTHER, so a tie goes to the lower line. An artifact is at 0."""
    return (abs(place[2] - other[2]), other[2]) if place[0] != 'artifact' else (0, 0)


def same_defect(group: dict, row: dict, place: tuple) -> bool:
    """Whether ROW, a finding of a plan lens, is a defect that another plan lens of GROUP found, with the same
    category. A heading of a delta spec names one requirement or scenario, so the same heading is the same place
    whatever each one quotes. Any other heading, such as `Decisions` of design.md, holds many defects: there one
    quote must hold the other. Two findings of one lens stay two rows, because a lens writes one finding per defect
    instance."""
    if not (place[0] == 'artifact' and row['lens'].startswith(PLAN_LENS) and row['lens'] not in group['lenses']
            and all(lens.startswith(PLAN_LENS) for lens in group['lenses']) and group['category'] == row['category']):
        return False
    spec = SPEC_ARTIFACT.fullmatch(place[1][0] or '')
    return any(other[0] == 'artifact' and other[1] == place[1]
               and (spec or other[2] in place[2] or place[2] in other[2]) for other in group['places'])


def merge_findings(rows: list[dict]) -> list[dict]:
    """Group findings by `prior` id, then by location. Findings with one `prior` id are one row wherever they cite,
    and two `prior` ids never share a row. An untagged finding joins a group when it is within LINE_SLACK of any
    member, so a chain at lines 10, 12 and 14 is one row whatever the order, and a finding of a plan lens joins a
    group of other plan lenses at the same defect with the same category (same_defect()). Near two tagged
    groups it joins the one with the nearest line, the lower line on a tie, and the untagged groups it touches join
    that one too. A group takes the highest severity and the widest member scope, with the scope_basis of the first
    member that has it."""
    groups: list[dict] = []
    order = lambda r: (severity_rank()[r['severity']], r['lens'], r['src'])
    for row in sorted((r for r in rows if r.get('prior')), key=order):
        row = dict(row, places=[location(row)])
        same = next((g for g in groups if g['prior'] == row['prior']), None)
        if same is None:
            groups.append(row)
        else:
            absorb(same, row)
    for row in sorted((r for r in rows if not r.get('prior')), key=order):
        row = dict(row, places=[location(row)])
        place = row['places'][0]
        hits = [g for g in groups if any(same_location(p, place) for p in g['places']) or same_defect(g, row, place)]
        if not hits:
            groups.append(row)
            continue
        tagged = [g for g in hits if g.get('prior')]
        nearest = lambda g: min((distance(place, p) for p in g['places'] if same_location(p, place)), default=(0, 0))
        target = min(tagged, key=nearest) if tagged else hits[0]
        absorb(target, row)
        for other in hits:  # a bridging finding joins the untagged groups it touches into one
            if other is not target and not other.get('prior'):
                absorb(target, other)
                groups.remove(other)
    return groups


# ------------------------------------------------------------------ runs and controller rows

def read_runs(path: Path | None, secrets: bool = True) -> list[tuple[int, str]]:
    """The `<exit code> <command>` lines of PATH. With SECRETS, a command that looks like a secret reads as the marker
    of filtered()."""
    if path is None:
        return []
    if not path.is_file():
        raise Refusal(f'--runs file missing: {path}')
    return [(code, command) for _, code, command in numbered_runs(path, secrets)]


def numbered_runs(path: Path, secrets: bool = True) -> list[tuple[int, int, str]]:
    """(line number, exit code, command) of each run of PATH, with the filter of read_runs()."""
    runs = []
    for number, line in run_lines(path.read_text()):
        code, _, command = line.partition(' ')
        if not (code.isascii() and code.isdigit()) or not command.strip():
            raise Refusal(f'--runs line {number} is not "<exit code> <command>": {line[:80]!r}')
        runs.append((number, int(code), filtered(command.strip()) if secrets else command.strip()))
    return runs


def run_keys(covered_by: str) -> list[str]:
    """The whole `covered_by` text, then the runner's own key after `runner: `. A `::` prefix (a file) is no key of
    its own: a run of a sibling test in the same file proves nothing about this row."""
    text = covered_by.strip()
    keys = [text]
    if ': ' in text:
        keys.append(text.split(': ', 1)[1].strip())
    return [k for k in dict.fromkeys(keys) if k]


NOTE = re.compile(r'\s+\([^()]*\)')
IDENTIFIER = re.compile(r'[A-Za-z_]\w*')


def run_key_groups(covered_by: str) -> list[list[str]]:
    """One list of keys per test that `covered_by` names; a run must match a key of every list. A cell names several
    tests with `;` between items or `,` between the names after one `prefix: `, and a `(note)` after a name is no name.
    A bare name after `Class.name` in the same item takes that class. A cell that names one test keeps run_keys."""
    text = NOTE.sub('', covered_by.strip()) or covered_by.strip()
    items = [item.strip() for item in text.split(';') if item.strip()]
    if len(items) == 1 and ',' not in items[0].split(': ', 1)[-1]:
        return [list(dict.fromkeys(run_keys(covered_by) + run_keys(items[0])))]
    groups = []
    for item in items:
        names = item.split(': ', 1)[1] if ': ' in item else item
        owner = None
        for name in (n.strip() for n in names.split(',')):
            if not name:
                continue
            if '.' in name and '/' not in name and not TEST_FILE.search(name) and '::' not in name:
                owner = name.rsplit('.', 1)[0]
                groups.append([name])
            elif owner and IDENTIFIER.fullmatch(name):
                groups.append([f'{owner}.{name}'])
            else:
                groups.append([name])
    return groups


HIDDEN_LABEL = 'a hidden command'
HIDDEN_REASON = 'the secret filter hides the command of a run item, so no run can prove it: name a test instead'


def items_cell(items: list[dict], commands: dict[int, str]) -> str:
    """The cell of the items of an envelope row: compact JSON, with the command of COMMANDS in place of a run number,
    or '' for no item. A number with no line stays, and no run proves it."""
    stored = [{'command': commands[item['run']]} if item.get('run') in commands else item for item in items]
    return json.dumps(stored, sort_keys=True, separators=(',', ':')) if stored else ''


def cell_text(cell: str) -> str:
    """What a `covered by` cell names, to search for a path in: the decoded values of its items, or the text cell."""
    items = cell_items(cell)
    return cell if items is None else ' '.join(str(value) for item in items for value in item.values())


def same_file(named: str, file: str) -> bool:
    """Whether the path NAMED of a command and FILE of an item can be one file: one ends with the whole other."""
    a, b = (f'/{path.removeprefix("./")}' for path in (named, file))
    return a.endswith(b) or b.endswith(a)


# A passed run proves a name only where the name ends: at the end of the command, a space, a quote or a `)`, each also after
# the `$` of a pattern. Each runner has its own characters for a part of a test, so this lists what may follow.
NAME_END = r'(?=(?:\\?\$)?(?:[\s\'")]|$))'
# A failed run is read loosely: `Class.method` names the class, and `test_a.py` does not name `test_a`.
NAMED_END = rf'(?![\w-])(?!\.(?:{SOURCE_SUFFIXES})\b)'


def proves_test(command: str, spellings: set[str], param: str, file: str) -> bool:
    """Whether COMMAND runs the whole test or case: the name, or the case itself, ends where NAME_END allows and stands
    in no open `[`. A `<file>::` id that holds the name must be an id of FILE with the name as its whole part after the
    file."""
    keys = [re.escape(name) for name in spellings] + [re.escape(name + param) for name in spellings if param]
    for key in keys:
        for found in re.finditer(r'(?<![\w.-])' + key + NAME_END, command):
            head = command[:found.start()]
            if head.count('[') > head.count(']'):  # inside the case id of another test
                continue
            before = head.split()
            token = '' if not before or command[found.start() - 1].isspace() else before[-1]
            named = token.split('::', 1)[0].strip('\'"') if '::' in token else ''
            if not TEST_FILE.fullmatch(named):
                return True
            if same_file(named, file) and token.split('::', 1)[1] == '':
                return True
    return False


def item_runs(item: dict, runs: list[tuple[int, str]]) -> tuple[str, set[int], set[int]]:
    """(label, the runs that name ITEM, the runs that run all of it). A failed run of the first set fails the row, and
    the item is proved only by a run of the second."""
    if 'command' in item:
        same = {i for i, (_, command) in enumerate(runs) if command == item['command']}
        if item['command'] == load_module('suite_review', SUITE_REVIEW).DROPPED:  # two hidden commands read the same, so a pass proves nothing
            return HIDDEN_LABEL, {i for i in same if runs[i][0] != 0}, set()
        return item['command'], same, same
    if 'file' not in item:
        return f'run {item.get("run")} (no line of the runs file)', set(), set()
    file = item['file']
    if 'test' not in item:
        named = {i for i, (_, command) in enumerate(runs) if run_matches(command, file)}
        return file, named, {i for i in named if re.search(r'(?<![\w.-])' + re.escape(file) + r'(?![\w.:\[-])', runs[i][1])}
    bare, bracket, rest = item['test'].partition('[')
    spellings = {bare} if '/' in bare else {bare, bare.replace('.', '::'), bare.replace('::', '.')}
    named = {i for i, (_, command) in enumerate(runs)
             if any(re.search(r'(?<![\w-])' + re.escape(name) + NAMED_END, command) for name in spellings)}
    return item['test'], named, {i for i in named if proves_test(runs[i][1], spellings, bracket + rest, file)}


def names_run(cell: str, run: tuple[int, str]) -> bool:
    """Whether a test or a command of CELL names RUN, a failed run."""
    items = cell_items(cell)
    if items is None:
        return any(run_matches(run[1], key) for keys in run_key_groups(cell) for key in keys)
    return any(item_runs(item, [run])[1] for item in items)


def run_matches(command: str, key: str) -> bool:
    # A key is a whole word: no letter, digit, dot or dash touches it. A path separator or a colon before it is
    # fine, so a suite file name matches inside a longer path and `Class.method` matches pytest's `Class::method`.
    variants = {key}
    if '/' not in key and not TEST_FILE.search(key):
        variants.add(key.replace('.', '::'))
    return any(re.search(r'(?<![\w.-])' + re.escape(k) + r'(?![\w.-])', command) for k in variants)


def missing_test(covered_by: str, repo_root: Path) -> str | None:
    """A `test_*` name in `covered_by` that the named file, when it exists under the repository, does not define.
    Each item, or each `;` part of a text cell, is checked against its own file."""
    items = cell_items(covered_by)
    if items is None:
        parts = [(found[1], part[found.end():]) for part in covered_by.split(';') if (found := TEST_FILE.search(part))]
    else:  # the brackets of a case hold parameter values, and no function name
        parts = [(item['file'], item['test'].partition('[')[0]) for item in items
                 if 'test' in item and item['file'].endswith(('.py', '.rb'))]  # only there does `def` define a test
    for file, named in parts:
        if not (repo_root / file).is_file():
            continue
        text = (repo_root / file).read_text(errors='replace')
        names = TEST_NAME.findall(named)  # after the file: its own stem is not a test name
        absent = next((name for name in names if not re.search(r'\bdef\s+' + re.escape(name) + r'\b', text)), None)
        if absent:
            return absent
    return None


def verify_rows(matrix: list[dict], runs: list[tuple[int, str]], phase: str, repo_root: Path) -> tuple[list[dict], set[int]]:
    rows = [dict(row) for row in matrix]
    matched: set[int] = set()
    for row in rows:
        if phase == 'implementation' and row['status'] == 'post-merge':
            row.pop('verified', None)  # only this function writes it, and a proof task proves the row after the merge
        if phase != 'implementation' or row['status'] == 'post-merge':
            continue
        absent = missing_test(row.get('covered_by', ''), repo_root)
        if absent:  # a runner that collects no test exits 0, so the name is checked here
            row['verified'] = 'not-run'
            said = f'{absent} is not defined in the named file'
            row['reason'] = '; '.join(filter(None, (said, row.get('reason') if cell_items(row['covered_by']) else None)))
            continue
        items = cell_items(row.get('covered_by', ''))
        if items is not None:
            found = [item_runs(item, runs) for item in items]
            hits = {i for _, named, _ in found for i in named}
            unrun = [label for label, _, proved in found if not any(runs[i][0] == 0 for i in proved)]
            if any(runs[i][0] != 0 for i in hits):
                row['verified'] = 'fail'
                matched.update(hits)
            elif unrun:
                row['verified'] = 'not-run'  # the reason of the merge first: a note of the agent must not hide it
                said = [HIDDEN_REASON if label == HIDDEN_LABEL else f'no verification run proves {label}' for label in unrun]
                row['reason'] = '; '.join(filter(None, (*said, row.get('reason'))))
            else:
                row['verified'] = 'pass'
                matched.update(hits)
            continue
        groups = run_key_groups(row.get('covered_by', ''))
        named = [[i for i, (_, command) in enumerate(runs) if any(run_matches(command, key) for key in keys)] for keys in groups]
        hits = sorted({i for found in named for i in found})
        unrun = next((keys[0] for keys, found in zip(groups, named) if not found), None) if len(groups) > 1 else None
        if not hits or unrun:
            row['verified'] = 'not-run'
            row.setdefault('reason', f'no verification run names {unrun}' if unrun else 'no verification run names this row')
        else:
            matched.update(hits)
            row['verified'] = 'pass' if all(runs[i][0] == 0 for i in hits) else 'fail'
    return rows, matched


def incomplete_lenses(statuses: dict[str, str], envelopes: dict[str, dict]) -> list[tuple[str, str, int]]:
    """(lens, status, count of gaps) for every lens that reports partial or blocked."""
    return [(lens, status, len(envelopes.get(lens, {}).get('gaps', []))) for lens, status in statuses.items()
            if status in ('blocked', 'partial')]


def ungraded_scope(requirements: list[dict], change_root: Path) -> tuple[list[str], dict[str, int]]:
    """The requirements that osr-verify left `not graded`, and for each scenario name the count of its other
    requirements, which is the count of matrix rows that it needs. A retry asks for each `not graded` requirement again."""
    ungraded = [row['requirement'] for row in requirements if row['grade'] == NOT_GRADED]
    needed: dict[str, int] = {}
    for block in delta_requirement_blocks(change_root):
        for scenario in set(block.scenarios):
            needed[scenario] = needed.get(scenario, 0) + (block.name not in ungraded)
    return ungraded, needed


def proof_tasks(change_root: Path) -> list:
    path = change_root / 'tasks.md'
    return proof_tasks_of(path.read_text(errors='replace')) if path.is_file() else []


def unproven_rows(matrix: list[dict], change_root: Path) -> list[dict]:
    """Each `post-merge` row of MATRIX whose covered_by names no proof task that covers each requirement with its
    scenario. A row holds no requirement, so a scenario name of two requirements needs both."""
    covered = {task.number: set(covers_of(task.body) or []) for task in proof_tasks(change_root)}
    blocks = delta_requirement_blocks(change_root)
    found = []
    for row in matrix:
        holders = {block.name for block in blocks if row['scenario'] in block.scenarios}
        cell = row.get('covered_by', '').strip()
        items = cell_items(cell)
        task = cell if items is None else items[0].get('task', '') if len(items) == 1 else ''
        if row['status'] == 'post-merge' and not (holders and holders <= covered.get(task, set())):
            found.append(row)
    return found


def proof_table_rows(change_root: Path) -> list[dict]:
    """One row of `## Post-merge proofs` for each proof task, with no result yet."""
    return [{'task': task.number, 'requirements': '; '.join(n for n in covers_of(task.body) or [] if n.lower() != 'none'),
             'reviewed': ' '.join(verify_commands_of(task.body)[:1]), 'ran': '', 'exit': '', 'commit': ''}
            for task in proof_tasks(change_root)]


def cut_quote(text: str) -> str:
    """TEXT, the quote of a failed run, within QUOTE_CHARS. A longer one is squashed, and if still too long it is cut
    and ends in a hash of the squashed whole, so two commands with one long prefix keep two ledger rows."""
    whole = text if len(text) <= QUOTE_CHARS else squash(text)
    if len(whole) <= QUOTE_CHARS:
        return whole
    mark = f' … {hashlib.sha256(whole.encode(errors="surrogatepass")).hexdigest()[:12]}'
    return whole[:QUOTE_CHARS - len(mark)].rstrip() + mark


def controller_rows(rows: list[dict], runs: list[tuple[int, str]], matched: set[int], scenarios: list[str],
                    incomplete: list[tuple[str, str, int]], phase: str, ungraded: list[str] = (),
                    needed: dict[str, int] | None = None, kind: str = PASS, unread: bool = False) -> list[dict]:
    """The rows the controller adds. Each evidence quote names its subject (the scenario and its test, the command,
    the lens and its status), so location() keys a controller row as it keys a lens row. NEEDED holds
    the count of matrix rows that a scenario name needs, 1 for a name that it does not hold. KIND is the kind of the round:
    a ctl-ungraded row is a should-fix in a pass and a blocker in any other round. UNREAD says that the round reads pages
    that no requirement names, so a verify lens that is not ok leaves lines that no grade shows: its ctl-lens row is a
    blocker."""
    ctl: list[dict] = []

    def add(ident, lens, severity, category, claim, action, quote, consequence=PLAIN_CONSEQUENCE):
        row = {'id': ident, 'src': ident, 'lens': lens, 'lenses': [lens], 'severity': severity, 'scope': 'in-change',
               'consequence': consequence, 'category': category, 'claim': claim, 'action': action, 'confidence': 1.0, 'parts': [(ident, claim, action)],
               'evidence': [{'artifact': 'review', 'heading': category, 'quote': quote[:QUOTE_CHARS]}]}
        row['places'] = [location(row)]
        ctl.append(row)

    for row in rows:
        if row.get('verified') == 'fail':
            add('ctl-verify', VERIFY_LENS, 'blocker', 'verification-failed',
                f"{row['status']} row '{row['scenario']}' failed its verification run", 'fix the test or the code, then rerun the review',
                cut_quote(f"{row['scenario']}: {row.get('covered_by', '')}"))
        if phase == 'implementation' and row['status'] == 'covered' and row.get('verified') == 'not-run':
            add('ctl-not-run', VERIFY_LENS, 'should-fix', 'not-run',
                f"covered row '{row['scenario']}' has no verification run", 'run the covering test and record it in verification-runs.txt', row['scenario'])
    for i, (code, command) in enumerate(runs):
        if code != 0 and i not in matched:
            add('ctl-unmatched', VERIFY_LENS, 'blocker', 'unmatched-failure',
                f'a verification run failed and matches no matrix row: exit {code}', 'map the run to a scenario or fix it',
                cut_quote(command))
    given = [row['scenario'] for row in rows]
    for name in ungraded:
        add('ctl-ungraded', VERIFY_LENS, 'should-fix' if kind == PASS else 'blocker', 'ungraded', f"osr-verify left the requirement '{name}' ungraded",
            'rerun the verify pass, the narrow round or the retry', name, consequence='')
    for scenario in scenarios:
        need = (needed or {}).get(scenario, 1)
        if given.count(scenario) < need:
            count = f'{given.count(scenario)} matrix rows for {need} requirements' if scenario in given else 'no matrix row'
            add('ctl-absent', VERIFY_LENS, 'should-fix', 'absent-row',
                f"delta scenario '{scenario}' has {count}", 'add the row with its covering task or test', scenario)
    for lens, status, gaps in incomplete:
        add('ctl-lens', lens, 'blocker' if unread and lens == VERIFY_LENS else 'should-fix', 'lens-status', f'lens {lens} reported {status}, gaps: {gaps}',
            'rerun the lens or accept the gap in the review', f'{lens} {status}')
    return ctl


# ------------------------------------------------------------------ the ledger and rounds

def higher(a: str, b: str) -> str:
    return a if severity_rank()[a] <= severity_rank()[b] else b


def override_of(severity: str, disposition: str) -> str:
    return OVERRIDE if severity == 'blocker' and disposition in TRIAGE_CLOSED else ''


def was(old: str, new: str) -> str:
    return f' (was {old})' if old != new else ''


def duplicate_problem(ledger: list[dict], ident: str, target: str) -> str | None:
    """Why IDENT cannot be a duplicate of TARGET, else None: no self link, no unknown target, no chain, and no row
    that names IDENT as its own target, so no cycle can form."""
    by_id = {row['id']: row for row in ledger}
    if target == ident:
        return f'{ident} cannot be a duplicate of itself'
    if target not in by_id:
        return f'the duplicate target {target or "(none)"} is not in the ledger'
    if by_id[target]['disposition'] == 'duplicate':
        return f'the duplicate target {target} is itself a duplicate of {by_id[target]["basis"]}: name that row'
    pointing = [row['id'] for row in ledger if row['disposition'] == 'duplicate' and row['basis'] == ident]
    if pointing:
        return f'{", ".join(pointing)} names {ident} as its duplicate target, so {ident} cannot become a duplicate'
    return None


def target_holds(target: dict | None, raised) -> bool:
    """Whether a duplicate of TARGET can stay closed: TARGET is accepted, deferred or refuted, or its id is in RAISED,
    the rows that the caller raised: assign() gives the matched rows, triage the ids of `## Findings`."""
    return target is not None and (target['disposition'] in TRIAGE_CLOSED - {'duplicate'} or target['id'] in raised)


def undo_round(ledger: list[dict], marked: set[str], round_no: int) -> set[str]:
    """Give each open row of MARKED, the ids that the replaced round marked new-evidence or regression, its earlier
    disposition, basis and severity back, and give each row that round ROUND_NO resolved its `fixed` disposition and
    its commit back. A row that is `fixed` again and has no fixed_after cell gets the round before ROUND_NO, since its fix
    came before the replaced round. A duplicate comes back only while its target is still a live row. Returns the ids of those rows."""
    restored = set()
    for row in ledger:
        resolved = RESOLVED_IN.match(row['basis']) if row['disposition'] == 'resolved' else None
        if resolved and int(resolved.group(1)) == round_no:
            row.update(disposition='fixed', basis=resolved.group(2), override='')
            row['fixed_after'] = round_no - 1 if row['fixed_after'] == '' else row['fixed_after']
            restored.add(row['id'])
            continue
        lens_ok = (LENS_RESOLVED.match(row['basis']) or GAP_RESOLVED.match(row['basis'])) if row['disposition'] == 'resolved' else None
        if lens_ok and int(lens_ok.group(1)) == round_no:
            row.update(disposition='', basis='', override='')
            restored.add(row['id'])
            continue
        if row['id'] not in marked or row['disposition']:
            continue
        reopened, regressed = REOPENED.match(row['basis']), REGRESSED.match(row['basis'])
        if reopened and reopened.group(1) == 'duplicate' and duplicate_problem(ledger, row['id'], reopened.group(3) or ''):
            continue  # the target changed between the runs, so the row stays open
        if reopened and reopened.group(1) in CLOSED_DISPOSITIONS:
            row['disposition'], row['basis'] = reopened.group(1), reopened.group(3) or ''
            row['severity'] = reopened.group(2) or row['severity']
        elif regressed:
            row['disposition'], row['basis'] = 'fixed', regressed.group(1)
            row['severity'] = regressed.group(2) or row['severity']
            row['fixed_after'] = round_no - 1 if row['fixed_after'] == '' else row['fixed_after']
        else:
            continue
        row['override'] = override_of(row['severity'], row['disposition'])
        restored.add(row['id'])
    return restored

def undo_replaced_round(text: str, ledger: list[dict], round_no: int) -> set[str]:
    """Undo the replaced round ROUND_NO of the review TEXT in LEDGER, for the rows that its Findings table marked
    new-evidence or regression. Returns the ids of the Findings rows that the undo did not give back."""
    listed = findings_table(text)
    marked = {row['id'] for row in listed if row.get('mark') in ('new-evidence', 'regression')}
    return {row['id'] for row in listed} - undo_round(ledger, marked, round_no)


def candidates_of(row: dict, ledger: list[dict], replaced: list[dict]) -> list[dict]:
    """The ledger rows a merged row can belong to, best first: its `prior` id, unless that is a ctl-lens, ctl-absent or
    ctl-ungraded row, which the merge closes without a triage; else, for a ctl-lens row, the open ctl-lens row of the same lens; else, in a rerun, the replaced round's rows at its place; else the open rows at its
    place, nearest first. A controller row, whose quote names its subject, can take any row at its place, an open one
    first, but a ctl-lens row never takes a resolved row: that lens is incomplete again, so it gets a new open row."""
    target = next((e for e in ledger if row.get('prior') and e['id'] == row['prior']), None)
    if target and not (lens_row_lens(target) or is_gap_row(target)):
        return [target]
    if row['src'] == 'ctl-lens':  # the quote is `<lens> <status>`, so match the open row of the lens whatever its status
        same_lens = [e for e in ledger if e['disposition'] == '' and lens_row_lens(e) == row['lens']]
        if same_lens:
            return same_lens
        ledger = [e for e in ledger if e['disposition'] != 'resolved']
        replaced = [e for e in replaced if e['disposition'] != 'resolved']
    def at(entries):
        near = [e for e in entries if any(same_location(e['location'], p) for p in row['places'])]
        gap = lambda e: min(distance(e['location'], p) for p in row['places'] if same_location(e['location'], p))
        return sorted(near, key=lambda e: (e['disposition'] != '', gap(e), id_number(e['id'])))
    kept = at(replaced)
    if kept:
        return kept
    return [e for e in at(ledger) if row['src'].startswith('ctl-') or e['disposition'] == '']


def assign(rows: list[dict], ledger: list[dict], round_no: int, next_id: int, replaced: list[dict],
           kept: set[str] = frozenset()) -> tuple[list[dict], list[dict], int]:
    """Give each row its ledger id and update the ledger in place. Returns the rows of `## Findings`, the repeats and
    the next id. A ledger row goes to one merged row: a tagged row first, then the nearest. A sighting of a row in
    TRIAGE_CLOSED at the row's place, with no higher severity, is a repeat. Any other sighting of such a row reopens it,
    and a sighting of a fixed row is a regression. Each sighting of a resolved row reopens it. KEPT holds the ids that a
    replaced round listed as open findings: such a row keeps the disposition that the author recorded between the two
    runs, unless the finding has a higher severity. A duplicate whose target does not hold (target_holds()) is neither
    a repeat nor kept: it reopens. A resolved gap row takes the severity and the consequence of the
    sighting. Any other reopened row, and a regressed row, takes the higher severity in `## Findings` too, and the
    consequence that goes with it: the ledger row's when the ledger row has the higher severity and a consequence, else
    the finding's, else PLAIN_CONSEQUENCE."""
    targets: dict[str, dict] = {}
    fresh: list[dict] = []
    options = [(row, candidates_of(row, ledger, replaced)) for row in rows]
    for row, candidates in sorted(options, key=lambda o: not o[0].get('prior')):
        free = next((entry for entry in candidates if entry['id'] not in targets), None)
        if free is None:
            fresh.append(row)
        else:
            targets[free['id']] = row
    by_id = {entry['id']: entry for entry in ledger}
    replaced_ids = {entry['id'] for entry in replaced}
    named = {entry['basis'] for entry in ledger if entry['disposition'] == 'duplicate'}  # before a duplicate reopens
    findings, repeats = [], []
    for ident, row in targets.items():
        entry = by_id[ident]
        row['id'], row['mark'] = ident, ''
        entry['last'] = round_no
        disposition = entry['disposition']
        orphaned = disposition == 'duplicate' and not target_holds(by_id.get(entry['basis']), targets)
        if disposition == '' or (ident in kept and not orphaned
                                 and higher(entry['severity'], row['severity']) == entry['severity']):
            if disposition == '':
                entry['severity'], entry['scope'] = row['severity'], row['scope']
                entry['consequence'] = row.get('consequence', '')
                if row['src'] == 'ctl-lens':
                    entry['claim'], entry['location'] = row['claim'], row['places'][0]
            findings.append(row)
            continue
        anew = disposition == 'resolved' and is_gap_row(entry)
        severity = row['severity'] if anew else higher(entry['severity'], row['severity'])
        if disposition in CLOSED_DISPOSITIONS:
            if disposition in TRIAGE_CLOSED and not orphaned and severity == entry['severity'] \
                    and all(same_location(p, entry['location']) for p in row['places']):
                repeats.append(row)
                continue
            basis = f"reopened from {disposition}{was(entry['severity'], severity)}" + (f": {entry['basis']}" if entry['basis'] else '')
            row['mark'] = 'new-evidence'
        else:  # fixed
            basis = f"regressed from fixed {entry['basis']}{was(entry['severity'], severity)}"
            row['mark'] = 'regression'
        if severity != row['severity']:
            row['consequence'] = entry.get('consequence') or row.get('consequence') or PLAIN_CONSEQUENCE
        entry.update(disposition='', basis=basis, override='', severity=severity, consequence=row.get('consequence', ''))
        row['severity'] = severity
        findings.append(row)
    for row in fresh:
        row['id'], row['mark'] = f'R-{next_id}', ''
        next_id += 1
        ledger.append({'id': row['id'], 'first': round_no, 'last': round_no, 'severity': row['severity'], 'scope': row['scope'],
                       'consequence': row.get('consequence', ''), 'location': row['places'][0], 'disposition': '', 'basis': '', 'fixed_after': '', 'override': '',
                       'judge': '', 'claim': row['claim']})
        findings.append(row)
    seen = {row['id'] for row in findings + repeats} | named
    ledger[:] = [e for e in ledger if not (e['id'] in replaced_ids and e['first'] == round_no and not e['disposition'] and e['id'] not in seen)]
    return findings, repeats, next_id


ARTIFACT_FILES = ('.openspec.yaml', 'proposal.md', 'design.md', 'tasks.md')


def artifact_digest(change_root: Path) -> str:
    """The SHA-256 of the change's artifact files: .openspec.yaml, proposal, design, tasks and every specs/**/*.md,
    each relative path and its bytes, in path order. review.md and stray files such as .DS_Store are left out."""
    digest = hashlib.sha256()
    files = [change_root / name for name in ARTIFACT_FILES] + list(change_root.glob('specs/**/*.md'))
    for file in sorted(p for p in files if p.is_file()):
        digest.update(file.relative_to(change_root).as_posix().encode() + b'\0' + file.read_bytes() + b'\0')
    return digest.hexdigest()


def specs_digest(change_root: Path) -> str:
    """The first 12 hex digits of the SHA-256 of the delta specs, specs/**/*.md, each relative path and its bytes in
    path order. A change of this digest starts a new verify pass."""
    digest = hashlib.sha256()
    for file in sorted(p for p in change_root.glob('specs/**/*.md') if p.is_file()):
        digest.update(file.relative_to(change_root).as_posix().encode() + b'\0' + file.read_bytes() + b'\0')
    return digest.hexdigest()[:12]


def accepted_table(ledger: list[dict]) -> list[str]:
    rows = [row for row in ledger if row['disposition'] in ('accepted', 'deferred')]
    if not rows:
        return ['None.']
    cells = []
    for row in rows:
        match = TICKET_BASIS.match(row['basis'])
        ticket, reason = (match.group(1), match.group(2)) if match else ('', row['basis'])
        cells.append(dict(row, reason=reason, ticket='' if ticket == 'none' else ticket))
    return table_lines(('id', 'severity', 'disposition', 'reason', 'ticket'), cells)


# ------------------------------------------------------------------ rendering

def evidence_text(item: dict) -> str:
    if 'dependency' in item:
        where = f"{item['dependency']}:{item['path']}:{item['line']}"
    elif 'path' in item:
        where = f"{item['path']}:{item['line']}"
    else:
        where = f"{item.get('artifact')} > {item.get('heading')}"
    quote = re.sub(r'\s—\s+(?="|$)', ' - ', item.get('quote', '')[:120])  # evidence_places() splits at the separator
    return f'{where} — "{quote}"'


def evidence_cell(row: dict) -> str:
    """The first evidence item, then the scope basis of a row outside in-change."""
    text = evidence_text(row['evidence'][0])
    if row['scope'] != 'in-change' and row.get('scope_basis'):
        text += f"; scope basis: {evidence_text(row['scope_basis'])}"
    return text


FINDING_COLUMNS = ('id', 'lens', 'severity', 'scope', 'claim', 'evidence', 'action', 'mark', 'judge', 'consequence')
REPEAT_COLUMNS = ('id', 'lens', 'severity', 'claim', 'evidence')


def table_row(row: dict) -> dict:
    return dict(row, lens=','.join(row['lenses']), evidence=evidence_cell(row), action=row.get('action', ''),
                mark=row.get('mark', ''), judge=row.get('judge', ''), consequence=row.get('consequence', ''))


def findings_lines(rows: list[dict]) -> list[str]:
    return table_lines(FINDING_COLUMNS, [table_row(row) for row in rows])


def repeats_lines(rows: list[dict]) -> list[str]:
    """The table of `## Repeats`, or `None.`"""
    if not rows:
        return ['None.']
    return table_lines(REPEAT_COLUMNS, [table_row(row) for row in rows])


def matrix_table(rows: list[dict]) -> list[str]:
    return table_lines(('scenario', 'covered by', 'status', 'verified', 'added'),
                       [{'scenario': row['scenario'], 'covered by': row.get('covered_by', ''), 'status': row['status'],
                         'verified': row.get('verified', ''), 'added': row.get('added', '')} for row in rows])


def plan_review_section(existing: Path) -> list[str]:
    """The plan review to keep: the previous file's findings and matrix when it was a plan review, else its kept section."""
    if not existing.is_file():
        return []
    text = existing.read_text()
    try:
        front = read_frontmatter(text)
    except ValueError:
        return []
    if front.get('phase') == 'plan':
        date = str(front.get('reviewed_at', ''))[:10]
        body = ['', f'## Plan review ({date})', '', f"Verdict {front.get('verdict')} at head {front.get('head')}.", '', '### Findings', '']
        body += section(text, '## Findings').strip('\n').splitlines()
        body += ['', '### Coverage matrix', ''] + section(text, '## Coverage matrix').strip('\n').splitlines()
        return body
    match = re.search(r'^## Plan review \(.*$', text, re.M)
    if match:
        kept = text[match.start():].rstrip('\n')
        return ['', *kept.splitlines()]
    return []


INTENT_COLUMNS = ('item', 'source', 'requirements')


def questions_lines(envelopes: dict[str, dict], spec: dict) -> list[str]:
    """One `- <agent>: <question>` line per question of the plan envelopes, in the order of the plan lenses."""
    order = [lens for lens in spec['phases']['plan'] if lens in envelopes]
    return [f'- osr-{lens}: {cell(question)}' for lens in order for question in envelopes[lens].get('questions') or []]


def intent_lines(envelope: dict) -> list[str]:
    """`## Intent` as a table: each item of the intent list with its source and what carries it. That is its requirements,
    then `task <number>` for each entry of its `tasks`, or `none`. handoff_check.py makes sure that such a task holds a
    read check."""
    rows = [{'item': entry['item'], 'source': entry['source'],
             'requirements': '; '.join([*entry['requirements'], *(f'task {number}' for number in entry.get('tasks') or [])])
             or 'none'}
            for entry in envelope.get('intent') or []]
    return table_lines(INTENT_COLUMNS, rows) if rows else []


def kept_lines(text: str | None, heading: str) -> list[str]:
    """The body of HEADING in the old review.md, for a round with no envelope that writes it. `None.` reads as empty."""
    body = [line for line in (section(text, heading) if text else '').splitlines() if line.strip()]
    return [] if body == ['None.'] else body


def unasked_rows(envelope: dict | None, change_root: Path) -> list[dict]:
    """One `unasked` should-fix for each delta requirement that no item of the intent list names. An envelope that is
    not ok, or has no intent list, maps nothing, so it adds no row."""
    if not envelope or envelope['status'] != 'ok' or 'intent' not in envelope:
        return []
    named = {name for entry in envelope['intent'] for name in entry['requirements']}
    rows = []
    for name in delta_requirements(change_root):
        if name in named:
            continue
        claim = f"the requirement '{name}' carries no item of the proposal's What Changes and no part of the goal"
        action = 'add the item to proposal.md, or drop the requirement'
        row = {'id': 'ctl-unasked', 'src': 'ctl-unasked', 'lens': INTENT_LENS, 'lenses': [INTENT_LENS], 'severity': 'should-fix',
               'scope': 'in-change', 'consequence': 'next-change', 'category': 'unasked', 'claim': claim, 'action': action,
               'confidence': 1.0, 'parts': [('ctl-unasked', claim, action)],
               'evidence': [{'artifact': INTENT_PLACE[0], 'heading': INTENT_PLACE[1], 'quote': name[:200]}]}
        row['places'] = [location(row)]
        rows.append(row)
    return rows


def instruction_gaps(handoff: Path) -> list[str]:
    """The lines of instructions-gaps.txt that the prior step wrote, [] without the file."""
    path = handoff / INSTRUCTIONS_GAPS
    return [line.strip() for line in path.read_text().splitlines() if line.strip()] if path.is_file() else []


def write_instructions(handoff: Path, change: str, repo_root: Path, artifacts: tuple[str, ...] = PLAN_ARTIFACTS) -> list[str]:
    """Write `openspec instructions <artifact> --change CHANGE --json` for each of ARTIFACTS, PLAN_ARTIFACTS in the
    plan phase and APPLY_ARTIFACTS in the implementation phase, to the instructions directory of HANDOFF, and return
    one `<artifact> (<why>)` gap for each run that fails. A failed run writes no file: the agents start without it,
    and the merge records the gap under the round."""
    target = handoff / INSTRUCTIONS_DIR
    target.mkdir(exist_ok=True)
    for old in target.glob('*.json'):
        old.unlink()
    gaps = []
    for artifact in artifacts:
        try:
            result = subprocess.run(['openspec', 'instructions', artifact, '--change', change, '--json'], capture_output=True,
                                    text=True, cwd=repo_root, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as error:
            gaps.append(f'{artifact} ({type(error).__name__})')
            continue
        if result.returncode != 0:
            gaps.append(f'{artifact} (exit {result.returncode})')
            continue
        try:
            json.loads(result.stdout)
        except ValueError:
            gaps.append(f'{artifact} (no JSON)')
            continue
        (target / f'{artifact}.json').write_text(result.stdout)
    (handoff / INSTRUCTIONS_GAPS).write_text(''.join(f'{gap}\n' for gap in gaps))
    return gaps


def render(change_root: Path, phase: str, head: str, statuses: dict[str, str], findings: list[dict], matrix: list[dict],
           dropped: list[dict], runs: list[tuple[int, str]], envelopes: dict[str, dict], verdict: str, spec: dict,
           incomplete: list[tuple[str, str, int]], state: dict) -> str:
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    out = ['---', f'verdict: {verdict}', f'phase: {phase}', *(['plan: skipped'] if state.get('plan_skipped') else []),
           f'reviewed_at: {now}', f'head: {head}',
           f"round: {state['round']}", f"next_id: {state['next_id']}", 'lenses:']
    out += [f'  {lens}: {statuses[lens]}' for lens in spec['lenses']]
    out += ['---', '# Review', '']
    if incomplete:
        out += ['## Incomplete lenses', '']
        for lens, status, count in incomplete:
            batches = envelopes.get(lens, {}).get('incomplete_batches')
            where = f", batches: {', '.join(map(str, batches))}" if batches else ''
            out += [f'- {lens}: {status}, gaps: {count}{where}', *(f'  - {cell(gap)}' for gap in envelopes.get(lens, {}).get('gaps', []))]
        out += ['', 'The verdict covers only what the lenses checked. While the `ctl-lens` row of an incomplete lens is open, '
                    'the verdict cannot be `approve`.', '']
    if 'questions' in state:
        out += ['## Questions', '', *(state['questions'] or ['None.']), '', '## Intent', '', *(state['intent'] or ['None.']), '']
    if state.get('escalation'):
        out += ['## Escalation', '', *state['escalation'], '']
    out += ['## Findings', '', *findings_lines(findings), '', '## Repeats', '', *repeats_lines(state['repeats']), '',
            '## Accepted', '', *accepted_table(state['ledger']), '', '## Rounds', '', *rounds_table(state['rounds']), '',
            '## Judge', '', state['judge'], '']
    if phase == 'implementation':
        out += ['## Requirements', '', *requirement_lines(state['requirements']), '']
    if state.get('proofs'):
        out += ['## Post-merge proofs', '', *table_lines(PROOF_COLUMNS, state['proofs']), '']
    out += ['## Coverage matrix', '', *matrix_table(matrix), '', '### Not run', '']
    not_run = [row for row in matrix if row.get('verified') == 'not-run']
    out += [f"- {cell(row['scenario'])}: {cell(row.get('reason', ''))}" for row in not_run] or (['Plan phase: no verification runs.'] if phase == 'plan' else ['None.'])
    out += ['', '## Verification runs', '']
    out += [f'- exit {code}: `{command}`' + (f' (round {recorded})' if (recorded := state['run_rounds'].get(command)) else '')
            for code, command in runs] or ['None.']
    out += ['', '## Dropped', '']
    out += [f"- {row['src']} ({row['lens']}, confidence {row['confidence']}): {cell(row['claim'])}" for row in dropped] or ['None.']
    notes = [f'- {lens}: {cell(note)}' for lens, env in envelopes.items() for note in env.get('notes', [])]
    done = {lens for lens, _, _ in incomplete}  # their gaps are listed under Incomplete lenses
    gaps = [f'- {lens} gap: {cell(gap)}' for lens, env in envelopes.items() if lens not in done for gap in env.get('gaps', [])]
    if notes or gaps:
        out += ['', '## Lens notes', '', *notes, *gaps]
    out += ['', '## Ledger', '', *ledger_table(state['ledger'])]
    if state.get('reviewed'):
        out += ['', '## Reviewed files', '', *reviewed_files_table(state['reviewed'])]
    if phase == 'implementation':
        out += plan_review_section(change_root / 'review.md')
    return '\n'.join(out) + '\n'


# ------------------------------------------------------------------ judge

JUDGE_CAP = 60  # questions per merge
CHOICE_THRESHOLD = 0.6  # the probability at which a scope or severity answer flags a row
REPEAT_THRESHOLD = 0.5  # the probability at which a repeat answer flags a row
SCOPE_QUESTION = 'Which scope fits this review finding? The scope says where the fix of the finding goes.'
SEVERITY_QUESTION = 'Which severity fits this review finding?'
REPEAT_QUESTION = 'Does finding B raise the same defect as ledger row A?'


def filtered(text: str) -> str:
    """TEXT with each line that looks like a secret replaced by suite_review's marker."""
    return '\n'.join(load_module('suite_review', SUITE_REVIEW).secret_free(text.split('\n'), secret_quote()))


def artifact_section(change_root: Path, artifact: str | None, heading: str | None) -> str:
    """The body of HEADING in a change artifact, or '' when either is missing. A path outside the change is missing."""
    if not (artifact and heading):
        return ''
    return (artifact_text(change_root, artifact, heading) or '').strip()


def first_quote(row: dict) -> str:
    return row['evidence'][0].get('quote', '') if row.get('evidence') else ''


def scope_state(row: dict, change_root: Path) -> str:
    """The claim, the action, the first quote, the cited heading's text and the scope sections of the change: What
    Changes and Out of scope of proposal.md and Goals / Non-Goals of design.md, each one that the change has."""
    basis = row.get('scope_basis') or (row['evidence'][0] if 'artifact' in row['evidence'][0] else {})
    parts = [f"Claim: {row['claim']}", f"Action: {row['action']}", f'First quote: {first_quote(row)}']
    cited = artifact_section(change_root, basis.get('artifact'), basis.get('heading'))
    if cited:
        parts.append(f"Cited heading ({basis['artifact']} > {basis['heading']}):\n{cited}")
    for artifact, heading in (('proposal.md', 'What Changes'), ('design.md', 'Goals / Non-Goals'), ('proposal.md', 'Out of scope')):
        text = artifact_section(change_root, artifact, heading)
        if text:
            parts.append(f'{artifact} > {heading}:\n{text}')
    return filtered('\n\n'.join(parts))


def severity_state(row: dict) -> str:
    return filtered(f"Claim: {row['claim']}\nAction: {row['action']}\nFirst quote: {first_quote(row)}")


def repeat_state(row: dict, entry: dict) -> str:
    return filtered(f"Ledger row A ({entry['id']}, {entry['severity']}, {entry['disposition']}): {entry['claim']}\n"
                    f"Location of A: {location_text(entry['location'])}\n"
                    f"Finding B: {row['claim']}\nFirst quote of B: {first_quote(row)}")


def questions(rows: list[dict], ledger: list[dict], change_root: Path):
    """(row, kind, question, labels, state, flag) for each question, in row order: the scope and the severity of each
    lens row, then a repeat question for each ledger row that the operator closed at the place of an untagged lens row. FLAG makes the
    judge text from an answer, or None when the answer agrees or stays under its threshold."""
    schema = handoff_schema()
    severity_labels = [f'{word}={text}' for word, text in schema['severity_definitions'].items()]
    scope_labels = [f'{word}={text}' for word, text in schema['scope_definitions'].items()]
    def choice_flag(name, word):
        def flag(answer):
            p = answer['probabilities'].get(answer['choice'], 0.0)
            return f"{name}? {answer['choice']} {p:.2f}" if answer['choice'] != word and p >= CHOICE_THRESHOLD else None
        return flag
    def repeat_flag(ident):
        return lambda answer: f"repeat? {ident} {answer['probability']:.2f}" if answer['probability'] >= REPEAT_THRESHOLD else None
    for row in rows:
        if row['src'].startswith('ctl-'):
            continue
        yield row, 'choice', SCOPE_QUESTION, scope_labels, scope_state(row, change_root), choice_flag('scope', row['scope'])
        yield row, 'choice', SEVERITY_QUESTION, severity_labels, severity_state(row), choice_flag('severity', row['severity'])
        if row.get('prior'):
            continue
        for entry in ledger:
            if (entry['id'] != row['id'] and entry['disposition'] in TRIAGE_CLOSED
                    and any(same_location(entry['location'], place) for place in row['places'])):
                yield row, 'noul', REPEAT_QUESTION, (), repeat_state(row, entry), repeat_flag(entry['id'])


def judge(rows: list[dict], ledger: list[dict], change_root: Path, command: Path | None, off: str = '--no-judge') -> str:
    """Ask the judge COMMAND about the rows and put each flag into the row's `judge` cell, and into the `judge` cell
    of its ledger row. It never changes a severity, a scope, a disposition or the verdict. Without a command it asks
    nothing, and OFF says why. Returns the `## Judge` line."""
    if command is None:
        return f'judge: 0 questions, 0.000 USD, stopped: {off}'
    suite = load_module('suite_review', SUITE_REVIEW)
    asked, cost, stopped = 0, 0.0, ''
    for row, kind, question, labels, state, flag in questions(rows, ledger, change_root):
        if len(state) > suite.JUDGE_STATE_CHARS:
            continue
        if asked == JUDGE_CAP:
            stopped = f'cap of {JUDGE_CAP} questions'
            break
        answer = suite.ask_judge(state, command, kind=kind, question=question, labels=labels)
        if 'unavailable' in answer:
            print(f"JUDGE_UNAVAILABLE ({answer['unavailable']})")
            stopped = f"judge unavailable ({answer['unavailable']})"
            break
        asked += 1
        if not answer.ok:
            continue
        cost += answer['cost_usd']
        text = flag(answer)
        if text:
            row['judge'] = f"{row['judge']}; {text}" if row.get('judge') else text
    by_id = {entry['id']: entry for entry in ledger}
    for row in rows:  # the ledger keeps the latest flag of each row, and a round with no flag leaves it
        if row.get('judge') and row['id'] in by_id:
            by_id[row['id']]['judge'] = row['judge']
    return f'judge: {asked} questions, {cost:.3f} USD' + (f', stopped: {stopped}' if stopped else '')


# ------------------------------------------------------------------ merge

def read_review(change_root: Path) -> tuple[str | None, dict, list[dict] | None]:
    """review.md's text, its frontmatter and its ledger (None without one). Refuses a ledger that does not parse."""
    review = change_root / 'review.md'
    if not review.is_file():
        return None, {}, None
    text = review.read_text()
    try:
        ledger = ledger_rows(text)
        front = read_frontmatter(text) if ledger is not None else {}
    except ValueError as error:
        raise Refusal(f'{review}: {error}') from None
    if ledger is not None:
        ids = [row['id'] for row in ledger]
        twice = sorted({i for i in ids if ids.count(i) > 1}, key=id_number)
        if twice:
            raise Refusal(f'{review}: the ledger holds {", ".join(twice)} more than once')
        top = max((id_number(i) for i in ids), default=0)
        if not re.fullmatch(r'[1-9][0-9]*', str(front.get('next_id', ''))) or int(front['next_id']) <= top:
            raise Refusal(f'{review}: next_id {front.get("next_id")!r} is not above the highest ledger id R-{top}')
    return text, front, ledger


def carried_decision(decision: str) -> str:
    """The DECISION cell of a replaced round without its escalation and its instructions gaps, which the merge adds again."""
    return '; '.join(part for part in decision.split('; ') if part != ESCALATED and not part.startswith(GAP_NOTE))


def after_failed_round(rounds: list[dict], round_no: int, change_root: Path) -> bool:
    """Whether the latest verify round before ROUND_NO asked for a change on the delta specs that CHANGE_ROOT holds now.
    A pass without --full after such a round stands for a retry with nothing to grade, or reruns a --full pass."""
    run = verify_run([row for row in rounds if row['round'] < round_no and row['phase'] == 'implementation'])
    return bool(run) and run[-1]['verdict'] == 'changes-requested' and run[-1]['specs'] == specs_digest(change_root)


def merge(args) -> int:
    change_root = Path(args.change_root).resolve()
    repo_root = Path(args.repo_root).resolve() if args.repo_root else change_root.parents[2]
    spec = handoff_schema()
    if args.phase == 'implementation' and args.runs is None:
        raise Refusal('--runs is required in the implementation phase')
    text, front, ledger = read_review(change_root)
    started = ledger is None
    try:
        next_id = int(front.get('next_id', 1)) if not started else 1
    except (ValueError, KeyError) as error:
        raise Refusal(f'{change_root / "review.md"}: next_id does not parse: {error}') from None
    plan = plan_of(args, change_root, repo_root, text, ledger)
    rounds = round_lines(text) if not started else []
    ledger = ledger or []
    digest = artifact_digest(change_root)
    replacing, round_no = plan.replaced is not None, plan.number
    decision = full_reason(args) or (carried_decision(plan.replaced['decision']) if replacing else '')
    spec_lines = spec_check_lines(Path(args.handoff), args.phase)
    gated = bool(spec_lines)
    agents = [] if gated else round_agents(spec, args.phase, plan.kind)
    envelopes = load_envelopes(Path(args.handoff), change_root.name, args.phase, args.head, change_root, gated,
                               required=bool(round_agents(spec, args.phase, plan.kind)))
    if VERIFY_LENS in agents:
        envelopes = join_verify(envelopes, Path(args.handoff), change_root, text, plan)
    known = {row['id'] for row in ledger}
    unknown = sorted({f['prior'] for env in envelopes.values() for f in env['findings'] if f.get('prior') and f['prior'] not in known})
    if unknown:
        raise Refusal(f'a finding names the prior id {", ".join(unknown)}, which the ledger of review.md does not hold')
    carried = front.get('lenses') if isinstance(front.get('lenses'), dict) else {}
    if gated:
        statuses = {lens: carried.get(lens, 'not-applicable') if plan.kind != PASS else 'not-applicable'
                    for lens in spec['lenses']}
    else:
        statuses = require_lenses(envelopes, args.phase, spec, plan.kind, carried)
    if args.phase == 'plan':
        statuses[SPEC_LENS] = 'blocked' if gated else 'ok'
    held: set[str] = set()
    if replacing:
        held = undo_replaced_round(text, ledger, round_no)
    kept, dropped = reread(envelopes, change_root, repo_root)
    findings = merge_findings(kept)
    runs = read_runs(Path(args.runs)) if args.runs and args.phase == 'implementation' else []
    run_rounds = {command: str(round_no) for _, command in runs}
    requirements: list[dict] = []
    outside: list[dict] = []
    if args.phase == 'plan':
        rows_of_round = []  # the plan phase keeps no coverage matrix: spec_check.py maps each scenario to a task
    else:
        verify = envelopes[VERIFY_LENS]
        commands_by_line = {number: command for number, _, command in numbered_runs(Path(args.runs))}
        verify['matrix'] = [dict(row, covered_by=items_cell(row['covered_by'], commands_by_line)) for row in verify['matrix']]
        if plan.kind == NARROW:
            refuse_missing_runs(change_root, read_runs(Path(args.runs), secrets=False))
            rows_of_round, _, _, outside = retry_matrix(text, verify, change_root, plan)
        elif plan.kind == RETRY:
            rows_of_round, replaced_rows, lost, outside = retry_matrix(text, verify, change_root, plan)
            commands = task_verify_commands(change_root)
            replaced_runs, old = [], []
            for code, command, recorded in carried_runs(text):
                if of_replaced_retry(recorded, plan):
                    replaced_runs.append((code, command))
                else:
                    old.append((code, command))
                    run_rounds.setdefault(command, recorded)  # a run of this round has its number already
            carried_old = live_runs(old, rows_of_round, commands)
            if replacing:
                leaving = replaced_runs + [run for run in old if run not in carried_old]
                checked, _ = verify_rows(rows_of_round, runs, args.phase, repo_root)
                unrun = {row['scenario'] for row in checked if row.get('verified') == 'not-run'}
                lost += [row for row in replaced_rows if row['scenario'] in unrun]
                replaced_rows = [row for row in replaced_rows if row['scenario'] not in unrun]
                refuse_lost_runs(leaving, runs, rows_of_round + lost, replaced_rows, commands)
            runs = joined_runs(carried_old, runs)
        else:
            rows_of_round = [dict(row, added=str(round_no)) for row in verify['matrix']]
            if not args.full and after_failed_round(rounds, round_no, change_root):
                # The pass that stands for a retry. No run of an earlier head proves anything here, so only the failed
                # ones are carried, those of a replaced run of this pass too, and a plan round can have erased them, so each
                # task command must run again.
                refuse_missing_runs(change_root, read_runs(Path(args.runs), secrets=False), 'this pass stands for a retry')
                old = [(code, command, recorded) for code, command, recorded in carried_runs(text)
                       if code != 0]
                failed = [(code, command) for code, command, _ in old]
                if not replacing:  # a rerun keeps what the first run of this pass judged live
                    failed = live_runs(failed, carried_matrix(text) + rows_of_round, task_verify_commands(change_root))
                for _, command, recorded in old:
                    run_rounds.setdefault(command, recorded)
                runs = joined_runs(failed, runs)
        requirements = graded_requirements(verify, change_root, text, plan)
    matrix, matched = verify_rows(rows_of_round, runs, args.phase, repo_root)
    incomplete = incomplete_lenses({lens: statuses[lens] for lens in agents}, envelopes)
    if gated:  # the script's rows alone: no agent ran, so no matrix row is missing
        ctl = spec_rows(spec_lines)
    else:
        scenarios = delta_scenarios(change_root) if args.phase == 'implementation' else []
        ungraded, needed = ungraded_scope(requirements, change_root) if args.phase == 'implementation' else ([], {})
        ctl = controller_rows(matrix, runs, matched, scenarios, incomplete, args.phase, ungraded, needed, plan.kind, bool(plan.unnamed))
        ctl += requirement_rows(requirements)
        ctl += proof_row_findings(unproven_rows(matrix, change_root)) if args.phase == 'implementation' else []
        ctl += unasked_rows(envelopes.get(INTENT_LENS), change_root)
        if plan.kind in (RETRY, NARROW) and VERIFY_LENS not in {lens for lens, _, _ in incomplete}:
            # a plan round can stand between the rounds of one verify run
            run = verify_run([row for row in rounds if row['round'] < round_no and row['phase'] == args.phase])
            since = round_no if plan.kind == NARROW else next((row['round'] for row in run[:1] if row['kind'] == NARROW), 0)
            ctl += older_lens_rows(ledger, since)
    replaced = [row for row in ledger if row['last'] == round_no] if replacing else []
    rows, repeats, next_id = assign(findings + ctl, ledger, round_no, next_id, replaced, held)
    every = bool(agents) and all(envelopes[lens]['status'] == 'ok' for lens in agents)
    raised = {row['id'] for row in rows + repeats}
    resolved = resolve_fixed_rows(ledger, round_no, every, raised)
    resolved += resolve_lens_rows(ledger, round_no, agents, {lens for lens, _, _ in incomplete}, raised)
    if VERIFY_LENS in agents:
        resolved += resolve_gap_rows(ledger, round_no, raised)
    rows.sort(key=lambda r: (severity_rank()[r['severity']], r['lenses'][0], id_number(r['id'])))
    dispositions = dispositions_of(ledger)
    verdict = verdict_of(rows, not_run=has_not_run(matrix), dispositions=dispositions)
    escalation = escalation_lines([row for row in rows if dispositions.get(row['id']) not in CLOSED_DISPOSITIONS], plan)
    # The judge is the command of --judge, else of the variable that suite_review.py names.
    command, off = (None, '--no-judge') if args.no_judge else load_module('suite_review', SUITE_REVIEW).judge_command(args.judge)
    judged = judge(rows, ledger, change_root, command, off or '')
    first = {row['id']: row['first'] for row in ledger}
    gaps = instruction_gaps(Path(args.handoff))
    if gaps:
        decision = '; '.join([*([decision] if decision else []), GAP_NOTE + ', '.join(gaps)])
    if escalation:
        decision = '; '.join([*([decision] if decision else []), ESCALATED])
    line = {'round': round_no, 'phase': args.phase, 'kind': plan.kind, 'head': args.head, 'digest': digest,
            'specs': specs_digest(change_root), 'verdict': verdict,
            'new': sum(1 for row in rows if first[row['id']] == round_no), 'repeats': len(repeats),
            'regressions': sum(1 for row in rows if row['mark'] == 'regression'), 'resolved': len(resolved),
            'decision': decision}
    rounds = [row for row in rounds if row['round'] != round_no] + [line]
    reviewed = []
    if args.phase == 'implementation':
        try:
            reviewed = reviewed_files(repo_root, change_root, args.head, base_of(args, repo_root))
        except ValueError as error:
            if args.base:
                raise Refusal(f'the reviewed files cannot be listed: {error}') from None
            print(f'no Reviewed files record: {error}', file=sys.stderr)  # no default branch, so no files of the change
    else:
        try:
            pending = uncommitted(repo_root, change_root)
            if pending:
                raise ValueError(pending)  # the head does not hold what the reviewers read
            reviewed = change_dir_rows(repo_root, change_root, args.head)
        except ValueError as error:
            print(f'no Reviewed files record: {error}', file=sys.stderr)
    state = {'reviewed': reviewed, 'ledger': ledger, 'round': round_no, 'next_id': next_id, 'repeats': repeats,
             'rounds': rounds, 'judge': judged, 'requirements': requirements, 'escalation': escalation,
             'plan_skipped': plan_skipped(rounds), 'run_rounds': run_rounds,
             'proofs': proof_table_rows(change_root) if args.phase == 'implementation' else []}
    if args.phase == 'plan':
        state['questions'] = questions_lines(envelopes, spec) if envelopes else kept_lines(text, '## Questions')
        state['intent'] = (intent_lines(envelopes[INTENT_LENS]) if INTENT_LENS in envelopes
                           else kept_lines(text, '## Intent'))
    out = render(change_root, args.phase, args.head, statuses, rows, matrix, dropped, runs, envelopes, verdict, spec, incomplete, state)
    (change_root / 'review.md').write_text(out)
    if started:
        print('started a ledger')
    print(f'verdict: {verdict}')
    if incomplete:
        print('incomplete lenses: ' + ', '.join(f'{lens} ({status}, {count} gaps)' for lens, status, count in incomplete))
    print(f'review: {change_root / "review.md"}')
    print(plan.line())
    print(f"round {round_no}{' (replaced)' if replacing else ''}: {line['new']} new, {line['repeats']} repeats, "
          f"{line['regressions']} regressions, {line['resolved']} resolved")
    if gated:
        print(f'spec check: {len(spec_lines)} failures became ctl-spec rows; no agent ran')
    print(f'findings: {len(findings)} merged + {len(ctl)} controller rows; dropped {len(dropped)}; matrix rows {len(matrix)}')
    for row in outside:
        print(f"ignored: the matrix row of '{row['scenario']}', because no requirement of this {'narrow round' if plan.kind == NARROW else plan.kind} has that scenario")
    if escalation:
        print(f'escalated: round {round_no} is the last retry; see ## Escalation in review.md')
    print(judged)
    return 0


# ------------------------------------------------------------------ prior

def open_ids(text: str, ledger: list[dict], severities: tuple[str, ...] | None = None) -> list[str]:
    """The ids of the latest round's `## Findings` rows that have no disposition, with one of SEVERITIES if given."""
    disposition = dispositions_of(ledger)
    return [row['id'] for row in findings_table(text)
            if not disposition.get(row['id']) and (severities is None or row['severity'] in severities)]


def full_reason(args) -> str:
    """The reason of a --full round, stripped. Refuses --full without a --reason of REASON_MIN or more characters."""
    reason = (getattr(args, 'reason', None) or '').strip()
    if args.full and len(reason) < REASON_MIN:
        raise Refusal(f'--full needs --reason of {REASON_MIN} or more characters that says why this round must start '
                      'every lens of the phase')
    return reason if args.full else ''


def base_of(args, repo_root: Path, quiet: bool = False) -> str:
    """The base of the diff: --base, or its remote branch when --base is behind it, else default_branch(). Says so on
    stderr when it takes the remote branch, unless QUIET."""
    if not args.base:
        return default_branch(repo_root)
    base = current_base(repo_root, args.base)
    if base != args.base and not quiet:
        print(f'--base {args.base} is behind {base}, so {base} is the base', file=sys.stderr)
    return base


def plan_skipped(rounds: list[dict]) -> bool:
    """True when ROUNDS hold a plan round and no plan pass: a small change whose plan agents never ran. The record
    stays in the implementation phase too."""
    plan = [row for row in rounds if row['phase'] == 'plan']
    return bool(plan) and not any(row['kind'] in (PASS, 'full') for row in plan)


def read_again(plan, rounds: list[dict], args, change_root: Path, repo_root: Path, text: str | None):
    """PLAN with the documentation pages that a rerun or a retry after a narrow round reads again: each one that differs
    between the head of the round before that narrow round and this head or the head of a round of that run, so that a
    page whose text a later commit restores is read too. A retry with nothing to grade stays a retry
    when a narrow round began its run and only such pages changed, and else it is a pass."""
    nothing = plan.kind == RETRY and not failed_requirements(text, plan)
    earlier = [row for row in rounds if row['phase'] == 'implementation' and row['round'] < plan.number]
    run = verify_run(earlier + ([plan.replaced] if plan.replaced else []))
    pages: tuple[str, ...] = ()
    if args.phase == 'implementation' and plan.kind in (NARROW, RETRY) and plan.scope is None and run \
            and run[0]['kind'] == NARROW:
        before = [row for row in earlier if row['round'] < run[0]['round']]
        commit = resolve_commit(repo_root, before[-1]['head']) if before else None
        if commit is None:
            return dataclasses.replace(plan, kind=PASS, attempt=1,
                                       reason='the head of the round before the narrow round is no commit of this repository')
        heads = [resolve_commit(repo_root, row['head']) for row in run]
        if None in heads:
            return dataclasses.replace(plan, kind=PASS, attempt=1, reason='the head of an earlier round is no commit of this repository')
        try:
            changed = {path for head in [*heads, args.head] for path in diff_names(repo_root, commit, head)}
            found = documents(repo_root, change_root, args.head, sorted(changed))
        except ValueError as error:
            return dataclasses.replace(plan, kind=PASS, attempt=1, reason=f'git cannot list the changed pages: {error}')
        pages = tuple(map(shown, found))
    if nothing and pages and plan.replaced is None:
        scope = narrow_scope(args, change_root, repo_root, text)
        if scope.reason or scope.requirements or not scope.unnamed:
            pages = ()
        else:
            plan = dataclasses.replace(plan, reason=f'retry {plan.attempt - 1} of {RETRY_CAP}: osr-verify reads the changed documents')
    if nothing and pages and plan.replaced is not None:
        # A rerun cannot ask narrow_scope(), since review.md holds the content of this head. So it stays a retry only
        # when every file that the fix changed is a page: an older version also merged a retry of nothing after code.
        try:
            fixed = [path for path in diff_names(repo_root, heads[-2], args.head) if path != change_paths(repo_root, change_root)[0]]
            if documents(repo_root, change_root, args.head, fixed) != fixed:
                pages = ()
        except ValueError:
            pages = ()
    if nothing and not pages:
        return dataclasses.replace(plan, kind=PASS, attempt=1,
                                   reason='review.md holds no requirement below MET, so a retry has nothing to grade')
    return dataclasses.replace(plan, unnamed=pages) if pages else plan


def plan_of(args, change_root: Path, repo_root: Path, text: str | None, ledger: list[dict] | None):
    """The round plan that the merge will give for ARGS: phase, head, --full with its --reason, --plan-pass and
    --base. The size of the change counts only in the plan phase before any plan pass, so only then does it run
    `openspec show`."""
    reason = full_reason(args)
    plan_pass = getattr(args, 'plan_pass', False)
    if plan_pass and args.phase != 'plan':
        raise Refusal('--plan-pass starts the plan agents, so it belongs to the plan phase')
    try:
        rounds = round_lines(text) if ledger is not None else []
    except ValueError as error:
        raise Refusal(f'{change_root / "review.md"}: the rounds do not parse: {error}') from None
    passed = any(row['phase'] == 'plan' and row['kind'] in (PASS, 'full') for row in rounds)
    size = change_size(repo_root, change_root) if args.phase == 'plan' and not (args.full or plan_pass or passed) else None
    try:
        plan = round_plan(rounds, args.phase, args.head, artifact_digest(change_root), specs_digest(change_root), repo_root,
                          change_root, full=args.full, size=size, plan_pass=plan_pass,
                          fixed=bool(rounds) and any(row['disposition'] == 'fixed' and str(row['fixed_after']) == str(rounds[-1]['round'])
                                                     for row in ledger or []),
                          narrow=lambda: narrow_scope(args, change_root, repo_root, text))
    except RoundRefused as error:
        raise Refusal(str(error)) from None
    plan = read_again(plan, rounds, args, change_root, repo_root, text)
    if size is not None and size.gap:
        print(f'change size: {size.gap} failed, so the change counts as not small', file=sys.stderr)
    return dataclasses.replace(plan, reason=reason) if reason else plan


def files(args) -> int:
    """The files of diff-files.txt: the files that differ between the head and its merge base with the default branch.
    With --handoff, write diff-files.txt and diff-hunks.txt, the changed line ranges of those files, into that
    directory. Else print the files. The round line goes to stderr."""
    change_root = Path(args.change_root).resolve()
    repo_root = Path(args.repo_root).resolve() if args.repo_root else change_root.parents[2]
    text, _, ledger = read_review(change_root)
    plan = plan_of(args, change_root, repo_root, text, ledger)
    try:
        base = merge_base(repo_root, args.head, base_of(args, repo_root))
        paths = diff_names(repo_root, base, args.head)
        hunks = changed_text(repo_root, base, args.head, paths).hunk_lines() if args.handoff else []
    except ValueError as error:
        raise Refusal(str(error)) from None
    if args.handoff:
        handoff = Path(args.handoff).resolve()
        if not handoff.is_dir():
            raise Refusal(f'handoff directory missing: {handoff}')
        (handoff / 'diff-files.txt').write_text(''.join(f'{path}\n' for path in paths))
        (handoff / 'diff-hunks.txt').write_text(''.join(f'{line}\n' for line in hunks))
    else:
        print('\n'.join(paths))
    print(plan.line(), file=sys.stderr)
    return 0


UNCOMMITTED_LINE = 'The change artifacts are uncommitted: read them with the Read tool, not git show.'
RUNS_KEY = 'verification-runs.txt'  # the prompt line that names the runs of the tests, which run before osr-verify
RETRY_REQUIREMENTS, RETRY_ROWS = 'retry requirements', 'retry rows'  # the prompt lines that name what a retry or a narrow round grades
CHANGED_FILES = 'changed files'  # the prompt line of a narrow round that is no rerun
UNNAMED_FILES = 'unnamed files'  # the pages that a round reads for no requirement
VERIFY_REQUIREMENTS, VERIFY_BATCH = 'verify requirements', 'verify batch'  # the prompt lines of one verify batch
PROMPT_KEYS = ('prior', 'kind', 'diff-hunks.txt', RUNS_KEY, INSTRUCTIONS_DIR, RETRY_REQUIREMENTS, RETRY_ROWS, CHANGED_FILES,
               UNNAMED_FILES,
               VERIFY_REQUIREMENTS, VERIFY_BATCH)
VERIFY_PROMPT, VERIFY_BASE = 'osr-verify.txt', 'osr-verify.base'  # the single verify prompt, and its copy under batches
BATCH_PROMPT = re.compile(r'^osr-verify-([1-9][0-9]*)\.txt$')
GATE_KEYS = ('phase', 'change root', 'head')  # the prompt lines without which evidence_gate.py tests no envelope
GATE_LINE = re.compile(rf"^({'|'.join(GATE_KEYS)}):[ \t]*(.*?)[ \t]*$", re.M)


def require_prompts(prompts_dir: Path, agents: list[str]) -> None:
    """Refuse unless each of AGENTS has a prompt file that the hand-back gate can read: osr-<agent>.txt with a value for
    each of GATE_KEYS. The verify prompt can be VERIFY_BASE, which an earlier run with batches left. The refusal names the
    files of no agent too, because a wrong name is the usual cause."""
    problems, expected = [], {f'osr-{agent}.txt' for agent in agents}
    for agent in agents:
        path = prompts_dir / f'osr-{agent}.txt'
        if path.name == VERIFY_PROMPT and not path.is_file() and (prompts_dir / VERIFY_BASE).is_file():
            path = prompts_dir / VERIFY_BASE
        if not path.is_file():
            problems.append(f'{path.name} is absent')
            continue
        prompt = path.read_text()
        if agent == 'plan-fit':
            rules = re.findall(r'^fit rulebook:[ \t]*(.*)$', prompt, re.M)
            rulebook = Path(rules[0].strip()) if len(rules) == 1 else Path()
            if not rulebook.is_absolute() or not rulebook.is_file():
                problems.append(f'{path.name} needs a fit rulebook line with an absolute path to a file')
        values = dict(GATE_LINE.findall(prompt))
        absent = [key for key in GATE_KEYS if not values.get(key)]
        if absent:
            problems.append(f'{path.name} has no {", ".join(absent)} line')
    if problems:
        if 'verify' in agents:  # the batch files of an earlier run belong to osr-verify
            expected |= {path.name for path in batch_prompts(prompts_dir).values()}
        others = sorted(path.name for path in prompts_dir.glob('*.txt') if path.name not in expected)
        found = f' (found {", ".join(others)})' if others else ''
        raise Refusal(f'{prompts_dir}: {"; ".join(problems)}{found}. The hand-back gate cannot test the envelope of such an '
                      'agent: correct the prompt files (step 2), then run prior again before you start an agent')


def kept_prompt_lines(text: str) -> list[str]:
    """TEXT without its lines of PROMPT_KEYS and its uncommitted line: the lines the controller wrote."""
    return [line for line in text.splitlines()
            if line != UNCOMMITTED_LINE and not line.startswith(tuple(f'{key}:' for key in PROMPT_KEYS))]


def set_prompt_lines(prompts: list[Path], lines: list[str]) -> None:
    """Drop every line of PROMPT_KEYS and the uncommitted line from each prompt file, then append LINES."""
    for prompt in prompts:
        prompt.write_text('\n'.join(kept_prompt_lines(prompt.read_text()) + lines).rstrip('\n') + '\n')


def batch_prompts(prompts_dir: Path) -> dict[int, Path]:
    """The batch prompt files of PROMPTS_DIR by batch number."""
    found = {}
    for path in prompts_dir.glob('osr-verify-*.txt'):
        match = BATCH_PROMPT.match(path.name)
        if match:
            found[int(match.group(1))] = path
    return dict(sorted(found.items()))


def arrange_verify_prompts(prompts_dir: Path, batches: list[VerifyBatch]) -> dict[Path, list[str]]:
    """Write the verify prompt files of BATCHES and return the prompt lines of each batch. The base prompt comes from
    VERIFY_PROMPT when it exists, because the controller wrote it after any earlier run, else from VERIFY_BASE. The
    batch files of an earlier run are removed first. With more than one batch, the base moves to VERIFY_BASE, and each
    batch k gets osr-verify-<k>.txt with a VERIFY_BATCH line and a VERIFY_REQUIREMENTS line. With one batch or none,
    the base goes back to VERIFY_PROMPT and no batch line is written. require_prompts() made sure that one of the two
    exists."""
    base_file, single = prompts_dir / VERIFY_BASE, prompts_dir / VERIFY_PROMPT
    source = single if single.is_file() else base_file
    for path in batch_prompts(prompts_dir).values():
        path.unlink()
    base = '\n'.join(kept_prompt_lines(source.read_text())).rstrip('\n') + '\n'
    if len(batches) <= 1:
        single.write_text(base)
        base_file.unlink(missing_ok=True)
        return {single: []}
    base_file.write_text(base)
    single.unlink(missing_ok=True)
    lines = {}
    for number, batch in enumerate(batches, 1):
        path = prompts_dir / f'osr-verify-{number}.txt'
        path.write_text(base)
        lines[path] = [f'{VERIFY_BATCH}: {number}', f"{VERIFY_REQUIREMENTS}: {'; '.join(batch.requirements)}"]
    return lines


def retry_rows(ledger: list[dict]) -> list[str]:
    """The ids of the fixed rows that a retry or a narrow round checks: every fixed row but the ctl-spec rows, which the script closes."""
    return [row['id'] for row in ledger if row['disposition'] == 'fixed' and not is_spec_row(row)]


def prior(args) -> int:
    change_root, handoff = Path(args.change_root).resolve(), Path(args.handoff).resolve()
    repo_root = Path(args.repo_root).resolve() if args.repo_root else change_root.parents[2]
    if not handoff.is_dir():
        raise Refusal(f'handoff directory missing: {handoff}')
    if args.phase == 'implementation' and args.runs is None:
        raise Refusal('--runs is required in the implementation phase: run the tests first, and record each run as '
                      '"<exit code> <command>" in verification-runs.txt')
    runs = read_runs(Path(args.runs).resolve()) if args.phase == 'implementation' else []
    target = handoff / 'prior.json'
    target.unlink(missing_ok=True)
    (handoff / SPEC_CHECK_FILE).unlink(missing_ok=True)
    (handoff / INSTRUCTIONS_GAPS).unlink(missing_ok=True)
    prompts = sorted((handoff / 'prompts').glob('*.txt'))
    set_prompt_lines(prompts, [])
    text, front, ledger = read_review(change_root)
    plan = plan_of(args, change_root, repo_root, text, ledger)
    agents = round_agents(handoff_schema(), args.phase, plan.kind)
    if ledger and plan.replaced:
        undo_replaced_round(text, ledger, plan.number)
    entries = []
    if ledger:
        by_id = {row['id']: row for row in ledger}
        rerun = lambda entry: lens_row_lens(entry) in agents or (VERIFY_LENS in agents and is_gap_row(entry))
        untriaged = [ident for ident in open_ids(text, ledger, ACTION_SEVERITIES)
                     if ident not in by_id or not rerun(by_id[ident])]  # a rerun lens sees its rows
        if untriaged:
            raise Refusal(f'the latest round has untriaged rows: {", ".join(untriaged)}. Run triage on each before the next round.')
        entries = [{'id': row['id'], 'severity': row['severity'], 'scope': row['scope'], 'disposition': row['disposition'],
                    'claim': row['claim'], 'location': row['location']} for row in ledger]
    failures = []
    if args.phase == 'plan':
        # A pass writes the intent table again, and a failure line would stop its agents, so only a check reads the table.
        recorded = change_root / 'review.md' if plan.kind == CHECK and text is not None else None
        failures = run_spec_check(Path(args.spec_script) if args.spec_script else SPEC_CHECK, change_root, recorded)
    if agents and not failures:
        require_prompts(handoff / 'prompts', agents)
    if args.phase == 'plan':
        (handoff / SPEC_CHECK_FILE).write_text(''.join(f'{line}\n' for line in failures))
    target.write_text(json.dumps(entries, indent=2) + '\n')
    lines = [f'kind: {plan.kind}']
    if uncommitted(repo_root, change_root):
        lines.append(UNCOMMITTED_LINE)
    lines.append(f'diff-hunks.txt: {handoff / "diff-hunks.txt"}')
    if args.phase == 'implementation':
        failed = sum(1 for code, _ in runs if code != 0)
        lines.append(f'{RUNS_KEY}: {Path(args.runs).resolve()} ({failed} failed)')
    batch_lines: dict[Path, list[str]] = {}
    if 'verify' in agents:
        graded = requirements_of_round(text, plan)
        batches = verify_batches(delta_requirement_blocks(change_root), graded)
        batch_lines = arrange_verify_prompts(handoff / 'prompts', batches)
        if graded is not None:
            retried = [list(batch.requirements) for batch in batches] if len(batches) > 1 else [graded]
            for path, names in zip(batch_lines, retried):
                batch_lines[path].append(f"{RETRY_REQUIREMENTS}: {'; '.join(names) or 'none'}")
        prompts = sorted((handoff / 'prompts').glob('*.txt'))
    if plan.kind in (RETRY, NARROW):
        lines.append(f"{RETRY_ROWS}: {', '.join(retry_rows(ledger or [])) or 'none'}")
    if plan.scope is not None:
        lines.append(f"{CHANGED_FILES}: {', '.join(plan.scope.changed)}")
    if plan.unnamed:
        lines.append(f"{UNNAMED_FILES}: {', '.join(plan.unnamed)}")
    print(plan.line())
    if 'verify' in agents:
        for number, batch in enumerate(batches, 1):
            print(batch.line(number))
    if agents and not failures:
        artifacts = PLAN_ARTIFACTS if args.phase == 'plan' else APPLY_ARTIFACTS
        gaps = write_instructions(handoff, change_root.name, repo_root, artifacts)
        lines.append(f'{INSTRUCTIONS_DIR}: {handoff / INSTRUCTIONS_DIR}')
        for gap in gaps:
            print(f'instructions gap: openspec instructions {gap}: the agents start without that file, and the merge '
                  'records the gap under the round')
    for prompt in prompts:
        set_prompt_lines([prompt], [*lines, *batch_lines.get(prompt, []), f'prior: {target}'])
    print(f'prior: {target} ({len(entries)} rows, {len(prompts)} prompt files)')
    if args.phase == 'implementation':
        print(f'verification runs: {len(runs)}, {sum(1 for code, _ in runs if code != 0)} failed')
    if args.phase == 'plan':
        if failures:
            print(f'spec check: {len(failures)} failures in {handoff / SPEC_CHECK_FILE}: start no agent; run the merge, '
                  'which makes each one a ctl-spec blocker')
            for line in failures:
                print(f'  {line}')
        else:
            print('spec check: clean')
        if not agents and plan.skipped:
            print(f'round {plan.number} of the plan phase starts no agent: {plan.reason}. Run the merge, which records '
                  'the spec check and plan: skipped')
        elif not agents:
            print(f'round {plan.number} of the plan phase starts no agent: run the merge, which records the spec check. '
                  'A second agent pass needs --full --reason')
        else:
            print(f'round {plan.number} of the plan phase starts the plan agents: {plan.reason}')
    return 0


# ------------------------------------------------------------------ decide

def recommend(row: dict) -> tuple[str, str]:
    """The action that Decide recommends for one open row, fix, log or none, and the rule that gives it. A blocker
    gets fix. A should-fix gets fix when its consequence is one of FIX_CONSEQUENCES, else log, and log too when its
    judge cell flags JUDGE_SUGGESTION. A suggestion gets log, and a note none."""
    severity = row.get('severity', '')
    consequence = (row.get('consequence') or '').strip()
    if severity == 'blocker':
        return 'fix', 'a blocker gets fix'
    if severity == 'should-fix':
        if JUDGE_SUGGESTION in (row.get('judge') or ''):
            return 'log', f'the judge flags {JUDGE_SUGGESTION}'
        if consequence in FIX_CONSEQUENCES:
            return 'fix', f'a should-fix with consequence {consequence} gets fix'
        return 'log', f"a should-fix with consequence {consequence or 'none'} gets log"
    if severity == 'suggestion':
        return 'log', 'a suggestion gets log'
    return 'none', f"a {severity or 'row with no severity'} gets none"


def open_rows(text: str, ledger: list[dict]) -> list[dict]:
    """The latest round's open `## Findings` rows, each with the consequence and judge of its ledger row where the
    findings row has none."""
    by_id = {row['id']: row for row in ledger}
    wanted = set(open_ids(text, ledger))
    rows = []
    for row in findings_table(text):
        if row['id'] not in wanted:
            continue
        kept = by_id.get(row['id'], {})
        rows.append({**row, 'consequence': row.get('consequence') or kept.get('consequence', ''),
                     'judge': row.get('judge') or kept.get('judge', '')})
    return rows


def decide(args) -> int:
    change_root = Path(args.change_root).resolve()
    text, _, ledger = read_review(change_root)
    if ledger is None:
        raise Refusal(f"{change_root / 'review.md'} has no ## Ledger: run the merge first")
    for question in kept_lines(text, '## Questions'):
        print(f"question {question.removeprefix('- ')}")
    rows = open_rows(text, ledger)
    if not rows:
        print('no open rows')
        return 0
    for row in rows:
        action, rule = recommend(row)
        print(f"{row['id']} {row['severity']} {row.get('consequence') or '-'}: {action} ({rule})")
    fixes = [row['id'] for row in rows if row['severity'] == 'blocker']
    plan_phase = read_frontmatter(text).get('phase') == 'plan'
    run = [] if plan_phase else verify_run([row for row in round_lines(text) if row['phase'] == 'implementation'])
    if plan_phase:
        what = 'spec_check.py alone, after the fix of '
    else:
        try:
            unmet = any(row['grade'] != 'MET' for row in requirement_table(text))
        except ValueError as error:
            raise Refusal(f'review.md: the Requirements table does not parse: {error}') from None
        if unmet:
            what = 'a retry of osr-verify'
        elif run and run[0]['kind'] == NARROW:
            what = 'a retry of osr-verify if the fix edits only unnamed documentation pages, else a verify pass'
        else:
            what = 'a verify pass, since no requirement is below MET'
        what += ', after the fix of '
    print(f"new pass: {what + ', '.join(fixes) if fixes else 'no, no open blocker'}")
    return 0


# ------------------------------------------------------------------ triage

def triage_problem(ledger: list[dict], ident: str, disposition: str, args, repo_root: Path, raised: set) -> str | None:
    """Why the disposition cannot be recorded on IDENT, else None. Sets args.basis for fixed and duplicate."""
    by_id = {row['id']: row for row in ledger}
    if ident not in by_id:
        return f'{ident} is not in the ledger'
    if disposition in ('accepted', 'deferred', 'refuted') and len((args.reason or '').strip()) < REASON_MIN:
        return f'{disposition} needs --reason of {REASON_MIN} or more characters'
    if disposition in ('accepted', 'deferred') and args.ticket is None:
        return f'{disposition} needs a ticket target: --ticket gh, --ticket beads or --ticket none'
    if disposition == 'deferred' and args.ticket == 'none':
        return 'deferred needs a ticket: --ticket gh or --ticket beads'
    if disposition == 'fixed':
        commit = resolve_commit(repo_root, args.evidence or '')
        if commit is None:
            return f'the evidence {args.evidence!r} is no commit: fixed needs --evidence <rev> that names a commit'
        args.basis = commit
    if disposition == 'duplicate':
        problem = duplicate_problem(ledger, ident, args.evidence or '')
        if problem:
            return problem
        if not target_holds(next(row for row in ledger if row['id'] == args.evidence), raised):
            return (f'the duplicate target {args.evidence} holds nothing: ## Findings does not list it, and it is not '
                    'accepted, deferred or refuted')
        args.basis = args.evidence
    return None


def ticket_for(rows: list[dict], change: str, reason: str, target: str, repo_root: Path) -> str:
    """Open one issue or bead for ROWS through pr_triage.open_issue(), with every row in its body, and return its
    URL or id."""
    triage = load_module('pr_triage', PR_TRIAGE)
    ids = ', '.join(row['id'] for row in rows)
    first = rows[0]
    title = (f"openspec-review {change} {first['id']}: {' '.join(first['claim'].split())[:80]}" if len(rows) == 1
             else f"openspec-review {change} {ids}: {len(rows)} review rows")
    listed = ''.join(f"- {row['id']} ({row['severity']}, {row['scope']}) at {location_text(row['location'])}: "
                     f"{' '.join(row['claim'].split())}\n" for row in rows)
    body = f"OpenSpec change `{change}`, review ledger rows {ids}.\n\nReason: {reason}\n\n{listed}"
    with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False) as handle:
        handle.write(body)
    try:
        repo = triage.current_repo(repo_root) if target == 'gh' else None
        ticket = triage.open_issue(repo, title, handle.name, root=repo_root, target=target,
                                   labels=(*triage.ISSUE_LABELS, 'tech-debt'))
    except triage.Failure as error:
        raise Refusal(f"{ids}: the {target} ticket failed, so no row was recorded: {error}") from None
    finally:
        Path(handle.name).unlink(missing_ok=True)
    if not ticket.strip():
        raise Refusal(f"{ids}: the {target} ticket failed, so no row was recorded: "
                      f"{'bd' if target == 'beads' else 'gh'} printed no id or URL")
    return ticket.strip()


def write_triage(review: Path, text: str, ledger: list[dict]) -> str:
    """review.md with the ledger, `## Accepted` and the verdict that the latest round's rows now give."""
    text = replace_section(text, '## Ledger', ledger_table(ledger))
    text = replace_section(text, '## Accepted', accepted_table(ledger))
    text = set_frontmatter(text, 'verdict', review_verdict(text))
    review.write_text(text)
    return text


def triage(args) -> int:
    change_root = Path(args.change_root).resolve()
    repo_root = Path(args.repo_root).resolve() if args.repo_root else change_root.parents[2]
    review = change_root / 'review.md'
    text, _, ledger = read_review(change_root)
    if ledger is None:
        raise Refusal(f'{review} has no ## Ledger: run the merge first')
    if args.severity and not args.accept_open:
        raise Refusal('--severity takes effect only with --accept-open')
    if args.accept_open and args.defer_open:
        raise Refusal('name --accept-open or --defer-open, not both')
    if args.defer_open:
        if args.words:
            raise Refusal('--defer-open takes no row id and no disposition')
        if args.ticket in (None, 'none'):
            raise Refusal('--defer-open needs a ticket: --ticket gh or --ticket beads')
        ids = [row['id'] for row in open_rows(text, ledger) if recommend(row)[0] == 'log']
        if not ids:
            print('no open rows')
            return 0
        chosen = 'deferred'
        if not (args.reason or '').strip():
            args.reason = DEFER_REASON
    elif args.accept_open:
        if args.words:
            raise Refusal('--accept-open takes no row id and no disposition')
        ids = open_ids(text, ledger, (args.severity,) if args.severity else None)
        if not ids:
            print('no open rows')
            return 0
        chosen = 'accepted'
    else:
        ids, chosen = args.words[:-1], (args.words[-1] if args.words else '')
        if chosen == 'resolved':
            raise Refusal('only a merge sets resolved, when its round no longer raises a fixed row. Record fixed with '
                          '--evidence <commit>, and the next round checks the fix')
        if not ids or chosen not in DISPOSITIONS:
            raise Refusal(f'name one or more row ids and one of {", ".join(DISPOSITIONS)}, or --accept-open or --defer-open')
        repeated = sorted({ident for ident in ids if ids.count(ident) > 1})
        if repeated:
            raise Refusal(f'the row ids repeat {", ".join(repeated)}')
    raised = {row.get('id') for row in findings_table(text)}
    for ident in ids:  # every row is checked before the ticket opens
        problem = triage_problem(ledger, ident, chosen, args, repo_root, raised)
        if problem:
            raise Refusal(problem)
    by_id = {row['id']: row for row in ledger}
    rows = [by_id[ident] for ident in ids]
    if chosen in ('accepted', 'deferred'):
        ticket = 'none' if args.ticket == 'none' else ticket_for(rows, change_root.name, args.reason.strip(), args.ticket, repo_root)
        basis = f'ticket: {ticket}; reason: {args.reason.strip()}'
    elif chosen == 'refuted':
        basis = args.reason.strip()
    else:
        basis = args.basis
    stamp = {}
    if chosen == 'fixed':
        try:
            rounds = round_lines(text)
        except ValueError as error:
            raise Refusal(f'{review}: the rounds do not parse: {error}') from None
        if not rounds:
            raise Refusal(f'{review} has no ## Rounds row: run the merge first')
        stamp = {'fixed_after': rounds[-1]['round']}
    for row in rows:  # the ticket exists, so every row is recorded at once
        row.update(disposition=chosen, basis=basis, override=override_of(row['severity'], chosen), **stamp)
    text = write_triage(review, text, ledger)
    for row in rows:
        print(f"{row['id']}: {chosen} ({basis})")
    print(f"verdict: {read_frontmatter(text)['verdict']}")
    return 0


# ------------------------------------------------------------------ deep

# A second-opinion severity to the severity of a phase agent. In the implementation phase osr-verify writes only
# blocker and should-fix, so a minor or nit finding goes to notes there.
DEEP_SEVERITY = {'plan': {'blocker': 'blocker', 'major': 'should-fix', 'minor': 'suggestion', 'nit': 'note'},
                 'implementation': {'blocker': 'blocker', 'major': 'should-fix'}}
DEEP_CONFIDENCE = {'CONFIRMED': 0.9, 'PLAUSIBLE': 0.6}
DEEP_CONSEQUENCE = {'plan': 'next-change', 'implementation': 'wrong-behaviour'}
DEEP_FAMILIES = {'claude': re.compile(r'^(?:claude|opus|sonnet|haiku|fable)(?:[-.]|$)', re.I),
                 'codex': re.compile(r'^(?:gpt|codex|o[1-9]\d*)(?:[-.]|$)', re.I)}
DEEP_DONE = ('DONE', 'DONE_WITH_CONCERNS')
HEADING = re.compile(r'#{1,6}\s+(.+?)\s*#*\s*$')


def deep_reader(report_path: Path) -> tuple[str, str]:
    """The reader and the model of a second_reader.py cycle report, from the `Reader:` line of its cycle-N.md."""
    rendered = report_path.with_suffix('.md')
    if not rendered.is_file():
        raise Refusal(f'{rendered} is missing: the deep pass needs the cycle report that second_reader.py writes beside it')
    match = re.search(r'^Reader: (\S+) \(([^)]*)\)', rendered.read_text(), re.M)
    if not match:
        raise Refusal(f'{rendered} names no reader on a `Reader:` line')
    return match.group(1), match.group(2)


def deep_evidence(item: dict, repo_root: Path, change_root: Path) -> dict | None:
    """The evidence item of a second-opinion finding: the line it cites, in the artifact form with the nearest heading
    for a file of the change, else in the path form. None when the finding cites no readable non-blank line."""
    path, line = str(item.get('path') or ''), item.get('line')
    if not path or not isinstance(line, int) or line < 1:
        return None
    file = (repo_root / path).resolve()
    if not file.is_relative_to(repo_root.resolve()) or not file.is_file():
        return None
    lines = file.read_text(errors='replace').splitlines()
    if line > len(lines) or not lines[line - 1].strip():
        return None
    quote = lines[line - 1].strip()[:200].strip()
    if file.is_relative_to(change_root.resolve()):
        heading = next((m.group(1) for text in reversed(lines[:line - 1]) if (m := HEADING.match(text))), None)
        if heading and not HEADING.match(lines[line - 1]):
            return {'artifact': file.relative_to(change_root.resolve()).as_posix(), 'heading': heading, 'quote': quote}
    return {'path': path, 'line': line, 'quote': quote}


def deep_envelope(report: dict, phase: str, change: str, head: str, repo_root: Path, change_root: Path,
                  caps: dict) -> dict:
    """The osr-second-opinion envelope of one second-opinion REPORT, under the rules of the phase agents: their
    severities, the plan blocker basis and the plan finding cap. What the rules leave out goes to notes. The
    edge-case rule reaches the reader through deep-focus.md, which the skill writes for both phases."""
    prefix = handoff_schema()['lenses'][handoff_schema()['deep']['lens']]
    findings, notes = [], []
    rank = {'blocker': 0, 'major': 1, 'minor': 2, 'nit': 3}
    for item in sorted(report.get('findings', []), key=lambda f: (rank.get(f.get('severity'), 9), f.get('confidence') != 'CONFIRMED')):
        label = f"{item.get('id', '?')} ({item.get('severity')}, {item.get('path')}:{item.get('line')})"
        severity = DEEP_SEVERITY[phase].get(item.get('severity'))
        if severity is None:
            notes.append(f"{label}: {item.get('claim', '')} [osr-verify writes only blocker and should-fix]")
            continue
        evidence = deep_evidence(item, repo_root, change_root)
        if evidence is None:
            notes.append(f"{label}: {item.get('claim', '')} [cites no line at head]")
            continue
        if phase == 'plan' and severity == 'blocker' and not PLAN_BASIS.fullmatch(evidence.get('artifact', '')):
            severity = 'should-fix'
            notes.append(f'{label}: a plan blocker that quotes no line it breaks, so it counts as should-fix')
        finding = {'id': f'{prefix}-{len(findings) + 1}', 'lens': handoff_schema()['deep']['lens'], 'severity': severity,
                   'scope': 'in-change', 'category': 'second-opinion', 'claim': str(item.get('claim', '')).strip() or '(no claim)',
                   'evidence': [evidence], 'action': str(item.get('fix', '')).strip() or 'see the claim',
                   'confidence': DEEP_CONFIDENCE.get(item.get('confidence'), 0.6)}
        if severity in ('blocker', 'should-fix'):
            finding['consequence'] = DEEP_CONSEQUENCE[phase]
        findings.append(finding)
    if phase == 'plan' and len(findings) > caps['findings']:
        notes += [f"{f['id']} past the cap of {caps['findings']}: {f['claim']}" for f in findings[caps['findings']:]]
        findings = findings[:caps['findings']]
    status = 'ok' if report.get('status') == 'DONE' else 'partial'
    gaps = [] if status == 'ok' else [f"the second-opinion cycle ended {report.get('status')}"]
    return {'kind': 'review', 'agent': handoff_schema()['deep']['agent'], 'schema_version': 2,
            'generated_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'change': change, 'phase': phase,
            'head': head, 'status': status, 'findings': findings, 'matrix': [], 'gaps': gaps,
            'notes': [*map(str, report.get('notes', [])), *notes]}


def deep(args) -> int:
    """Write <handoff>/osr-second-opinion.json from a second_reader.py cycle report. Refuses a reader of the phase
    agents' family, and a report that did not finish."""
    report_path = Path(args.report)
    try:
        report = strict_loads(report_path.read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f'{report_path} is unreadable: {error}') from None
    if not isinstance(report, dict) or not isinstance(report.get('findings', []), list) \
            or not all(isinstance(item, dict) for item in report.get('findings', [])):
        raise Refusal(f'{report_path} is not a second-opinion cycle report: it needs an object whose findings are a '
                      'list of objects')
    reader, model = deep_reader(report_path)
    other = 'claude' if args.harness == 'codex' else 'codex'
    if reader != other or not DEEP_FAMILIES[other].match(model):
        raise Refusal(f'the deep pass needs a {other} reader and model, got {reader} ({model}). '
                      f'Run second_reader.py with --reader {other}')
    if report.get('status') not in DEEP_DONE:
        raise Refusal(f'the second-opinion cycle ended {report.get("status")}: the merge runs without the deep pass')
    change_root = Path(args.change_root).resolve()
    repo_root = Path(args.repo_root).resolve() if args.repo_root else change_root.parents[2]
    handoff = Path(args.handoff)
    if not handoff.is_dir():
        raise Refusal(f'handoff directory missing: {handoff}')
    data = deep_envelope(report, args.phase, change_root.name, args.head, repo_root, change_root,
                         handoff_schema()['plan_caps'])
    target = handoff / f"{data['agent']}.json"
    target.write_text(json.dumps(data, indent=1) + '\n')
    print(f'deep: {target} ({len(data["findings"])} findings, {len(data["notes"])} notes) from {reader} ({model})')
    return 0


# ------------------------------------------------------------------ proofs after the merge

def proof(args) -> int:
    change_root = Path(args.change_root).resolve()
    repo_root = Path(args.repo_root).resolve() if args.repo_root else change_root.parents[2]
    review = change_root / 'review.md'
    if not review.is_file():
        raise Refusal(f'{review} is missing')
    text = review.read_text()
    try:
        front = read_frontmatter(text)
        rows = proof_rows(text)
    except ValueError as error:
        raise Refusal(f'{review} does not parse: {error}') from None
    if rows and any(not set(PROOF_COLUMNS) <= set(row) for row in rows):
        raise Refusal(f'{review}: the Post-merge proofs table lacks a column of {", ".join(PROOF_COLUMNS)}')
    if front.get('phase') != 'implementation' or not rows:
        raise Refusal(f'{review} lists no post-merge proof: run the implementation review first')
    current = git(repo_root, 'rev-parse', '--verify', 'HEAD').stdout.strip()
    try:
        landing = change_landing(repo_root, change_root, str(front.get('head')))
    except ValueError as error:
        raise Refusal(f'the landing commit of the change cannot be read: {error}') from None
    if not landing or not descends(repo_root, current, landing):
        raise Refusal('the change has not landed under the current commit: fetch, then run proof on the default branch '
                      'after the merge')
    if not descends(repo_root, default_branch(repo_root), current):
        raise Refusal('the default branch does not hold the current commit: merge a correction first, then fetch and run '
                      'proof on the default branch')
    _, tasks_path = change_paths(repo_root, change_root)
    shown, local = git(repo_root, 'show', f'HEAD:{tasks_path}'), change_root / 'tasks.md'
    if shown.returncode or not local.is_file() or shown.stdout != local.read_text():
        raise Refusal(f'{tasks_path} differs from the current commit: commit it first')
    runs = read_runs(Path(args.runs), secrets=False)  # matched before any filter: tasks.md holds each command
    if not runs:
        raise Refusal('--runs holds no run: nothing to record')
    commands = {task.number: verify_commands_of(task.body) for task in proof_tasks(change_root)}
    ran: dict[str, tuple[str, int]] = {}
    for code, command in runs:
        numbers = [number for number, held in commands.items() if held == [squash(command)]]
        if not numbers:
            raise Refusal(f'--runs names a command that no proof task holds: {filtered(squash(command))}')
        ran.update({number: (squash(command), code) for number in numbers})
    unlisted = sorted(set(ran) - {row['task'] for row in rows})
    if unlisted:
        raise Refusal(f'{review} has no row for proof task(s) {", ".join(unlisted)}: run the implementation review again')
    for row in rows:
        if row['task'] in ran:
            command, code = ran[row['task']]
            row.update(ran=command, exit=str(code), commit=current)
            if squash(row['reviewed']) != command:
                print(f'proof task {row["task"]}: the command that ran differs from the reviewed command; read both in review.md')
    review.write_text(replace_section(text, '## Post-merge proofs', table_lines(PROOF_COLUMNS, rows)))
    for row in rows:
        result = f'exit {row["exit"]} at {row["commit"][:12]}' if row['exit'] else 'no run yet'
        print(f'proof task {row["task"]}: {result}')
    return 0


# ------------------------------------------------------------------ commands

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    m = commands.add_parser('merge')
    m.add_argument('handoff')
    m.add_argument('--change-root', required=True)
    m.add_argument('--phase', choices=('plan', 'implementation'), required=True)
    m.add_argument('--head', required=True)
    m.add_argument('--runs')
    m.add_argument('--repo-root')
    m.add_argument('--full', action='store_true', help='make this round a pass, a rerun too; needs --reason')
    m.add_argument('--reason', help='why a --full round must start every lens of the phase')
    m.add_argument('--plan-pass', action='store_true', help='start the plan agents for a small change')
    m.add_argument('--base', help='the default branch, else default_branch() of the lib: the base of the reviewed files')
    m.add_argument('--no-judge', action='store_true', help='ask the judge nothing')
    m.add_argument('--judge', help='the judge command to run (default: the command of SB_AGENT_SKILLS_JUDGE)')
    r = commands.add_parser('prior')
    r.add_argument('--change-root', required=True)
    r.add_argument('--handoff', required=True)
    r.add_argument('--phase', choices=('plan', 'implementation'), required=True)
    r.add_argument('--head', required=True)
    r.add_argument('--repo-root')
    r.add_argument('--base', help='the default branch, else default_branch() of the lib')
    r.add_argument('--runs', help='the implementation phase: the runs of the tests, "<exit code> <command>" per line')
    r.add_argument('--full', action='store_true', help='make this round a pass; needs --reason')
    r.add_argument('--reason', help='why a --full round must start every lens of the phase')
    r.add_argument('--plan-pass', action='store_true', help='start the plan agents for a small change')
    r.add_argument('--spec-script', help='the spec check to run in the plan phase, else spec_check.py beside this script')
    f = commands.add_parser('files')
    f.add_argument('--change-root', required=True)
    f.add_argument('--phase', choices=('plan', 'implementation'), required=True)
    f.add_argument('--head', required=True)
    f.add_argument('--repo-root')
    f.add_argument('--base', help='the default branch, else default_branch() of the lib')
    f.add_argument('--full', action='store_true', help='make this round a pass; needs --reason')
    f.add_argument('--reason', help='why a --full round must start every lens of the phase')
    f.add_argument('--plan-pass', action='store_true', help='start the plan agents for a small change')
    f.add_argument('--handoff', help='write diff-files.txt and diff-hunks.txt into this directory')
    t = commands.add_parser('triage')
    t.add_argument('words', nargs='*', metavar='id... disposition',
                   help='one or more row ids, then one of ' + ', '.join(DISPOSITIONS))
    t.add_argument('--change-root', required=True)
    t.add_argument('--repo-root')
    t.add_argument('--evidence')
    t.add_argument('--reason')
    t.add_argument('--ticket', choices=('gh', 'beads', 'none'))
    t.add_argument('--accept-open', action='store_true')
    t.add_argument('--severity', choices=tuple(severity_rank()), help='with --accept-open: only the open rows of this severity')
    t.add_argument('--defer-open', action='store_true', help='defer every open row that decide logs, with one ticket')
    d = commands.add_parser('decide')
    d.add_argument('--change-root', required=True)
    d.add_argument('--repo-root')
    e = commands.add_parser('deep')
    e.add_argument('--harness', choices=('claude', 'codex'), default='claude')
    e.add_argument('report', help='the cycle-N.json that second_reader.py run wrote, with its cycle-N.md beside it')
    e.add_argument('--handoff', required=True)
    e.add_argument('--change-root', required=True)
    e.add_argument('--phase', choices=('plan', 'implementation'), required=True)
    e.add_argument('--head', required=True)
    e.add_argument('--repo-root')
    q = commands.add_parser('proof')
    q.add_argument('--change-root', required=True)
    q.add_argument('--runs', required=True, help='the runs of the proof commands, "<exit code> <command>" per line')
    q.add_argument('--repo-root')
    p = commands.add_parser('phase')
    p.add_argument('--base', required=True)
    p.add_argument('--repo-root', default='.')
    args = parser.parse_args(argv)
    try:
        if args.command == 'phase':
            print(review_phase(base_of(args, Path(args.repo_root)), Path(args.repo_root)))
            return 0
        return {'merge': merge, 'prior': prior, 'files': files, 'triage': triage, 'decide': decide, 'deep': deep, 'proof': proof}[args.command](args)
    except Refusal as refusal:
        print(f'REFUSED: {refusal}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
