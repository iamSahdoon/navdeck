"""The Windows platform: everything that needs Windows itself (registry, Windows API calls).

This is the only file allowed to import winreg and ctypes. It finds the IDEs (W1), registers the
global hotkey, starts NavDeck with Windows, opens File Explorer (W2), reads Windows' look and gives
the panel Windows' blur and square corners (W3). Contract: base.py.
"""

import ctypes
import glob
import json
import logging
import os
import sys
import winreg
from collections.abc import Callable
from ctypes import wintypes
from pathlib import Path

from PySide6.QtCore import QAbstractNativeEventFilter, QCoreApplication

from navdeck import ide_launcher
from navdeck.hotkey import windows_codes
from navdeck.models import Appearance, IdeInfo

log = logging.getLogger(__name__)

# user32.dll holds Windows' hotkey functions. Our own copy of it (not ctypes.windll.user32, which
# every module shares), with argument types, so ctypes passes the right kind of numbers.
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
_user32.RegisterHotKey.restype = wintypes.BOOL
_user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
_user32.UnregisterHotKey.restype = wintypes.BOOL
_user32.SystemParametersInfoW.argtypes = [
    wintypes.UINT,
    wintypes.UINT,
    ctypes.c_void_p,
    wintypes.UINT,
]
_user32.SystemParametersInfoW.restype = wintypes.BOOL
_user32.GetSysColor.argtypes = [ctypes.c_int]
_user32.GetSysColor.restype = wintypes.DWORD

_WM_HOTKEY = 0x0312  # the message Windows sends when a registered hotkey is pressed
_MOD_NOREPEAT = 0x4000  # holding the keys down sends one message, not a stream of them
_HOTKEY_ID = 1  # NavDeck has one hotkey, so one fixed id is enough

# Start with Windows: the current user's start-up list (no admin rights needed) and our value.
_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_RUN_VALUE = "NavDeck"

# Windows' look (design system §2): the "Colors" page of Settings writes these values.
_PERSONALIZE_KEY = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
_SPI_GETHIGHCONTRAST = 0x0042
_SPI_GETCLIENTAREAANIMATION = 0x1042  # "Show animations in Windows"
_HCF_HIGHCONTRASTON = 0x1
# GetSysColor numbers of the colours a High Contrast theme defines.
_SYSTEM_COLORS = {
    "window": 5,  # COLOR_WINDOW
    "window_text": 8,  # COLOR_WINDOWTEXT
    "highlight": 13,  # COLOR_HIGHLIGHT
    "highlight_text": 14,  # COLOR_HIGHLIGHTTEXT
    "gray_text": 17,  # COLOR_GRAYTEXT
}

# Blur and corners. SetWindowCompositionAttribute is the call Windows' own shell uses for blur;
# it isn't documented, so every step checks for failure and the panel can draw solid. Plain blur
# (not acrylic) shows a little of what is behind the panel (decided 2026-12-18, C10).
_WCA_ACCENT_POLICY = 19
_ACCENT_DISABLED = 0
_ACCENT_ENABLE_BLURBEHIND = 3
_DWMWA_WINDOW_CORNER_PREFERENCE = 33  # Windows 11 only
_DWMWCP_DONOTROUND = 1
_WINDOWS_11_BUILD = 22000


class _HighContrast(ctypes.Structure):
    """Windows' HIGHCONTRASTW structure: whether High Contrast is on."""

    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwFlags", wintypes.DWORD),
        ("lpszDefaultScheme", wintypes.LPWSTR),
    ]


class _AccentPolicy(ctypes.Structure):
    """Windows' ACCENT_POLICY structure: which effect to draw behind a window."""

    _fields_ = [
        ("AccentState", ctypes.c_int),
        ("AccentFlags", ctypes.c_int),
        ("GradientColor", wintypes.DWORD),
        ("AnimationId", ctypes.c_int),
    ]


class _CompositionData(ctypes.Structure):
    """Windows' WINDOWCOMPOSITIONATTRIBDATA structure: one setting and where its value is."""

    _fields_ = [
        ("Attribute", ctypes.c_int),
        ("Data", ctypes.c_void_p),
        ("SizeOfData", ctypes.c_size_t),
    ]


# Undocumented, so a Windows without it is handled: None, and the panel draws solid.
_set_composition = getattr(_user32, "SetWindowCompositionAttribute", None)
if _set_composition is not None:
    _set_composition.argtypes = [wintypes.HWND, ctypes.POINTER(_CompositionData)]
    _set_composition.restype = wintypes.BOOL
