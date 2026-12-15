"""Tests for the platform layer: the contract, the module choice, and the safe defaults."""

import inspect
import logging
import sys
from pathlib import Path

import pytest

from navdeck import platform_support
from navdeck.models import Appearance
from navdeck.platform_support import base, unsupported, windows


def input_names(function) -> list[str]:
    """Return the names of a function's inputs, e.g. ["hwnd", "translucent"]."""
    return list(inspect.signature(function).parameters)


def check_contract(platform) -> None:
    """Fail unless the platform has every contract function, with the same inputs as base.py."""
    for name in base.CONTRACT_FUNCTIONS:
        function = getattr(platform, name, None)
        assert callable(function), f"{name} is missing"
        assert input_names(function) == input_names(getattr(base, name)), name


@pytest.mark.parametrize("module", [windows, unsupported], ids=["windows", "unsupported"])
def test_platform_module_defines_every_contract_function(module):
    check_contract(module)


def test_fake_platform_matches_the_contract(fake_platform):
    check_contract(fake_platform)


def test_package_offers_the_module_for_this_system():
    expected = windows if sys.platform == "win32" else unsupported
    for name in base.CONTRACT_FUNCTIONS:
        assert getattr(platform_support, name) is getattr(expected, name)


def test_unsupported_returns_safe_defaults():
    assert unsupported.detect_ides() == []
    assert unsupported.get_appearance() == Appearance(None, False, False, False, False, True)
    assert unsupported.apply_window_material(0, True) is False
    assert unsupported.start_hotkey("Ctrl+Alt+P", lambda: None) is False
    assert unsupported.stop_hotkey() is None
    assert unsupported.set_start_with_windows(True, None) is None


def test_windows_stubs_give_the_fallback_answers_and_log(caplog):
    with caplog.at_level(logging.INFO):
        assert windows.get_appearance() == unsupported.get_appearance()
        assert windows.apply_window_material(0, True) is False
        assert windows.start_hotkey("Ctrl+Alt+P", lambda: None) is False
        assert windows.stop_hotkey() is None
        assert windows.set_start_with_windows(True, None) is None
    assert "get_appearance: not implemented yet" in caplog.text


# --- IDE detection on Windows (W1) ----------------------------------------------------------


def make_exe(path: Path) -> str:
    """Create an empty file standing in for an IDE program; return its path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"")
    return str(path)


def test_detect_ides_keeps_one_of_each_program_that_exists(monkeypatch, tmp_path):
    code = make_exe(tmp_path / "Microsoft VS Code" / "Code.exe")
    gone = str(tmp_path / "IntelliJ IDEA 2025.1" / "bin" / "idea64.exe")  # uninstalled
    monkeypatch.setattr(
        windows,
        "_found_in_uninstall_list",
        lambda: [
            (code, "Microsoft Visual Studio Code (User)", "1.151.0"),
            (gone, "IntelliJ IDEA 2025.1", ""),
        ],
    )
    monkeypatch.setattr(
        windows, "_found_in_known_folders", lambda: [(code, "Microsoft VS Code", "")]
    )
    ides = windows.detect_ides()
    assert [(ide.name, ide.version, ide.exe_path) for ide in ides] == [("VS Code", "1.151.0", code)]


def test_known_folders_find_toolbox_and_program_files_installs(monkeypatch, tmp_path):
    local = tmp_path / "local [me]"  # "[" must not be read as a glob pattern
    program_files = tmp_path / "Program Files"
    monkeypatch.setenv("LOCALAPPDATA", str(local))
    monkeypatch.setenv("ProgramFiles", str(program_files))
    make_exe(local / "Programs" / "Microsoft VS Code" / "Code.exe")
    toolbox = local / "Programs" / "PyCharm Professional"
    make_exe(toolbox / "bin" / "pycharm64.exe")
    (toolbox / "product-info.json").write_text('{"name": "PyCharm", "version": "2024.3.5"}')
    broken = local / "Programs" / "IntelliJ IDEA Ultimate"
    make_exe(broken / "bin" / "idea64.exe")
    (broken / "product-info.json").write_text("[not json")  # still listed, without a version
    make_exe(program_files / "JetBrains" / "IntelliJ IDEA 2026.2.1" / "bin" / "idea64.exe")
    make_exe(program_files / "JetBrains" / "IntelliJ IDEA 2026.2.1" / "bin" / "fsnotifier64.exe")
    make_exe(program_files / "Android" / "Android Studio" / "bin" / "studio64.exe")
    monkeypatch.setattr(windows, "_UNINSTALL_PLACES", [])  # read no registry lists

    names = sorted(ide.name for ide in windows.detect_ides())
    assert names == [
        "Android Studio",
        "IntelliJ IDEA 2026.2.1",
        "IntelliJ IDEA Ultimate",
        "PyCharm Professional 2024.3.5",
        "VS Code",
    ]


def test_known_folders_without_the_usual_variables_find_nothing(monkeypatch):
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    monkeypatch.delenv("ProgramFiles", raising=False)
    assert windows._found_in_known_folders() == []


def test_reading_the_real_installed_programs_list_works():
    # Read-only. Which IDEs this PC has doesn't matter: only that reading gives clean results.
    for exe, name, version in windows._found_in_uninstall_list():
        assert exe.lower().endswith(".exe")
        assert isinstance(name, str) and isinstance(version, str)


def test_open_in_file_manager_asks_qt_to_open_the_folder(monkeypatch, tmp_path):
    opened = []

    class FakeDesktopServices:
        """Records the URL instead of opening a real file manager window."""

        @staticmethod
        def openUrl(url):
            opened.append(url)

    monkeypatch.setattr(unsupported, "QDesktopServices", FakeDesktopServices)
    folder = tmp_path / "my project ü"
    windows.open_in_file_manager(folder)
    unsupported.open_in_file_manager(folder)
    assert [Path(url.toLocalFile()) for url in opened] == [folder, folder]


def test_fake_platform_records_what_the_app_asked_for(fake_platform):
    presses = []
    assert fake_platform.start_hotkey("Ctrl+Alt+P", lambda: presses.append(1)) is True
    fake_platform.on_hotkey()
    assert presses == [1]

    fake_platform.hotkey_free = False
    assert fake_platform.start_hotkey("Ctrl+Alt+O", lambda: None) is False

    fake_platform.material_works = False
    assert fake_platform.apply_window_material(0, True) is False
