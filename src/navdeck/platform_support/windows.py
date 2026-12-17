"""The Windows platform: everything that needs Windows itself (registry, Windows API calls).

This is the only file allowed to import winreg and ctypes. IDE detection (W1), the global hotkey,
start with Windows and File Explorer (W2) are real; the look (get_appearance,
apply_window_material) is still a stub that logs "not implemented yet" and gives the same answer
as unsupported.py, until W3. Contract: base.py.
"""

import ctypes
import glob
import json
import logging
import os
import winreg
from collections.abc import Callable
from ctypes import wintypes
from pathlib import Path

from PySide6.QtCore import QAbstractNativeEventFilter, QCoreApplication

from navdeck import ide_launcher
from navdeck.hotkey import windows_codes
from navdeck.models import Appearance, IdeInfo
from navdeck.platform_support import unsupported

log = logging.getLogger(__name__)

# user32.dll holds Windows' hotkey functions. Our own copy of it (not ctypes.windll.user32, which
# every module shares), with argument types, so ctypes passes the right kind of numbers.
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
_user32.RegisterHotKey.restype = wintypes.BOOL
_user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
_user32.UnregisterHotKey.restype = wintypes.BOOL

_WM_HOTKEY = 0x0312  # the message Windows sends when a registered hotkey is pressed
_MOD_NOREPEAT = 0x4000  # holding the keys down sends one message, not a stream of them
_HOTKEY_ID = 1  # NavDeck has one hotkey, so one fixed id is enough

# Start with Windows: the current user's start-up list (no admin rights needed) and our value.
_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_RUN_VALUE = "NavDeck"

# Windows' installed-programs list ("Apps & features"), one sub-key per program.
_UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
# Programs installed for this user (HKCU) or for everyone (HKLM); 64-bit programs and 32-bit
# ones have separate lists, so each place is read in both views.
_UNINSTALL_PLACES = [
    (winreg.HKEY_CURRENT_USER, winreg.KEY_WOW64_64KEY),
    (winreg.HKEY_CURRENT_USER, winreg.KEY_WOW64_32KEY),
    (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_64KEY),
    (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY),
]


def _not_implemented_yet(name: str) -> None:
    """Log that a Windows function is still a stub, so its effect isn't silently missing."""
    log.info("%s: not implemented yet on Windows; using the fallback", name)


def detect_ides() -> list[IdeInfo]:
    """Find the installed IDEs, every version and edition whose .exe exists (R12)."""
    found = _found_in_uninstall_list() + _found_in_known_folders()
    ides = [ide_launcher.make_detected_ide(exe, label, version) for exe, label, version in found]
    ides = [ide for ide in ides if ide is not None and os.path.isfile(ide.exe_path)]
    ides = ide_launcher.remove_duplicates(ides)
    log.info("found %d IDE(s): %s", len(ides), ", ".join(ide.name for ide in ides) or "none")
    return ides


def _found_in_uninstall_list() -> list[tuple[str, str, str]]:
    """Read Windows' installed-programs list. Returns (exe path, name, version) for every entry
    that points to an IDE program (whether the file still exists is checked later)."""
    found = []
    for hive, view in _UNINSTALL_PLACES:
        try:
            uninstall = winreg.OpenKey(hive, _UNINSTALL_KEY, 0, winreg.KEY_READ | view)
        except OSError:  # this list doesn't exist on this PC
            continue
        with uninstall:
            for index in range(winreg.QueryInfoKey(uninstall)[0]):  # [0] = number of sub-keys
                try:
                    sub_key = winreg.EnumKey(uninstall, index)
                    with winreg.OpenKey(uninstall, sub_key, 0, winreg.KEY_READ | view) as entry:
                        name = _read_text(entry, "DisplayName")
                        version = _read_text(entry, "DisplayVersion")
                        icon = _read_text(entry, "DisplayIcon")
                        location = _read_text(entry, "InstallLocation")
                except OSError:  # removed while we read, or not allowed to read: skip it
                    continue
                exe = ide_launcher.exe_from_uninstall_entry(name, icon, location)
                if exe:
                    found.append((exe, name, version))
    return found


def _read_text(key, value_name: str) -> str:
    """One text value of a registry key, with %VARIABLES% filled in; "" if it isn't there."""
    try:
        value, _value_type = winreg.QueryValueEx(key, value_name)
    except OSError:
        return ""
    return os.path.expandvars(value) if isinstance(value, str) else ""


