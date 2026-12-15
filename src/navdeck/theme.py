"""Colours and sizes: turns Windows' look (an Appearance) into design tokens and a Qt style sheet.

Pure Python (no Qt). Token names and values come from docs/product_design_system.md §2-3.
The one rule that needs maths: on the accent surface, white text must reach a contrast of at
least 4.5:1, so the accent is darkened step by step until it does (as Windows' Start does).
"""

from navdeck.models import LABEL_COMPLETED, LABEL_IN_PROGRESS, LABEL_LIVE, Appearance

MIN_CONTRAST = 4.5  # the smallest text contrast allowed anywhere (R28)
WHITE = "#FFFFFF"
DARKEN_STEP = 0.95  # each darkening step keeps 95% of every colour channel (5% darker)
UNDO_BAR_DARKEN = 0.90  # the Undo bar is the surface darkened 10% (design system §4.4)

# The surface modes (design system §2). The "fallback" for other systems is the light mode.
MODE_ACCENT = "accent"
MODE_DARK = "dark"
MODE_LIGHT = "light"
MODE_HIGH_CONTRAST = "high_contrast"

# --- Colour tokens per mode (design system §3, "Colour tokens") --------------------------------
# The accent mode's "surface" is the darkened accent, filled in by build_theme().
_ACCENT_TOKENS = {
    "text": "#FFFFFF",
    "text_secondary": "rgba(255,255,255,0.80)",
    "hairline": "rgba(255,255,255,0.18)",
    "hover_overlay": "rgba(255,255,255,0.12)",
    "pressed_overlay": "rgba(0,0,0,0.10)",
    "hover_border": "rgba(255,255,255,0.55)",
    "pressed_border": "rgba(255,255,255,0.70)",
    "focus_border": "#FFFFFF",
    "search_bg": "rgba(255,255,255,0.95)",
    "search_text": "#333333",
    "warning_icon": "#FFD27A",
    "danger_text": "#FFB3B3",
    "missing_opacity": 0.55,
}

_DARK_TOKENS = {
    "surface": "#202020",
    "text": "#FFFFFF",
    "text_secondary": "rgba(255,255,255,0.75)",
    "hairline": "rgba(255,255,255,0.12)",
    "hover_overlay": "rgba(255,255,255,0.08)",
    "pressed_overlay": "rgba(0,0,0,0.10)",
    "hover_border": "rgba(255,255,255,0.55)",
    "pressed_border": "rgba(255,255,255,0.70)",
    "focus_border": "#FFFFFF",
    "search_bg": "rgba(255,255,255,0.10)",
    "search_text": "#DDDDDD",
    "warning_icon": "#FFD27A",
    "danger_text": "#FFB3B3",
    "missing_opacity": 0.55,
}

_LIGHT_TOKENS = {
    "surface": "#F3F3F3",
    "text": "#1A1A1A",
    "text_secondary": "#555555",
    "hairline": "rgba(0,0,0,0.10)",
    "hover_overlay": "rgba(0,0,0,0.05)",
    "pressed_overlay": "rgba(0,0,0,0.08)",
    "hover_border": "rgba(0,0,0,0.35)",
    "pressed_border": "rgba(0,0,0,0.55)",
    "focus_border": "#1A1A1A",
    "search_bg": "#FFFFFF",
    "search_text": "#555555",
    "undo_bar_bg": "#E6E6E6",
    "warning_icon": "#9A6400",
    "danger_text": "#B42318",
    "missing_opacity": 0.55,
}

# High Contrast uses Windows' own "Window", "WindowText" and "GrayText" colours. Until stage W3
# reads the real ones, these are the colours of Windows' default "High Contrast Black" theme.
# Lines and borders use the text colour and there are no see-through overlays, so every edge
# stays clearly visible.
_HC_WINDOW = "#000000"
_HC_WINDOW_TEXT = "#FFFFFF"
_HC_GRAY_TEXT = "#3FF23F"
_HIGH_CONTRAST_TOKENS = {
    "surface": _HC_WINDOW,
    "text": _HC_WINDOW_TEXT,
    "text_secondary": _HC_GRAY_TEXT,
    "hairline": _HC_WINDOW_TEXT,
    "hover_overlay": "transparent",
    "pressed_overlay": "transparent",
    "hover_border": _HC_WINDOW_TEXT,
    "pressed_border": _HC_WINDOW_TEXT,
    "focus_border": _HC_WINDOW_TEXT,
    "search_bg": _HC_WINDOW,
    "search_text": _HC_WINDOW_TEXT,
    "undo_bar_bg": _HC_WINDOW,  # solid system colour; the bar keeps its text readable
    "warning_icon": _HC_WINDOW_TEXT,
    "danger_text": _HC_WINDOW_TEXT,
    "missing_opacity": 0.55,
}

