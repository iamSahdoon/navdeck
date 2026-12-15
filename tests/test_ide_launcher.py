"""Tests for ide_launcher: naming detected IDEs, list order, choosing with every fallback,
commands, launching."""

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
    exe_from_uninstall_entry,
    ide_name_from_id,
    launch,
    make_detected_ide,
    remove_duplicates,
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


# --- Naming detected IDEs (W1) ---------------------------------------------------------------
# Sample entries as Windows' installed-programs list really writes them.

CODE = r"C:\Users\me\AppData\Local\Programs\Microsoft VS Code\Code.exe"
IDEA = r"C:\Program Files\JetBrains\IntelliJ IDEA 2026.2.1\bin\idea64.exe"


def test_uninstall_entry_points_to_the_program_in_its_icon():
    assert exe_from_uninstall_entry("Microsoft Visual Studio Code (User)", CODE, "") == CODE
    cursor = r"C:\Users\me\AppData\Local\Programs\cursor\Cursor.exe"
    assert exe_from_uninstall_entry("Cursor 0.45.14", cursor + ",0", "") == cursor
    assert exe_from_uninstall_entry("IntelliJ IDEA 2026.2.1", f'"{IDEA}",0', "") == IDEA


def test_uninstall_entry_without_a_program_icon_uses_the_install_folder():
    studio = exe_from_uninstall_entry(
        "Android Studio", r"C:\Program Files\Android\uninstall.ico", "D:\\Android Studio\\"
    )
    assert studio == r"D:\Android Studio\bin\studio64.exe"
    assert exe_from_uninstall_entry("PyCharm Community Edition 2023.2", "", r"E:\PyCharm CE") == (
        r"E:\PyCharm CE\bin\pycharm64.exe"
    )


def test_uninstall_entries_of_other_programs_give_nothing():
    assert exe_from_uninstall_entry("7-Zip 24.08", r"C:\Program Files\7-Zip\7zFM.exe", "") == ""
    assert exe_from_uninstall_entry("Git", "", r"C:\Program Files\Git") == ""
    assert exe_from_uninstall_entry("", "", "") == ""


@pytest.mark.parametrize(
    ("exe", "label", "version", "name", "kind", "shown_version"),
    [
        (CODE, "Microsoft Visual Studio Code (User)", "1.151.0", "VS Code", "vscode", "1.151.0"),
        (r"C:\c\Cursor.exe", "Cursor (User)", "3.18.9", "Cursor", "cursor", "3.18.9"),
        # JetBrains writes the version in the name; DisplayVersion is a build number.
        (
            IDEA,
            "IntelliJ IDEA 2026.2.1",
            "262.9437.185",
            "IntelliJ IDEA 2026.2.1",
            "intellij",
            "2026.2.1",
        ),
        (
            r"C:\i\bin\idea64.exe",
            "IntelliJ IDEA Community Edition 2023.2",
            "232.8660.185",
            "IntelliJ IDEA Community 2023.2",
            "intellij",
            "2023.2",
        ),
        (
            r"C:\p\bin\pycharm64.exe",
            "PyCharm Community Edition 2025.1",
            "251.1",
            "PyCharm Community 2025.1",
            "pycharm",
            "2025.1",
        ),
        # A JetBrains Toolbox folder has the edition in its name and the version beside it.
        (
            r"C:\t\bin\pycharm64.exe",
            "PyCharm Professional",
            "2024.3.5",
            "PyCharm Professional 2024.3.5",
            "pycharm",
            "2024.3.5",
        ),
        (
            r"C:\u\bin\idea64.exe",
            "IntelliJ IDEA Ultimate",
            "",
            "IntelliJ IDEA Ultimate",
            "intellij",
            "",
        ),
        (
            r"C:\a\bin\studio64.exe",
            "Android Studio",
            "2024.1",
            "Android Studio 2024.1",
            "android_studio",
            "2024.1",
        ),
    ],
)
def test_detected_ide_gets_its_name_kind_and_version(
    exe, label, version, name, kind, shown_version
):
    ide = make_detected_ide(exe, label, version)
    assert (ide.name, ide.kind, ide.version) == (name, kind, shown_version)
    assert ide.id == make_ide_id(exe)
    assert ide.exe_path == exe


def test_a_program_navdeck_does_not_know_is_not_an_ide():
    assert make_detected_ide(r"C:\Program Files\JetBrains\x\bin\fsnotifier64.exe", "", "") is None


def test_duplicates_are_listed_once_with_the_newest_version():
    cursor = r"C:\c\Cursor.exe"
    old = make_detected_ide(cursor, "Cursor 0.45.14", "0.45.14")  # left behind by an update
    new = make_detected_ide(cursor, "Cursor (User)", "3.18.9")
    upper = make_detected_ide(cursor.upper(), "Cursor (User)", "3.18.9")  # same file, other case
    idea = make_detected_ide(IDEA, "IntelliJ IDEA 2026.2.1", "")
    ides = remove_duplicates([old, idea, new, upper, idea])
    assert [(ide.name, ide.version) for ide in ides] == [
        ("IntelliJ IDEA 2026.2.1", "2026.2.1"),
        ("Cursor", "3.18.9"),
    ]


def test_two_intellij_versions_are_both_listed_and_the_newest_comes_first():
    old = make_detected_ide(r"C:\j\IDEA 2025.3\bin\idea64.exe", "IntelliJ IDEA 2025.3", "")
    new = make_detected_ide(IDEA, "IntelliJ IDEA 2026.2.1", "")
    names = [ide.name for ide in build_ide_list(remove_duplicates([old, new]), [])]
    assert names == ["IntelliJ IDEA 2026.2.1", "IntelliJ IDEA 2025.3"]
