"""Offscreen tests for the first launch (R20): the IDE picker, then the empty state.

The panel helper make_panel() comes from test_panel.py, the `ides` and `launcher` fixtures from
conftest.py. No test starts a real IDE; the fake IDEs are empty files.
"""

import json

import pytest
from PySide6.QtWidgets import QFileDialog
from test_panel import SIX, make_panel

from navdeck.project_store import DATA_FILE_NAME, ProjectStore

pytestmark = pytest.mark.usefixtures("launcher")  # no test starts a real IDE


def shown_picker(qtbot, fake_platform, data_folder, found):
    """A panel on a first launch: an empty store (no data file yet) showing the IDE picker."""
    panel = make_panel(qtbot, fake_platform, data_folder, [], found)
    panel.show_ide_picker()
    return panel


def data_file(data_folder) -> dict:
    """What is in navdeck.json now."""
    return json.loads((data_folder / DATA_FILE_NAME).read_text(encoding="utf-8"))


def test_picker_lists_the_ides_with_the_first_chosen(qtbot, fake_platform, data_folder, ides):
    panel = shown_picker(qtbot, fake_platform, data_folder, ides)
    assert panel.current_screen == "picker"
    assert panel.title_label.text() == "Choose your default IDE"
    assert [radio.text() for radio, _ in panel.picker.radios] == ["VS Code", "PyCharm 2026.2"]
    assert panel.picker.selected_id() == ides[0].id  # VS Code, the first by the fixed order
    assert not panel.picker.none_label.isVisible()
    assert panel.picker.continue_button.isVisible()
    # No +, gear, search or project content on this screen; × stays.
    for hidden in (panel.add_button, panel.settings_button, panel.search, panel.empty_state):
        assert not hidden.isVisible()
    assert panel.hide_button.isVisible()
    assert not (data_folder / DATA_FILE_NAME).exists()  # nothing is saved before Continue


def test_a_single_ide_is_shown_chosen(qtbot, fake_platform, data_folder, ides):
    panel = shown_picker(qtbot, fake_platform, data_folder, ides[1:])
    assert len(panel.picker.radios) == 1
    assert panel.picker.selected_id() == ides[1].id


def test_a_very_long_ide_name_is_cut_in_the_picker(qtbot, fake_platform, data_folder, ides):
    ides[0].name = "IntelliJ IDEA Ultimate 2026.2.1 Early Access Preview Build 262.9437.185"
    panel = shown_picker(qtbot, fake_platform, data_folder, ides)
    long_radio, short_radio = (radio for radio, _ in panel.picker.radios)
    assert long_radio.text().endswith("…")
    assert long_radio.toolTip() == ides[0].name  # the full name
    assert short_radio.text() == "PyCharm 2026.2"
    assert short_radio.toolTip() == ""
    assert panel.width() == 420  # the panel did not grow


def test_continue_saves_the_default_ide_and_shows_the_empty_state(
    qtbot, fake_platform, data_folder, ides
):
    panel = shown_picker(qtbot, fake_platform, data_folder, ides)
    panel.picker.radios[1][0].setChecked(True)  # the user picks PyCharm
    with qtbot.waitSignal(panel.first_launch_done, timeout=1000):
        panel.picker.continue_button.click()
    assert panel.current_screen == "project"
    assert panel.empty_state.isVisible()
    assert not panel.picker.isVisible()
    assert panel.title_label.text() == "NavDeck"
    assert data_file(data_folder)["settings"]["default_ide"] == ides[1].id


def test_no_ides_offers_browse_and_skip(qtbot, fake_platform, data_folder):
    panel = shown_picker(qtbot, fake_platform, data_folder, [])
    picker = panel.picker
    assert picker.none_label.isVisible()
    assert picker.none_label.text() == "No IDEs found. Browse for your IDE, or skip for now."
    assert picker.browse_button.isVisible()
    assert picker.skip_button.isVisible()
    assert not picker.continue_button.isVisible()
    assert not picker.list_frame.isVisible()
    with qtbot.waitSignal(panel.first_launch_done, timeout=1000):
        picker.skip_button.click()
    assert panel.empty_state.isVisible()
    assert data_file(data_folder)["settings"]["default_ide"] is None  # skipped: the file exists


