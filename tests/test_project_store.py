"""Tests for project_store.py: adding, removing, saving, reading and settings."""

import json
import os
from pathlib import Path

import pytest

from navdeck.models import LABEL_LIVE, Project, make_ide_id
from navdeck.project_store import ProjectStore, get_data_folder


def new_store(folder) -> ProjectStore:
    """Make a store on a temporary folder and load it (no file yet = first launch)."""
    store = ProjectStore(folder)
    store.load()
    return store


def reload(folder) -> ProjectStore:
    """Open the same folder again, like restarting NavDeck."""
    return new_store(folder)


def write_data_file(folder, text: str) -> None:
    """Put the given text into navdeck.json."""
    (folder / "navdeck.json").write_text(text, encoding="utf-8")


# --- First launch and adding ------------------------------------------------------------------


def test_load_without_file_is_first_launch_and_creates_nothing(tmp_path):
    """No data file means a first launch, and loading must not create the file."""
    result = ProjectStore(tmp_path).load()
    assert result.first_launch is True
    assert result.was_broken is False
    assert not (tmp_path / "navdeck.json").exists()


def test_add_project_uses_folder_name_and_saves(tmp_path):
    """A new project is named after its folder, has defaults, and is written to the file."""
    store = new_store(tmp_path)
    project, added = store.add_project(r"D:\Code\pearl-pdf")
    assert added is True
    assert project.name == "pearl-pdf"
    assert project.pinned is False and project.label is None and project.saved_ide is None
    saved = json.loads((tmp_path / "navdeck.json").read_text(encoding="utf-8"))
    assert saved["projects"][0]["name"] == "pearl-pdf"
    assert saved["version"] == 1


def test_add_duplicate_path_ignoring_case_is_not_added(tmp_path):
    """D:\\Code\\App and d:\\code\\app are the same folder."""
    store = new_store(tmp_path)
    first, _ = store.add_project(r"D:\Code\App")
    again, added = store.add_project("d:\\code\\app\\")
    assert added is False
    assert again is first
    assert len(store.projects) == 1


def test_add_accepts_spaces_unicode_and_network_paths(tmp_path):
    """Paths with spaces, non-English letters and \\\\server\\share are all fine."""
    store = new_store(tmp_path)
    for path in [r"D:\My Projects\app", r"D:\Проекты\café", r"\\nas\work\auth-service"]:
        _, added = store.add_project(path)
        assert added is True
    reloaded = reload(tmp_path)
    assert [p.name for p in reloaded.projects] == ["app", "café", "auth-service"]


# --- Remove and undo --------------------------------------------------------------------------


def test_remove_then_restore_brings_back_everything(tmp_path):
    """Undo restores the same id, name, path, pin, label, saved IDE and added date."""
    store = new_store(tmp_path)
    project, _ = store.add_project(r"D:\Code\pearl-pdf")
    store.set_pinned(project.id, True)
    store.set_label(project.id, LABEL_LIVE)
    store.set_saved_ide(project.id, r"c:\ide\code.exe")
    before = Project(**vars(project))  # a copy to compare with

    removed = store.remove_project(project.id)
    assert store.projects == []
    assert reload(tmp_path).projects == []

    store.restore_project(removed)
    assert store.projects == [before]
    assert reload(tmp_path).projects == [before]


def test_remove_unknown_id_returns_none(tmp_path):
    """Removing something that isn't there does nothing."""
    store = new_store(tmp_path)
    assert store.remove_project("nope") is None


# --- Pin, label, saved IDE, locate ------------------------------------------------------------


def test_pin_label_and_saved_ide_persist_after_reload(tmp_path):
    """These changes are saved immediately, so a restart still has them."""
    store = new_store(tmp_path)
    project, _ = store.add_project(r"D:\Code\pearl-pdf")
    store.set_pinned(project.id, True)
    store.set_label(project.id, LABEL_LIVE)
    store.set_saved_ide(project.id, r"c:\ide\code.exe")
    loaded = reload(tmp_path).projects[0]
    assert loaded.pinned is True
    assert loaded.label == LABEL_LIVE
    assert loaded.saved_ide == r"c:\ide\code.exe"


def test_set_label_none_clears_and_unknown_label_is_an_error(tmp_path):
    """ "No label" clears it; a made-up label is a programming mistake."""
    store = new_store(tmp_path)
    project, _ = store.add_project(r"D:\Code\a")
    store.set_label(project.id, LABEL_LIVE)
    store.set_label(project.id, None)
    assert project.label is None
    with pytest.raises(ValueError):
        store.set_label(project.id, "shiny")


def test_relocate_keeps_name_and_other_properties(tmp_path):
    """Locate folder... changes only the path."""
    store = new_store(tmp_path)
    project, _ = store.add_project(r"D:\Code\pearl-pdf")
    store.set_pinned(project.id, True)
    assert store.relocate_project(project.id, r"E:\Moved\pearl-pdf-new") is True
    loaded = reload(tmp_path).projects[0]
    assert loaded.path == r"E:\Moved\pearl-pdf-new"
    assert loaded.name == "pearl-pdf"
    assert loaded.pinned is True
    assert loaded.id == project.id


