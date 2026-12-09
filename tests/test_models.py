"""Tests for models.py: the default values match docs/data_model.md."""

from navdeck.models import (
    LABEL_COMPLETED,
    LABEL_IN_PROGRESS,
    LABEL_LIVE,
    LABEL_NAMES,
    Appearance,
    IdeInfo,
    Project,
    Settings,
)


def test_project_defaults():
    """A new project is unpinned, has no label and no saved IDE."""
    project = Project(name="pearl-pdf", path="D:\\Code\\pearl-pdf")
    assert project.pinned is False
    assert project.label is None
    assert project.saved_ide is None


def test_project_gets_its_own_id_and_time():
    """Each project gets a new 32-character id and an ISO time like 2026-12-05T10:15:00."""
    first = Project(name="a", path="C:\\a")
    second = Project(name="a", path="C:\\a")
    assert first.id != second.id
    assert len(first.id) == 32
    assert len(first.added_at) == len("2026-12-05T10:15:00")


def test_settings_defaults():
    """A fresh install starts with Windows start-up on and the Ctrl+Alt+P hotkey."""
    settings = Settings()
    assert settings.start_with_windows is True
    assert settings.default_ide is None
    assert settings.hotkey == "Ctrl+Alt+P"
    assert settings.notified_update is None


def test_label_names_cover_every_label():
    """Every label word has the text the UI shows."""
    assert LABEL_NAMES == {
        LABEL_LIVE: "Live",
        LABEL_IN_PROGRESS: "In Progress",
        LABEL_COMPLETED: "Completed",
    }
    assert LABEL_LIVE == "live"


def test_appearance_defaults_are_the_nothing_known_look():
    """Appearance() is the safe look used when Windows can't be asked."""
    assert Appearance() == Appearance(None, False, False, False, False, True)


def test_ide_info_version_may_be_empty():
    """An IdeInfo without a version has an empty version text."""
    ide = IdeInfo(id="c:\\x\\code.exe", name="VS Code", kind="vscode", exe_path="C:\\x\\Code.exe")
    assert ide.version == ""
