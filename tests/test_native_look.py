"""Offscreen tests for W3: the panel follows Windows' look (blur, live changes, the tray glyph).

The panel helper make_panel() comes from test_panel.py.
"""

import pytest
from PySide6.QtCore import QEvent
from PySide6.QtGui import QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication
from test_panel import SIX, make_panel

from navdeck import app as navdeck_app
from navdeck import platform_support as platform
from navdeck.models import Appearance
from navdeck.theme import build_theme, darken_until_readable
from navdeck.tray import Tray

pytestmark = pytest.mark.usefixtures("launcher")  # no test starts a real IDE

LIGHT = Appearance(dark_mode=False, transparency=True)


def surface_alpha(panel) -> int:
    """How opaque the panel paints its surface, read from a corner pixel inside the border."""
    return panel.grab().toImage().pixelColor(3, 3).alpha()


def test_surface_is_see_through_only_while_the_blur_is_on(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    assert panel.blur is True
    assert surface_alpha(panel) == round(0.80 * 255)  # design §2: 0.80 over the blur

    fake_platform.material_works = False  # the blur fails: solid, never half see-through
    panel._apply_material()
    assert panel.blur is False
    assert surface_alpha(panel) == 255


def test_transparency_off_asks_windows_for_a_solid_window(
    qtbot, fake_platform, data_folder, monkeypatch
):
    asked = []

    def material(hwnd: int, translucent: bool) -> bool:
        asked.append(translucent)
        return fake_platform.apply_window_material(hwnd, translucent)

    monkeypatch.setattr(platform, "apply_window_material", material)
    fake_platform.appearance.transparency = False
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    assert asked and set(asked) == {False}
    assert panel.blur is False
    assert surface_alpha(panel) == 255


def test_apply_theme_recolours_the_open_panel(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    old_icon = panel.add_button.icon().cacheKey()
    light = build_theme(LIGHT)
    panel.apply_theme(light)
    assert panel.theme is light
    assert panel.grid.theme is light and panel.message.theme is light
    assert panel.settings_view.theme is light
    assert all(tile.theme is light for tile in panel.grid.tiles)  # the tiles were redrawn
    assert "#1A1A1A" in panel.styleSheet()  # light text
    assert panel.add_button.icon().cacheKey() != old_icon
    assert len(panel.grid.tiles) == len(SIX)


def test_windows_colour_change_and_every_opening_ask_for_the_look(
    qtbot, fake_platform, data_folder, still
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    with qtbot.waitSignal(panel.look_changed, timeout=100):
        QApplication.sendEvent(panel, QEvent(QEvent.Type.ThemeChange))  # what Qt sends
    panel.hide_panel()
    with qtbot.waitSignal(panel.look_changed, timeout=100):
        panel.show_panel()
    with qtbot.assertNotEmitted(panel.look_changed):  # already open: nothing to re-read
        panel.show_panel()


def test_current_theme_takes_the_accent_from_qt(qtbot, monkeypatch):
    monkeypatch.setattr(
        platform, "get_appearance", lambda: Appearance(accent_on_taskbar=True, transparency=True)
    )
    theme = navdeck_app.current_theme()
    qt_accent = QGuiApplication.palette().color(QPalette.ColorRole.Accent).name()
    assert theme["mode"] == "accent"
    assert theme["surface"] == darken_until_readable(qt_accent, theme["surface_opacity"])


def test_update_look_recolours_panel_and_tray_only_when_it_changed(
    qtbot, fake_platform, data_folder, monkeypatch
):
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    tray = Tray(panel.theme, "Ctrl+Alt+P")
    themes = [panel.theme]
    monkeypatch.setattr(navdeck_app, "current_theme", lambda: themes[-1])
    navdeck_app.update_look(panel, tray)  # the same look: nothing is redrawn
    assert panel.theme is themes[0]

    themes.append(build_theme(LIGHT))
    navdeck_app.update_look(panel, tray)
    assert panel.theme is themes[1]
    assert "#1A1A1A" in tray.menu.styleSheet()


def glyph_colour(tray: Tray) -> str:
    """The colour of the tray glyph's filled top-left square."""
    return tray.icon().pixmap(16, 16).toImage().pixelColor(2, 2).name().upper()


def test_tray_glyph_is_dark_on_a_light_taskbar(qtbot, fake_platform):
    tray = Tray(build_theme(fake_platform.get_appearance()), "Ctrl+Alt+P")  # dark taskbar
    assert glyph_colour(tray) == "#FFFFFF"
    tray.apply_theme(build_theme(LIGHT))
    assert glyph_colour(tray) == "#1A1A1A"
    high_contrast_white = Appearance(
        high_contrast=True,
        contrast_colors={
            "window": "#FFFFFF",
            "window_text": "#000000",
            "gray_text": "#600000",
            "highlight": "#37006E",
            "highlight_text": "#FFFFFF",
        },
    )
    tray.apply_theme(build_theme(high_contrast_white))
    assert glyph_colour(tray) == "#1A1A1A"


def test_look_changing_mid_use_keeps_the_panel_working(qtbot, fake_platform, data_folder, still):
    # Try to break it: Windows changes its look while a tile is flipped, Undo is waiting and
    # then while Settings is open.
    panel = make_panel(qtbot, fake_platform, data_folder, SIX)
    panel.grid.flip(panel.grid.tiles[-1].project.id)
    assert panel.grid.flipped_tile is not None
    panel.remove_project(panel.grid.tiles[0].project.id)
    assert panel.undo_bar.isVisible()
    panel.apply_theme(build_theme(LIGHT))
    assert panel.undo_bar.isVisible() and panel.removed_project is not None
    assert len(panel.grid.tiles) == len(SIX) - 1
    panel.undo_remove()
    assert len(panel.grid.tiles) == len(SIX)

    panel.show_settings()
    panel.apply_theme(build_theme(Appearance(high_contrast=True)))
    assert panel.current_screen == "settings"
    assert panel.settings_view.isVisible() and not panel.grid.isVisible()
    panel.settings_view.menu.aboutToShow.emit()  # the Default IDE list builds in High Contrast