def test_relocate_to_another_projects_folder_is_blocked(tmp_path):
    """You can't point a project at a folder another project already uses."""
    store = new_store(tmp_path)
    first, _ = store.add_project(r"D:\Code\one")
    second, _ = store.add_project(r"D:\Code\two")
    assert store.relocate_project(second.id, r"d:\code\ONE") is False
    assert second.path == r"D:\Code\two"
    assert first.path == r"D:\Code\one"


# --- Settings and custom IDEs -----------------------------------------------------------------


def test_settings_persist_and_reset_keeps_projects_and_custom_ides(tmp_path):
    """Reset restores the three settings but never touches projects or custom IDEs."""
    store = new_store(tmp_path)
    store.add_project(r"D:\Code\pearl-pdf")
    ide = store.add_custom_ide(r"C:\Program Files\Notepad++\notepad++.exe")
    store.set_start_with_windows(False)
    store.set_default_ide(ide.exe_path)
    store.set_hotkey("Ctrl+Shift+K")
    store.set_notified_update("1.2.0")

    loaded = reload(tmp_path)
    assert loaded.settings.start_with_windows is False
    assert loaded.settings.default_ide == ide.exe_path
    assert loaded.settings.hotkey == "Ctrl+Shift+K"

    loaded.reset_settings()
    after = reload(tmp_path)
    assert after.settings.start_with_windows is True
    assert after.settings.default_ide is None
    assert after.settings.hotkey == "Ctrl+Alt+P"
    assert after.settings.notified_update == "1.2.0"  # not a user setting, so it stays
    assert len(after.projects) == 1
    assert len(after.custom_ides) == 1


def test_custom_ide_is_normalised_named_and_not_duplicated(tmp_path):
    """The exe path is the id (lower case); the name is the file name without .exe."""
    store = new_store(tmp_path)
    ide = store.add_custom_ide(r"C:\Program Files\Notepad++\Notepad++.exe")
    assert ide.exe_path == r"c:\program files\notepad++\notepad++.exe"
    assert ide.name == "Notepad++"
    again = store.add_custom_ide(r"c:\program files\notepad++\notepad++.EXE")
    assert again is ide
    store.remove_custom_ide(ide.exe_path)
    assert reload(tmp_path).custom_ides == []


# --- Tolerant reading and broken files --------------------------------------------------------


def test_missing_fields_get_defaults(tmp_path):
    """An old or hand-edited file with gaps still loads."""
    write_data_file(
        tmp_path,
        json.dumps({"projects": [{"path": r"D:\Code\app"}], "settings": {"hotkey": "ctrl+alt+k"}}),
    )
    store = ProjectStore(tmp_path)
    result = store.load()
    assert result.first_launch is False and result.was_broken is False
    project = store.projects[0]
    assert project.name == "app"
    assert len(project.id) == 32
    assert project.pinned is False and project.label is None and project.added_at
    assert store.settings.hotkey == "Ctrl+Alt+K"  # tidied
    assert store.settings.start_with_windows is True


def test_unknown_label_becomes_none_and_project_without_path_is_dropped(tmp_path):
    """Bad values are replaced by defaults; a project without a path is useless."""
    entries = [
        {"path": r"D:\Code\a", "label": "shiny"},
        {"name": "no-path"},
        {"path": "", "name": "empty-path"},
        "not an object",
        {"path": r"D:\Code\b", "label": ["list"], "pinned": "yes"},
    ]
    write_data_file(tmp_path, json.dumps({"version": 1, "projects": entries}))
    store = ProjectStore(tmp_path)
    store.load()
    assert [p.name for p in store.projects] == ["a", "b"]
    assert store.projects[0].label is None
    assert store.projects[1].label is None and store.projects[1].pinned is False


def test_invalid_hotkey_in_file_becomes_default(tmp_path):
    """A hotkey that breaks the rules is replaced by Ctrl+Alt+P."""
    write_data_file(tmp_path, json.dumps({"settings": {"hotkey": "Win+P"}}))
    store = ProjectStore(tmp_path)
    store.load()
    assert store.settings.hotkey == "Ctrl+Alt+P"


@pytest.mark.parametrize(
    "text",
    [
        "{ broken",  # invalid JSON
        "[1, 2, 3]",  # root is not an object
        '{"projects": "nope"}',  # projects is not a list
        '{"version": 2, "projects": []}',  # newer than this NavDeck understands
    ],
)
def test_broken_file_is_renamed_and_store_starts_empty(tmp_path, text):
    """An unreadable file is kept under a new name and NavDeck starts fresh."""
    write_data_file(tmp_path, text)
    store = ProjectStore(tmp_path)
    result = store.load()
    assert result.first_launch is True and result.was_broken is True
    assert store.projects == []
    assert not (tmp_path / "navdeck.json").exists()
    kept = list(tmp_path.glob("navdeck.broken-*.json"))
    assert len(kept) == 1
    assert kept[0].read_text(encoding="utf-8") == text


