"""The data shapes NavDeck works with: projects, settings, IDEs and the Windows look.

These are plain dataclasses (no Qt, no file code). The defaults match docs/data_model.md.
The project store (stage C2) saves and loads them; the UI (later stages) only shows them.
"""

import os
from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

# --- Labels (R08) -------------------------------------------------------------------------------
# Labels are stored in the data file as these exact words. To add a label later, add a constant
# here and one line in LABEL_NAMES.
LABEL_LIVE = "live"
LABEL_IN_PROGRESS = "in_progress"
LABEL_COMPLETED = "completed"

# Stored word -> the text shown in the UI. Its keys are also the list of valid labels.
LABEL_NAMES = {
    LABEL_LIVE: "Live",
    LABEL_IN_PROGRESS: "In Progress",
    LABEL_COMPLETED: "Completed",
}

# The hotkey a fresh install starts with (R18).
DEFAULT_HOTKEY = "Ctrl+Alt+P"


def make_ide_id(exe_path: str) -> str:
    """Return the IDE id for an .exe path: absolute and lower case on Windows (data_model §3)."""
    return os.path.normcase(os.path.abspath(exe_path))


def _new_id() -> str:
    """Make a fresh project id: a random uuid4 as 32 hex characters, never shown to the user."""
    return uuid4().hex


def _now() -> str:
    """Return the current local time as text like "2026-12-05T10:15:00" (ISO 8601)."""
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class Project:
    """One project folder shown as a tile."""

    name: str  # folder name when added; NavDeck never changes it
    path: str  # absolute folder path, as chosen
    # default_factory calls the function for every new Project, so each gets its own id and time.
    id: str = field(default_factory=_new_id)
    pinned: bool = False
    label: str | None = None  # one of the LABEL_* words, or None for "No label"
    saved_ide: str | None = None  # an IDE id; None = use the default IDE
    added_at: str = field(default_factory=_now)


@dataclass
class Settings:
    """The user's settings (R16-R18)."""

    start_with_windows: bool = True
    default_ide: str | None = None  # an IDE id; None = none chosen or skipped
    hotkey: str = DEFAULT_HOTKEY
    notified_update: str | None = None  # last version announced, so we don't repeat it


@dataclass
class CustomIde:
    """An IDE the user picked with "Browse for IDE..." (the only IDEs that are stored)."""

    exe_path: str  # absolute path to the .exe; also its IDE id
    name: str  # file name without ".exe", e.g. "notepad++"


@dataclass
class IdeInfo:
    """Any IDE NavDeck can launch, found on the PC or added by the user. Never saved to the file."""

    id: str  # the exe path, normalised (lower case on Windows)
    name: str  # shown to the user, e.g. "IntelliJ IDEA Ultimate 2026.2"
    kind: str  # "vscode", "cursor", "intellij", "pycharm", "android_studio" or "custom"
    exe_path: str
    version: str = ""  # may be empty


@dataclass
class Appearance:
    """What Windows currently looks like. The defaults are the safe "nothing known" look."""

    accent: str | None = None  # accent colour as "#rrggbb"; None if unknown
    accent_on_taskbar: bool = False  # "Show accent colour on Start and taskbar"
    dark_mode: bool = False
    transparency: bool = False  # Windows "Transparency effects"
    high_contrast: bool = False
    animations: bool = True  # Windows "Show animations"
    # Windows' own colours while High Contrast is on, as "#rrggbb" under the keys "window",
    # "window_text", "gray_text", "highlight" and "highlight_text"; None when not known.
    contrast_colors: dict[str, str] | None = None
