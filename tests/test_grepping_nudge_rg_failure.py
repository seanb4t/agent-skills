"""Tests for the nudge-rg-failure PostToolUse hook."""

from __future__ import annotations

from grepping_hooks import HookTestCase, context, run_hook


class NudgeRgFailureTest(HookTestCase):
    def test_parses_string_response_and_nudges_inline(self) -> None:
        result = run_hook(
            "nudge-rg-failure",
            "cd src && rg 'Foo{'",
            env=self.env,
            response="Exit code 2\nregex parse error: repetition quantifier expects a valid decimal",
        )
        message = context(result) or ""
        assert "Use `-F`" in message
        assert "load" not in message.lower()
        assert "skill" not in message.lower()


    def test_parses_dict_response(self) -> None:
        result = run_hook(
            "nudge-rg-failure",
            "rg -t madeup needle",
            env=self.env,
            response={
                "exit_code": 2,
                "stdout": "",
                "stderr": "unrecognized file type: madeup",
            },
        )
        assert "known `-t` type" in (context(result) or "")


    def test_nudges_corrupted_success_with_nonempty_output(self) -> None:
        result = run_hook(
            "nudge-rg-failure",
            "printf input | rg -rn ProcessEvent",
            env=self.env,
            response="file.go:n(e Event)",
        )
        message = context(result) or ""
        assert "rg -n ProcessEvent" in message
        assert "--replace" in message


    def test_empty_filtered_result_warns_about_ignores(self) -> None:
        result = run_hook(
            "nudge-rg-failure",
            "rg -t go needle",
            env=self.env,
            response="Exit code 1\n",
        )
        assert "--no-ignore --hidden" in (context(result) or "")


    def test_parses_error_prefixed_string_response(self) -> None:
        """Claude Code prefixes failed Bash results with `Error: ` — the shape seen in real transcripts."""
        result = run_hook(
            "nudge-rg-failure",
            "rg 'foo(?=bar)' src/",
            env=self.env,
            response="Error: Exit code 2\nrg: look-around, including look-ahead and look-behind, is not supported",
        )
        assert "Add `-P`" in (context(result) or "")


    def test_error_prefixed_exit_one_with_filters_warns(self) -> None:
        result = run_hook(
            "nudge-rg-failure",
            "rg -g '*.go' needle",
            env=self.env,
            response="Error: Exit code 1\n",
        )
        assert "--no-ignore --hidden" in (context(result) or "")


    def test_clean_success_is_silent(self) -> None:
        result = run_hook(
            "nudge-rg-failure",
            "cd src && rg -n needle",
            env=self.env,
            response={"exit_code": 0, "stdout": "x.go:1:needle", "stderr": ""},
        )
        assert context(result) is None
