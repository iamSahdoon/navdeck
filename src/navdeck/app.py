"""Start-up and wiring for NavDeck.

For now (stage C7) it loads your projects, finds the IDEs and shows the panel as a normal
window in the middle of the screen. Later stages add the tray icon, the hotkey and the rest
(architecture §8).
"""

import logging
import sys

from PySide6.QtWidgets import QApplication

from navdeck import platform_support as platform
from navdeck.panel import Panel
from navdeck.project_store import ProjectStore, get_data_folder
from navdeck.theme import build_theme

log = logging.getLogger(__name__)


def _setup_logging() -> None:
    """Write log lines like "2026-12-05 10:15:02 INFO app: …" to the terminal."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(module)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def _log_notification(text: str) -> None:
    """Stand-in until C8 adds the tray icon: a notification is only written to the log."""
    log.info("notification: %s", text)


def main() -> int:
    """Start NavDeck, wait until its window is closed, and return the exit code."""
    _setup_logging()
    app = QApplication(sys.argv)  # every Qt app needs exactly one of these, created first
    app.setApplicationName("NavDeck")

    store = ProjectStore(get_data_folder())
    store.load()  # a missing or broken file simply gives an empty project list
    theme = build_theme(platform.get_appearance())

    panel = Panel(store, theme, platform.detect_ides())
    panel.notify.connect(_log_notification)
    # Centre the window on the screen (C8 moves it next to the tray instead).
    panel.move(panel.screen().availableGeometry().center() - panel.rect().center())
    panel.show()
    return app.exec()  # runs the event loop; returns only when the window is closed
