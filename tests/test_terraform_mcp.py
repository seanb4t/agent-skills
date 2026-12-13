#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx", "pyyaml"]
# ///
"""Tests for terraform_mcp.py using real MCP response fixtures."""

import contextlib
import io
import json
import os
import re
import sys
from pathlib import Path

import unittest
import unittest.mock

import yaml

import importlib.util
import types

# The gateway imports httpx at module level but the tested parsers never call it.
if importlib.util.find_spec("httpx") is None:
    sys.modules["httpx"] = types.ModuleType("httpx")
SCRIPT = Path(__file__).resolve().parents[1] / "plugins/sb-agent-skills/skills/terraform/scripts/terraform_mcp.py"
_spec = importlib.util.spec_from_file_location("terraform_mcp", SCRIPT)
_module = importlib.util.module_from_spec(_spec)
sys.modules["terraform_mcp"] = _module
_spec.loader.exec_module(_module)

from terraform_mcp import (
    parse_provider_search_markdown,
    unwrap_result,
    format_output,
    _is_mcp_list_runs_broken,
    _extract_runs_from_api_response,
)

# Load fixtures
FIXTURES_DIR = Path(__file__).parent / "fixtures/terraform"


def load_fixture(name: str) -> dict:
    """Load a JSON fixture file."""
    with open(FIXTURES_DIR / f"{name}.json") as f:
        return json.load(f)


class TestParseProviderSearchMarkdown(unittest.TestCase):
    """Tests for parse_provider_search_markdown function."""

    def test_parse_real_search_providers_response(self):
        """Test parsing real markdown from search_providers MCP response."""
        fixture = load_fixture("search_providers")
        # Get the raw text from the MCP response
        text = fixture["result"]["content"][0]["text"]

        entries = parse_provider_search_markdown(text)

        # Should parse multiple entries (includes header explanation)
        assert len(entries) >= 5

        # Should find connect_lambda_function_association
        connect_entries = [
            e for e in entries if e["title"] == "connect_lambda_function_association"
        ]
        assert len(connect_entries) == 1
        assert connect_entries[0]["id"] == "10930629"
        assert connect_entries[0]["category"] == "resources"

        # Should find lambda_function
        lambda_entries = [e for e in entries if e["title"] == "lambda_function"]
        assert len(lambda_entries) == 1
        assert lambda_entries[0]["id"] == "10931109"

    def test_parse_with_target_slug_exact_match(self):
        """Test that target_slug prioritizes exact title matches."""
        fixture = load_fixture("search_providers")
        text = fixture["result"]["content"][0]["text"]

        entries = parse_provider_search_markdown(text, target_slug="lambda_function")

        # Should return only the exact match
        assert len(entries) == 1
        assert entries[0]["title"] == "lambda_function"
        assert entries[0]["id"] == "10931109"

    def test_parse_with_target_slug_case_insensitive(self):
        """Test that target_slug matching is case-insensitive."""
        fixture = load_fixture("search_providers")
        text = fixture["result"]["content"][0]["text"]

        entries = parse_provider_search_markdown(text, target_slug="LAMBDA_FUNCTION")

        assert len(entries) == 1
        assert entries[0]["title"] == "lambda_function"

    def test_parse_with_no_match_returns_all(self):
        """Test that unmatched target_slug returns all entries."""
        fixture = load_fixture("search_providers")
        text = fixture["result"]["content"][0]["text"]

        entries = parse_provider_search_markdown(
            text, target_slug="nonexistent_resource"
        )

        # Should return all entries since no exact match
        assert len(entries) >= 5

    def test_parse_empty_text(self):
        """Test parsing empty text returns empty list."""
        entries = parse_provider_search_markdown("")
        assert entries == []

    def test_parse_text_without_entries(self):
        """Test parsing text without any provider entries."""
        text = "Some random text without provider entries"
        entries = parse_provider_search_markdown(text)
        assert entries == []


class TestUnwrapResult(unittest.TestCase):
    """Tests for unwrap_result function."""

    def test_unwrap_json_content(self):
        """Test unwrapping JSON content from MCP response."""
        fixture = load_fixture("list_workspaces")
        result = unwrap_result(fixture)

        # Should parse the JSON string in the text field
        assert isinstance(result, dict)
        assert "data" in result
        assert isinstance(result["data"], list)
        assert len(result["data"]) >= 1

        # Check first workspace structure
        workspace = result["data"][0]
        assert workspace["type"] == "workspaces"
        assert "attributes" in workspace
        assert workspace["attributes"]["name"] == "example-workspace"

    def test_unwrap_markdown_content(self):
        """Test unwrapping markdown (non-JSON) content from MCP response."""
        fixture = load_fixture("get_provider_details")
        result = unwrap_result(fixture)

        # Should return raw text since it's not JSON
        assert isinstance(result, str)
        assert "aws_lambda_function" in result
        assert "# Resource:" in result

    def test_unwrap_unsuccessful_result(self):
        """Test that unsuccessful results are returned as-is."""
        data = {"success": False, "error": "Something went wrong"}
        result = unwrap_result(data)
        assert result == data

    def test_unwrap_empty_content(self):
        """Test unwrapping empty content."""
        data = {"success": True, "result": {"content": []}}
        result = unwrap_result(data)
        assert result == []


class TestFormatOutput(unittest.TestCase):
    """Tests for format_output function."""

    def test_format_json(self):
        """Test JSON output format."""
        data = {"key": "value", "number": 42}
        output = format_output(data, "json")
        assert output == '{"key":"value","number":42}'

    def test_format_yaml(self):
        """Test YAML output format."""
        data = {"key": "value"}
        output = format_output(data, "yaml")
        assert output == "key: value\n"

    def test_format_compact(self):
        """Test compact output format."""
        data = {"key": "value"}
        output = format_output(data, "compact")
        assert output == "{key: value}\n"


