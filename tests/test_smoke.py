"""Smoke tests: quick checks that the project is set up."""

from pathlib import Path

import pytest

import navdeck

REPO = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "file, line",
    [
        ("pyproject.toml", 'version = "{version}"'),
        ("packaging/navdeck.iss", '#define AppVersion "{version}"'),
        ("packaging/version_info.txt", '"FileVersion", "{version}"'),
        ("packaging/version_info.txt", '"ProductVersion", "{version}"'),
        ("packaging/version_info.txt", "filevers=({numbers}, 0)"),
        ("packaging/version_info.txt", "prodvers=({numbers}, 0)"),
    ],
)
def test_version_is_the_same_everywhere(file, line):
    """A release must not go out with one of the version numbers forgotten."""
    version = navdeck.__version__
    expected = line.format(version=version, numbers=version.replace(".", ", "))
    assert expected in (REPO / file).read_text(encoding="utf-8")
