"""Offscreen tests for the Settings screen (R16-R18, R27) and the panel's screen switching.

The panel helper make_panel() comes from test_panel.py, the `ides` and `launcher` fixtures from
conftest.py. The app's hook for
a new hotkey is a small recording function here, so nothing touches Windows.
"""

import sys
from pathlib import Path

import pytest
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QFileDialog, QPushButton, QToolButton, QWidgetAction
from test_panel import SIX, make_panel

from navdeck import app as navdeck_app
from navdeck import platform_support as platform
from navdeck.models import DEFAULT_HOTKEY
from navdeck.panel import Panel
from navdeck.project_store import ProjectStore
from navdeck.settings_view import shortcut_text
from navdeck.theme import build_theme

pytestmark = pytest.mark.usefixtures("launcher")  # no test starts a real IDE

CTRL = Qt.KeyboardModifier.ControlModifier
ALT = Qt.KeyboardModifier.AltModifier
SHIFT = Qt.KeyboardModifier.ShiftModifier
META = Qt.KeyboardModifier.MetaModifier


class HotkeyHook:
    """Stands in for the app's change_hotkey: records the hotkeys and can refuse them."""

    def __init__(self):
        self.asked: list[str] = []
        self.free = True  # False = act as if another app has the hotkey

    def __call__(self, hotkey: str) -> bool:
        self.asked.append(hotkey)
        return self.free


@pytest.fixture
def hook() -> HotkeyHook:
    return HotkeyHook()


def settings_panel(qtbot, fake_platform, data_folder, found, hook, names=SIX):
    """A shown panel on the Settings screen, with the hotkey hook replaced."""
    panel = make_panel(qtbot, fake_platform, data_folder, names, found)
    panel.settings_view.change_hotkey = hook
    panel.show_settings()
    return panel


def saved(data_folder) -> ProjectStore:
    """What a restarted NavDeck would read from the data file."""
    store = ProjectStore(data_folder)
    store.load()
    return store


def record(view, key, modifiers=Qt.KeyboardModifier.NoModifier) -> None:
    """Click the recorder, then press a shortcut."""
    view.recorder.click()
    QTest.keyClick(view.recorder, key, modifiers)


def ide_rows_now(view) -> list:
    """The rows of the Default IDE list that is open now."""
    return [a.defaultWidget() for a in view.menu.actions() if isinstance(a, QWidgetAction)]


def ide_rows(view) -> list:
    """The rows of the Default IDE list, built as when it opens."""
    view._fill_menu()
    return [a.defaultWidget() for a in view.menu.actions() if isinstance(a, QWidgetAction)]


# --- Switching screens -----------------------------------------------------------------------


def test_the_gear_opens_settings_and_back_returns(qtbot, fake_platform, data_folder, ides, still):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX, ides)
    panel.settings_button.click()
    assert panel.current_screen == "settings"
    assert panel.title_label.text() == "Settings"
    assert panel.settings_view.isVisible()
    assert panel.back_button.isVisible()
    for hidden in (panel.add_button, panel.settings_button, panel.search, panel.grid):
        assert not hidden.isVisible()
    assert panel.hide_button.isVisible()
    panel.back_button.click()
    assert panel.current_screen == "project"
    assert panel.title_label.text() == "NavDeck"
    assert panel.grid.isVisible()
    assert panel.search.isVisible()
    assert not panel.back_button.isVisible()
    assert not panel.settings_view.isVisible()


def test_esc_on_settings_goes_back_and_the_next_esc_hides(
    qtbot, fake_platform, data_folder, ides, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX, ides)
    panel.show_settings()
    QTest.keyClick(panel, Qt.Key.Key_Escape)
    assert panel.current_screen == "project"
    assert panel.isVisible()
    QTest.keyClick(panel, Qt.Key.Key_Escape)
    assert not panel.isVisible()


def test_the_tray_settings_item_opens_the_hidden_panel_on_settings(
    qtbot, fake_platform, data_folder, ides, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX, ides)
    panel.hide_panel()
    assert not panel.isVisible()
    panel.show_settings()
    assert panel.isVisible()
    assert panel.current_screen == "settings"
    assert panel.settings_view.isVisible()


def test_a_reopened_panel_starts_on_the_project_screen(
    qtbot, fake_platform, data_folder, ides, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX, ides)
    panel.show_settings()
    panel.hide_panel()
    panel.show_panel()
    assert panel.current_screen == "project"
    assert panel.grid.isVisible()


