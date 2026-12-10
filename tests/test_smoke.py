"""Smoke tests: quick checks that the project is set up."""

import navdeck


def test_version_is_0_1_0():
    """The package reports the version written in pyproject.toml."""
    assert navdeck.__version__ == "0.1.0"
