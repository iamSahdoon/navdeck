"""The platform contract: every function a platform module (windows.py, unsupported.py) must have.

This file is documentation that Python can check. Each function below is a stub that only
describes its inputs, output and behaviour (docs/architecture.md §5). The real code lives in
windows.py and unsupported.py; tests/test_platform_contract.py checks that both define every name
in CONTRACT_FUNCTIONS with the same inputs.
"""

from collections.abc import Callable
from pathlib import Path

from navdeck.models import Appearance, IdeInfo

# The names every platform module must define.
CONTRACT_FUNCTIONS = [
    "detect_ides",
    "get_appearance",
    "apply_window_material",
    "start_hotkey",
    "stop_hotkey",
    "set_start_with_windows",
    "open_in_file_manager",
]


def detect_ides() -> list[IdeInfo]:
    """Find the installed IDEs (VS Code, Cursor, IntelliJ IDEA, PyCharm, Android Studio).

    Returns every version and edition found whose .exe exists; an empty list if none.
    """
    raise NotImplementedError


def get_appearance() -> Appearance:
    """Read how Windows looks now: accent on taskbar, dark mode, transparency, contrast, motion.

    The accent colour itself is left as None; app.py fills it in from Qt's palette.
    """
    raise NotImplementedError


def apply_window_material(hwnd: int, translucent: bool) -> bool:
    """Give the window square corners and, if translucent is True, Windows' acrylic background.

    hwnd is the window's native id. Returns True only if acrylic is now on; any failure
    returns False, and the panel then draws a solid background.
    """
    raise NotImplementedError


def start_hotkey(hotkey: str, on_pressed: Callable[[], None]) -> bool:
    """Register a system-wide hotkey such as "Ctrl+Alt+P"; call on_pressed each time it's pressed.

    Returns False if the hotkey is taken by another program or registering failed.
    """
    raise NotImplementedError


def stop_hotkey() -> None:
    """Unregister the hotkey started by start_hotkey(). Safe to call when none is registered."""
    raise NotImplementedError


def set_start_with_windows(enabled: bool, exe_path: Path | None) -> None:
    """Turn "start NavDeck when Windows starts" on or off.

    exe_path is NavDeck.exe's location, or None when running from source (then nothing is
    written and a log line says it was skipped).
    """
    raise NotImplementedError


def open_in_file_manager(folder: Path) -> None:
    """Open the folder in the system's file manager (File Explorer on Windows)."""
    raise NotImplementedError
