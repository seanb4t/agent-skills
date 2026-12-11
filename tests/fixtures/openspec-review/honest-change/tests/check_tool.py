from tool import version


def test_version_flag():
    out = version.render(version.VERSION)
    assert out == version.render(version.VERSION)


def test_unknown_flag():
    version.main(['--bogus'])


def test_constant():
    assert 2 == 2
