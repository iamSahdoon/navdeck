"""The Windows platform: everything that needs Windows itself (registry, Windows API calls).

This is the only file allowed to import winreg and ctypes. IDE detection is real (W1); the other
functions are still stubs: they log "not implemented yet" and give the same answer as
unsupported.py, so the app already runs. Stages W2-W3 replace them. Contract: base.py.
"""

import glob
import json
import logging
import os
import winreg
from collections.abc import Callable
from pathlib import Path

from navdeck import ide_launcher
from navdeck.models import Appearance, IdeInfo
from navdeck.platform_support import unsupported

log = logging.getLogger(__name__)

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
