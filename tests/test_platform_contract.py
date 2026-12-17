"""Tests for the platform layer: the contract, the module choice, and the safe defaults."""

import inspect
import logging
import sys
import threading
import uuid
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


# --- Windows' look (W3) ------------------------------------------------------------------------


def fake_personalize(monkeypatch, values: dict[str, int], high_contrast: bool = False) -> None:
    """Make get_appearance() read these Personalize values instead of the real registry."""
    monkeypatch.setattr(
        windows, "_read_personalize", lambda name, default: values.get(name, default)
    )
    monkeypatch.setattr(windows, "_high_contrast_on", lambda: high_contrast)


def test_windows_look_is_read_from_the_personalize_values(monkeypatch):
    fake_personalize(
        monkeypatch, {"SystemUsesLightTheme": 0, "ColorPrevalence": 1, "EnableTransparency": 0}
    )
    look = windows.get_appearance()
    assert (look.dark_mode, look.accent_on_taskbar, look.transparency) == (True, True, False)
    assert look.accent is None  # app.py fills it in from Qt
    assert look.high_contrast is False and look.contrast_colors is None


def test_accent_on_taskbar_left_on_in_light_mode_does_not_count(monkeypatch):
    # Windows greys the setting out in light mode but keeps the old value.
    fake_personalize(monkeypatch, {"SystemUsesLightTheme": 1, "ColorPrevalence": 1})
    look = windows.get_appearance()
    assert look.dark_mode is False
    assert look.accent_on_taskbar is False


def test_missing_values_count_as_windows_defaults(monkeypatch):
    fake_personalize(monkeypatch, {})
    look = windows.get_appearance()
    assert (look.dark_mode, look.accent_on_taskbar, look.transparency) == (True, False, True)


def test_high_contrast_brings_windows_own_colours(monkeypatch):
    fake_personalize(monkeypatch, {}, high_contrast=True)
    look = windows.get_appearance()
    assert look.high_contrast is True
    assert set(look.contrast_colors) == {
        "window",
        "window_text",
        "gray_text",
        "highlight",
        "highlight_text",
    }


def test_reading_the_real_look_works():
    look = windows.get_appearance()
    assert isinstance(look.dark_mode, bool) and isinstance(look.animations, bool)
    colors = windows._system_colors()
    assert all(len(value) == 7 and value.startswith("#") for value in colors.values())


def test_material_on_a_window_that_does_not_exist_fails_safely(caplog):
    with caplog.at_level(logging.WARNING):
        assert windows.apply_window_material(0, True) is False
    assert "window blur is not available" in caplog.text


def test_asking_for_a_solid_window_never_reports_blur():
    assert windows.apply_window_material(0, False) is False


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


def test_unsupported_opens_the_folder_through_qt(monkeypatch, tmp_path):
    opened = []

    class FakeDesktopServices:
        """Records the URL instead of opening a real file manager window."""

        @staticmethod
        def openUrl(url):
            opened.append(url)

    monkeypatch.setattr(unsupported, "QDesktopServices", FakeDesktopServices)
    folder = tmp_path / "my project ü"
    unsupported.open_in_file_manager(folder)
    assert [Path(url.toLocalFile()) for url in opened] == [folder]


# --- File Explorer, start with Windows and the hotkey on Windows (W2) -----------------------


def test_windows_opens_the_folder_with_explorer(monkeypatch, tmp_path):
    opened = []
    monkeypatch.setattr(windows.os, "startfile", opened.append)  # no real Explorer window
    folder = tmp_path / "my project ü"
    windows.open_in_file_manager(folder)
    assert opened == [folder]


def test_a_folder_explorer_cannot_open_is_logged_not_raised(tmp_path, caplog):
    windows.open_in_file_manager(tmp_path / "gone")  # the real call: the folder doesn't exist
    assert "could not open" in caplog.text


@pytest.fixture
def run_key(monkeypatch):
    """A throw-away registry key standing in for Windows' real start-up list; deleted after."""
    key = rf"Software\NavDeck-test-{uuid.uuid4().hex}"
    monkeypatch.setattr(windows, "_RUN_KEY", key)
    yield key
    try:
        windows.winreg.DeleteKey(windows.winreg.HKEY_CURRENT_USER, key)
    except FileNotFoundError:
        pass


