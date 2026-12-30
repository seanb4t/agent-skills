"""Tests for the rg-guard PreToolUse hook."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import unittest

from grepping_hooks import HOOKS, HookTestCase, context, deny_reason, payload, run_hook

DENIED = [
    ("rg -rn ProcessEvent", "rg -n ProcessEvent"),
    ("rg -rln ProcessEvent", "rg -ln ProcessEvent"),
    ("rg -rl ProcessEvent", "rg -l ProcessEvent"),
    ("rg -nr ProcessEvent", "rg -n ProcessEvent"),
    ("cd src && rg -rn ProcessEvent", "rg -n ProcessEvent"),
    ("printf x | rg -rn ProcessEvent", "rg -n ProcessEvent"),
    ("git ls-files | xargs rg -rn ProcessEvent", "xargs rg -n ProcessEvent"),
    ("timeout 5 rg -rn ProcessEvent", "timeout 5 rg -n ProcessEvent"),
    ("rg -ro ProcessEvent", "rg -o ProcessEvent"),
    ("rg -nR ProcessEvent", "rg -n ProcessEvent"),
    ("rg --recursive ProcessEvent", "rg ProcessEvent"),
    ("rg --no-pager ProcessEvent", "rg ProcessEvent"),
    ("rg --include='*.go' ProcessEvent", "rg -g '*.go' ProcessEvent"),
    ("rg --exclude='*_test.go' ProcessEvent", "rg -g '!*_test.go' ProcessEvent"),
    ("rg --exclude-dir=.git ProcessEvent", "rg -g '!.git/**' ProcessEvent"),
    ("rg -E 'A|B'", "rg 'A|B'"),
    (r"rg 'A\|B'", "rg 'A|B'"),
    ("rg 'foo(?=bar)'", "rg -P 'foo(?=bar)'"),
    (r"rg '\1foo'", r"rg -P '\1foo'"),
]
ALLOWED = [
    "rg -n ProcessEvent",
    "rg -o -r '$1' 'id=(.*)'",
    "rg -or '$1' 'id=(.*)'",
    "rg -E utf-8 ProcessEvent",
    "rg -E x-user-defined ProcessEvent",
    r"rg -F 'A\|B'",
    r"rg -FP 'A\|B'",
    "rg -P 'foo(?=bar)'",
    r"rg '^\| col \|' README.md",
    "rg -e foo -- -R",
    "rg -- --include",
]
WARNED = [
    ("rg -h ProcessEvent", "--no-filename"),
    (r"rg 'first\nsecond'", "needs `-U`"),
    ("ssh router 'journalctl | rg error'", "filtering runs locally"),
]


class RgGuardTest(HookTestCase):
    def test_denies_deterministic_failures(self) -> None:
        for command, correction in DENIED:
            with self.subTest(command=command):
                reason = deny_reason(run_hook("rg-guard", command, env=self.env))
                self.assertIsNotNone(reason)
                self.assertIn(correction, reason)
                self.assertIn("RG_GUARD_OK=1", reason)

    def test_allows_valid_rg(self) -> None:
        for command in ALLOWED:
            with self.subTest(command=command):
                self.assertEqual(payload(run_hook("rg-guard", command, env=self.env)), {})

    def test_escape_hatch_bypasses_deny_and_logs(self) -> None:
        result = run_hook("rg-guard", "RG_GUARD_OK=1 rg -rn foo", env=self.env)
        self.assertEqual(payload(result), {})
        log = Path(self.env["HOME"]) / ".claude/logs/rg-guard.jsonl"
        record = json.loads(log.read_text().splitlines()[0])
        self.assertEqual(record["decision"], "bypass")

    def test_the_log_holds_no_command_text_and_only_the_user_reads_it(self) -> None:
        log = Path(self.env["HOME"]) / ".claude/logs/rg-guard.jsonl"
        log.parent.mkdir(parents=True)
        log.touch(0o644)
        for command in ("rg -rn private-word", "RG_GUARD_OK=1 rg -rn private-word", "rg private-word"):
            run_hook("rg-guard", command, env=self.env)
        self.assertEqual(len(log.read_text().splitlines()), 3)
        self.assertNotIn("private-word", log.read_text())
        self.assertEqual(log.stat().st_mode & 0o777, 0o600)

    def test_ambiguous_cases_warn_only(self) -> None:
        for command, expected in WARNED:
            with self.subTest(command=command):
                result = run_hook("rg-guard", command, env=self.env)
                self.assertIsNone(deny_reason(result))
                self.assertIn(expected, context(result) or "")

    def test_each_answer_holds_only_the_keys_that_both_read(self) -> None:
        for command, keys in (
            ("rg -rn needle", {"permissionDecision", "permissionDecisionReason"}),
            ("grep -rn needle .", {"additionalContext"}),
        ):
            with self.subTest(command=command):
                answer = payload(run_hook("rg-guard", command, env=self.env))
                self.assertEqual(set(answer), {"hookSpecificOutput"})
                output = answer["hookSpecificOutput"]
                self.assertEqual(set(output), {"hookEventName"} | keys)
                self.assertEqual(output["hookEventName"], "PreToolUse")
                self.assertEqual(output.get("permissionDecision", "deny"), "deny")
                self.assertTrue(all(output[key].strip() for key in keys))

    def test_a_command_with_nothing_to_say_prints_nothing(self) -> None:
        for command in ("rg -n needle", "git status"):
            with self.subTest(command=command):
                result = run_hook("rg-guard", command, env=self.env)
                self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)

    def test_grep_nudge_remains_available(self) -> None:
        result = run_hook("rg-guard", "cd src && grep -rn needle .", env=self.env)
        self.assertIn("Prefer rg", context(result) or "")

    def test_subagent_payload_is_denied_and_identified(self) -> None:
        result = run_hook("rg-guard", "rg -rn needle", env=self.env, agent_id="agent-a1")
        self.assertIsNotNone(deny_reason(result))
        log = Path(self.env["HOME"]) / ".claude/logs/rg-guard.jsonl"
        record = json.loads(log.read_text().splitlines()[0])
        self.assertEqual(record["agent_id"], "agent-a1")
        self.assertEqual(record["decision"], "deny")


@unittest.skipUnless(shutil.which("uv"), "uv is required")
class UvIsolationTest(HookTestCase):
    """The plugin runs these hooks through `uv run --script`, so each needs inline script metadata: without
    it uv runs the hook in a .venv found in the agent's working directory."""

    def test_each_hook_declares_inline_metadata(self) -> None:
        for name in ("rg-guard", "nudge-rg-failure"):
            with self.subTest(hook=name):
                head = (HOOKS / name).read_text().splitlines()[:5]
                self.assertEqual(head[1:4], ["# /// script", '# requires-python = ">=3.11"', "# dependencies = []"])
                self.assertEqual(head[4], "# ///")


