"""IDEs: naming the IDEs Windows has, the ordered IDE list, choosing the IDE for a project, the
launch command, and launching.

Pure Python (no Qt). The rules come from docs/requirements.md R10-R12 and docs/architecture.md §9.
The notice texts live in docs/product_design_system.md §9; this module only returns their keys.
"""

import logging
import os
import re
import subprocess
from pathlib import PureWindowsPath

from navdeck.models import CustomIde, IdeInfo, Project, Settings, make_ide_id

log = logging.getLogger(__name__)

# The fixed order IDEs are listed and chosen in (R10, R12). "custom" always comes last.
KIND_ORDER = ["vscode", "cursor", "intellij", "pycharm", "android_studio", "custom"]

# These two start a new window only when told to (R11). The other IDEs open each folder in its
# own window by themselves. The exe names cover a VS Code or Cursor added with "Browse for IDE...",
# which is of kind "custom".
NEW_WINDOW_KINDS = {"vscode", "cursor"}
NEW_WINDOW_EXES = {"code.exe", "cursor.exe"}

# Notice keys returned by choose_ide(); the texts are in the design system, section 9.
NOTICE_SAVED_IDE_MISSING = "n_saved_ide_missing"
NOTICE_DEFAULT_IDE_MISSING = "n_default_ide_missing"
NOTICE_NO_IDE = "n_no_ide"

# The program file of each IDE NavDeck detects, its kind, and the name shown for that kind.
# A missing IDE is no longer in the list, so "was not found" notices also name it from here.
_KINDS_BY_EXE = {
    "code.exe": "vscode",
    "cursor.exe": "cursor",
    "idea64.exe": "intellij",
    "pycharm64.exe": "pycharm",
    "studio64.exe": "android_studio",
}
_PRODUCT_NAMES = {
    "vscode": "VS Code",
    "cursor": "Cursor",
    "intellij": "IntelliJ IDEA",
    "pycharm": "PyCharm",
    "android_studio": "Android Studio",
}
# Where the program sits inside each IDE's install folder (the folder Windows' list may give).
_EXE_IN_FOLDER = {
    "vscode": "Code.exe",
    "cursor": "Cursor.exe",
    "intellij": r"bin\idea64.exe",
    "pycharm": r"bin\pycharm64.exe",
    "android_studio": r"bin\studio64.exe",
}
# Words in Windows' list that name each IDE ("Microsoft Visual Studio Code (User)", ...).
_LISTED_AS = {
    "vscode": "visual studio code",
    "cursor": "cursor",
    "intellij": "intellij idea",
    "pycharm": "pycharm",
    "android_studio": "android studio",
}
_EDITIONS = ["Community", "Ultimate", "Professional"]
# A JetBrains-style version: a year, then one or two numbers ("2026.2", "2026.2.1").
_YEAR_VERSION = re.compile(r"\b20\d\d\.\d+(?:\.\d+)?\b")


def _version_key(ide: IdeInfo) -> tuple[int, ...]:
    """Turn a version like "2026.2" into (2026, 2) so versions compare as numbers, not text."""
    return tuple(int(part) for part in re.findall(r"\d+", ide.version))


def build_ide_list(detected: list[IdeInfo], custom: list[CustomIde]) -> list[IdeInfo]:
    """Return every IDE in the fixed order, newest version first within a kind (R10, R12)."""
    # Python's sort keeps equal items in their old order, so sorting by version first and by
    # kind second gives "kind order, newest first inside each kind".
    ides = sorted(detected, key=_version_key, reverse=True)
    ides.sort(key=lambda ide: KIND_ORDER.index(ide.kind))

    detected_ids = {ide.id for ide in detected}
    for item in custom:
        ide_id = make_ide_id(item.exe_path)
        if ide_id not in detected_ids:  # browsing to an IDE NavDeck already found adds nothing
            ides.append(IdeInfo(ide_id, item.name, "custom", item.exe_path))
    return ides


def usable_ides(detected: list[IdeInfo], custom: list[CustomIde]) -> list[IdeInfo]:
    """Return build_ide_list() without the IDEs whose .exe is no longer there (R12)."""
    return [ide for ide in build_ide_list(detected, custom) if os.path.isfile(ide.exe_path)]


def ide_name_from_id(ide_id: str) -> str:
    """Return a short name for an IDE id, used in "was not found" notices when it is not listed."""
    file_name = PureWindowsPath(ide_id).name.lower()
    kind = _KINDS_BY_EXE.get(file_name)
    return _PRODUCT_NAMES[kind] if kind else PureWindowsPath(file_name).stem


# --- Naming what detection found (R12) ------------------------------------------------------
# platform_support/windows.py reads Windows (registry, folders); these helpers only turn the text
# it read into IdeInfo, so they can be tested with sample data on any computer.


