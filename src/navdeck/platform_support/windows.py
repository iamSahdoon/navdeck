"""The Windows platform: everything that needs Windows itself (registry, Windows API calls).

This is the only file allowed to import winreg and ctypes. For now (stage C4) every function is
a stub: it logs "not implemented yet" and gives the same answer as unsupported.py, so the app
already runs. Stages W1-W3 replace the stubs with real Windows code. Contract: base.py.
"""

import logging
from collections.abc import Callable
from pathlib import Path

from navdeck.models import Appearance, IdeInfo
from navdeck.platform_support import unsupported

log = logging.getLogger(__name__)


def _not_implemented_yet(name: str) -> None:
    """Log that a Windows function is still a stub, so its effect isn't silently missing."""
    log.info("%s: not implemented yet on Windows; using the fallback", name)


def detect_ides() -> list[IdeInfo]:
    """Find installed IDEs. Stub until W1: returns no IDEs."""
    _not_implemented_yet("detect_ides")
    return unsupported.detect_ides()


def get_appearance() -> Appearance:
    """Read Windows' look. Stub until W3: returns the "nothing known" look."""
    _not_implemented_yet("get_appearance")
    return unsupported.get_appearance()


def apply_window_material(hwnd: int, translucent: bool) -> bool:
    """Square corners and acrylic. Stub until W3: returns False (solid background)."""
    _not_implemented_yet("apply_window_material")
    return unsupported.apply_window_material(hwnd, translucent)


def start_hotkey(hotkey: str, on_pressed: Callable[[], None]) -> bool:
    """Register the global hotkey. Stub until W2: returns False."""
    _not_implemented_yet("start_hotkey")
    return unsupported.start_hotkey(hotkey, on_pressed)


def stop_hotkey() -> None:
    """Unregister the global hotkey. Stub until W2: does nothing."""
    _not_implemented_yet("stop_hotkey")
    unsupported.stop_hotkey()


def set_start_with_windows(enabled: bool, exe_path: Path | None) -> None:
    """Write or delete the Run registry entry. Stub until W2: does nothing."""
    _not_implemented_yet("set_start_with_windows")
    unsupported.set_start_with_windows(enabled, exe_path)


def open_in_file_manager(folder: Path) -> None:
    """Open the folder in File Explorer. Stub until W2: opens it through Qt instead."""
    _not_implemented_yet("open_in_file_manager")
    unsupported.open_in_file_manager(folder)
