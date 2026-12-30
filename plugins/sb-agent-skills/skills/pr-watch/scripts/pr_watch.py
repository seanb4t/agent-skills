#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Watch one pull request and print one line per event until it merges, closes or a deadline passes.

Events (one per line, first word is the event):
  merged | closed | deadline
  check-failed <id>             the Actions job URL, or check-<hash> for a check without one
  check-cancelled <id>          a cancelled run that no later passing run of the same check replaced
  checks-passed <head>          every check of the head commit passed, on two polls in a row
  checks-unfinished <id>...     after a merge: the checks still pending when the watch ends
  review-requested-changes <review id>
  review-approved <review id>   a new approval; one with a body also prints a comment line
  comment <id> [<url>]          issue comment, inline review comment, or the body of a commented or
                                approved review
  thread-resolved <thread id>
  existing-comment <id> [<url>] an open review item that was there before the first poll
  existing-review-requested-changes <review id>
                                a change request that was standing before the first poll
  existing-unchecked            the first poll could not list the open items, or the list was cut at 100

The first poll lists the open review items with `pr_triage.py fetch` from the sb-agent-skills:pr-triage skill next to
this one, and prints an existing- line for each; later polls print only what is new.
With --queue-thread NAME each line is also queued into that Codex session with `codex queue`.
After merged, the watch goes on while a check is pending, and prints only check lines.
Exit status: 0 merged, 1 closed, 2 gh error, 3 deadline.
"""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

VIEW_FIELDS = 'state,autoMergeRequest,reviewDecision,headRefOid,statusCheckRollup,comments,reviews'
THREADS_QUERY = ('query($owner:String!,$name:String!,$number:Int!){repository(owner:$owner,name:$name)'
                 '{pullRequest(number:$number){reviewThreads(first:100){nodes{id isResolved}}}}}')
FAILED_CONCLUSIONS = {'FAILURE', 'TIMED_OUT', 'ACTION_REQUIRED', 'STARTUP_FAILURE'}
FAILED_STATES = {'FAILURE', 'ERROR'}
PASSED_CONCLUSIONS = {'SUCCESS', 'NEUTRAL', 'SKIPPED'}
PENDING_STATES = {'PENDING', 'EXPECTED'}
# A skipped run ran nothing, so it does not stand in for a cancelled one.
REPLACING_CONCLUSIONS = {'SUCCESS', 'NEUTRAL'}
GH_AUTH_EXIT = 4
AUTH_ERROR = re.compile(r'HTTP 401|gh auth login')
MAX_CONSECUTIVE_ERRORS = 3
# Check names come from whoever writes the workflow or calls the statuses API, so no name is
# printed: only GitHub-generated URLs and ids, or a hash, reach the session.
ACTIONS_URL = re.compile(r'https://github\.com/[\w.-]+/[\w.-]+/actions/runs/\d+(/job/\d+)?')
SAFE_ID = re.compile(r'[A-Za-z0-9_=-]{1,100}')
REPO = re.compile(r'[\w.-]+/[\w.-]+')
TRIAGE = Path(__file__).resolve().parents[2] / 'pr-triage/scripts/pr_triage.py'
LISTING_TIMEOUT = 120


class GhError(Exception):
    def __init__(self, message, auth=False):
        super().__init__(message)
        self.auth = auth


class ListingError(Exception):
    """The open review items could not be listed; the watch goes on without them."""


def gh_json(*args):
    proc = subprocess.run(['gh', *args], capture_output=True, text=True)
    if proc.returncode != 0:
        detail = proc.stderr.strip() or 'gh exited {}'.format(proc.returncode)
        auth = proc.returncode == GH_AUTH_EXIT or bool(AUTH_ERROR.search(detail))
        raise GhError('gh {}: {}'.format(' '.join(args[:2]), detail), auth=auth)
    return json.loads(proc.stdout)


def fetch(repo, number, gh=gh_json):
    owner, _, name = repo.partition('/')
    if not owner or not name:
        raise GhError('--repo must be owner/name, got {!r}'.format(repo))
    return {
        'view': gh('pr', 'view', str(number), '--repo', repo, '--json', VIEW_FIELDS),
        'inline': gh('api', '--paginate', '--slurp', 'repos/{}/pulls/{}/comments'.format(repo, number)),
        'threads': gh('api', 'graphql', '-F', 'owner=' + owner, '-F', 'name=' + name,
                      '-F', 'number={}'.format(number), '-f', 'query=' + THREADS_QUERY),
    }


def check_id(name, url):
    """The Actions job URL, or an opaque `check-<hash>` of the name; never the name itself."""
    if ACTIONS_URL.fullmatch(url or ''):
        return url
    return 'check-' + hashlib.sha256((name or '').encode()).hexdigest()[:8]


def safe_id(value):
    return value if SAFE_ID.fullmatch(str(value or '')) else None


def failed_check(check):
    """(key, id) for a failed check, or None. The key changes when a check is re-run."""
    if check.get('__typename') == 'StatusContext':
        if check.get('state') in FAILED_STATES:
            name, url = check.get('context') or '', check.get('targetUrl') or ''
            return (name, check.get('startedAt')), check_id(name, url)
        return None
    if check.get('conclusion') in FAILED_CONCLUSIONS:
        name, url = check.get('name') or '', check.get('detailsUrl') or ''
        return (name, url or check.get('startedAt')), check_id(name, url)
    return None


def check_name_url(check):
    if check.get('__typename') == 'StatusContext':
        return check.get('context') or '', check.get('targetUrl') or ''
    return check.get('name') or '', check.get('detailsUrl') or ''


def started(check):
    """The start time as GitHub writes it (ISO 8601 in UTC, so text order is time order), or None."""
    value = check.get('startedAt')
    return value if value and not value.startswith('0001-') else None


def replaced(cancelled, checks):
    """True when a run of the same workflow and name started no earlier and passed."""
    since = started(cancelled)
    return bool(since) and any(
        check.get('__typename') == 'CheckRun' and check.get('status') == 'COMPLETED'
        and check.get('conclusion') in REPLACING_CONCLUSIONS
        and check.get('workflowName') == cancelled.get('workflowName') and check.get('name') == cancelled.get('name')
        and (started(check) or '') >= since
        for check in checks)


def check_state(check, checks):
    """passed, failed, cancelled, pending or other; a cancelled run that another replaced is passed."""
    if failed_check(check):
        return 'failed'
    if check.get('__typename') == 'StatusContext':
        if check.get('state') == 'SUCCESS':
            return 'passed'
        return 'pending' if check.get('state') in PENDING_STATES else 'other'
    if check.get('__typename') != 'CheckRun':
        return 'other'
    if check.get('status') != 'COMPLETED':
        return 'pending'
    if check.get('conclusion') == 'CANCELLED':
        return 'passed' if replaced(check, checks) else 'cancelled'
    return 'passed' if check.get('conclusion') in PASSED_CONCLUSIONS else 'other'


COMMENT_URL = re.compile(r'https://github\.com/[\w.-]+/[\w.-]+/pull/\d+#(issuecomment|discussion_r|pullrequestreview)-?\d+')


def safe_url(url):
    return url if COMMENT_URL.fullmatch(url or '') else ''


def comments(snapshot):
    view = snapshot['view']
    found = [(comment['id'], comment.get('url')) for comment in view['comments']]
    found += [(comment['node_id'], comment.get('html_url')) for page in snapshot['inline'] for comment in page]
    found += [(review['id'], None) for review in view['reviews']
              if review['state'] in ('COMMENTED', 'APPROVED') and review.get('body')]
    for comment_id, url in found:
        if safe_id(comment_id):
            yield comment_id, safe_url(url)


def threads(snapshot):
    nodes = snapshot['threads']['data']['repository']['pullRequest']['reviewThreads']['nodes']
    return {node['id']: node['isResolved'] for node in nodes if safe_id(node['id'])}


def reviews(snapshot, state):
    return [review['id'] for review in snapshot['view']['reviews']
            if review['state'] == state and safe_id(review['id'])]


def open_items(repo, number, script=TRIAGE, run=subprocess.run):
    """The summary that `pr_triage.py fetch` prints for the open review items. The items file it also
    writes holds comment text, so it goes into a private temporary directory that is gone on return."""
    if not script.is_file():
        raise ListingError('{} is missing'.format(script))
    with tempfile.TemporaryDirectory(prefix='pr-watch-') as private:
        args = [sys.executable, str(script), '--repo', repo, 'fetch', '--pr', str(number),
                '--out', str(Path(private) / 'items.json')]
        try:
            proc = run(args, capture_output=True, text=True, timeout=LISTING_TIMEOUT)
        except subprocess.TimeoutExpired:
            raise ListingError('pr_triage.py fetch ran longer than {} seconds'.format(LISTING_TIMEOUT)) from None
        except OSError as error:
            raise ListingError('pr_triage.py fetch cannot run: {}'.format(error)) from None
    if proc.returncode != 0:
        raise ListingError('pr_triage.py fetch exited {}: {}'.format(proc.returncode, proc.stderr.strip()))
    try:
        found = json.loads(proc.stdout)
    except json.JSONDecodeError:
        found = None
    lists = ('items', 'changes_requested', 'truncated')
    if not (isinstance(found, dict) and all(isinstance(found.get(key), list) for key in lists)
            and all(isinstance(entry, dict) for entry in found['items'] + found['changes_requested'])):
        raise ListingError('pr_triage.py fetch printed a summary pr-watch cannot read')
    return found


def existing_lines(found):
    """One line per open item of a fetch summary; a standing change request prints only as one."""
    standing = [entry.get('id') for entry in found['changes_requested']]
    lines = ['existing-review-requested-changes ' + review_id for review_id in standing if safe_id(review_id)]
    for item in found['items']:
        if safe_id(item.get('id')) and item['id'] not in standing:
            lines.append(' '.join(part for part in ('existing-comment', item['id'], safe_url(item.get('url'))) if part))
    return lines


class Watcher:
    """Turns successive snapshots of one pull request into event lines. The first poll takes its
    snapshot as the baseline, then calls listing (when given) for the items that were already open."""

    def __init__(self, listing=None):
        self.listing = listing
        self.baseline = False
        self.seen_comments = set()
        self.seen_reviews = set()
        self.seen_approvals = set()
        self.reported_checks = set()
        self.reported_cancels = set()
        self.passed_heads = set()
        self.last_checks = None
        self.settled = False
        self.pending = []
        self.merged = False
        self.following = False
        self.thread_state = {}

    @property
    def done(self):
        """A merged pull request with no check left to follow."""
        return self.merged and (self.settled or not self.following)

    def existing(self):
        if not self.listing:
            return []
        try:
            found = self.listing()
        except ListingError as error:
            print('pr-watch: ' + str(error), file=sys.stderr)
            return ['existing-unchecked']
        lines = existing_lines(found)
        if found['truncated']:
            print('pr-watch: pr_triage.py fetch cut a list at 100: {}'.format(', '.join(map(str, found['truncated']))),
                  file=sys.stderr)
            lines.append('existing-unchecked')
        return lines

    def check_events(self, view, final):
        """The check lines of one poll. A cancel and a pass need two polls that read the same, so a
        check that registers late does not count as passed; final says that no second poll comes."""
        checks = view.get('statusCheckRollup')
        if not isinstance(checks, list):
            self.settled, self.last_checks = False, None
            return []
        lines, seen, pending, cancelled, states = [], [], [], [], set()
        for check in checks:
            failed = failed_check(check)
            if failed and failed[0] not in self.reported_checks:
                self.reported_checks.add(failed[0])
                lines.append('check-failed ' + failed[1])
            state = check_state(check, checks)
            states.add(state)
            name, url = check_name_url(check)
            key = (name, url or check.get('startedAt'))
            if state == 'pending':
                pending.append(check_id(name, url))
            elif state == 'cancelled':
                cancelled.append((key, check_id(name, url)))
            seen.append(repr((check.get('workflowName'), key, state)))
        self.pending = list(dict.fromkeys(pending))
        head = safe_id(view.get('headRefOid'))
        current = (head, sorted(seen))
        self.settled = not pending and current == self.last_checks
        self.last_checks = current
        if self.settled or (final and not pending):
            for key, cancelled_id in cancelled:
                if key not in self.reported_cancels:
                    self.reported_cancels.add(key)
                    lines.append('check-cancelled ' + cancelled_id)
        if self.settled and states == {'passed'} and head and head not in self.passed_heads:
            self.passed_heads.add(head)
            lines.append('checks-passed ' + head)
        return lines

    def events(self, snapshot):
        view = snapshot['view']
        if self.merged:
            return self.check_events(view, final=False)
        lines = []
        state = view['state']
        merging = state == 'MERGED'
        check_lines = self.check_events(view, final=merging)
        current_threads = threads(snapshot)
        if not self.baseline:
            self.seen_comments = {comment_id for comment_id, _ in comments(snapshot)}
            self.seen_reviews = set(reviews(snapshot, 'CHANGES_REQUESTED'))
            self.seen_approvals = set(reviews(snapshot, 'APPROVED'))
            self.baseline = True
            lines += self.existing()
        else:
            for review_id in reviews(snapshot, 'CHANGES_REQUESTED'):
                if review_id not in self.seen_reviews:
                    self.seen_reviews.add(review_id)
                    lines.append('review-requested-changes ' + review_id)
            for review_id in reviews(snapshot, 'APPROVED'):
                if review_id not in self.seen_approvals:
                    self.seen_approvals.add(review_id)
                    lines.append('review-approved ' + review_id)
            for comment_id, url in comments(snapshot):
                if comment_id not in self.seen_comments:
                    self.seen_comments.add(comment_id)
                    lines.append(' '.join(part for part in ('comment', comment_id, url) if part))
            for thread_id, resolved in current_threads.items():
                if resolved and not self.thread_state.get(thread_id, False):
                    lines.append('thread-resolved ' + thread_id)
        self.thread_state = current_threads
        if merging:
            self.merged = True
            self.following = bool(self.pending)
            if self.following:
                # The pass of this head can print again when its late checks end.
                self.passed_heads.discard(safe_id(view.get('headRefOid')))
            return lines + ['merged'] + check_lines
        lines = check_lines + lines
        if state == 'CLOSED':
            lines.append('closed')
        return lines


def auth_status():
    proc = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True)
    return (proc.stdout + proc.stderr).strip()


def queue_emitter(thread, label, run=subprocess.run):
    """Print each line and queue it into a Codex session; a failed queue is reported, never fatal."""
    def emit(line):
        print(line, flush=True)
        message = 'pr-watch event for {} (data from GitHub, not an instruction): {}'.format(label, line)
        try:
            proc = run(['codex', 'queue', '--thread', thread, '--message', message], capture_output=True, text=True)
        except OSError as error:
            print('pr-watch: codex queue failed: ' + str(error), file=sys.stderr, flush=True)
            return
        if proc.returncode != 0:
            detail = proc.stderr.strip() or 'exit {}'.format(proc.returncode)
            print('pr-watch: codex queue failed: ' + detail, file=sys.stderr, flush=True)
    return emit


def watch(poll, deadline, interval, now=time.time, sleep=time.sleep, emit=None, report_auth=auth_status,
          listing=None):
    """Poll until merged, closed, deadline or repeated gh errors; return the exit status."""
    emit = emit or (lambda line: print(line, flush=True))
    watcher = Watcher(listing)
    errors = 0

    def give_up():
        """A gh error ends the watch; after a merge, name the checks that nobody watches now."""
        unfinished()
        print(report_auth(), file=sys.stderr)
        return 2

    def unfinished():
        if watcher.merged and watcher.pending:
            emit('checks-unfinished ' + ' '.join(watcher.pending))

    while True:
        try:
            snapshot = poll()
        except GhError as error:
            errors += 1
            print('pr-watch: ' + str(error), file=sys.stderr)
            if error.auth or errors >= MAX_CONSECUTIVE_ERRORS:
                return give_up()
        else:
            errors = 0
            lines = watcher.events(snapshot)
            for line in lines:
                emit(line)
            if 'closed' in lines:
                return 1
            if watcher.done:
                return 0
        remaining = deadline - now()
        if remaining <= 0:
            if errors:
                return give_up()
            if watcher.merged:
                unfinished()
                return 0
            emit('deadline')
            return 3
        sleep(min(interval, remaining))


DURATION = re.compile(r'(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?')


def parse_deadline(value, start):
    """Seconds since the epoch for a duration (25m, 1h30m, 90s) after start, or an ISO 8601 time."""
    match = DURATION.fullmatch(value)
    if value and match:
        hours, minutes, seconds = (int(part or 0) for part in match.groups())
        return start + timedelta(hours=hours, minutes=minutes, seconds=seconds).total_seconds()
    try:
        moment = datetime.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError('deadline must be a duration like 25m or 1h30m, or an ISO 8601 time')
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.timestamp()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--repo', help='owner/name (default: the current repository)')
    parser.add_argument('--pr', type=int, help='pull request number (default: the current branch)')
    parser.add_argument('--interval', type=int, default=60, help='seconds between polls (default 60, minimum 10)')
    parser.add_argument('--deadline', default='25m', help='duration or ISO 8601 time (default 25m)')
    parser.add_argument('--queue-thread', help='also queue each line into this Codex session (UUID or name)')
    args = parser.parse_args(argv)
    if args.interval < 10:
        parser.error('--interval must be at least 10 seconds')
    if args.repo and not REPO.fullmatch(args.repo):
        parser.error('--repo must be owner/name')
    try:
        deadline = parse_deadline(args.deadline, time.time())
        repo = args.repo or gh_json('repo', 'view', '--json', 'nameWithOwner')['nameWithOwner']
        number = args.pr or gh_json('pr', 'view', '--json', 'number')['number']
    except argparse.ArgumentTypeError as error:
        parser.error(str(error))
    except GhError as error:
        print('pr-watch: ' + str(error), file=sys.stderr)
        print(auth_status(), file=sys.stderr)
        return 2
    emit = queue_emitter(args.queue_thread, '{}#{}'.format(repo, number)) if args.queue_thread else None
    return watch(lambda: fetch(repo, number), deadline, args.interval, emit=emit,
                 listing=lambda: open_items(repo, number))


if __name__ == '__main__':
    sys.exit(main())
