"""Tests for ide_launcher: list order, choosing with every fallback, commands, launching."""

import subprocess
import sys

import pytest

from navdeck.ide_launcher import (
    NOTICE_DEFAULT_IDE_MISSING,
    NOTICE_NO_IDE,
    NOTICE_SAVED_IDE_MISSING,
    build_command,
    build_ide_list,
    choose_ide,
    ide_name_from_id,
    launch,
    usable_ides,
)
from navdeck.models import CustomIde, IdeInfo, Project, Settings, make_ide_id


def make_ide(kind: str, version: str = "", name: str = "") -> IdeInfo:
    """Make a fake detected IDE; its id is simply "<kind>-<version>"."""
    ide_id = f"{kind}-{version}"
    return IdeInfo(ide_id, name or kind, kind, f"C:\\ides\\{ide_id}.exe", version)


# --- build_ide_list -------------------------------------------------------------------------


def test_list_follows_the_fixed_kind_order():
    detected = [
        make_ide("android_studio"),
        make_ide("pycharm"),
        make_ide("vscode"),
        make_ide("intellij"),
        make_ide("cursor"),
    ]
    kinds = [ide.kind for ide in build_ide_list(detected, [])]
    assert kinds == ["vscode", "cursor", "intellij", "pycharm", "android_studio"]


def test_list_puts_newest_version_first_within_a_kind():
    old, new = make_ide("intellij", "2025.3"), make_ide("intellij", "2026.1")
    newest = make_ide("intellij", "2026.10")  # 10 is newer than 1, which text sorting gets wrong
    ides = build_ide_list([old, newest, new], [])
    assert [ide.version for ide in ides] == ["2026.10", "2026.1", "2025.3"]


def test_list_adds_custom_ides_last_in_stored_order():
    custom = [CustomIde("C:\\tools\\zed.exe", "zed"), CustomIde("C:\\tools\\atom.exe", "atom")]
    ides = build_ide_list([make_ide("pycharm"), make_ide("vscode")], custom)
    assert [ide.name for ide in ides] == ["vscode", "pycharm", "zed", "atom"]
    assert ides[-1].kind == "custom"
    assert ides[-1].id.endswith("atom.exe")


def test_list_skips_a_custom_ide_that_is_already_detected():
    path = r"C:\ides\Code.exe"
    vscode = IdeInfo(make_ide_id(path), "VS Code", "vscode", path)  # real ids are normalised paths
    ides = build_ide_list([vscode], [CustomIde(path, "code")])
    assert ides == [vscode]


def test_list_of_nothing_is_empty():
    assert build_ide_list([], []) == []


# --- choose_ide (every R10 fallback) --------------------------------------------------------


def make_ides() -> list[IdeInfo]:
    """VS Code, Cursor and PyCharm, already in list order."""
    return build_ide_list([make_ide("pycharm"), make_ide("vscode"), make_ide("cursor")], [])


def test_choose_uses_the_saved_ide_first():
    ides = make_ides()
    project = Project("app", "C:\\app", saved_ide="pycharm-")
    ide, notice = choose_ide(project, Settings(default_ide="vscode-"), ides)
    assert ide.kind == "pycharm"
    assert notice is None


def test_choose_uses_the_default_when_there_is_no_saved_ide():
    ide, notice = choose_ide(
        Project("app", "C:\\app"), Settings(default_ide="cursor-"), make_ides()
    )
    assert ide.kind == "cursor"
    assert notice is None


def test_choose_saved_ide_missing_falls_back_to_default_with_notice():
    project = Project("app", "C:\\app", saved_ide="gone-")
    ide, notice = choose_ide(project, Settings(default_ide="cursor-"), make_ides())
    assert ide.kind == "cursor"
    assert notice == NOTICE_SAVED_IDE_MISSING


def test_choose_default_missing_falls_back_to_first_ide_with_notice():
    ide, notice = choose_ide(Project("app", "C:\\app"), Settings(default_ide="gone-"), make_ides())
    assert ide.kind == "vscode"
    assert notice == NOTICE_DEFAULT_IDE_MISSING