# --- Fixed tokens, the same on every surface ---------------------------------------------------
# Label pills: pale background + dark text, readable on any accent. Label word -> (background, text).
LABEL_COLORS = {
    LABEL_LIVE: ("#D8EFD9", "#1E5A24"),
    LABEL_IN_PROGRESS: ("#FBE8C4", "#7A4B06"),
    LABEL_COMPLETED: ("#E4E4E0", "#4A4A46"),
}

# Sizes and spacing in pixels (design system §3, "Size and spacing tokens").
SIZES = {
    "panel_width": 420,
    "panel_padding": 10,
    "panel_gap_to_taskbar": 8,
    "header_height": 32,
    "search_height": 30,
    "gap_section": 8,
    "grid_columns": 3,
    "tile_height": 84,
    "tile_padding": 9,
    "visible_rows": 5,
    "hairline_width": 1,
    "focus_width": 2,
    "pressed_width": 3,
    "hover_width": 1,
    "radius": 0,
    "undo_bar_height": 32,
    "message_height": 32,
    "message_gap": 4,
    "icon_header": 18,
    "icon_tile": 16,
    "icon_small": 13,
    "pill_padding": (1, 6),  # vertical, horizontal
}

# How long things move, in milliseconds (design system §3, "Motion tokens").
MOTION = {
    "panel_show": 200,
    "panel_hide": 150,
    "tile_hover": 100,
    "tile_press": 80,
    "tile_flip": 200,
    "undo_bar": 150,
    "message_popup": 150,
}
SLIDE_DISTANCE = 12  # how far the panel and the message pop-up slide, in pixels

# Text styles: name -> (size in pixels, weight). The font is Windows' own system font.
TYPOGRAPHY = {
    "title": (15, 600),
    "tile_name": (13, 500),
    "body": (13, 400),
    "small": (11, 400),
}


# --- Contrast maths ----------------------------------------------------------------------------


def _to_rgb(color: str) -> tuple[int, int, int]:
    """Turn "#rrggbb" into its red, green and blue amounts (0-255 each)."""
    hex_digits = color.lstrip("#")
    return int(hex_digits[0:2], 16), int(hex_digits[2:4], 16), int(hex_digits[4:6], 16)


def _to_hex(rgb: tuple[int, int, int]) -> str:
    """Turn red, green and blue amounts (0-255 each) back into "#RRGGBB"."""
    red, green, blue = rgb
    return f"#{red:02X}{green:02X}{blue:02X}"


def _relative_luminance(color: str) -> float:
    """How bright a colour looks, from 0 (black) to 1 (white), by the WCAG 2 formula."""
    channels = []
    for amount in _to_rgb(color):
        value = amount / 255
        # Screens store colours "gamma-encoded"; this undoes that to get the real light level.
        if value <= 0.04045:
            channels.append(value / 12.92)
        else:
            channels.append(((value + 0.055) / 1.055) ** 2.4)
    red, green, blue = channels
    # Our eyes are most sensitive to green and least to blue, so the channels weigh differently.
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(a: str, b: str) -> float:
    """Return the contrast between two "#rrggbb" colours: 1.0 (same) up to 21.0 (black/white)."""
    lighter = max(_relative_luminance(a), _relative_luminance(b))
    darker = min(_relative_luminance(a), _relative_luminance(b))
    return (lighter + 0.05) / (darker + 0.05)


def darken(color: str, factor: float) -> str:
    """Return "#rrggbb" with every colour channel multiplied by `factor` (0.9 = 10% darker)."""
    red, green, blue = _to_rgb(color)
    return _to_hex((int(red * factor), int(green * factor), int(blue * factor)))


def darken_until_readable(accent: str) -> str:
    """Darken the accent step by step until white text on it reaches 4.5:1; return "#RRGGBB".

    An accent that already passes comes back unchanged (in upper case).
    """
    red, green, blue = _to_rgb(accent)
    while contrast_ratio(WHITE, _to_hex((red, green, blue))) < MIN_CONTRAST:
        # int() rounds down, so every step is really darker; black always passes, so this ends.
        red = int(red * DARKEN_STEP)
        green = int(green * DARKEN_STEP)
        blue = int(blue * DARKEN_STEP)
    return _to_hex((red, green, blue))


