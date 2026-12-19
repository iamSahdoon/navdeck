"""Tests for theme: contrast maths, accent darkening, mode choice, tokens and the style sheet."""

import re
from pathlib import Path

import pytest
from PySide6.QtWidgets import QLineEdit

from navdeck.models import LABEL_NAMES, Appearance
from navdeck.theme import (
    DEFAULT_CONTRAST_COLORS,
    LABEL_COLORS,
    SIZES,
    build_theme,
    contrast_ratio,
    darken,
    darken_until_readable,
    pick_mode,
    show_through,
    style_sheet,
)

DESIGN_DOC = Path(__file__).resolve().parents[1] / "docs" / "product_design_system.md"

MUSTARD = "#C9A227"
TEAL = "#008080"
NEON_YELLOW = "#DFFF00"
NEAR_BLACK = "#111111"


def accent_appearance(accent: str, transparency: bool = True) -> Appearance:
    """Windows with this accent shown on Start and the taskbar."""
    return Appearance(accent=accent, accent_on_taskbar=True, transparency=transparency)


def design_doc_token_names(section_title: str) -> set[str]:
    """Read the `token` names from the first column of one token table in the design doc."""
    text = DESIGN_DOC.read_text(encoding="utf-8")
    section = text.split(f"### {section_title}\n")[1].split("\n###")[0]
    return set(re.findall(r"^\| `(\w+)`", section, flags=re.MULTILINE))


# --- Contrast and darkening -------------------------------------------------------------------


