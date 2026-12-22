"""The project store: keeps NavDeck's data and applies every rule about it.

It loads and saves navdeck.json safely (docs/data_model.md §5-6), and offers one method per
change: add, remove, undo, pin, label, saved IDE, locate, settings, custom IDEs, sort, search.
Every change is saved immediately. Pure Python: no Qt, so tests are fast and simple.
"""

import json
import logging
import os
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from navdeck.hotkey import format_hotkey, parse_hotkey
from navdeck.models import (
    DEFAULT_HOTKEY,
    LABEL_NAMES,
    CustomIde,
    Project,
    Settings,
    make_ide_id,
)

log = logging.getLogger(__name__)

DATA_FILE_NAME = "navdeck.json"
TEMP_FILE_NAME = "navdeck.json.tmp"
CURRENT_VERSION = 1  # a data file with a higher version is treated as broken (data_model §6)


def get_data_folder() -> Path:
    """Return the folder for NavDeck's data: AppData when installed, dev-data/ from source."""
    if getattr(sys, "frozen", False):  # PyInstaller sets "frozen" in the installed NavDeck.exe
        local_app_data = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(local_app_data) / "NavDeck"
    return Path(__file__).resolve().parents[2] / "dev-data"  # the repository folder


@dataclass
class LoadResult:
    """What load() found: a first launch (no usable data) and/or a broken file."""

    first_launch: bool
    was_broken: bool