# A here-document makes Claude Code leave standard input open, so a search with no path then waits (#49).
HEREDOC = "cat > notes <<'EOF'\nx\nEOF\n"
WAITS = [
    (HEREDOC + "rg foo", "rg foo ."),
    (HEREDOC + "cd src && rg -n foo | head -5", "rg -n foo ."),
    (HEREDOC + 'rg "$x" 2>/dev/null', 'rg "$x" .'),
    (HEREDOC + "rg -e foo -t py", "rg -e foo -t py ."),
    (HEREDOC + "rg -f patterns", "rg -f patterns ."),
    (HEREDOC + "rg foo # why", "rg foo ."),
    (HEREDOC + "rg foo --", "rg foo -- ."),
    ('git commit -m "$(cat <<\'EOF\'\nwords (a\nEOF\n)"; rg foo', "rg foo ."),
    ("wc -l < notes; rg foo", "rg foo ."),
    ('echo "a <<b"; rg foo', "rg foo ."),
    ("rg foo # <<x", "rg foo ."),
    ('echo "x < y"; rg foo', "rg foo ."),
    # `-` reads standard input, also when the shell tool gives /dev/null.
    ("rg foo -", "rg foo ."),
]
ALLOWED_STDIN = [
    "rg foo",
    "rg -l foo --glob '!a/**'",
    'echo "<p>"; rg foo',
    "diff <(a) <(b); rg foo",
    "echo $((1<<2)); rg foo",
    'cat <<< "$x"; rg foo',
    "producer | rg foo -",
    "rg foo < file",
    "rg foo - < file",
    "rg foo <<< text",
    "rg foo <<EOF\nrg bar\nEOF",
    "rg foo < <(cmd)",
    "<file rg foo",
]
# Each of these stays allowed also after a here-document.
ALLOWED_AFTER_HEREDOC = [
    "rg foo .",
    "rg --files",
    "rg --type-list",
    "rg --version",
    "rg --help",
    "rg -f patterns path",
    "rg -e foo path",
    'rg foo "$dir"',
    "rg foo src/*.py",
    "rg $args",
    "rg fo*",
    "xargs rg foo",
    "command -v rg jq",
    "producer | rg foo",
    "producer |& rg foo",
    "producer |\n rg foo",
    "x=$(rg foo)",
    'echo "$(rg foo)"',
    "echo `rg foo`",
    'rg "${@}"',
    'rg foo "${!prefix@}"',
    'cmd | while read -r x; do rg "$x"; done',
    "cmd | { rg foo; }",
    "cmd | (cd x && rg foo)",
    "f() { rg foo; }",
    "for x in a b; do rg foo; done < list",
    "if true; then rg foo; fi",
    "case $x in a) rg foo;; esac",
    "bash -c 'rg foo'",
    "echo 'rg foo'",
    "echo hi # ; rg foo",
    "rg foo &",
    "true && rg foo &",
    "exec < file; rg foo",
    "rg --no-such-flag foo",
    'rg "unterminated',
]


class RgGuardStdinTest(HookTestCase):
    def test_denies_a_search_that_waits_on_standard_input(self) -> None:
        for command, correction in WAITS:
            with self.subTest(command=command):
                reason = deny_reason(run_hook("rg-guard", command, env=self.env))
                self.assertIsNotNone(reason)
                self.assertIn(f"`{correction}`", reason)

    def test_names_no_path_for_patterns_from_standard_input(self) -> None:
        reason = deny_reason(run_hook("rg-guard", "rg -f - src", env=self.env))
        self.assertIn("patterns from standard input", reason or "")

    def test_allows_a_search_that_ends(self) -> None:
        for command in ALLOWED_STDIN + [HEREDOC + command for command in ALLOWED_AFTER_HEREDOC]:
            with self.subTest(command=command):
                self.assertIsNone(deny_reason(run_hook("rg-guard", command, env=self.env)))

    def test_the_bypass_allows_a_search_that_waits(self) -> None:
        self.assertEqual(payload(run_hook("rg-guard", "RG_GUARD_OK=1 rg foo -", env=self.env)), {})
