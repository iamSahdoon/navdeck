"""IDEs: the ordered IDE list, choosing the IDE for a project, the launch command, and launching.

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

# A missing IDE is no longer in the list, so its name comes from its exe file name.
_NAMES_BY_EXE = {
    "code.exe": "VS Code",
    "cursor.exe": "Cursor",
    "idea64.exe": "IntelliJ IDEA",
    "pycharm64.exe": "PyCharm",
    "studio64.exe": "Android Studio",
}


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
    return _NAMES_BY_EXE.get(file_name, PureWindowsPath(file_name).stem)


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