def test_contrast_ratio_of_known_pairs():
    assert contrast_ratio("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert contrast_ratio("#FFFFFF", "#FFFFFF") == pytest.approx(1.0)
    assert contrast_ratio("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.01)
    assert contrast_ratio("#FFFFFF", "#000000") == contrast_ratio("#000000", "#FFFFFF")


@pytest.mark.parametrize("accent", [MUSTARD, TEAL, NEON_YELLOW, NEAR_BLACK, "#FFFFFF"])
def test_darkened_accent_reaches_the_minimum_contrast_with_white(accent):
    assert contrast_ratio("#FFFFFF", darken_until_readable(accent)) >= 4.5


def test_readable_accents_stay_unchanged():
    assert darken_until_readable(NEAR_BLACK) == NEAR_BLACK
    assert darken_until_readable("#1a2b3c") == "#1A2B3C"  # always returned in upper case
    assert darken_until_readable(TEAL) == TEAL  # solid: white text already passes
    assert darken_until_readable(TEAL, 0.90) != TEAL  # see-through: a white window lifts it


def test_bright_accent_is_darkened_but_keeps_its_hue():
    darker = darken_until_readable(NEON_YELLOW)
    assert darker != NEON_YELLOW
    red, green, blue = (int(darker[i : i + 2], 16) for i in (1, 3, 5))
    assert green > red > blue  # still a yellow-green, just darker


# --- Mode choice ------------------------------------------------------------------------------


def test_mode_follows_the_windows_settings():
    assert pick_mode(accent_appearance(MUSTARD)) == "accent"
    assert pick_mode(Appearance(accent=MUSTARD, dark_mode=True)) == "dark"
    assert pick_mode(Appearance(accent=MUSTARD, dark_mode=False)) == "light"
    high_contrast = Appearance(accent=MUSTARD, accent_on_taskbar=True, high_contrast=True)
    assert pick_mode(high_contrast) == "high_contrast"


def test_accent_on_taskbar_with_unknown_accent_uses_dark_or_light():
    assert pick_mode(Appearance(accent=None, accent_on_taskbar=True, dark_mode=True)) == "dark"
    assert pick_mode(Appearance(accent=None, accent_on_taskbar=True)) == "light"


def test_fallback_look_is_the_light_theme():
    assert build_theme(Appearance()) == build_theme(Appearance(dark_mode=False))
    assert build_theme(Appearance())["mode"] == "light"


# --- Token values -----------------------------------------------------------------------------


def test_light_mode_values():
    theme = build_theme(Appearance(dark_mode=False, transparency=True))
    assert theme["surface"] == "#F3F3F3"
    assert theme["text"] == "#1A1A1A"
    assert theme["text_secondary"] == "#555555"
    assert theme["hairline"] == "rgba(0,0,0,0.10)"
    assert theme["search_bg"] == "#FFFFFF"
    assert theme["focus_border"] == "#1A1A1A"
    assert theme["surface_opacity"] == 0.91


def test_dark_mode_values():
    theme = build_theme(Appearance(dark_mode=True, transparency=True))
    assert theme["surface"] == "#202020"
    assert theme["text"] == "#FFFFFF"
    assert theme["text_secondary"] == "rgba(255,255,255,0.75)"
    assert theme["surface_opacity"] == 0.90


def test_accent_mode_uses_the_darkened_accent_with_white_text():
    theme = build_theme(accent_appearance(MUSTARD))
    assert theme["surface"] == darken_until_readable(MUSTARD, theme["surface_opacity"])
    assert theme["text"] == "#FFFFFF"
    assert theme["text_secondary"] == "rgba(255,255,255,0.80)"


@pytest.mark.parametrize(
    "appearance",
    [
        accent_appearance(MUSTARD),
        accent_appearance(TEAL),
        accent_appearance(NEON_YELLOW),
        accent_appearance(NEAR_BLACK),
        Appearance(dark_mode=True),
        Appearance(dark_mode=False),
        Appearance(high_contrast=True),
    ],
)
def test_text_on_every_surface_reaches_the_minimum_contrast(appearance):
    theme = build_theme(appearance)
    assert contrast_ratio(theme["text"], theme["surface"]) >= 4.5


def test_show_through_mixes_the_surface_with_what_is_behind():
    assert show_through("#202020", 0.90, "#FFFFFF") == "#363636"  # 10% white lifts 32 to 54
    assert show_through("#F3F3F3", 0.91, "#000000") == "#DDDDDD"  # 9% black lowers 243 to 221
    assert show_through("#123456", 1.0, "#FFFFFF") == "#123456"  # solid: nothing shows


@pytest.mark.parametrize(
    "accent", [MUSTARD, TEAL, NEON_YELLOW, NEAR_BLACK, "#FFFFFF", "#00FFFF", "#FFC000"]
)
def test_accent_text_stays_readable_with_a_white_window_behind(accent):
    theme = build_theme(accent_appearance(accent))
    worst = show_through(theme["surface"], theme["surface_opacity"], "#FFFFFF")
    assert contrast_ratio(theme["text"], worst) >= 4.5


@pytest.mark.parametrize("dark_mode", [True, False])
def test_dark_and_light_text_stays_readable_with_the_worst_window_behind(dark_mode):
    theme = build_theme(Appearance(dark_mode=dark_mode, transparency=True))
    # Dark text needs a dark window behind it to be at its worst; white text a white one.
    worst_window = "#FFFFFF" if dark_mode else "#000000"
    worst = show_through(theme["surface"], theme["surface_opacity"], worst_window)
    assert contrast_ratio(theme["text"], worst) >= 4.5


def test_windows_blue_is_darkened_just_enough_for_the_panel_opacity():
    # Sabique's numbers (2026-12-18, F1): at 0.90 the blue becomes #0066B4 (it was #005699 at 0.80).
    assert build_theme(accent_appearance("#0078D4"))["surface"] == "#0066B4"


def test_solid_accent_is_not_darkened_more_than_needed():
    # Transparency off draws the surface solid, so the old rule (white text on the surface) holds.
    theme = build_theme(accent_appearance(TEAL, transparency=False))
    assert theme["surface"] == TEAL


def test_surface_is_solid_without_transparency_or_in_high_contrast():
    assert build_theme(accent_appearance(MUSTARD, transparency=False))["surface_opacity"] == 1.0
    assert build_theme(Appearance(high_contrast=True, transparency=True))["surface_opacity"] == 1.0


def test_tokens_match_the_design_system_names():
    colour_names = design_doc_token_names("Colour tokens")
    assert len(colour_names) == 18  # guards against the doc table being read wrongly
    every_mode = [
        accent_appearance(MUSTARD),
        Appearance(dark_mode=True),
        Appearance(dark_mode=False),
        Appearance(high_contrast=True),
    ]
    for appearance in every_mode:
        assert set(build_theme(appearance)) == colour_names | {
            "mode",
            "surface_opacity",
            "animations",
            "light_taskbar",
        }
    assert set(SIZES) == design_doc_token_names("Size and spacing tokens")
    assert set(LABEL_COLORS) == set(LABEL_NAMES)


@pytest.mark.parametrize("label", sorted(LABEL_COLORS))
def test_every_label_pill_text_reaches_the_minimum_contrast(label):
    background, text = LABEL_COLORS[label]
    assert contrast_ratio(background, text) >= 4.5


@pytest.mark.parametrize("label", sorted(LABEL_COLORS))
@pytest.mark.parametrize("accent", [MUSTARD, TEAL, NEON_YELLOW, "#FFFFFF", "#0078D4", "#107C10"])
@pytest.mark.parametrize("transparency", [True, False])
def test_label_pills_stand_out_from_every_accent_surface(label, accent, transparency):
    # The pills are the same on every surface; an accent surface is always dark enough for white
    # text, so a bright pill stays clearly lighter than it (Sabique's "Bright" pills, F1).
    surface = build_theme(accent_appearance(accent, transparency))["surface"]
    assert contrast_ratio(LABEL_COLORS[label][0], surface) >= 2.0


# --- Style sheet ------------------------------------------------------------------------------


def test_style_sheet_uses_the_theme_colours():
    sheet = style_sheet(build_theme(Appearance(dark_mode=True)))
    assert "color: #FFFFFF;" in sheet
    assert "background: rgba(255,255,255,0.10);" in sheet  # dark search box
    assert "QMenu" in sheet


def test_style_sheet_is_accepted_by_qt(qtbot):
    widget = QLineEdit()
    qtbot.addWidget(widget)
    widget.setStyleSheet(style_sheet(build_theme(accent_appearance(MUSTARD))))
    widget.ensurePolished()
    assert widget.palette().text().color().name().upper() == "#333333"  # search_text on accent


def test_undo_bar_is_the_surface_darkened_ten_percent():
    assert build_theme(Appearance(dark_mode=True))["undo_bar_bg"] == "#1C1C1C"  # 0x20 × 0.9
    assert build_theme(Appearance(dark_mode=False))["undo_bar_bg"] == "#E6E6E6"  # design value
    accent = build_theme(accent_appearance(MUSTARD))
    assert accent["undo_bar_bg"] == darken(accent["surface"], 0.9)
    # Darker than a surface that white text already passes on, so its text stays readable.
    assert contrast_ratio(accent["text"], accent["undo_bar_bg"]) >= 4.5


# --- High Contrast and the taskbar (W3) ---------------------------------------------------------

HIGH_CONTRAST_WHITE = {
    "window": "#FFFFFF",
    "window_text": "#000000",
    "gray_text": "#600000",
    "highlight": "#37006E",
    "highlight_text": "#FFFFFF",
}


def test_high_contrast_uses_windows_own_colours():
    theme = build_theme(Appearance(high_contrast=True, contrast_colors=HIGH_CONTRAST_WHITE))
    assert theme["surface"] == "#FFFFFF"
    assert theme["text"] == theme["hairline"] == theme["search_border"] == "#000000"
    assert theme["text_secondary"] == "#600000"
    assert theme["focus_border"] == theme["menu_selected_bg"] == "#37006E"
    assert theme["menu_selected_text"] == "#FFFFFF"
    assert theme["surface_opacity"] == 1.0


def test_high_contrast_without_known_colours_uses_high_contrast_black():
    theme = build_theme(Appearance(high_contrast=True))
    assert theme["surface"] == DEFAULT_CONTRAST_COLORS["window"]
    assert theme["text"] == DEFAULT_CONTRAST_COLORS["window_text"]


@pytest.mark.parametrize("colors", [DEFAULT_CONTRAST_COLORS, HIGH_CONTRAST_WHITE])
def test_high_contrast_menu_highlight_and_search_edge_are_visible(colors):
    theme = build_theme(Appearance(high_contrast=True, contrast_colors=colors))
    # Seen in C5/C8: with see-through overlays both were invisible in High Contrast.
    assert theme["menu_selected_bg"] != theme["surface"]
    assert contrast_ratio(theme["search_border"], theme["search_bg"]) >= 4.5
    assert contrast_ratio(theme["menu_selected_text"], theme["menu_selected_bg"]) >= 4.5


def test_normal_modes_keep_their_look_for_the_new_tokens():
    theme = build_theme(Appearance(dark_mode=True))
    assert theme["search_border"] == "transparent"
    assert theme["menu_selected_bg"] == theme["hover_overlay"]
    assert theme["menu_selected_text"] == theme["text"]


@pytest.mark.parametrize(
    ("appearance", "light"),
    [
        (Appearance(dark_mode=False), True),
        (Appearance(dark_mode=True), False),
        (accent_appearance(MUSTARD), False),
        (Appearance(high_contrast=True), False),  # High Contrast Black: black taskbar
        (Appearance(high_contrast=True, contrast_colors=HIGH_CONTRAST_WHITE), True),
    ],
)
def test_light_taskbar_follows_the_surface(appearance, light):
    assert build_theme(appearance)["light_taskbar"] is light


def test_style_sheet_has_the_high_contrast_edges_and_highlight():
    sheet = style_sheet(build_theme(Appearance(high_contrast=True)))
    assert "border: 1px solid #FFFFFF;" in sheet  # the search box's edge at rest
    assert "background: #1AEBFF;" in sheet  # the chosen menu item