_dwmapi = ctypes.WinDLL("dwmapi")  # the Desktop Window Manager: draws every window's frame
_dwmapi.DwmSetWindowAttribute.argtypes = [
    wintypes.HWND,
    wintypes.DWORD,
    ctypes.c_void_p,
    wintypes.DWORD,
]
_dwmapi.DwmSetWindowAttribute.restype = ctypes.c_long  # HRESULT: 0 = worked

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
    """Read Windows' look now (R19). The accent colour is left as None: app.py takes it from
    Qt's palette. A value Windows hasn't written yet counts as Windows' default."""
    dark_mode = _read_personalize("SystemUsesLightTheme", 0) == 0  # Windows 10's default: dark
    high_contrast = _high_contrast_on()
    return Appearance(
        accent=None,
        # Windows shows the accent on Start and the taskbar only in dark mode, even if the
        # value was left on when the user switched to light mode.
        accent_on_taskbar=dark_mode and _read_personalize("ColorPrevalence", 0) == 1,
        dark_mode=dark_mode,
        transparency=_read_personalize("EnableTransparency", 1) == 1,
        high_contrast=high_contrast,
        animations=_animations_on(),
        contrast_colors=_system_colors() if high_contrast else None,
    )


def _read_personalize(value_name: str, default: int) -> int:
    """One number from the Personalize registry key, or `default` if it isn't there."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _PERSONALIZE_KEY) as key:
            value, _value_type = winreg.QueryValueEx(key, value_name)
    except OSError:
        return default
    return value if isinstance(value, int) else default


def _high_contrast_on() -> bool:
    """Whether a High Contrast theme is on."""
    info = _HighContrast()
    info.cbSize = ctypes.sizeof(_HighContrast)
    if not _user32.SystemParametersInfoW(_SPI_GETHIGHCONTRAST, info.cbSize, ctypes.byref(info), 0):
        return False
    return bool(info.dwFlags & _HCF_HIGHCONTRASTON)


def _animations_on() -> bool:
    """Whether "Show animations in Windows" is on (on if Windows can't say)."""
    enabled = wintypes.BOOL(True)
    _user32.SystemParametersInfoW(_SPI_GETCLIENTAREAANIMATION, 0, ctypes.byref(enabled), 0)
    return bool(enabled.value)


def _system_colors() -> dict[str, str]:
    """The current theme's system colours as "#RRGGBB" (the High Contrast colours, R19)."""
    colors = {}
    for name, number in _SYSTEM_COLORS.items():
        value = _user32.GetSysColor(number)  # 0x00BBGGRR: blue in the high byte
        red, green, blue = value & 0xFF, (value >> 8) & 0xFF, (value >> 16) & 0xFF
        colors[name] = f"#{red:02X}{green:02X}{blue:02X}"
    return colors


def apply_window_material(hwnd: int, translucent: bool) -> bool:
    """Square corners, and Windows' blur behind the window when `translucent` (R19).

    Returns True only if the blur is now on; False (any failure, or not translucent) means the
    panel must draw its surface solid.
    """
    if sys.getwindowsversion().build >= _WINDOWS_11_BUILD:
        _square_corners(hwnd)
    state = _ACCENT_ENABLE_BLURBEHIND if translucent else _ACCENT_DISABLED
    policy = _AccentPolicy(state, 0, 0, 0)  # no tint of its own: the panel paints the surface
    data = _CompositionData(
        _WCA_ACCENT_POLICY,
        ctypes.cast(ctypes.byref(policy), ctypes.c_void_p),
        ctypes.sizeof(policy),
    )
    worked = _set_composition is not None and bool(_set_composition(hwnd, ctypes.byref(data)))
    if translucent and not worked:
        log.warning("window blur is not available; the panel is drawn solid")
    return translucent and worked


def _square_corners(hwnd: int) -> None:
    """Ask Windows 11 not to round the window's corners (design: square everywhere)."""
    preference = ctypes.c_int(_DWMWCP_DONOTROUND)
    result = _dwmapi.DwmSetWindowAttribute(
        hwnd,
        _DWMWA_WINDOW_CORNER_PREFERENCE,
        ctypes.byref(preference),
        ctypes.sizeof(preference),
    )
    if result != 0:  # not S_OK; the corners just stay as Windows draws them
        log.info("square corners not applied (Windows error %#x)", result & 0xFFFFFFFF)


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
