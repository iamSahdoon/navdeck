"""The safe fallback platform, used on any system that isn't Windows.

Every function answers "nothing found" or a default and never crashes, so NavDeck still starts
(and tests can run anywhere). The contract is described in base.py.
"""

import logging
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices

from navdeck.models import Appearance, IdeInfo

log = logging.getLogger(__name__)


def detect_ides() -> list[IdeInfo]:
    """Return no IDEs: detecting them is only possible on Windows."""
    return []


def get_appearance() -> Appearance:
    """Return the "nothing known" look; the theme turns it into the light fallback surface."""
    return Appearance(
        accent=None,
        accent_on_taskbar=False,
        dark_mode=False,
        transparency=False,
        high_contrast=False,
        animations=True,
    )


def apply_window_material(hwnd: int, translucent: bool) -> bool:
    """Return False: there is no acrylic here, so the panel draws a solid background."""
    return False


def start_hotkey(hotkey: str, on_pressed: Callable[[], None]) -> bool:
    """Return False: a system-wide hotkey isn't available here."""
    return False


def stop_hotkey() -> None:
    """Do nothing: no hotkey was ever registered."""


def set_start_with_windows(enabled: bool, exe_path: Path | None) -> None:
    """Do nothing except log it: starting with the system is only supported on Windows."""
    log.info("Start with Windows is not supported on this system; skipped")


def open_in_file_manager(folder: Path) -> None:
    """Open the folder with the system's default file manager, through Qt."""
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))
