"""Smoke tests: quick checks that the project is set up and the hello window can be built."""

import navdeck
from navdeck.app import create_hello_window


def test_version_is_0_1_0():
    """The package reports the version written in pyproject.toml."""
    assert navdeck.__version__ == "0.1.0"


def test_hello_window_title_is_navdeck(qtbot):
    """The hello window is titled "NavDeck"."""
    window = create_hello_window()
    qtbot.addWidget(window)  # pytest-qt closes and cleans up the window after the test
    assert window.windowTitle() == "NavDeck"
