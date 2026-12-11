"""The license, the marketplace and the two manifests of the plugin."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / 'plugins/sb-agent-skills'


def manifest(agent):
    return json.loads((PLUGIN / f'.{agent}-plugin/plugin.json').read_text())


def test_the_license_is_the_apache_license_2_0():
    title = [line.strip() for line in (ROOT / 'LICENSE').read_text().splitlines()[:2]]
    assert title == ['Apache License', 'Version 2.0, January 2004']
    assert [manifest(agent)['license'] for agent in ('claude', 'codex')] == ['Apache-2.0', 'Apache-2.0']


def test_the_marketplace_names_the_plugin_directory():
    market = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
    assert market['name'] == 'seanb4t'
    assert [(plugin['name'], plugin['source']) for plugin in market['plugins']] == [
        ('sb-agent-skills', './plugins/sb-agent-skills')]
    assert PLUGIN.is_dir()


def test_each_manifest_names_the_plugin():
    assert [manifest(agent)['name'] for agent in ('claude', 'codex')] == ['sb-agent-skills', 'sb-agent-skills']


def test_the_manifest_for_claude_code_holds_no_version():
    assert 'version' not in manifest('claude')
