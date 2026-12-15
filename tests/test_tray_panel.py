"""Offscreen tests for C8: the panel's place and motion, the tray icon, single copy, menu spacing.

The panel helper make_panel() comes from test_panel.py.
"""

import uuid

import pytest
from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtWidgets import QApplication, QFileDialog, QSystemTrayIcon, QWidget
from test_panel import SIX, make_panel

from navdeck import app as navdeck_app
from navdeck.models import Project
from navdeck.panel import panel_position, taskbar_edge
from navdeck.theme import SIZES, build_theme, style_sheet
from navdeck.tile_grid import TileGrid
from navdeck.tray import Tray

SCREEN = QRect(0, 0, 1920, 1080)
SIZE = QSize(420, 500)


class FakeScreen:
    """A screen of a chosen size, with a 40 px taskbar on one edge."""

    def __init__(self, edge: str, width: int = 1920, height: int = 1080):
        self.whole = QRect(0, 0, width, height)
        cut = {"bottom": (0, 0, 0, -40), "top": (0, 40, 0, 0), "left": (40, 0, 0, 0)}
        cut["right"] = (0, 0, -40, 0)
        self.free = self.whole.adjusted(*cut[edge])

    def geometry(self) -> QRect:
        return self.whole

    def availableGeometry(self) -> QRect:
        return self.free


@pytest.mark.parametrize(
    ("available", "edge", "corner"),
    [
        (QRect(0, 0, 1920, 1040), "bottom", (1492, 532)),  # 8 px above the taskbar and from right
        (QRect(0, 40, 1920, 1040), "top", (1492, 48)),
        (QRect(40, 0, 1880, 1080), "left", (48, 572)),
        (QRect(0, 0, 1880, 1080), "right", (1452, 572)),
        (SCREEN, "bottom", (1492, 572)),  # no taskbar (or auto-hide): bottom-right corner
    ],
)
def test_panel_goes_to_the_tray_corner_for_every_taskbar_edge(available, edge, corner):
    assert taskbar_edge(SCREEN, available) == edge
    spot = panel_position(SCREEN, available, SIZE)
    assert (spot.x(), spot.y()) == corner


def test_panel_position_on_a_second_monitor_left_of_the_first():
    screen = QRect(-1280, 0, 1280, 1024)
    spot = panel_position(screen, screen, SIZE)
    assert (spot.x(), spot.y()) == (-428, 516)