def test_file_with_invalid_utf8_counts_as_broken(tmp_path):
    """Bytes that aren't UTF-8 text are handled like any other broken file."""
    (tmp_path / "navdeck.json").write_bytes(b"\xff\xfe\x00 not text")
    store = ProjectStore(tmp_path)
    assert store.load().was_broken is True


# --- Safe saving ------------------------------------------------------------------------------


def test_failed_save_keeps_the_old_file_and_does_not_crash(tmp_path, monkeypatch):
    """If the swap fails, the old complete file stays and the app keeps running."""
    store = new_store(tmp_path)
    store.add_project(r"D:\Code\one")
    good_text = (tmp_path / "navdeck.json").read_text(encoding="utf-8")

    def fail(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", fail)
    store.add_project(r"D:\Code\two")  # must not raise
    assert store.save() is False
    assert (tmp_path / "navdeck.json").read_text(encoding="utf-8") == good_text
    assert len(store.projects) == 2  # the data is still in memory

    monkeypatch.undo()  # disk is fine again: the next change saves everything
    assert store.save() is True
    assert len(reload(tmp_path).projects) == 2


def test_save_creates_the_data_folder_and_leaves_no_temp_file(tmp_path):
    """The folder is created if missing, and navdeck.json.tmp doesn't stay behind."""
    folder = tmp_path / "new" / "NavDeck"
    store = ProjectStore(folder)
    store.add_project(r"D:\Code\one")
    assert sorted(p.name for p in folder.iterdir()) == ["navdeck.json"]


def test_data_folder_from_source_is_dev_data():
    """Running from source (not frozen), data goes to dev-data/ in the repository."""
    assert get_data_folder().name == "dev-data"


# --- Edge cases (fix-edge-cases) --------------------------------------------------------------


def test_a_locked_file_is_never_overwritten(tmp_path, monkeypatch):
    """Another program holds the good file at start, so it can't be read or renamed: NavDeck
    starts empty, but must not save that emptiness over the user's projects."""
    new_store(tmp_path).add_project(r"D:\Code\one")

    def locked(*args, **kwargs):
        raise PermissionError("in use by another program")

    monkeypatch.setattr(Path, "read_text", locked)
    monkeypatch.setattr(os, "replace", locked)
    store = ProjectStore(tmp_path)
    assert store.load().was_broken is True
    monkeypatch.undo()  # the other program let go
    store.set_default_ide(None)  # what "Skip for now" does
    assert store.save() is False
    assert [project.name for project in reload(tmp_path).projects] == ["one"]


def test_a_file_saved_with_a_bom_still_loads(tmp_path):
    """Some editors put an invisible mark (BOM) at the start of a UTF-8 file."""
    text = json.dumps({"projects": [{"path": r"D:\Code\one"}]})
    (tmp_path / "navdeck.json").write_text(text, encoding="utf-8-sig")
    assert [project.name for project in reload(tmp_path).projects] == ["one"]


def test_absurdly_nested_json_counts_as_broken(tmp_path):
    write_data_file(tmp_path, "[" * 200_000)
    assert ProjectStore(tmp_path).load().was_broken is True


def test_a_folder_name_utf8_cannot_write_is_saved(tmp_path):
    """Windows allows half a character (a lone surrogate) in a folder name."""
    path = "D:\\Code\\caf\u00e9 \ud800"
    new_store(tmp_path).add_project(path)
    assert [project.path for project in reload(tmp_path).projects] == [path]


def test_an_id_used_twice_in_the_file_is_replaced(tmp_path):
    entries = [{"id": "same", "path": r"D:\Code\one"}, {"id": "same", "path": r"D:\Code\two"}]
    write_data_file(tmp_path, json.dumps({"projects": entries}))
    first, second = reload(tmp_path).projects
    assert first.id == "same"
    assert second.id != "same"


def test_a_custom_ide_path_with_capitals_in_the_file_can_be_removed(tmp_path):
    write_data_file(tmp_path, json.dumps({"custom_ides": [{"exe_path": r"C:\Tools\Ed.exe"}]}))
    store = reload(tmp_path)
    assert store.custom_ides[0].name == "Ed"
    store.remove_custom_ide(make_ide_id(r"C:\Tools\Ed.exe"))
    assert store.custom_ides == []


def test_undo_after_adding_the_folder_again_makes_no_duplicate(tmp_path):
    store = new_store(tmp_path)
    removed, _ = store.add_project(r"D:\Code\one")
    store.remove_project(removed.id)
    again, _ = store.add_project(r"D:\Code\one")
    store.restore_project(removed)
    assert store.projects == [again]
