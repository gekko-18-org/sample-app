import sys


def test_runtime():
    """mise.toml の Python で動く"""
    assert sys.version_info[:2] == (3, 13)


def test_odd():
    assert 3 % 2 == 1