class TestListRunsResponseHandling(unittest.TestCase):
    """Tests for list_runs response handling with real fixture."""

    def test_is_mcp_list_runs_broken_detects_bug(self):
        """Test that _is_mcp_list_runs_broken detects the MCP bug."""
        fixture = load_fixture("list_runs")
        result = unwrap_result(fixture)

        assert _is_mcp_list_runs_broken(result) is True

    def test_is_mcp_list_runs_broken_false_for_valid(self):
        """Test that _is_mcp_list_runs_broken returns False for valid data."""
        valid_data = {"data": [{"id": "run-123", "type": "runs"}]}
        assert _is_mcp_list_runs_broken(valid_data) is False

    def test_is_mcp_list_runs_broken_false_for_non_dict(self):
        """Test that _is_mcp_list_runs_broken handles non-dict input."""
        assert _is_mcp_list_runs_broken([]) is False
        assert _is_mcp_list_runs_broken("string") is False
        assert _is_mcp_list_runs_broken(None) is False


class TestExtractRunsFromApiResponse(unittest.TestCase):
    """Tests for _extract_runs_from_api_response function."""

    def test_extract_from_api_response(self):
        """Test extracting runs from direct API response."""
        fixture = load_fixture("list_runs_api")
        data = fixture["data"]

        runs = _extract_runs_from_api_response(data)

        assert isinstance(runs, list)
        assert len(runs) >= 1
        # Check first run structure
        assert runs[0]["type"] == "runs"
        assert "attributes" in runs[0]
        assert "status" in runs[0]["attributes"]

    def test_extract_from_list(self):
        """Test extracting runs from a list directly."""
        data = [{"id": "run-1"}, {"id": "run-2"}]
        runs = _extract_runs_from_api_response(data)
        assert runs == data

    def test_extract_from_items_key(self):
        """Test extracting runs from items key."""
        data = {"items": [{"id": "run-1"}]}
        runs = _extract_runs_from_api_response(data)
        assert runs == [{"id": "run-1"}]

    def test_extract_empty_for_broken_response(self):
        """Test that broken MCP response returns empty list."""
        data = {"data": {"type": ""}}
        runs = _extract_runs_from_api_response(data)
        assert runs == []


class FakeServer:
    """An MCP server process that answers only a request with an id, and gives `answers` by method."""

    def __init__(self, **answers):
        self.answers = answers
        self.sent = []
        self.replies = []
        self.stdin = self.stdout = self
        self.stderr = None

    def poll(self):
        return None

    def write(self, data):
        message = json.loads(data)
        self.sent.append(message)
        if "id" in message:
            result = self.answers.get(message["method"].replace("/", "_"), {})
            self.replies.append(json.dumps({"id": message["id"], "result": result}))

    def flush(self):
        pass

    def readline(self):
        if not self.replies:
            raise AssertionError("the client waits for an answer that does not come")
        return self.replies.pop(0).encode()


class TestMcpClient(unittest.TestCase):
    def test_the_initialized_message_is_a_notification(self):
        server = FakeServer()
        _module.MCPStdioClient(server).initialize()
        self.assertEqual([m["method"] for m in server.sent], ["initialize", "notifications/initialized"])
        self.assertNotIn("id", server.sent[1])

    def test_a_failed_tool_call_is_an_error(self):
        server = FakeServer(tools_call={"isError": True, "content": [{"type": "text", "text": "run not found"}]})
        result = _module.MCPStdioClient(server).call_tool("get_run_details", {"run_id": "run-1"})
        self.assertEqual(result, {"success": False, "error": "run not found"})


class TestRunOutputs(unittest.TestCase):
    def test_sensitive_values_are_not_printed(self):
        named = {"url": {"value": "https://a.example", "sensitive": False},
                 "password": {"value": "made-up-secret", "sensitive": True, "type": "string"}}
        listed = [{"name": "password", "value": "made-up-secret", "sensitive": True},
                  {"attributes": {"name": "key", "value": "made-up-secret", "sensitive": True}}]
        for outputs in (named, listed):
            with self.subTest(outputs=type(outputs).__name__):
                text = json.dumps({"outputs": outputs})
                server = FakeServer(tools_call={"content": [{"type": "text", "text": text}]})
                args = types.SimpleNamespace(run_id="run-1", workspace=None)
                out = io.StringIO()
                with contextlib.redirect_stdout(out), unittest.mock.patch.dict(os.environ, {"TFE_ORG": "org"}):
                    status = _module.workflow_run_outputs(_module.MCPStdioClient(server), args, "json")
                self.assertEqual(status, 0)
                self.assertIn("<sensitive>", out.getvalue())
                self.assertNotIn("made-up-secret", out.getvalue())


class TestSkillGrants(unittest.TestCase):
    def test_the_skill_allows_each_command_but_the_one_that_calls_any_tool(self):
        front = yaml.safe_load((SCRIPT.parents[1] / "SKILL.md").read_text().split("---\n")[1])
        start = "Bash(${CLAUDE_PLUGIN_ROOT}/scripts/run-script ${CLAUDE_SKILL_DIR}/scripts/terraform_mcp.py "
        granted = [tool for tool in front["allowed-tools"] if tool.startswith("Bash")]
        assert all(tool.startswith(start) for tool in granted), granted
        commands = set(re.findall(r'add_parser\(\s*"([\w-]+)"', SCRIPT.read_text()))
        assert {tool.removeprefix(start).removesuffix(":*)") for tool in granted} == commands - {"tool"}


if __name__ == "__main__":
    unittest.main()
