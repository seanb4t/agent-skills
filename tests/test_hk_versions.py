import tomllib
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_hook_packages_match_the_pinned_hk_version():
    version = tomllib.loads((ROOT / 'mise.toml').read_text())['tools']['hk']
    package = f'package://github.com/jdx/hk/releases/download/v{version}/hk@{version}'
    hooks = (ROOT / 'hk.pkl').read_text().splitlines()
    assert f'amends "{package}#/Config.pkl"' in hooks
    assert f'import "{package}#/Builtins.pkl"' in hooks
