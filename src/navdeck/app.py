"""Start-up and wiring for NavDeck: a tray app with one panel (architecture §8).

It makes sure only one copy runs, sets up logging, loads your projects, connects the tray
icon to the panel and registers the global hotkey. On the very first start it shows the IDE
picker. It reads Windows' look and gives the panel and the tray a new theme when it changes,
and starts the daily check for a newer release.
"""

import getpass
import logging
import signal
import sys
import tempfile
from collections.abc import Callable
from dataclasses import replace
from logging.handlers import RotatingFileHandler
from pathlib import Path

from PySide6.QtCore import QLockFile
from PySide6.QtGui import QGuiApplication, QIcon, QPalette
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication

from navdeck import platform_support as platform
from navdeck.panel import Panel
from navdeck.project_store import ProjectStore, get_data_folder
from navdeck.theme import build_theme
from navdeck.tray import APP_ICON, COPY, Tray
from navdeck.update_check import UpdateChecker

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


def apply_start_with_windows(enabled: bool) -> None:
    """Make Windows' start-up list match the setting. Only the installed NavDeck.exe can be in
    it; when running from source nothing is written (the platform layer logs that)."""
    exe_path = Path(sys.executable) if getattr(sys, "frozen", False) else None
    platform.set_start_with_windows(enabled, exe_path)


def switch_hotkey(new: str, old: str, on_pressed: Callable[[], None]) -> bool:
    """Register a new global hotkey (R18). If another app has it, register the old one again so
    it keeps working, and return False."""
    if platform.start_hotkey(new, on_pressed):
        return True
    platform.start_hotkey(old, on_pressed)
    return False


def current_theme() -> dict:
    """Windows' look right now as a theme: the platform's settings plus the accent colour,
    which Qt reads from Windows (architecture §8, step 8)."""
    accent = QGuiApplication.palette().color(QPalette.ColorRole.Accent)
    appearance = replace(
        platform.get_appearance(), accent=accent.name() if accent.isValid() else None
    )
    return build_theme(appearance)


def update_look(panel: Panel, tray: Tray) -> None:
    """Windows' look may have changed (R19): re-colour the panel and the tray if it really did.
    Windows often announces one change several times, so an unchanged look costs nothing."""
    theme = current_theme()
    if theme == panel.theme:
        return
    log.info("Windows' look changed: %s surface", theme["mode"])
    panel.apply_theme(theme)
    tray.apply_theme(theme)


def announce_update(version: str, store: ProjectStore, panel: Panel, tray: Tray) -> None:
    """A newer NavDeck exists (R26): show the Settings line, and notify once per version."""
    panel.settings_view.show_update(version)
    if store.settings.notified_update != version:  # not again for a version already announced
        store.set_notified_update(version)
        tray.notify(COPY["n_update"].format(version=version))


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
    theme = current_theme()

    tray = Tray(theme, store.settings.hotkey)

    def change_hotkey(hotkey: str) -> bool:
        """Settings asks to use a new hotkey: False when another app has it (the old one stays)."""
        if not switch_hotkey(hotkey, store.settings.hotkey, panel.toggle):
            return False
        tray.set_hotkey(hotkey)
        return True

    panel = Panel(store, theme, platform.detect_ides(), change_hotkey)
    panel.notify.connect(tray.notify)
    panel.look_changed.connect(lambda: update_look(panel, tray))
    tray.clicked.connect(panel.show_or_hide)
    tray.open_requested.connect(panel.show_panel)
    tray.add_requested.connect(panel.show_panel)
    tray.add_requested.connect(panel.ask_for_folder)  # after the panel is up
    tray.settings_requested.connect(panel.show_settings)
    panel.settings_view.start_with_windows_changed.connect(apply_start_with_windows)
    tray.quit_requested.connect(app.quit)
    answer_second_copies(server, panel.show_panel)
    tray.show()
    if not platform.start_hotkey(store.settings.hotkey, panel.toggle):  # R04: one notice a start
        hotkey_taken = COPY["n_hotkey_taken"].format(hotkey=store.settings.hotkey)
        tray.notify(hotkey_taken, click_opens_settings=True)
    if loaded.was_broken:
        tray.notify(COPY["n_data_broken"])
    if loaded.first_launch:
        # R20: the picker comes first; the hint and Start with Windows follow its Continue/Skip.
        def finish_first_launch() -> None:
            apply_start_with_windows(store.settings.start_with_windows)
            tray.notify(COPY["n_first_launch"].format(hotkey=store.settings.hotkey))

        panel.first_launch_done.connect(finish_first_launch)
        panel.show_ide_picker()
        panel.show_panel()
    else:
        apply_start_with_windows(store.settings.start_with_windows)  # registry matches the setting
    checker = UpdateChecker()
    checker.update_available.connect(lambda version: announce_update(version, store, panel, tray))
    checker.start()
    log.info("NavDeck started: %d project(s), data in %s", len(store.projects), data_folder)

    code = app.exec()  # runs the event loop; returns only on "Quit NavDeck"
    platform.stop_hotkey()
    tray.hide()  # otherwise Windows keeps a dead icon until the mouse moves over it
    log.info("NavDeck quit")
    return code
