"""Offscreen tests for the panel and the tile grid: tiles, search, empty states, keys (C5)."""

import pytest
from PySide6.QtCore import Qt

from navdeck.models import LABEL_LIVE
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