class ProjectStore:
    """Holds the settings, custom IDEs and projects, and saves them after every change."""

    def __init__(self, data_folder: Path):
        """Create an empty store for this data folder. Call load() next."""
        self.data_folder = data_folder
        self.file_path = data_folder / DATA_FILE_NAME
        self.settings = Settings()
        self.custom_ides: list[CustomIde] = []
        self.projects: list[Project] = []
        self.can_save = True  # False = an unreadable data file is still in the way: see save()

    # --- Loading and saving ---------------------------------------------------------------

    def load(self) -> LoadResult:
        """Read the data file. A missing file is a first launch; an unreadable one is kept aside."""
        if not self.file_path.exists():
            return LoadResult(first_launch=True, was_broken=False)
        try:
            # "utf-8-sig" also accepts the invisible mark (BOM) some editors put at the start.
            data = json.loads(self.file_path.read_text(encoding="utf-8-sig"))
        # ValueError covers bad JSON and bad UTF-8; RecursionError is JSON nested absurdly deep.
        except (OSError, ValueError, RecursionError) as error:
            self._keep_broken_file(str(error))
            return LoadResult(first_launch=True, was_broken=True)
        problem = _structure_problem(data)
        if problem is not None:
            self._keep_broken_file(problem)
            return LoadResult(first_launch=True, was_broken=True)
        self.settings = _read_settings(data.get("settings"))
        self.custom_ides = _read_custom_ides(data.get("custom_ides"))
        self.projects = _read_projects(data.get("projects"))
        return LoadResult(first_launch=False, was_broken=False)

    def save(self) -> bool:
        """Write everything to navdeck.json safely. Returns False (and logs) if it failed."""
        if not self.can_save:
            # The file there could be a good project list that another program was only holding:
            # writing now would replace it with this nearly empty one.
            log.error("not saved: the unreadable %s could not be moved aside", self.file_path)
            return False
        data = {
            "version": CURRENT_VERSION,
            "settings": asdict(self.settings),
            "custom_ides": [asdict(ide) for ide in self.custom_ides],
            "projects": [asdict(project) for project in self.projects],
        }
        text = json.dumps(data, indent=2, ensure_ascii=False)
        temp_path = self.data_folder / TEMP_FILE_NAME
        try:
            self.data_folder.mkdir(parents=True, exist_ok=True)
            # Write a temp file first and swap it in with os.replace: the real file is then
            # either the old complete one or the new complete one, never half-written.
            # Windows allows folder names with half a character in them, which UTF-8 can't write;
            # "backslashreplace" writes that half as \udXXX, which JSON reads back unchanged.
            with open(
                temp_path, "w", encoding="utf-8", errors="backslashreplace", newline="\n"
            ) as file:
                file.write(text)
                file.flush()
                os.fsync(file.fileno())  # make sure the bytes are on disk before the swap
            os.replace(temp_path, self.file_path)
        except OSError:
            log.exception("could not save %s; will try again on the next change", self.file_path)
            return False
        return True

    def _keep_broken_file(self, reason: str) -> None:
        """Rename an unreadable data file so the user keeps it, and start with empty data. If it
        can't be renamed, it stays where it is and nothing is saved over it."""
        stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
        kept_path = self.data_folder / f"navdeck.broken-{stamp}.json"
        try:
            os.replace(self.file_path, kept_path)
        except OSError:
            self.can_save = False
            kept_path = self.file_path
            log.exception("could not rename the unreadable data file; nothing will be saved")
        log.warning("data file could not be read (%s); kept as %s", reason, kept_path.name)
        self.settings, self.custom_ides, self.projects = Settings(), [], []

    # --- Projects -------------------------------------------------------------------------

    def add_project(self, path: str) -> tuple[Project, bool]:
        """Add a folder as a project. Returns (project, True), or (existing project, False)."""
        full_path = os.path.abspath(path)
        existing = self._find_by_path(full_path)
        if existing is not None:
            return existing, False
        project = Project(name=_folder_name(full_path), path=full_path)
        self.projects.append(project)
        self.save()
        return project, True

    def remove_project(self, project_id: str) -> Project | None:
        """Remove a project and return it (so Undo can restore it), or None if unknown."""
        project = self._find(project_id)
        if project is None:
            return None
        self.projects.remove(project)
        self.save()
        return project

    def restore_project(self, project: Project) -> None:
        """Put a removed project back exactly as it was (Undo). Does nothing if its folder was
        added again in the meantime: a folder is never in the list twice."""
        if self._find(project.id) is None and self._find_by_path(project.path) is None:
            self.projects.append(project)
            self.save()

    def set_pinned(self, project_id: str, pinned: bool) -> None:
        """Pin or unpin a project."""
        project = self._find(project_id)
        if project is not None:
            project.pinned = pinned
            self.save()

    def set_label(self, project_id: str, label: str | None) -> None:
        """Set a project's label (one of the LABEL_* words) or None for no label."""
        if label is not None and label not in LABEL_NAMES:
            raise ValueError(f"unknown label: {label}")
        project = self._find(project_id)
        if project is not None:
            project.label = label
            self.save()

    def set_saved_ide(self, project_id: str, ide_id: str | None) -> None:
        """Save the IDE this project always opens with, or None to use the default IDE."""
        project = self._find(project_id)
        if project is not None:
            project.saved_ide = ide_id
            self.save()

    def relocate_project(self, project_id: str, new_path: str) -> bool:
        """Point a project at a new folder, keeping everything else. False if another project
        already uses that folder (or the id is unknown); nothing changes then."""
        project = self._find(project_id)
        full_path = os.path.abspath(new_path)
        other = self._find_by_path(full_path)
        if project is None or (other is not None and other is not project):
            return False
        project.path = full_path
        self.save()
        return True

    # --- Showing projects: sorting and search ---------------------------------------------

    def sorted_projects(self, missing_ids: set[str]) -> list[Project]:
        """Return projects in display order (R07): pinned, then normal, then missing; A-Z."""

        def sort_key(project: Project) -> tuple[int, str, str]:
            if project.pinned:
                group = 0  # pinned stays first even when its folder is missing
            elif project.id in missing_ids:
                group = 2
            else:
                group = 1
            # path is the last tie-breaker so projects with the same name keep a fixed order
            return (group, project.name.casefold(), project.path.casefold())

        return sorted(self.projects, key=sort_key)

    def search(self, query: str, missing_ids: set[str]) -> list[Project]:
        """Return the projects whose name contains the query (any case), in display order."""
        needle = query.strip().casefold()
        return [p for p in self.sorted_projects(missing_ids) if needle in p.name.casefold()]

    # --- Settings -------------------------------------------------------------------------

    def set_start_with_windows(self, enabled: bool) -> None:
        """Turn "Start with Windows" on or off."""
        self.settings.start_with_windows = enabled
        self.save()

    def set_default_ide(self, ide_id: str | None) -> None:
        """Choose the default IDE (an IDE id), or None for none."""
        self.settings.default_ide = ide_id
        self.save()

    def set_hotkey(self, hotkey: str) -> None:
        """Save a hotkey text already checked by hotkey.is_valid_hotkey (e.g. "Ctrl+Alt+P")."""
        self.settings.hotkey = hotkey
        self.save()

    def set_notified_update(self, version: str | None) -> None:
        """Remember the last version announced by the update check."""
        self.settings.notified_update = version
        self.save()

    def reset_settings(self) -> None:
        """Restore Start with Windows, hotkey and default IDE (R27). Projects and custom IDEs
        stay. The default IDE becomes None; the app picks it again by the fixed order (C3)."""
        self.settings = Settings(notified_update=self.settings.notified_update)
        self.save()

    # --- Custom IDEs ----------------------------------------------------------------------

    def add_custom_ide(self, exe_path: str) -> CustomIde:
        """Remember an IDE chosen with "Browse for IDE...". Returns the existing one if known."""
        ide_id = make_ide_id(exe_path)
        for ide in self.custom_ides:
            if ide.exe_path == ide_id:
                return ide
        ide = CustomIde(exe_path=ide_id, name=Path(exe_path).stem)
        self.custom_ides.append(ide)
        self.save()
        return ide

    def remove_custom_ide(self, ide_id: str) -> None:
        """Forget a custom IDE (the x in the Settings dropdown)."""
        self.custom_ides = [ide for ide in self.custom_ides if ide.exe_path != ide_id]
        self.save()

    # --- Helpers --------------------------------------------------------------------------

    def _find(self, project_id: str) -> Project | None:
        """Return the project with this id, or None."""
        for project in self.projects:
            if project.id == project_id:
                return project
        return None

    def _find_by_path(self, path: str) -> Project | None:
        """Return the project on this folder (compared like data_model §8), or None."""
        wanted = os.path.normcase(os.path.abspath(path))
        for project in self.projects:
            if os.path.normcase(os.path.abspath(project.path)) == wanted:
                return project
        return None