# --- Building the theme ------------------------------------------------------------------------


def pick_mode(appearance: Appearance) -> str:
    """Choose the surface mode from Windows' settings (design system §2)."""
    if appearance.high_contrast:
        return MODE_HIGH_CONTRAST
    # Accent on taskbar but the accent colour unknown: use dark/light rather than guess a colour.
    if appearance.accent_on_taskbar and appearance.accent:
        return MODE_ACCENT
    if appearance.dark_mode:
        return MODE_DARK
    return MODE_LIGHT


def build_theme(appearance: Appearance) -> dict:
    """Return every colour token for the current Windows look, plus "mode", "surface_opacity"
    and "animations" (False when Windows' "Show animations" is off).

    "surface_opacity" is how opaque the surface is drawn over acrylic: 0.94 (accent, dark) or
    0.95 (light), and 1.0 (solid) when Transparency effects is off or High Contrast is on.
    If acrylic itself fails, the panel draws solid anyway.
    """
    mode = pick_mode(appearance)
    if mode == MODE_ACCENT:
        theme = dict(_ACCENT_TOKENS)
        theme["surface"] = darken_until_readable(appearance.accent)
    elif mode == MODE_DARK:
        theme = dict(_DARK_TOKENS)
    elif mode == MODE_LIGHT:
        theme = dict(_LIGHT_TOKENS)
    else:
        theme = dict(_HIGH_CONTRAST_TOKENS)

    if mode in (MODE_ACCENT, MODE_DARK):
        theme["undo_bar_bg"] = darken(theme["surface"], UNDO_BAR_DARKEN)

    theme["mode"] = mode
    theme["animations"] = appearance.animations
    if mode == MODE_HIGH_CONTRAST or not appearance.transparency:
        theme["surface_opacity"] = 1.0
    elif mode == MODE_LIGHT:
        theme["surface_opacity"] = 0.95
    else:
        theme["surface_opacity"] = 0.94
    return theme


