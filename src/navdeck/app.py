"""Start-up and wiring for NavDeck: a tray app with one panel (architecture §8).

It makes sure only one copy runs, sets up logging, loads your projects, and connects the tray
icon to the panel. The hotkey, start with Windows and first launch come in later stages.
"""

import getpass
import logging
import signal
import sys
import tempfile
from collections.abc import Callable
from logging.handlers import RotatingFileHandler
from pathlib import Path

from PySide6.QtCore import QLockFile
from PySide6.QtGui import QIcon
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication

from navdeck import platform_support as platform
from navdeck.panel import Panel
from navdeck.project_store import ProjectStore, get_data_folder
from navdeck.theme import build_theme
from navdeck.tray import APP_ICON, COPY, Tray

log = logging.getLogger(__name__)

LOG_FILE_NAME = "navdeck.log"
LOG_MAX_BYTES = 1_000_000  # then it becomes navdeck.log.1 and a new file starts
CONNECT_MS = 3000  # how long a second copy waits for the first one to answer


def _setup_logging(data_folder: Path) -> None:
    """Write lines like "2026-12-05 10:15:02 INFO app: …" to navdeck.log and the terminal."""
    handlers: list[logging.Handler] = [
        RotatingFileHandler(
            data_folder / LOG_FILE_NAME, maxBytes=LOG_MAX_BYTES, backupCount=1, encoding="utf-8"
        )
    ]
    if sys.stderr is not None:  # the installed app has no terminal
        handlers.append(logging.StreamHandler())
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(module)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=handlers,
    )


def _log_unexpected_error(error_type, error, traceback) -> None:
    """Log an error nothing else handled. NavDeck keeps running; no crash dialog."""
    log.error("unexpected error", exc_info=(error_type, error, traceback))


def instance_name() -> str:
    """The name that makes NavDeck single per Windows user (R25)."""
    return f"NavDeck-{getpass.getuser()}"


def claim_single_copy(name: str) -> tuple[QLockFile, QLocalServer] | None:
    """Become the one running NavDeck, or tell the running one to open its panel.

    Returns the lock and the server to keep alive, or None if another copy is running.
    """
    # The lock decides who is first, even when two copies start at the same moment.
    lock = QLockFile(str(Path(tempfile.gettempdir()) / f"{name}.lock"))
    lock.setStaleLockTime(0)  # stale only when its program is gone, never just because it is old
    if not lock.tryLock(0):  # 0 = don't wait
        socket = QLocalSocket()
        socket.connectToServer(name)  # connecting is the whole message: "show yourself"
        socket.waitForConnected(CONNECT_MS)
        return None
    server = QLocalServer()
    server.listen(name)
    return lock, server


def answer_second_copies(server: QLocalServer, show_panel: Callable[[], None]) -> None:
    """Open the panel every time NavDeck is started again while this copy runs."""

    def answer() -> None:
        # Take the connection and drop it: Qt stops accepting once 30 are left waiting.
        server.nextPendingConnection().close()
        show_panel()

    server.newConnection.connect(answer)


def main() -> int:
    """Start NavDeck, run until "Quit NavDeck" is chosen, and return the exit code."""
    # Ctrl+C in the terminal ends NavDeck at once. Python's own handling would never get a turn
    # while Qt waits for events. (Every change is already saved, so nothing is lost.)
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = QApplication(sys.argv)  # every Qt app needs exactly one of these, created first
    app.setApplicationName("NavDeck")
    app.setQuitOnLastWindowClosed(False)  # hiding or closing the panel never quits
    app.setWindowIcon(QIcon(str(APP_ICON)))

    single = claim_single_copy(instance_name())
    if single is None:
        return 0
    _lock, server = single

    data_folder = get_data_folder()
    data_folder.mkdir(parents=True, exist_ok=True)
    _setup_logging(data_folder)
    sys.excepthook = _log_unexpected_error

    store = ProjectStore(data_folder)
    loaded = store.load()  # a missing or broken file simply gives an empty project list
    theme = build_theme(platform.get_appearance())

    panel = Panel(store, theme, platform.detect_ides())
    tray = Tray(theme, store.settings.hotkey)
    panel.notify.connect(tray.notify)
    tray.clicked.connect(panel.show_or_hide)
    tray.open_requested.connect(panel.show_panel)
    tray.add_requested.connect(panel.show_panel)
    tray.add_requested.connect(panel.ask_for_folder)  # after the panel is up
    tray.settings_requested.connect(panel.show_panel)  # C9 adds the Settings screen
    tray.quit_requested.connect(app.quit)
    answer_second_copies(server, panel.show_panel)
    tray.show()
    if loaded.was_broken:
        tray.notify(COPY["n_data_broken"])
    log.info("NavDeck started: %d project(s), data in %s", len(store.projects), data_folder)

    code = app.exec()  # runs the event loop; returns only on "Quit NavDeck"
    tray.hide()  # otherwise Windows keeps a dead icon until the mouse moves over it
    log.info("NavDeck quit")
    return code