def test_choose_saved_and_default_both_missing_uses_first_ide_with_default_notice():
    project = Project("app", "C:\\app", saved_ide="gone1-")
    ide, notice = choose_ide(project, Settings(default_ide="gone2-"), make_ides())
    assert ide.kind == "vscode"
    assert notice == NOTICE_DEFAULT_IDE_MISSING


def test_choose_no_default_chosen_quietly_uses_first_ide():
    ide, notice = choose_ide(Project("app", "C:\\app"), Settings(default_ide=None), make_ides())
    assert ide.kind == "vscode"
    assert notice is None


def test_choose_no_ides_returns_none_with_no_ide_notice():
    project = Project("app", "C:\\app", saved_ide="pycharm-")
    assert choose_ide(project, Settings(default_ide="vscode-"), []) == (None, NOTICE_NO_IDE)


def test_choose_never_changes_the_saved_choices():
    project = Project("app", "C:\\app", saved_ide="gone-")
    settings = Settings(default_ide="also-gone-")
    choose_ide(project, settings, make_ides())
    assert project.saved_ide == "gone-"
    assert settings.default_ide == "also-gone-"


def test_ide_name_from_id_knows_detected_ides_and_uses_the_file_name_for_others():
    assert (
        ide_name_from_id("c:\\users\\me\\appdata\\local\\programs\\microsoft vs code\\code.exe")
        == "VS Code"
    )
    assert ide_name_from_id("c:\\jetbrains\\idea\\bin\\idea64.exe") == "IntelliJ IDEA"
    assert ide_name_from_id("c:\\tools\\notepad++.exe") == "notepad++"


# --- build_command --------------------------------------------------------------------------


def test_command_for_vscode_and_cursor_asks_for_a_new_window():
    for kind in ("vscode", "cursor"):
        ide = make_ide(kind)
        assert build_command(ide, "D:\\my code\\app") == [
            ide.exe_path,
            "--new-window",
            "D:\\my code\\app",
        ]


def test_command_for_jetbrains_and_custom_is_just_the_folder():
    for kind in ("intellij", "pycharm", "android_studio", "custom"):
        ide = make_ide(kind)
        assert build_command(ide, "D:\\app") == [ide.exe_path, "D:\\app"]


# --- launch ---------------------------------------------------------------------------------


def test_launch_starts_the_command_without_a_shell_and_returns_true(monkeypatch):
    calls = []
    monkeypatch.setattr(
        subprocess, "Popen", lambda command, **options: calls.append((command, options))
    )
    ide = make_ide("vscode")
    assert launch(ide, "D:\\app") is True
    command, options = calls[0]
    assert command == build_command(ide, "D:\\app")
    assert not options.get("shell")


def test_launch_really_starts_a_program():
    # Python itself is a program that exists everywhere; "--version" makes it exit at once.
    ide = IdeInfo("python", "python", "custom", sys.executable)
    assert launch(ide, "--version") is True


def test_launch_returns_false_when_the_exe_does_not_exist():
    ide = IdeInfo("x", "x", "custom", "C:\\no\\such\\folder\\missing-ide.exe")
    assert launch(ide, "D:\\app") is False


@pytest.mark.parametrize("file_name", ["Code.exe", "cursor.exe"])
def test_browsed_vs_code_or_cursor_still_opens_a_new_window(file_name):
    exe = f"C:\\Tools\\{file_name}"
    ide = IdeInfo(exe.lower(), "Code", "custom", exe)
    assert build_command(ide, "D:\\my project") == [exe, "--new-window", "D:\\my project"]


def test_usable_ides_drops_programs_that_are_gone(tmp_path):
    here = tmp_path / "editor.exe"
    here.write_bytes(b"")
    gone = tmp_path / "uninstalled.exe"
    custom = [CustomIde(str(here), "editor"), CustomIde(str(gone), "uninstalled")]
    assert [ide.name for ide in usable_ides([], custom)] == ["editor"]