def test_the_panel_is_frameless_on_top_and_off_the_taskbar(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    for flag in (
        Qt.WindowType.Tool,
        Qt.WindowType.FramelessWindowHint,
        Qt.WindowType.WindowStaysOnTopHint,
    ):
        assert panel.windowFlags() & flag == flag


def test_show_panel_puts_it_by_the_corner_and_it_stays_there(
    qtbot, fake_platform, data_folder, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    screen = QApplication.primaryScreen()
    expected = panel_position(screen.geometry(), screen.availableGeometry(), panel.size())
    assert panel.pos() == expected
    bottom, height = panel.geometry().bottom(), panel.height()
    panel.search.setText("alp")  # fewer rows: the panel gets shorter, its corner stays put
    assert panel.height() == height - SIZES["tile_height"]
    assert panel.geometry().bottom() == bottom


def test_every_opening_starts_with_an_empty_search(qtbot, fake_platform, data_folder, still):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.search.setText("alp")
    panel.hide_panel()
    assert not panel.isVisible()
    panel.show_panel()
    assert panel.search.text() == "" and len(panel.grid.tiles) == 6


def test_show_or_hide_is_what_a_tray_click_does(qtbot, fake_platform, data_folder, still):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.show_or_hide()
    assert not panel.isVisible()
    panel.show_or_hide()
    assert panel.isVisible()


def test_toggle_brings_a_panel_without_focus_forward(qtbot, fake_platform, data_folder, still):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    other = QWidget()
    qtbot.addWidget(other)
    with qtbot.waitActive(other):
        other.show()
        other.activateWindow()
    panel.toggle()  # open but behind: forward, not hidden (R04)
    assert panel.isVisible()
    qtbot.waitUntil(panel.isActiveWindow)
    panel.toggle()  # open and focused: hide
    assert not panel.isVisible()


def test_hide_slides_away_and_showing_again_turns_it_round(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.waitUntil(lambda: panel.glide.position == 1)
    rest = panel.pos()
    panel.hide_panel()
    assert panel.isVisible() and not panel.is_open()  # still on screen, on its way out
    qtbot.waitUntil(lambda: panel.glide.position < 0.8)
    panel.show_panel()  # interrupted: back from where it is
    assert panel.is_open()
    qtbot.waitUntil(lambda: panel.glide.position == 1)
    assert panel.isVisible() and panel.pos() == rest


def test_hammering_show_and_hide_ends_in_the_last_state(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    for number in range(40):
        panel.show_or_hide()
        qtbot.wait(number % 3 * 10)
    panel.show_panel()
    qtbot.waitUntil(lambda: panel.glide.position == 1)
    assert panel.isVisible() and panel.pos() == panel.home
    panel.hide_panel()
    qtbot.waitUntil(lambda: not panel.isVisible())


def test_a_very_small_screen_gives_a_shorter_scrolling_grid(
    qtbot, fake_platform, data_folder, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, [f"p{n:02}" for n in range(30)])
    panel.screen_of_panel = FakeScreen("bottom", 800, 480)
    panel.refresh()
    assert panel.height() <= 440 - 2 * SIZES["panel_gap_to_taskbar"]
    assert panel.geometry().top() >= 0
    assert panel.grid.height() < panel.grid.full_height
    assert panel.grid.verticalScrollBar().maximum() > 0


def test_message_pop_up_goes_below_when_the_taskbar_is_on_top(
    qtbot, fake_platform, data_folder, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.screen_of_panel = FakeScreen("top")
    panel.refresh()
    panel.message.show_message("Drop a folder, not a file")
    assert panel.message.y() == panel.y() + panel.height() + SIZES["message_gap"]


def test_message_pop_up_slides_out_and_back(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    qtbot.waitUntil(lambda: panel.glide.position == 1)
    panel.message.timer.setInterval(400)
    panel.message.show_message("Drop a folder, not a file")
    qtbot.waitUntil(lambda: panel.message.glide.position == 1)
    assert panel.message.geometry().bottom() == panel.y() - SIZES["message_gap"] - 1
    qtbot.waitUntil(lambda: not panel.message.isVisible())


def test_without_animations_a_reopened_panel_and_message_are_fully_shown(
    qtbot, fake_platform, data_folder, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    for _ in range(2):  # the second time round used to stay see-through
        panel.message.show_message("Drop a folder, not a file")
        assert panel.message.glide.position == 1 and panel.glide.position == 1
        panel.hide_panel()
        panel.show_panel()


def test_no_message_pop_up_while_the_panel_is_hidden(qtbot, fake_platform, data_folder, still):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.hide_panel()
    panel.message.show_message("Drop a folder, not a file")
    assert not panel.message.isVisible()


def test_undo_bar_slides_up_and_down(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.remove_project(panel.grid.tiles[0].project.id)
    qtbot.waitUntil(lambda: panel.undo_bar.height() == SIZES["undo_bar_height"])
    panel._end_undo()
    qtbot.waitUntil(lambda: panel.undo_bar.isHidden())


def test_add_project_does_not_open_a_second_folder_picker(
    qtbot, fake_platform, data_folder, monkeypatch
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    asked = []
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *_: asked.append(1) or "")
    monkeypatch.setattr(QApplication, "activeModalWidget", staticmethod(lambda: panel))
    panel.ask_for_folder()
    assert asked == []


# --- The tray icon (R02, R23) --------------------------------------------------------------------


def test_tray_menu_tooltip_and_clicks(qtbot, fake_platform, monkeypatch):
    tray = Tray(build_theme(fake_platform.get_appearance()), "Ctrl+Alt+P")
    assert not tray.icon().isNull()
    assert tray.toolTip() == "NavDeck — Ctrl+Alt+P"
    texts = [action.text() for action in tray.menu.actions() if not action.isSeparator()]
    assert texts == ["Open NavDeck", "Add project…", "Settings", "Quit NavDeck"]
    for text, signal in zip(
        texts,
        [tray.open_requested, tray.add_requested, tray.settings_requested, tray.quit_requested],
    ):
        action = next(a for a in tray.menu.actions() if a.text() == text)
        with qtbot.waitSignal(signal, timeout=100):
            action.trigger()
    with qtbot.waitSignal(tray.clicked, timeout=100):
        tray.activated.emit(QSystemTrayIcon.ActivationReason.Trigger)
    with qtbot.assertNotEmitted(tray.clicked):  # a right-click only opens the menu
        tray.activated.emit(QSystemTrayIcon.ActivationReason.Context)
    shown = []
    monkeypatch.setattr(tray, "showMessage", lambda title, text, *_: shown.append((title, text)))
    tray.notify("Opening pearl-pdf in VS Code…")
    assert shown == [("NavDeck", "Opening pearl-pdf in VS Code…")]


# --- Single copy (R25) ---------------------------------------------------------------------------


def test_a_second_copy_tells_the_first_to_show_and_gives_up(qtbot):
    name = f"NavDeck-test-{uuid.uuid4().hex}"
    first = navdeck_app.claim_single_copy(name)
    assert first is not None
    lock, server = first
    with qtbot.waitSignal(server.newConnection):
        assert navdeck_app.claim_single_copy(name) is None
    server.close()
    lock.unlock()
    again = navdeck_app.claim_single_copy(name)  # after the first one quit
    assert again is not None
    again[1].close()
    again[0].unlock()


def test_the_first_copy_answers_every_later_start(qtbot):
    name = f"NavDeck-test-{uuid.uuid4().hex}"
    lock, server = navdeck_app.claim_single_copy(name)
    shown = []
    navdeck_app.answer_second_copies(server, lambda: shown.append(1))
    for number in range(1, 41):  # more than the 30 connections Qt would keep waiting
        assert navdeck_app.claim_single_copy(name) is None
        qtbot.waitUntil(lambda wanted=number: len(shown) == wanted)
    server.close()
    lock.unlock()


# --- Tile hover and press (design §5, §6) --------------------------------------------------------


def test_a_tile_washes_on_hover_and_press_and_clears(qtbot, fake_platform, data_folder, still):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    tile = panel.grid.tiles[0]
    tile.enterEvent(None)
    assert (tile._wash, tile.fade.position) == ("hover_overlay", 1)
    qtbot.mousePress(tile, Qt.MouseButton.LeftButton)
    assert (tile._wash, tile.fade.position) == ("pressed_overlay", 1)
    tile.leaveEvent(None)
    assert tile.fade.position == 0 and not tile.pressed


# --- Menu spacing (design §4.9) ------------------------------------------------------------------


def test_menu_icons_keep_clear_of_the_menu_edge(qtbot, fake_platform):
    theme = build_theme(fake_platform.get_appearance())
    host = QWidget()
    qtbot.addWidget(host)
    host.setStyleSheet(style_sheet(theme))
    grid = TileGrid(theme, lambda project: ([], None))
    grid.setParent(host)
    menu = grid.build_menu(Project(name="pdf", path="C:/pdf"))
    menu.ensurePolished()
    menu.adjustSize()
    image = menu.grab().toImage()
    pin = next(action for action in menu.actions() if action.text() == "Pin")
    row = menu.actionGeometry(pin)
    background = image.pixelColor(row.right() - 2, row.top() + 2)

    def has_ink(x: int) -> bool:
        return any(image.pixelColor(x, y) != background for y in range(row.top(), row.bottom()))

    assert not any(has_ink(x) for x in range(2, 9))  # clear space before the icon
    assert any(has_ink(x) for x in range(10, 28))  # then the icon itself


# --- The global hotkey (W2) ----------------------------------------------------------------------


def test_switch_hotkey_keeps_the_old_one_when_the_new_one_is_taken(monkeypatch, fake_platform):
    monkeypatch.setattr(navdeck_app.platform, "start_hotkey", fake_platform.start_hotkey)
    press = []

    def on_pressed():
        press.append(1)

    assert navdeck_app.switch_hotkey("Ctrl+Shift+K", "Ctrl+Alt+P", on_pressed) is True
    assert fake_platform.hotkey == "Ctrl+Shift+K"

    taken = {"Ctrl+Alt+O"}
    free = fake_platform.start_hotkey
    monkeypatch.setattr(
        navdeck_app.platform,
        "start_hotkey",
        lambda hotkey, callback: hotkey not in taken and free(hotkey, callback),
    )
    assert navdeck_app.switch_hotkey("Ctrl+Alt+O", "Ctrl+Shift+K", on_pressed) is False
    assert fake_platform.hotkey == "Ctrl+Shift+K"  # registered again: still works
    fake_platform.on_hotkey()
    assert press == [1]


def test_only_the_hotkey_clash_notification_opens_settings_when_clicked(qtbot, fake_platform):
    tray = Tray(build_theme(fake_platform.get_appearance()), "Ctrl+Alt+P")
    tray.showMessage = lambda *_: None  # no real notification during tests
    tray.notify("Ctrl+Alt+P is used by another app.", click_opens_settings=True)
    with qtbot.waitSignal(tray.settings_requested, timeout=100):
        tray.messageClicked.emit()
    tray.notify("Opening pearl-pdf in VS Code…")
    with qtbot.assertNotEmitted(tray.settings_requested):
        tray.messageClicked.emit()


def test_the_hotkey_while_recording_ends_recording_and_keeps_the_panel(
    qtbot, fake_platform, data_folder, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.show_settings()
    recorder = panel.settings_view.recorder
    recorder.setFocus()
    recorder.click()
    assert recorder.recording
    panel.toggle()  # Windows gave the current hotkey to NavDeck instead of the recorder
    assert panel.isVisible()
    assert not recorder.recording
    assert recorder.text() == "Ctrl+Alt+P"