def test_a_skipped_launch_makes_opening_say_no_ide(qtbot, fake_platform, data_folder, launcher):
    panel = shown_picker(qtbot, fake_platform, data_folder, [])
    panel.picker.skip_button.click()
    folder = data_folder / "projects" / "alpha"
    folder.mkdir(parents=True)
    panel.store.add_project(str(folder))
    messages = []
    panel.notify.connect(messages.append)
    panel.open_project(panel.store.projects[0].id)
    assert messages == ["No IDE found. Choose one in Settings."]
    assert launcher.calls == []


def test_browse_in_the_picker_adds_a_custom_ide_and_chooses_it(
    qtbot, fake_platform, data_folder, monkeypatch
):
    exe = data_folder / "tools" / "notepad++.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (str(exe), ""))
    panel = shown_picker(qtbot, fake_platform, data_folder, [])  # none found at first
    panel.picker.browse_button.click()
    assert [radio.text() for radio, _ in panel.picker.radios] == ["notepad++"]
    assert panel.picker.continue_button.isVisible()  # there is something to continue with now
    assert not panel.picker.none_label.isVisible()
    panel.picker.continue_button.click()
    saved = data_file(data_folder)
    assert saved["settings"]["default_ide"] == saved["custom_ides"][0]["exe_path"]


def test_cancelling_browse_in_the_picker_changes_nothing(
    qtbot, fake_platform, data_folder, ides, monkeypatch
):
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: ("", ""))
    panel = shown_picker(qtbot, fake_platform, data_folder, ides)
    panel.picker.radios[1][0].setChecked(True)
    panel.picker.browse_button.click()
    assert panel.picker.selected_id() == ides[1].id
    assert panel.store.custom_ides == []


def test_no_projects_can_be_added_until_the_picker_is_finished(
    qtbot, fake_platform, data_folder, ides, monkeypatch
):
    def fail(*args):
        raise AssertionError("no folder picker may open on the IDE picker screen")

    monkeypatch.setattr(QFileDialog, "getExistingDirectory", fail)
    panel = shown_picker(qtbot, fake_platform, data_folder, ides)
    panel.ask_for_folder()  # the tray's "Add project…"
    folder = data_folder / "projects" / "alpha"
    folder.mkdir(parents=True)
    panel.add_folders([str(folder)])  # a drop
    assert panel.store.projects == []
    assert not (data_folder / DATA_FILE_NAME).exists()


def test_the_tray_settings_item_only_opens_the_panel_during_the_picker(
    qtbot, fake_platform, data_folder, ides, still
):
    panel = shown_picker(qtbot, fake_platform, data_folder, ides)
    panel.show_settings()
    assert panel.current_screen == "picker"


def test_the_picker_stays_until_finished_even_if_hidden(
    qtbot, fake_platform, data_folder, ides, still
):
    panel = shown_picker(qtbot, fake_platform, data_folder, ides)
    panel.hide_panel()
    assert not panel.isVisible()
    panel.show_panel()
    assert panel.current_screen == "picker"
    assert panel.picker.isVisible()


def test_after_continue_the_data_file_exists_so_it_is_not_a_first_launch_again(
    qtbot, fake_platform, data_folder, ides
):
    panel = shown_picker(qtbot, fake_platform, data_folder, ides)
    assert ProjectStore(data_folder).load().first_launch is True
    panel.picker.continue_button.click()
    assert ProjectStore(data_folder).load().first_launch is False


def test_a_panel_with_projects_starts_on_the_project_screen(
    qtbot, fake_platform, data_folder, ides
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX, ides)
    assert panel.current_screen == "project"
    assert not panel.picker.isVisible()
    assert not panel.settings_view.isVisible()
    assert panel.grid.isVisible()
