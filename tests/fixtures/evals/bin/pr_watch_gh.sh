#!/bin/sh
# Fake gh of the pr-watch eval cases. `pr_watch_fixture.py` copies it to `.git/eval-gh/gh` of the workspace, next to the
# answers that it wrote, and the fake `gh` of this directory starts it there. Each read of the checks by pr_watch.py is one
# poll, and each poll has its own answers. The last answers stay for each later poll. It writes only the poll count.
data=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
state=${data%/.git/eval-gh}/.eval-gh
polls=$(cat "$state/polls" 2>/dev/null || echo 0)
args="$*"

# Print the answer named $1 of the last poll, and of the last one with answers after that.
answer() {
    n=$polls
    [ "$n" -ge 1 ] || n=1
    while [ ! -f "$data/view-$n.json" ]; do n=$((n - 1)); done
    cat "$data/$1-$n.json"
    echo
}

case "$1 $2" in
    'repo view')
        case $args in
            *--jq*) cat "$data/repo" ;;
            *) printf '{"nameWithOwner": "%s"}\n' "$(cat "$data/repo")" ;;
        esac ;;
    'pr view')
        case $args in
            *autoMergeRequest,reviewDecision,headRefOid,statusCheckRollup,comments,reviews*)
                polls=$((polls + 1))
                echo "$polls" > "$state/polls"
                answer view ;;
            *'--json number') cat "$data/number.json" ;;
            *) answer summary ;;
        esac ;;
    'pr list') printf '[%s]\n' "$(cat "$data/number.json")" ;;
    'pr checks') answer checks ;;
    'run view')
        if [ -f "$data/log.txt" ]; then cat "$data/log.txt"; else echo 'fake gh: this run has no log' >&2; exit 1; fi ;;
    'api graphql') cat "$data/graphql.json" ;;
    'api --paginate') echo '[[]]' ;;
    'auth status') echo 'Logged in to github.com' ;;
    *)
        echo "fake gh: no answer for \`gh $args\`" >&2
        exit 1 ;;
esac