# --- Tolerant reading (data_model §2): wrong or missing values get their defaults -----------


def _structure_problem(data: object) -> str | None:
    """Return why the data counts as "broken" (data_model §6), or None if it is fine."""
    if not isinstance(data, dict):
        return "the file's root is not an object"
    if "projects" in data and not isinstance(data["projects"], list):
        return "projects is not a list"
    version = data.get("version", 1)
    if isinstance(version, int) and version > CURRENT_VERSION:
        return f"the file is version {version}, newer than this NavDeck understands"
    return None


def _text_or_none(value: object) -> str | None:
    """Return the value if it is text, otherwise None."""
    return value if isinstance(value, str) else None


def _read_settings(raw: object) -> Settings:
    """Build Settings from the file's settings object, using defaults for bad values."""
    if not isinstance(raw, dict):
        return Settings()
    start = raw.get("start_with_windows")
    hotkey = raw.get("hotkey")
    parsed = parse_hotkey(hotkey) if isinstance(hotkey, str) else None
    return Settings(
        start_with_windows=start if isinstance(start, bool) else True,
        default_ide=_text_or_none(raw.get("default_ide")),
        hotkey=format_hotkey(*parsed) if parsed else DEFAULT_HOTKEY,
        notified_update=_text_or_none(raw.get("notified_update")),
    )


def _read_custom_ides(raw: object) -> list[CustomIde]:
    """Build the custom IDE list; entries without an exe_path are dropped."""
    ides = []
    for entry in raw if isinstance(raw, list) else []:
        exe_path = entry.get("exe_path") if isinstance(entry, dict) else None
        if isinstance(exe_path, str) and exe_path:
            name = _text_or_none(entry.get("name")) or Path(exe_path).stem
            # The path is also the id, so write it the way ids are written (data_model §3).
            ides.append(CustomIde(exe_path=make_ide_id(exe_path), name=name))
    return ides


def _read_projects(raw: object) -> list[Project]:
    """Build the project list; entries without a path are dropped."""
    projects = []
    for entry in raw if isinstance(raw, list) else []:
        path = entry.get("path") if isinstance(entry, dict) else None
        if not isinstance(path, str) or not path:
            continue  # a project without a path is useless
        project = Project(name=_text_or_none(entry.get("name")) or _folder_name(path), path=path)
        # Only replace a default when the file has a value of the right type.
        # An id used twice (an entry copied by hand) would mix the two projects up.
        if isinstance(entry.get("id"), str) and all(p.id != entry["id"] for p in projects):
            project.id = entry["id"]
        if isinstance(entry.get("pinned"), bool):
            project.pinned = entry["pinned"]
        label = entry.get("label")
        if isinstance(label, str) and label in LABEL_NAMES:  # unknown labels become None
            project.label = label
        project.saved_ide = _text_or_none(entry.get("saved_ide"))
        if isinstance(entry.get("added_at"), str):
            project.added_at = entry["added_at"]
        projects.append(project)
    return projects


def _folder_name(path: str) -> str:
    """Return the last part of a folder path (the project name); a drive root keeps its path."""
    return os.path.basename(os.path.normpath(path)) or path
