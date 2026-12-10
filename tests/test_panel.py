"""Offscreen tests for the panel and the tile grid: tiles, search, empty states, keys (C5);
adding, removing with Undo, pinning, labels and the right-click menu (C6)."""

import json

import pytest
from PySide6.QtCore import QMimeData, QPoint, QPointF, Qt, QUrl
from PySide6.QtGui import QContextMenuEvent, QDropEvent
from PySide6.QtWidgets import QFileDialog, QLabel, QMenu

from navdeck.models import LABEL_COMPLETED, LABEL_IN_PROGRESS, LABEL_LIVE
from navdeck.panel import Panel
from navdeck.project_store import ProjectStore
from navdeck.theme import SIZES, build_theme
from navdeck.tile_grid import accessible_name, to_qcolor


def make_panel(qtbot, fake_platform, data_folder, names: list[str]) -> Panel:
    """Build a shown panel whose store holds one project per name."""
    store = ProjectStore(data_folder)
    for name in names:
        store.add_project(str(data_folder / "projects" / name))
    panel = Panel(store, build_theme(fake_platform.get_appearance()))
    qtbot.addWidget(panel)  # pytest-qt closes and cleans up the window after the test
    with qtbot.waitActive(panel):  # focus only moves inside the active window
        panel.show()
        panel.activateWindow()
    return panel


def shown_names(panel: Panel) -> list[str]:
    """The project names of the tiles in the grid, in order."""
    return [tile.project.name for tile in panel.grid.tiles]


SIX = ["delta", "alpha", "foxtrot", "charlie", "echo", "bravo"]