def test_the_panel_fits_each_screen(qtbot, fake_platform, data_folder, ides, still):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX, ides)
    project_height = panel.height()
    panel.show_settings()
    assert panel.height() >= panel.settings_view.sizeHint().height()  # all rows fit
    assert panel.height() != project_height  # it fitted itself to the new screen
    panel.back_button.click()
    assert panel.height() == project_height


def test_adding_a_project_from_settings_shows_the_project_screen(
    qtbot, fake_platform, data_folder, ides, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX, ides)
    panel.show_settings()
    folder = data_folder / "projects" / "zulu"
    folder.mkdir(parents=True)
    panel.add_folders([str(folder)])
    assert panel.current_screen == "project"
    assert panel.grid.index_of(panel.store.projects[-1].id) is not None


# --- Start with Windows (R16) ---------------------------------------------------------------


def test_the_toggle_saves_and_tells_the_app(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    assert view.toggle.isChecked()
    assert view.toggle.text() == "On"
    with qtbot.waitSignal(view.start_with_windows_changed, timeout=1000) as signal:
        view.toggle.click()
    assert signal.args == [False]
    assert view.toggle.text() == "Off"
    assert saved(data_folder).settings.start_with_windows is False
    with qtbot.waitSignal(view.start_with_windows_changed, timeout=1000) as signal:
        view.toggle.click()
    assert signal.args == [True]


def test_showing_settings_does_not_count_as_a_change(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    panel.store.settings.start_with_windows = False
    with qtbot.assertNotEmitted(panel.settings_view.start_with_windows_changed):
        panel.settings_view.refresh()
    assert not panel.settings_view.toggle.isChecked()


def test_the_app_writes_start_with_windows_only_for_the_installed_exe(monkeypatch, fake_platform):
    monkeypatch.setattr(platform, "set_start_with_windows", fake_platform.set_start_with_windows)
    calls = []
    monkeypatch.setattr(
        platform, "set_start_with_windows", lambda enabled, exe: calls.append((enabled, exe))
    )
    navdeck_app.apply_start_with_windows(True)  # running from source: no exe to put in the list
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    navdeck_app.apply_start_with_windows(False)
    assert calls == [(True, None), (False, Path(sys.executable))]


# --- Default IDE (R17) ----------------------------------------------------------------------


def test_the_dropdown_shows_the_default_ide(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    assert view.dropdown.text() == "VS Code"  # nothing chosen yet: the first, as opening does
    panel.store.set_default_ide(ides[1].id)
    view.refresh()
    assert view.dropdown.toolTip() == "PyCharm 2026.2"  # (the text may be cut by a wide font)


def test_choosing_an_ide_in_the_list_saves_it_at_once(
    qtbot, fake_platform, data_folder, ides, hook
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    rows = ide_rows(view)
    assert len(rows) == 2
    rows[1].findChild(QPushButton, "ideChoice").click()
    assert view.dropdown.toolTip() == "PyCharm 2026.2"
    assert saved(data_folder).settings.default_ide == ides[1].id


def test_the_ide_list_works_with_the_keyboard(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    view.dropdown.showMenu()  # what Space or Alt+↓ on the button does
    popup = QApplication.activePopupWidget()
    assert popup is view.menu
    QTest.keyClick(popup, Qt.Key.Key_Down)
    assert [row.property("active") for row in ide_rows_now(view)] == [True, False]
    QTest.keyClick(popup, Qt.Key.Key_Down)  # the arrows show where they are...
    assert [row.property("active") for row in ide_rows_now(view)] == [False, True]
    QTest.keyClick(popup, Qt.Key.Key_Return)  # ...and Enter chooses that IDE
    assert saved(data_folder).settings.default_ide == ides[1].id
    assert not view.menu.isVisible()


def test_only_custom_ides_have_a_remove_button(
    qtbot, fake_platform, data_folder, ides, hook, monkeypatch
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    exe = data_folder / "tools" / "notepad++.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"")
    panel.store.add_custom_ide(str(exe))
    rows = ide_rows(panel.settings_view)
    assert [len(row.findChildren(QToolButton)) for row in rows] == [0, 0, 1]
    assert rows[2].findChild(QToolButton).toolTip() == "Remove notepad++"
    # Browse for IDE… is the last item, after a separator.
    actions = panel.settings_view.menu.actions()
    assert actions[-1].text() == "Browse for IDE…"
    assert actions[-2].isSeparator()


def test_every_tick_lines_up_when_a_custom_ide_is_listed(
    qtbot, fake_platform, data_folder, ides, hook
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    # Detected IDEs only: name and ✓ column, so the ✓ sits at the right edge.
    assert [row.layout().count() for row in ide_rows(view)] == [2, 2]
    exe = data_folder / "tools" / "zed.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"")
    panel.store.add_custom_ide(str(exe))
    # With a custom IDE every row has a × column (empty on detected IDEs), so the ✓s line up.
    assert [row.layout().count() for row in ide_rows(view)] == [3, 3, 3]


def test_the_dropdown_icon_has_room_for_the_gap_before_the_name(
    qtbot, fake_platform, data_folder, ides, hook
):
    view = settings_panel(qtbot, fake_platform, data_folder, ides, hook).settings_view
    assert (view.dropdown.iconSize().width(), view.dropdown.iconSize().height()) == (20, 16)
    assert not view.dropdown.grab().isNull()  # draws itself, with its own ▾


def test_removing_a_custom_ide_forgets_it_and_falls_back(
    qtbot, fake_platform, data_folder, ides, hook
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    exe = data_folder / "tools" / "notepad++.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"")
    custom = panel.store.add_custom_ide(str(exe))
    panel.store.set_default_ide(custom.exe_path)
    view = panel.settings_view
    view.refresh()
    assert view.dropdown.toolTip() == "notepad++"
    ide_rows(view)[2].findChild(QToolButton).click()
    assert saved(data_folder).custom_ides == []
    assert view.dropdown.text() == "VS Code"  # the default is gone: opening uses the first IDE
    assert [row.findChild(QPushButton, "ideChoice").text() for row in ide_rows(view)] == [
        "VS Code",
        "PyCharm 2026.2",
    ]


def test_browse_in_settings_adds_a_custom_ide_and_makes_it_the_default(
    qtbot, fake_platform, data_folder, ides, hook, monkeypatch
):
    exe = data_folder / "tools" / "my & editor.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (str(exe), ""))
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    panel.settings_view._browse()
    assert panel.settings_view.dropdown.toolTip() == "my & editor"
    assert panel.settings_view.dropdown.text() == "my && editor"  # "&&" shows as one "&"
    restarted = saved(data_folder)
    assert [ide.name for ide in restarted.custom_ides] == ["my & editor"]
    assert restarted.settings.default_ide == restarted.custom_ides[0].exe_path


def test_cancelling_browse_in_settings_changes_nothing(
    qtbot, fake_platform, data_folder, ides, hook, monkeypatch
):
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: ("", ""))
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    panel.settings_view._browse()
    assert panel.store.custom_ides == []
    assert panel.store.settings.default_ide is None


def test_a_very_long_ide_name_is_cut_on_the_button(qtbot, fake_platform, data_folder, ides, hook):
    ides[0].name = "An extremely long IDE name that can never fit on the Default IDE button"
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    assert view.dropdown.text().endswith("…")
    assert view.dropdown.toolTip() == ides[0].name
    assert panel.width() == 420  # the panel did not grow


def test_with_no_ide_the_dropdown_offers_browse(qtbot, fake_platform, data_folder, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, [], hook)
    view = panel.settings_view
    assert view.dropdown.text() == "Browse for IDE…"
    assert ide_rows(view) == []
    assert [action.text() for action in view.menu.actions()] == ["Browse for IDE…"]


# --- Hotkey (R18) ---------------------------------------------------------------------------


def test_recording_a_valid_shortcut_replaces_the_hotkey(
    qtbot, fake_platform, data_folder, ides, hook
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    assert view.recorder.text() == "Ctrl+Alt+P"
    view.recorder.click()
    assert view.recorder.text() == "Press your shortcut…"
    QTest.keyClick(view.recorder, Qt.Key.Key_K, CTRL | SHIFT)
    assert hook.asked == ["Ctrl+Shift+K"]
    assert view.recorder.text() == "Ctrl+Shift+K"
    assert not view.hotkey_message.isVisible()
    assert saved(data_folder).settings.hotkey == "Ctrl+Shift+K"
    # Back on the project screen the empty-state tip would use it; check the grid-less panel too.
    assert panel.store.settings.hotkey == "Ctrl+Shift+K"


def test_the_empty_state_tip_follows_the_hotkey(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook, names=[])
    record(panel.settings_view, Qt.Key.Key_K, CTRL | ALT)
    panel.back_button.click()
    assert panel.empty_tip.text() == "Tip: press Ctrl+Alt+K to open NavDeck."


@pytest.mark.parametrize(
    ("key", "modifiers"),
    [
        (Qt.Key.Key_P, Qt.KeyboardModifier.NoModifier),  # a key alone
        (Qt.Key.Key_P, SHIFT),  # Shift alone is not enough
        (Qt.Key.Key_P, META | CTRL),  # the Windows key is never allowed
        (Qt.Key.Key_Space, CTRL),  # not a letter, number or F-key
        (Qt.Key.Key_F13, CTRL),  # F1 to F12 only
        (Qt.Key.Key_Comma, CTRL | ALT),
    ],
)
def test_an_invalid_shortcut_is_refused_and_the_old_hotkey_stays(
    qtbot, fake_platform, data_folder, ides, hook, key, modifiers
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    record(view, key, modifiers)
    assert view.hotkey_message.isVisible()
    assert view.hotkey_message.text() == "Use Ctrl or Alt with one letter, number or F-key."
    assert view.recorder.text() == "Ctrl+Alt+P"
    assert hook.asked == []  # Windows was never asked
    assert panel.store.settings.hotkey == DEFAULT_HOTKEY


def test_a_hotkey_used_by_another_app_is_refused(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    hook.free = False
    record(view, Qt.Key.Key_K, CTRL | ALT)
    assert hook.asked == ["Ctrl+Alt+K"]
    assert view.hotkey_message.text() == "That shortcut is in use by another app. Try another."
    assert view.recorder.text() == "Ctrl+Alt+P"
    assert panel.store.settings.hotkey == DEFAULT_HOTKEY
    hook.free = True  # a good shortcut afterwards clears the message
    record(view, Qt.Key.Key_J, CTRL | ALT)
    assert not view.hotkey_message.isVisible()
    assert view.recorder.text() == "Ctrl+Alt+J"


def test_esc_cancels_recording_and_a_modifier_alone_waits(
    qtbot, fake_platform, data_folder, ides, hook
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    view.recorder.click()
    QTest.keyClick(view.recorder, Qt.Key.Key_Control, CTRL)  # only Ctrl so far
    assert view.recorder.recording
    QTest.keyClick(view.recorder, Qt.Key.Key_Escape)
    assert not view.recorder.recording
    assert view.recorder.text() == "Ctrl+Alt+P"
    assert hook.asked == []
    assert panel.current_screen == "settings"  # that Esc only cancelled the recording
    assert not view.hotkey_message.isVisible()


def test_leaving_the_recorder_cancels_recording(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    view.recorder.click()
    view.recorder.setFocus()
    view.toggle.setFocus()
    assert not view.recorder.recording
    assert view.recorder.text() == "Ctrl+Alt+P"


def test_the_reset_link_restores_the_default_hotkey(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    record(view, Qt.Key.Key_K, CTRL | SHIFT)
    view.reset_hotkey.click()
    assert hook.asked == ["Ctrl+Shift+K", "Ctrl+Alt+P"]
    assert view.recorder.text() == "Ctrl+Alt+P"
    assert saved(data_folder).settings.hotkey == "Ctrl+Alt+P"
    assert view.reset_hotkey.text() == "Reset to Ctrl+Alt+P"


def test_shortcut_text_writes_modifiers_in_the_standard_order():
    assert shortcut_text(SHIFT | ALT | CTRL, Qt.Key.Key_K) == "Ctrl+Alt+Shift+K"
    assert shortcut_text(CTRL, Qt.Key.Key_F5) == "Ctrl+F5"
    assert shortcut_text(META | ALT, Qt.Key.Key_P) == "Alt+Win+P"


# --- Reset all settings (R27) ---------------------------------------------------------------


def test_reset_restores_the_settings_and_keeps_projects_and_custom_ides(
    qtbot, fake_platform, data_folder, ides, hook
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    exe = data_folder / "tools" / "notepad++.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"")
    panel.store.add_custom_ide(str(exe))
    panel.store.set_default_ide(ides[1].id)
    panel.store.set_start_with_windows(False)
    record(view, Qt.Key.Key_K, CTRL | SHIFT)
    view.refresh()
    hook.asked.clear()

    with qtbot.waitSignal(view.start_with_windows_changed, timeout=1000) as signal:
        view.reset_button.click()
    assert signal.args == [True]
    assert hook.asked == ["Ctrl+Alt+P"]
    assert view.reset_message.isVisible()
    assert view.reset_message.text() == "Settings reset"  # no confirmation question first
    assert view.toggle.isChecked()
    assert view.recorder.text() == "Ctrl+Alt+P"
    assert view.dropdown.text() == "VS Code"  # re-chosen by the fixed order

    restarted = saved(data_folder)
    assert restarted.settings.start_with_windows is True
    assert restarted.settings.hotkey == "Ctrl+Alt+P"
    assert restarted.settings.default_ide == ides[0].id
    assert len(restarted.projects) == len(SIX)
    assert [ide.name for ide in restarted.custom_ides] == ["notepad++"]


def test_reset_without_any_ide_leaves_no_default(qtbot, fake_platform, data_folder, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, [], hook)
    panel.store.set_default_ide("c:\\gone\\code.exe")
    panel.settings_view.reset_button.click()
    assert saved(data_folder).settings.default_ide is None


def test_the_reset_message_is_gone_when_settings_is_shown_again(
    qtbot, fake_platform, data_folder, ides, hook, still
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    panel.settings_view.reset_button.click()
    panel.back_button.click()
    panel.show_settings()
    assert not panel.settings_view.reset_message.isVisible()


def test_settings_survive_a_restart(qtbot, fake_platform, data_folder, ides, hook):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    view.toggle.click()
    ide_rows(view)[1].findChild(QPushButton, "ideChoice").click()
    record(view, Qt.Key.Key_F9, CTRL)

    again = Panel(saved(data_folder), build_theme(fake_platform.get_appearance()), ides)
    qtbot.addWidget(again)
    assert not again.settings_view.toggle.isChecked()
    assert again.settings_view.dropdown.toolTip() == "PyCharm 2026.2"
    assert again.settings_view.recorder.text() == "Ctrl+F9"


def test_the_footer_shows_the_version(qtbot, fake_platform, data_folder, ides, hook):
    from navdeck import __version__

    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    texts = [label.text() for label in panel.settings_view.findChildren(type(panel.title_label))]
    assert f"NavDeck v{__version__}" in texts


def test_hammering_screens_and_keys_ends_in_a_consistent_state(
    qtbot, fake_platform, data_folder, ides, hook
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    for _ in range(15):
        panel.show_settings()
        panel.back_button.click()
        panel.settings_button.click()
        QTest.keyClick(panel, Qt.Key.Key_Escape)
        panel.hide_panel()
        panel.show_settings()  # opens a hidden panel straight on Settings
        panel.settings_view.recorder.click()
        QTest.keyClick(panel.settings_view.recorder, Qt.Key.Key_Escape)
    qtbot.wait(400)  # let the last slide finish
    assert panel.isVisible()
    assert panel.current_screen == "settings"
    assert panel.settings_view.isVisible()
    assert not panel.grid.isVisible()
    assert panel.width() == 420
    assert panel.store.settings.hotkey == DEFAULT_HOTKEY


def test_reset_keeps_the_current_hotkey_when_ctrl_alt_p_is_taken(
    qtbot, fake_platform, data_folder, ides, hook
):
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    view = panel.settings_view
    panel.store.set_start_with_windows(False)
    record(view, Qt.Key.Key_K, CTRL | SHIFT)
    view.refresh()
    hook.free = False  # another app has Ctrl+Alt+P now
    view.reset_button.click()
    assert hook.asked[-1] == "Ctrl+Alt+P"
    assert view.recorder.text() == "Ctrl+Shift+K"
    assert view.hotkey_message.isVisible()
    assert view.hotkey_message.text() == "That shortcut is in use by another app. Try another."
    assert view.reset_message.text() == "Settings reset"
    restarted = saved(data_folder)
    assert restarted.settings.hotkey == "Ctrl+Shift+K"  # the one that still works
    assert restarted.settings.start_with_windows is True  # the rest was reset


def test_a_digit_with_shift_is_recorded_as_the_digit(qtbot, fake_platform, data_folder, ides, hook):
    """Qt calls Shift+1 "!"; Windows' own key code (0x31) says which key it is."""
    panel = settings_panel(qtbot, fake_platform, data_folder, ides, hook)
    panel.settings_view.recorder.click()
    event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Exclam, CTRL | SHIFT, 0, 0x31, 0)
    QApplication.sendEvent(panel.settings_view.recorder, event)
    assert hook.asked == ["Ctrl+Shift+1"]