def style_sheet(theme: dict) -> str:
    """Build the Qt style sheet (Qt's version of CSS) for the panel from a theme.

    Holds the shared basics plus the rules for the panel's widgets (found by their object
    name, like "#title"); later stages add rules for their own widgets.
    The panel paints its own surface (so acrylic can show through), so it isn't set here.
    """
    body_size, body_weight = TYPOGRAPHY["body"]
    title_size, title_weight = TYPOGRAPHY["title"]
    name_size, name_weight = TYPOGRAPHY["tile_name"]
    small_size, small_weight = TYPOGRAPHY["small"]
    hairline = f"{SIZES['hairline_width']}px solid {theme['hairline']}"
    focus = f"{SIZES['focus_width']}px solid {theme['focus_border']}"
    return f"""
QWidget {{
    color: {theme["text"]};
    font-size: {body_size}px;
    font-weight: {body_weight};
}}
QLineEdit {{
    background: {theme["search_bg"]};
    color: {theme["search_text"]};
    border: {SIZES["hairline_width"]}px solid transparent;
    border-radius: {SIZES["radius"]}px;
    padding: 0px 4px;
}}
QLineEdit:focus {{
    border: {SIZES["hairline_width"]}px solid {theme["focus_border"]};
}}
#title {{
    font-size: {title_size}px;
    font-weight: {title_weight};
}}
#tileName {{
    font-size: {name_size}px;
    font-weight: {name_weight};
}}
#missingText {{
    font-size: {small_size}px;
    font-weight: {small_weight};
}}
#flipLocate, #flipRemove {{
    background: transparent;
    border: {hairline};
    padding: 0px 4px;
}}
#flipRemove {{
    color: {theme["danger_text"]};
}}
#flipLocate:hover, #flipRemove:hover {{
    background: {theme["hover_overlay"]};
}}
#flipLocate:pressed, #flipRemove:pressed {{
    background: {theme["pressed_overlay"]};
}}
#flipLocate:focus, #flipRemove:focus {{
    border: {focus};
}}
#secondary {{
    color: {theme["text_secondary"]};
}}
#small {{
    color: {theme["text_secondary"]};
    font-size: {small_size}px;
    font-weight: {small_weight};
}}
#headerButton {{
    background: transparent;
    border: none;
}}
#headerButton:hover {{
    background: {theme["hover_overlay"]};
}}
#headerButton:pressed {{
    background: {theme["pressed_overlay"]};
}}
#headerButton:focus {{
    border: {focus};
}}
#textButton {{
    background: transparent;
    border: {hairline};
    padding: 5px 14px;
}}
#textButton:hover {{
    background: {theme["hover_overlay"]};
}}
#textButton:pressed {{
    background: {theme["pressed_overlay"]};
}}
#textButton:focus, #linkButton:focus {{
    border: {focus};
}}
#linkButton {{
    background: transparent;
    border: {SIZES["focus_width"]}px solid transparent;  /* room for the focus border */
    padding: 2px 4px;
}}
#linkButton:hover {{
    text-decoration: underline;
}}
#linkButton:pressed {{
    background: {theme["pressed_overlay"]};
}}
QScrollArea {{
    background: transparent;
    border: none;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 6px;
    margin: 0px;
}}
QScrollBar::handle:vertical {{
    background: {theme["text_secondary"]};
    min-height: 24px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
}}
QMenu {{
    background: {theme["surface"]};
    color: {theme["text"]};
    border: {hairline};
}}
QMenu::item {{
    padding: 7px 8px 6px 12px;  /* 30 px rows; the ✓ ends 13 px from the edge */
}}
/* Without this rule Qt draws every icon right on the menu's left edge. */
QMenu::icon {{
    left: 10px;
}}
QMenu::right-arrow {{
    width: 10px;
    height: 10px;
    right: 8px;  /* ends 13 px from the edge, in line with the ✓ */
}}
/* The tray menu has no icons, ✓ or arrows, so its text gets the same room on both sides. */
QMenu#trayMenu::item {{
    padding-right: 12px;
}}
/* The Default IDE list: "Browse for IDE…" starts where the IDE names do (12 + 16 + 8 = 36). */
QMenu#ideMenu::item {{
    padding-left: 35px;
}}
QMenu::item:selected {{
    background: {theme["hover_overlay"]};
}}
QMenu::item:pressed {{
    background: {theme["pressed_overlay"]};
}}
#undoBar {{
    background: {theme["undo_bar_bg"]};
}}
/* Settings screen (design §4.7): rows with a hairline under them, square 1 px controls. */
#settingsRow {{
    border: none;
    border-bottom: {hairline};
}}
#toggle, #dropdown {{
    background: transparent;
    border: {hairline};
    padding: 5px 14px;
}}
/* Dropdown (design §4.7): with the 1 px border the icon starts 12 px from the edge; on the right
   there is room for the ▾ that DropdownButton paints 13 px from the edge. */
#dropdown {{
    text-align: left;
    padding: 5px 31px 5px 11px;
}}
#dropdown:focus {{
    padding: 4px 30px 4px 10px;  /* the 2 px focus border takes 1 px more: nothing moves */
}}
#toggle:hover, #dropdown:hover {{
    background: {theme["hover_overlay"]};
}}
#toggle:pressed, #dropdown:pressed {{
    background: {theme["pressed_overlay"]};
}}
#toggle:checked {{
    background: {theme["text"]};
    color: {theme["surface"]};
}}
#toggle:focus, #dropdown:focus {{
    border: {focus};
}}
#ideRow:hover, #ideRow[active="true"] {{
    background: {theme["hover_overlay"]};
}}
#ideChoice {{
    background: transparent;
    border: none;
    text-align: left;
    padding: 0px 8px 0px 11px;  /* + the menu's 1 px border: icons 12 px from its edge */
}}
#ideChoice:focus {{
    background: {theme["hover_overlay"]};
}}
/* IDE picker (design §4.6): a bordered list of 36 px radio rows. */
#pickerList {{
    border: {hairline};
}}
QRadioButton {{
    border: {SIZES["focus_width"]}px solid transparent;  /* room for the focus border */
    padding-left: 9px;  /* + this border and the list's 1 px frame: the ring starts 12 px in */
    spacing: 8px;
}}
QRadioButton:hover {{
    background: {theme["hover_overlay"]};
}}
QRadioButton:focus {{
    background: {theme["hover_overlay"]};
    border: {focus};
}}
QRadioButton::indicator {{
    width: 14px;
    height: 14px;
    border: 1px solid {theme["text"]};
    border-radius: 8px;
    background: transparent;
}}
QRadioButton::indicator:checked {{
    background: qradialgradient(cx: 0.5, cy: 0.5, radius: 0.5, fx: 0.5, fy: 0.5,
        stop: 0 {theme["text"]}, stop: 0.5 {theme["text"]},
        stop: 0.55 transparent, stop: 1 transparent);
}}
QMenu::separator {{
    height: {SIZES["hairline_width"]}px;
    background: {theme["hairline"]};
}}
"""