def test_panel_window_is_titled_navdeck(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    assert panel.windowTitle() == "NavDeck"
    assert panel.width() == SIZES["panel_width"]


def test_tiles_match_the_store_in_display_order(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    zeta, _ = panel.store.add_project(str(data_folder / "projects" / "zeta"))
    panel.store.set_pinned(zeta.id, True)
    panel.refresh()
    assert shown_names(panel) == ["zeta", "alpha", "bravo", "charlie", "delta", "echo", "foxtrot"]
    assert panel.grid.isVisible()
    assert not panel.empty_state.isVisible()


def test_search_filters_keeps_order_and_highlights_the_first(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, ["weekly-report", "pearl-pdf", "pdf-b"])
    qtbot.keyClicks(panel.search, "PDF")
    assert shown_names(panel) == ["pdf-b", "pearl-pdf"]
    assert panel.grid.highlighted == 0
    assert panel.grid.tiles[0].highlighted


def test_enter_in_search_opens_the_first_match(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, ["weekly-report", "pearl-pdf"])
    qtbot.keyClicks(panel.search, "pdf")
    with qtbot.waitSignal(panel.open_requested) as signal:
        qtbot.keyClick(panel.search, Qt.Key.Key_Return)
    assert signal.args == [panel.grid.tiles[0].project.id]


def test_no_search_text_means_no_highlight(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    assert panel.grid.highlighted is None


def test_empty_store_shows_the_empty_state_with_the_hotkey(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    assert panel.empty_state.isVisible()
    assert not panel.grid.isVisible()
    assert not panel.no_results.isVisible()
    assert panel.empty_tip.text() == "Tip: press Ctrl+Alt+P to open NavDeck."


def test_no_matches_shows_the_message_and_clear_search_works(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.keyClicks(panel.search, "zzz")
    assert panel.no_results.isVisible()
    assert not panel.grid.isVisible()
    assert panel.no_results_label.text() == 'No projects match "zzz"'
    panel._clear_search()
    assert panel.search.text() == ""
    assert len(panel.grid.tiles) == 6


def test_arrow_keys_move_the_highlight_in_two_dimensions(qtbot, fake_platform, data_folder):
    # R21: given 6 tiles, ↓ then → then ↓ puts the highlight on the 5th tile.
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.keyClick(panel.search, Qt.Key.Key_Down)
    assert panel.grid.highlighted == 0
    qtbot.keyClick(panel.grid, Qt.Key.Key_Right)
    qtbot.keyClick(panel.grid, Qt.Key.Key_Down)
    assert panel.grid.highlighted == 4
    qtbot.keyClick(panel.grid, Qt.Key.Key_Left)
    assert panel.grid.highlighted == 3


def test_down_with_no_tile_below_goes_to_the_last_tile(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX + ["golf"])  # 7 tiles
    qtbot.keyClick(panel.search, Qt.Key.Key_Down)
    panel.grid.set_highlight(5)
    qtbot.keyClick(panel.grid, Qt.Key.Key_Down)
    assert panel.grid.highlighted == 6
    qtbot.keyClick(panel.grid, Qt.Key.Key_Down)  # already on the last row: stays
    assert panel.grid.highlighted == 6


def test_up_from_the_top_row_returns_to_search(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.keyClick(panel.search, Qt.Key.Key_Down)
    assert panel.grid.hasFocus()
    qtbot.keyClick(panel.grid, Qt.Key.Key_Up)
    assert panel.search.hasFocus()
    assert panel.grid.highlighted is None


def test_typing_on_the_grid_goes_into_the_search_box(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.keyClick(panel.search, Qt.Key.Key_Down)
    qtbot.keyClicks(panel.grid, "ec")
    assert panel.search.hasFocus()
    assert panel.search.text() == "ec"
    assert shown_names(panel) == ["echo"]


def test_enter_on_the_grid_opens_the_highlighted_tile(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.keyClick(panel.search, Qt.Key.Key_Down)
    qtbot.keyClick(panel.grid, Qt.Key.Key_Right)
    with qtbot.waitSignal(panel.open_requested) as signal:
        qtbot.keyClick(panel.grid, Qt.Key.Key_Return)
    assert signal.args == [panel.grid.tiles[1].project.id]


def test_clicking_a_tile_asks_to_open_it(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    tile = panel.grid.tiles[2]
    with qtbot.waitSignal(panel.open_requested) as signal:
        qtbot.mouseClick(tile, Qt.MouseButton.LeftButton)
    assert signal.args == [tile.project.id]


def test_esc_clears_the_search_then_closes(qtbot, fake_platform, data_folder):
    # R21: given search text "pe", Esc clears it and the panel stays; a second Esc hides it.
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.keyClicks(panel.search, "pe")
    qtbot.keyClick(panel.search, Qt.Key.Key_Escape)
    assert panel.search.text() == ""
    assert panel.isVisible()
    qtbot.keyClick(panel.search, Qt.Key.Key_Escape)
    assert not panel.isVisible()


def test_empty_cells_get_no_lines(qtbot, fake_platform, data_folder):
    # 7 tiles: tiles 5 and 6 have nothing below them; tile 7 ends the grid on the right.
    panel = make_panel(qtbot, fake_platform, data_folder, SIX + ["golf"])
    rights = [tile.draw_right for tile in panel.grid.tiles]
    bottoms = [tile.draw_bottom for tile in panel.grid.tiles]
    assert rights == [False, False, True, False, False, True, True]
    assert bottoms == [False, False, False, False, True, True, True]


def test_columns_are_equal_even_with_one_tile(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, ["only-one"])
    tile_width = panel.grid.tiles[0].width()
    assert abs(tile_width - panel.grid.viewport().width() / 3) <= 1


def test_grid_shows_five_rows_then_scrolls(qtbot, fake_platform, data_folder):
    names = [f"project-{number:02d}" for number in range(20)]
    panel = make_panel(qtbot, fake_platform, data_folder, names)
    assert panel.grid.height() == SIZES["visible_rows"] * SIZES["tile_height"]
    assert panel.grid.verticalScrollBar().maximum() > 0
    qtbot.keyClick(panel.search, Qt.Key.Key_Down)
    for _ in range(6):
        qtbot.keyClick(panel.grid, Qt.Key.Key_Down)  # down to row 7, below the visible rows
    assert panel.grid.highlighted == 18
    assert panel.grid.verticalScrollBar().value() > 0  # scrolled to keep the highlight in view


def test_panel_height_follows_the_rows(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)  # 2 rows
    top_part = 2 * SIZES["panel_padding"] + SIZES["header_height"] + SIZES["search_height"]
    top_part += 2 * SIZES["gap_section"]
    assert panel.height() == top_part + 2 * SIZES["tile_height"]


def test_long_names_are_cut_and_the_tooltip_has_name_and_path(qtbot, fake_platform, data_folder):
    long_name = "a very long project folder name that never seems to end at all"
    panel = make_panel(qtbot, fake_platform, data_folder, [long_name])
    tile = panel.grid.tiles[0]
    assert tile.name_label.text().endswith("…")
    assert tile.toolTip() == f"{long_name}\n{tile.project.path}"


def test_unicode_and_space_names_are_shown(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, ["café ünï 项目", "my project"])
    assert shown_names(panel) == ["café ünï 项目", "my project"]
    # setText, because Qt's keyClicks test helper crashes on characters outside ASCII.
    panel.search.setText("项目")
    assert shown_names(panel) == ["café ünï 项目"]


def test_accessible_name_lists_label_and_pin(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, ["pearl-pdf"])
    project = panel.store.projects[0]
    assert accessible_name(project) == "pearl-pdf, no label"
    project.label = LABEL_LIVE
    project.pinned = True
    assert accessible_name(project) == "pearl-pdf, Live, pinned"


@pytest.mark.parametrize(
    ("token", "rgba"),
    [
        ("#1A1A1A", (26, 26, 26, 255)),
        ("rgba(255,255,255,0.80)", (255, 255, 255, 204)),
        ("transparent", (0, 0, 0, 0)),
    ],
)
def test_colour_tokens_become_qcolors(qtbot, token, rgba):
    color = to_qcolor(token)
    assert (color.red(), color.green(), color.blue(), color.alpha()) == rgba


# --- C6: adding, removing with Undo, pinning, labels, right-click menu ---------------------------


def saved_names(data_folder) -> list[str]:
    """The project names in the saved navdeck.json, as a fresh start would read them."""
    data = json.loads((data_folder / "navdeck.json").read_text(encoding="utf-8"))
    return sorted(project["name"] for project in data["projects"])


def make_folder(data_folder, name: str) -> str:
    """Create a real folder for a test project and return its path."""
    folder = data_folder / "real" / name
    folder.mkdir(parents=True)
    return str(folder)


def drop(panel, paths: list[str]) -> None:
    """Drop these paths on the panel, as File Explorer would."""
    mime = QMimeData()
    mime.setUrls([QUrl.fromLocalFile(path) for path in paths])
    event = QDropEvent(
        QPointF(20, 20),
        Qt.DropAction.CopyAction,
        mime,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    panel.dropEvent(event)


def menu_action(menu: QMenu, text: str):
    """Return the menu item with this text, also looking inside submenus."""
    for action in menu.actions():
        if action.text() == text:
            return action
        if action.menu() is not None:
            found = menu_action(action.menu(), text)
            if found is not None:
                return found
    return None


def test_plus_button_adds_the_chosen_folder(qtbot, fake_platform, data_folder, monkeypatch):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    folder = make_folder(data_folder, "pearl-pdf")
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda parent: folder)
    qtbot.mouseClick(panel.add_button, Qt.MouseButton.LeftButton)
    assert shown_names(panel) == ["pearl-pdf"]
    assert panel.grid.isVisible()
    assert not panel.empty_state.isVisible()
    assert saved_names(data_folder) == ["pearl-pdf"]


def test_empty_state_button_also_adds(qtbot, fake_platform, data_folder, monkeypatch):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    folder = make_folder(data_folder, "my project")
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda parent: folder)
    qtbot.mouseClick(panel.empty_button, Qt.MouseButton.LeftButton)
    assert shown_names(panel) == ["my project"]


def test_cancelling_the_folder_picker_adds_nothing(qtbot, fake_platform, data_folder, monkeypatch):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda parent: "")
    qtbot.mouseClick(panel.add_button, Qt.MouseButton.LeftButton)
    assert len(panel.grid.tiles) == 6


def test_duplicate_is_rejected_highlighted_and_announced(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.keyClicks(panel.search, "zzz")  # the duplicate is hidden by the search at first
    echo = next(p for p in panel.store.projects if p.name == "echo")
    panel.add_folders([echo.path.upper()])  # same folder, other capitals
    assert len(panel.store.projects) == 6
    assert panel.search.text() == ""
    assert panel.grid.highlighted == panel.grid.index_of(echo.id)
    assert panel.message.isVisible()
    assert panel.message.label.text() == "echo is already in NavDeck"


def test_dropping_folders_adds_them_and_a_file_shows_a_message(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    first = make_folder(data_folder, "café 项目")
    second = make_folder(data_folder, "second one")
    a_file = data_folder / "notes.txt"
    a_file.write_text("not a folder", encoding="utf-8")
    drop(panel, [first, second, str(a_file)])
    assert shown_names(panel) == ["café 项目", "second one"]
    assert panel.message.label.text() == "Drop a folder, not a file"
    assert saved_names(data_folder) == ["café 项目", "second one"]


def test_dropping_only_a_file_adds_nothing(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    a_file = data_folder / "notes.txt"
    a_file.write_text("not a folder", encoding="utf-8")
    drop(panel, [str(a_file)])
    assert panel.store.projects == []
    assert panel.empty_state.isVisible()
    assert panel.message.label.text() == "Drop a folder, not a file"


def test_message_pop_up_sits_above_the_panel_and_hides(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.message.timer.setInterval(20)  # instead of 4 s
    panel.message.show_message("echo is already in NavDeck")
    assert panel.message.width() == SIZES["panel_width"]
    assert panel.message.geometry().bottom() < panel.frameGeometry().top()
    qtbot.waitUntil(lambda: not panel.message.isVisible())


def test_message_pop_up_hides_with_the_panel(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.message.show_message("Drop a folder, not a file")
    panel.close()
    assert not panel.message.isVisible()


def test_remove_then_undo_restores_everything(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    echo = next(p for p in panel.store.projects if p.name == "echo")
    panel.store.set_label(echo.id, LABEL_LIVE)
    panel.store.set_pinned(echo.id, True)
    panel.store.set_saved_ide(echo.id, "c:\\fake\\code.exe")
    before = (echo.id, echo.name, echo.path, echo.pinned, echo.label, echo.saved_ide)
    before += (echo.added_at,)
    panel.refresh()
    panel.remove_project(echo.id)
    assert "echo" not in shown_names(panel)
    assert "echo" not in saved_names(data_folder)
    assert panel.undo_bar.isVisible()
    assert panel.undo_label.text() == "echo removed"
    panel.undo_remove()
    restored = panel.grid.tiles[0].project  # pinned, so first again
    after = (restored.id, restored.name, restored.path, restored.pinned, restored.label)
    after += (restored.saved_ide, restored.added_at)
    assert after == before
    assert not panel.undo_bar.isVisible()
    assert "echo" in saved_names(data_folder)


def test_removal_is_final_after_five_seconds(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    assert panel.undo_timer.interval() == 5000
    panel.undo_timer.setInterval(20)  # instead of 5 s
    panel.remove_project(panel.grid.tiles[0].project.id)
    qtbot.waitUntil(lambda: not panel.undo_bar.isVisible())
    assert panel.removed_project is None
    panel.undo_remove()  # Undo after the bar is gone does nothing
    assert len(panel.store.projects) == 5


def test_only_the_latest_removal_can_be_undone(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    alpha, bravo = panel.grid.tiles[0].project, panel.grid.tiles[1].project
    panel.remove_project(alpha.id)
    panel.remove_project(bravo.id)
    assert panel.undo_label.text() == "bravo removed"
    panel.undo_remove()
    assert shown_names(panel) == ["bravo", "charlie", "delta", "echo", "foxtrot"]


def test_removing_the_last_project_shows_the_empty_state_with_undo(
    qtbot, fake_platform, data_folder
):
    panel = make_panel(qtbot, fake_platform, data_folder, ["only-one"])
    panel.remove_project(panel.grid.tiles[0].project.id)
    assert panel.empty_state.isVisible()
    assert panel.undo_bar.isVisible()
    panel.undo_remove()
    assert shown_names(panel) == ["only-one"]


def test_long_name_is_cut_in_the_undo_bar(qtbot, fake_platform, data_folder):
    long_name = "a very long project folder name that never seems to end at all, really"
    panel = make_panel(qtbot, fake_platform, data_folder, [long_name])
    panel.remove_project(panel.grid.tiles[0].project.id)
    assert panel.undo_label.text().endswith("… removed")


def test_clicking_the_hover_pin_pins_and_moves_the_tile_first(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    tile = panel.grid.tiles[5]  # foxtrot
    assert not tile.pin_icon.isVisible()
    tile.enterEvent(None)  # the mouse is over the tile: the pin shows
    assert tile.pin_icon.isVisible()
    pin_centre = tile.pin_icon.geometry().center()
    with qtbot.assertNotEmitted(panel.open_requested):
        qtbot.mouseClick(tile, Qt.MouseButton.LeftButton, pos=pin_centre)
    first = panel.grid.tiles[0]
    assert first.project.name == "foxtrot"
    assert first.project.pinned
    assert first.pin_icon.isVisible()  # a pinned tile always shows its pin


def test_menu_pins_and_unpins(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    delta = panel.grid.tiles[3].project
    menu_action(panel.grid.build_menu(delta), "Pin").trigger()
    assert shown_names(panel)[0] == "delta"
    menu = panel.grid.build_menu(delta)
    assert menu_action(menu, "Pin") is None
    menu_action(menu, "Unpin").trigger()
    assert shown_names(panel) == ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot"]


def test_menu_sets_labels_and_ticks_the_current_one(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, ["pearl-pdf"])
    project = panel.store.projects[0]
    for text, label in [("Live", LABEL_LIVE), ("In Progress", LABEL_IN_PROGRESS)]:
        menu_action(panel.grid.build_menu(project), text).trigger()
        assert project.label == label
    menu_action(panel.grid.build_menu(project), "Completed").trigger()
    pill_texts = [label.text() for label in panel.grid.tiles[0].findChildren(QLabel)]
    assert "Completed" in pill_texts
    menu = panel.grid.build_menu(project)
    assert not menu_action(menu, "Completed").icon().isNull()  # ticked
    assert menu_action(menu, "Live").icon().isNull()
    menu_action(menu, "No label").trigger()
    assert project.label is None
    pill_texts = [label.text() for label in panel.grid.tiles[0].findChildren(QLabel)]
    assert "Completed" not in pill_texts
    assert not menu_action(panel.grid.build_menu(project), "No label").icon().isNull()


def test_menu_remove_removes_with_undo(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    alpha = panel.grid.tiles[0].project
    menu_action(panel.grid.build_menu(alpha), "Remove from NavDeck").trigger()
    assert "alpha" not in shown_names(panel)
    assert panel.undo_label.text() == "alpha removed"


def test_menu_key_opens_the_menu_for_the_highlighted_tile(
    qtbot, fake_platform, data_folder, monkeypatch
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    shown = []  # the menu itself would wait for a click, so only record what was asked for
    monkeypatch.setattr(panel.grid, "show_menu", lambda project_id, at: shown.append(project_id))
    qtbot.keyClick(panel.search, Qt.Key.Key_Down)
    qtbot.keyClick(panel.grid, Qt.Key.Key_Right)
    # What Windows sends for the Menu key or Shift+F10.
    panel.grid.contextMenuEvent(
        QContextMenuEvent(QContextMenuEvent.Reason.Keyboard, QPoint(), QPoint())
    )
    assert shown == [panel.grid.tiles[1].project.id]


def test_every_change_survives_a_restart(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    alpha, bravo = panel.grid.tiles[0].project, panel.grid.tiles[1].project
    panel.grid.pin_toggled.emit(bravo.id)
    panel.grid.label_chosen.emit(bravo.id, LABEL_COMPLETED)
    panel.remove_project(alpha.id)
    restarted = ProjectStore(data_folder)
    restarted.load()
    names = [project.name for project in restarted.sorted_projects(set())]
    assert names == ["bravo", "charlie", "delta", "echo", "foxtrot"]
    saved_bravo = next(p for p in restarted.projects if p.name == "bravo")
    assert saved_bravo.pinned
    assert saved_bravo.label == LABEL_COMPLETED


def test_panel_height_follows_removal_and_the_undo_bar(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX + ["golf"])  # 3 rows
    three_rows = panel.height()
    panel.remove_project(panel.grid.tiles[6].project.id)  # 2 rows + the Undo bar
    expected = three_rows - SIZES["tile_height"] + SIZES["undo_bar_height"]
    assert panel.height() == expected
    panel._end_undo()
    assert panel.height() == three_rows - SIZES["tile_height"]