def read_run_value(key: str, name: str = "NavDeck") -> str | None:
    """The text of one value in the test key, or None if it isn't there."""
    try:
        with windows.winreg.OpenKey(windows.winreg.HKEY_CURRENT_USER, key) as run:
            return windows.winreg.QueryValueEx(run, name)[0]
    except FileNotFoundError:
        return None


def test_start_with_windows_writes_and_removes_only_its_own_value(run_key):
    exe = Path(r"C:\Program Files\NavDeck\NavDeck.exe")
    windows.set_start_with_windows(True, exe)
    with windows.winreg.OpenKey(
        windows.winreg.HKEY_CURRENT_USER, run_key, 0, windows.winreg.KEY_SET_VALUE
    ) as run:
        windows.winreg.SetValueEx(run, "Other", 0, windows.winreg.REG_SZ, "other.exe")
    assert read_run_value(run_key) == r'"C:\Program Files\NavDeck\NavDeck.exe"'

    windows.set_start_with_windows(False, exe)
    assert read_run_value(run_key) is None
    assert read_run_value(run_key, "Other") == "other.exe"  # another program's entry stays
    windows.set_start_with_windows(False, exe)  # removing twice is fine
    with windows.winreg.OpenKey(
        windows.winreg.HKEY_CURRENT_USER, run_key, 0, windows.winreg.KEY_SET_VALUE
    ) as run:
        windows.winreg.DeleteValue(run, "Other")


def test_start_with_windows_from_source_changes_nothing(run_key, caplog):
    with caplog.at_level(logging.INFO):
        windows.set_start_with_windows(True, None)
    assert read_run_value(run_key) is None
    assert "running from source" in caplog.text


# An unusual shortcut, so the tests don't fight with a hotkey a real program uses.
TEST_HOTKEY = "Ctrl+Alt+Shift+F11"


def test_the_registered_hotkey_calls_back_when_windows_reports_it(qtbot):
    presses = []
    if not windows.start_hotkey(TEST_HOTKEY, lambda: presses.append(1)):
        pytest.skip(f"another program uses {TEST_HOTKEY} on this PC")
    try:
        # Post the message Windows sends for a hotkey press to this thread, as Windows would.
        thread = threading.get_native_id()
        windows._user32.PostThreadMessageW(thread, windows._WM_HOTKEY, windows._HOTKEY_ID, 0)
        qtbot.waitUntil(lambda: presses == [1], timeout=1000)
    finally:
        windows.stop_hotkey()
    windows.stop_hotkey()  # stopping twice is fine
    assert windows._hotkey_filter is None


def test_a_hotkey_another_program_has_is_refused_and_keeps_its_owner(qtbot):
    modifiers, key = windows.windows_codes(TEST_HOTKEY)
    other_id = 99  # stands in for another program holding the same shortcut
    if not windows._user32.RegisterHotKey(None, other_id, modifiers, key):
        pytest.skip(f"another program uses {TEST_HOTKEY} on this PC")
    try:
        assert windows.start_hotkey(TEST_HOTKEY, lambda: None) is False
        assert windows._hotkey_filter is None
    finally:
        windows._user32.UnregisterHotKey(None, other_id)
    assert windows.start_hotkey(TEST_HOTKEY, lambda: None) is True  # free again
    windows.stop_hotkey()


def test_an_invalid_hotkey_text_is_not_registered(qtbot):
    assert windows.start_hotkey("Win+P", lambda: None) is False


def test_fake_platform_records_what_the_app_asked_for(fake_platform):
    presses = []
    assert fake_platform.start_hotkey("Ctrl+Alt+P", lambda: presses.append(1)) is True
    fake_platform.on_hotkey()
    assert presses == [1]

    fake_platform.hotkey_free = False
    assert fake_platform.start_hotkey("Ctrl+Alt+O", lambda: None) is False

    fake_platform.material_works = False
    assert fake_platform.apply_window_material(0, True) is False