def _found_in_known_folders() -> list[tuple[str, str, str]]:
    """Look where IDEs are usually installed, for installs Windows' list doesn't have (JetBrains
    Toolbox, copied folders). Returns (exe path, install folder name, version)."""
    local = os.environ.get("LOCALAPPDATA", "")
    program_files = os.environ.get("ProgramFiles", "")
    patterns = []
    if local:
        local = glob.escape(local)  # a "[" in a user name must not count as a glob pattern
        patterns += [
            os.path.join(local, "Programs", "Microsoft VS Code", "Code.exe"),
            os.path.join(local, "Programs", "cursor", "Cursor.exe"),
            os.path.join(local, "Programs", "*", "bin", "*64.exe"),  # JetBrains Toolbox
        ]
    if program_files:
        program_files = glob.escape(program_files)
        patterns += [
            os.path.join(program_files, "JetBrains", "*", "bin", "*64.exe"),
            os.path.join(program_files, "Android", "Android Studio", "bin", "studio64.exe"),
        ]
    found = []
    for pattern in patterns:
        for exe in glob.glob(pattern):
            folder = Path(exe).parent
            if folder.name.lower() == "bin":  # JetBrains layout: <install folder>\bin\<exe>
                folder = folder.parent
            found.append((exe, folder.name, _product_version(folder)))
    return found


def _product_version(install_folder: Path) -> str:
    """JetBrains IDEs and Android Studio write their version in product-info.json; "" if none."""
    try:
        info = json.loads((install_folder / "product-info.json").read_text(encoding="utf-8"))
        return str(info.get("version", ""))
    except OSError, ValueError, AttributeError:  # no file, broken JSON, or not an object
        return ""


def get_appearance() -> Appearance:
    """Read Windows' look. Stub until W3: returns the "nothing known" look."""
    _not_implemented_yet("get_appearance")
    return unsupported.get_appearance()


def apply_window_material(hwnd: int, translucent: bool) -> bool:
    """Square corners and acrylic. Stub until W3: returns False (solid background)."""
    _not_implemented_yet("apply_window_material")
    return unsupported.apply_window_material(hwnd, translucent)


class _HotkeyFilter(QAbstractNativeEventFilter):
    """Looks at every Windows message Qt's event loop receives and spots our hotkey."""

    def __init__(self, on_pressed: Callable[[], None]):
        """Remember what to call when the hotkey is pressed."""
        super().__init__()
        self.on_pressed = on_pressed

    def nativeEventFilter(self, event_type, message):
        """Qt calls this for each message. Returns (handled, result) as Qt expects."""
        if event_type == b"windows_generic_MSG":
            # `message` is the address of Windows' MSG structure; read it in place.
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == _WM_HOTKEY and msg.wParam == _HOTKEY_ID:
                self.on_pressed()
                return True, 0
        return False, 0


_hotkey_filter: _HotkeyFilter | None = None  # the filter of the registered hotkey, if any


def start_hotkey(hotkey: str, on_pressed: Callable[[], None]) -> bool:
    """Register the global hotkey (R04); a new one replaces the old. Returns False if the text
    isn't an allowed hotkey or another program already has it."""
    global _hotkey_filter
    stop_hotkey()
    codes = windows_codes(hotkey)
    if codes is None:
        log.warning("hotkey %r is not an allowed shortcut; not registered", hotkey)
        return False
    modifiers, key = codes
    # No window (None): Windows posts WM_HOTKEY to this thread, where Qt's event loop runs.
    if not _user32.RegisterHotKey(None, _HOTKEY_ID, modifiers | _MOD_NOREPEAT, key):
        log.warning("hotkey %s is in use (Windows error %d)", hotkey, ctypes.get_last_error())
        return False
    _hotkey_filter = _HotkeyFilter(on_pressed)
    QCoreApplication.instance().installNativeEventFilter(_hotkey_filter)
    log.info("hotkey %s registered", hotkey)
    return True


def stop_hotkey() -> None:
    """Unregister the global hotkey. Does nothing when none is registered."""
    global _hotkey_filter
    if _hotkey_filter is None:
        return
    _user32.UnregisterHotKey(None, _HOTKEY_ID)
    QCoreApplication.instance().removeNativeEventFilter(_hotkey_filter)
    _hotkey_filter = None


def set_start_with_windows(enabled: bool, exe_path: Path | None) -> None:
    """Add NavDeck to, or remove it from, the current user's start-up list (R01). Only NavDeck's
    own "NavDeck" value is written or deleted. From source (exe_path None) nothing changes."""
    if exe_path is None:
        log.info("Start with Windows: running from source, not installed; skipped")
        return
    try:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, _RUN_KEY, 0, winreg.KEY_SET_VALUE) as run:
            if enabled:
                # Quotes keep a path with spaces ("C:\Program Files\...") in one piece.
                winreg.SetValueEx(run, _RUN_VALUE, 0, winreg.REG_SZ, f'"{exe_path}"')
            else:
                try:
                    winreg.DeleteValue(run, _RUN_VALUE)
                except FileNotFoundError:  # it wasn't in the list: nothing to remove
                    pass
    except OSError:
        log.warning("Start with Windows could not be changed", exc_info=True)
        return
    log.info("Start with Windows: %s", "on" if enabled else "off")


def open_in_file_manager(folder: Path) -> None:
    """Open the folder in File Explorer (R22)."""
    try:
        os.startfile(folder)  # opens the folder the way a double-click in Windows would
    except OSError:  # gone since the menu opened, or Windows refused
        log.warning("could not open %s in File Explorer", folder, exc_info=True)