def exe_from_uninstall_entry(display_name: str, display_icon: str, install_location: str) -> str:
    """Return the IDE program an entry of Windows' installed-programs list points to, or "".

    The entry's icon is usually the program itself ("C:\\...\\Code.exe,0"); if it isn't, the
    program is looked for in the install folder of the IDE the entry's name mentions.
    """
    icon = re.sub(r",\s*-?\d+$", "", display_icon.strip()).strip('"')  # drop ",0" and quotes
    if PureWindowsPath(icon).name.lower() in _KINDS_BY_EXE:
        return icon
    if install_location:
        for kind, words in _LISTED_AS.items():
            if words in display_name.lower():
                return str(PureWindowsPath(install_location.strip('"'), _EXE_IN_FOLDER[kind]))
    return ""


def make_detected_ide(exe_path: str, label: str, version: str) -> IdeInfo | None:
    """Turn one find into an IdeInfo, or None if the program isn't an IDE NavDeck knows.

    `label` is the text Windows' list or the install folder gives ("PyCharm Community Edition
    2023.2", "IntelliJ IDEA Ultimate"); `version` is the version written beside it, if any.
    """
    kind = _KINDS_BY_EXE.get(PureWindowsPath(exe_path).name.lower())
    if kind is None:
        return None
    product = _PRODUCT_NAMES[kind]
    if kind in ("vscode", "cursor"):
        # They update themselves in place, so there is only one of each; the version just sorts.
        return IdeInfo(make_ide_id(exe_path), product, kind, exe_path, version)
    # JetBrains IDEs (Android Studio too) can be installed side by side, so the name shows the
    # edition and version, as JetBrains writes them, e.g. "IntelliJ IDEA Community 2025.2".
    found = _YEAR_VERSION.search(label) or _YEAR_VERSION.search(version)
    year_version = found.group() if found else ""
    edition = next((word for word in _EDITIONS if word.lower() in label.lower()), "")
    name = " ".join(part for part in [product, edition, year_version] if part)
    return IdeInfo(make_ide_id(exe_path), name, kind, exe_path, year_version)


def remove_duplicates(ides: list[IdeInfo]) -> list[IdeInfo]:
    """Keep one IdeInfo per program. The same .exe is often found several times (both registry
    views, an old entry left by an update, a known folder); the newest version wins."""
    unique: dict[str, IdeInfo] = {}
    for ide in sorted(ides, key=_version_key, reverse=True):
        unique.setdefault(ide.id, ide)  # the first (newest) one stays
    return list(unique.values())


def choose_ide(
    project: Project, settings: Settings, ides: list[IdeInfo]
) -> tuple[IdeInfo | None, str | None]:
    """Pick the IDE for a project. Returns (ide, notice key); the key is None when all is normal.

    `ides` must be in the order build_ide_list() returns. Fallbacks (R10): saved IDE -> default IDE
    -> first IDE in the list -> nothing.
    """
    if not ides:
        return None, NOTICE_NO_IDE

    by_id = {ide.id: ide for ide in ides}
    saved = by_id.get(project.saved_ide)
    if saved:
        return saved, None

    default = by_id.get(settings.default_ide)
    if settings.default_ide is not None and default is None:
        # The default was chosen but is gone. This also covers a saved IDE that is gone too.
        return ides[0], NOTICE_DEFAULT_IDE_MISSING

    # No default chosen at all (e.g. after "Reset all settings") quietly means the first IDE.
    chosen = default or ides[0]
    if project.saved_ide is not None:
        return chosen, NOTICE_SAVED_IDE_MISSING
    return chosen, None


def build_command(ide: IdeInfo, folder: str) -> list[str]:
    """Return the exact command that opens the folder in the IDE (R11), as a list of arguments."""
    exe_name = PureWindowsPath(ide.exe_path).name.lower()
    if ide.kind in NEW_WINDOW_KINDS or exe_name in NEW_WINDOW_EXES:
        return [ide.exe_path, "--new-window", folder]
    return [ide.exe_path, folder]


def launch(ide: IdeInfo, folder: str) -> bool:
    """Start the IDE on the folder without waiting for it. Returns False if it cannot start."""
    command = build_command(ide, folder)
    try:
        # A list with no shell means spaces or odd characters in a path can't break the command.
        # DEVNULL for the three standard streams: NavDeck has no console when installed, and
        # Windows can refuse to start a program that inherits streams that don't exist.
        subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError as error:  # the .exe is missing, not allowed to run, or not a real program
        log.warning("could not start %s: %s", ide.exe_path, error)
        return False
    log.info("opening %s with %s", folder, ide.exe_path)
    return True
