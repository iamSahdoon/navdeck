# NavDeck — Product design system

**Purpose:** Defines exactly how NavDeck *looks, moves and reads*: every screen, state, size, colour token, animation, keyboard behaviour and every word on screen.
**Owns:** Layout and sizes, visual tokens, states (hover/pressed/focus/disabled), motion, wireframes, accessibility details, all UI copy.
**Depends on:** `requirements.md` (behaviour and glossary). Used by: `architecture.md` (`theme.py`, `panel.py`, `tile_grid.py`, `settings_view.py`, `ide_picker_view.py`, `tray.py`).
**Authority:** For anything visual or any wording, this document wins. For behaviour, `requirements.md` wins.

All sizes are in logical pixels at 100% Windows scaling; Qt scales them automatically.

---

## 1. Design principles

1. **Look like part of Windows.** Copy the surface Windows uses for its own flyouts (Start, tray overflow, calendar). *Why: NavDeck lives next to the taskbar; anything else looks foreign.*
2. **Simplicity, not minimalism.** Every element earns its place; nothing decorative. *Why: Apple design guide + our simplicity rule.*
3. **Instant and tactile.** React on press, never block input, short ease-out motion, visible pressed state. *Why: "feels fast" target (≤0.2 s).*
4. **Square and seamless.** Square corners everywhere; tiles share hairline borders. *Why: matches the Windows 10 taskbar flyouts the user chose.*
5. **Readable on any accent.** Text contrast ≥ 4.5:1 always. *Why: the accent changes with the wallpaper; text must never become unreadable.*

## 2. Surfaces (the three Windows modes)

`theme.py` picks one mode from three Windows values provided by the platform layer: accent colour, "accent on Start and taskbar" on/off, and light/dark mode. It re-picks whenever Windows reports a change.

| Mode | When | Surface | Text | Secondary text/icons |
|---|---|---|---|---|
| **Accent** | Accent on taskbar = on | Accent colour, darkened step by step until white text reaches ≥ 4.5:1 (also with a white window showing through, see Material) | `#FFFFFF` | `rgba(255,255,255,0.80)` |
| **Dark** | Accent on taskbar = off, dark mode | `#202020` | `#FFFFFF` | `rgba(255,255,255,0.75)` |
| **Light** | Accent on taskbar = off, light mode | `#F3F3F3` | `#1A1A1A` | `#555555` |
| **High contrast** | Windows High Contrast on | Windows "Window" colour, solid | Windows "WindowText" | Windows "GrayText" |
| **Fallback** | Platform can't report values (other OS) | Same as Light | as Light | as Light |

*Why darken the accent:* Windows itself uses a darker shade of the accent for Start and flyouts; darkening until contrast passes gives the same result with one simple rule.

Details (decided 2026-12-09, C4):
- **Darkening step:** each step keeps 95% of every colour channel (5% darker), so the hue stays the same; an accent that already passes is used as is.
- **Accent on taskbar, but accent colour unknown:** use Dark or Light (by the dark-mode setting) rather than guess a colour.
- **Fallback** is simply the Light result of the "nothing known" appearance; there is no separate fallback token set.
- **High contrast, other tokens:** `hairline`, `hover_border`, `pressed_border`, `warning_icon`, `danger_text`, `search_text` and `search_border` use WindowText; `search_bg` uses Window; `hover_overlay` and `pressed_overlay` are `transparent` (no see-through layers); `missing_opacity` stays 0.55.
- **High contrast, Windows' real colours (decided 2026-12-18, W3):** the platform layer reads Window, WindowText, GrayText, Highlight and HighlightText with `GetSysColor` while High Contrast is on. As in Windows' own High Contrast look, **Highlight marks the keyboard focus and the chosen menu item**: `focus_border` and `menu_selected_bg` use Highlight, `menu_selected_text` uses HighlightText (a WindowText focus border looked the same as the hover border, and a transparent menu highlight was invisible). The search box gets a 1 px WindowText edge at rest (`search_border`), because it is Window on a Window surface. When the colours can't be read, the default "High Contrast Black" values are used: Window `#000000`, WindowText `#FFFFFF`, GrayText `#3FF23F`, Highlight `#1AEBFF`, HighlightText `#000000`.

### Material
- Windows' plain **blur** behind the surface (not acrylic), so the panel shows a little glimpse of what is behind it; surface opacity **0.90** (accent, dark) / **0.91** (light). *Sabique's choice, 2026-12-18 (F1), "less see-through", after seeing the real panel over a busy video page; it replaces C10's 0.80 / 0.81 ("light blur, 80%"), which replaced the acrylic at 0.94 / 0.95 of W3.*
- Solid (opacity 1.0, no blur) when Windows "Transparency effects" is off, the blur is unavailable, or High Contrast is on.
- `theme.build_theme()` returns this as the `surface_opacity` value (0.90 / 0.91, or 1.0 when Transparency is off or High Contrast is on); if the blur itself fails, the panel draws solid anyway (decided 2026-12-09, C4).
- **Readable with anything behind it (C10):** text must reach ≥ 4.5:1 on the *worst case*, the surface shown through at its opacity over the colour that hurts most. Accent: white text over a **white** window (the accent is darkened until `surface` mixed with white at 1 − `surface_opacity` passes; so a typical Windows blue `#0078D4` becomes `#0066B4` at 0.90 (it was `#005699` at C10's 0.80), and with Transparency off the old rule applies, e.g. `#0078D4` stays). Dark `#202020` with white text over white gives 12.1:1; Light `#F3F3F3` with `#1A1A1A` over **black** gives 12.8:1, so neither needs a change. Tests: `test_theme.py`.
- Only the panel has the blur (decided 2026-12-18, W3); the message pop-up and the menus are drawn solid in `surface` (they are small and short-lived; the difference is about 20 % of what is behind).
- The blur has no tint of its own; the panel paints `surface` at `surface_opacity` on top. Live changes: the panel takes the new look while it is open (accent, dark/light, accent on taskbar, High Contrast — Windows announces those); Transparency effects and Show animations are also re-read each time the panel opens.

## 3. Tokens

Names are used in code (`theme.py`) and in this document. Values with "on accent/dark" vs "on light" switch automatically.

### Colour tokens
| Token | On accent / dark | On light |
|---|---|---|
| `surface` | see §2 | `#F3F3F3` |
| `text` | `#FFFFFF` | `#1A1A1A` |
| `text_secondary` | `rgba(255,255,255,0.80)` (dark: 0.75) | `#555555` |
| `hairline` | `rgba(255,255,255,0.18)` (dark: 0.12) | `rgba(0,0,0,0.10)` |
| `hover_overlay` | `rgba(255,255,255,0.12)` (dark: 0.08) | `rgba(0,0,0,0.05)` |
| `pressed_overlay` | `rgba(0,0,0,0.10)` | `rgba(0,0,0,0.08)` |
| `hover_border` | `rgba(255,255,255,0.55)` | `rgba(0,0,0,0.35)` |
| `pressed_border` | `rgba(255,255,255,0.70)` | `rgba(0,0,0,0.55)` |
| `focus_border` | `#FFFFFF` | `#1A1A1A` |
| `search_bg` | `rgba(255,255,255,0.95)` (dark: `rgba(255,255,255,0.10)`) | `#FFFFFF` |
| `search_text` | `#333333` (dark: `#DDDDDD`) | `#555555` |
| `search_border` | `transparent` (High Contrast: WindowText) | `transparent` |
| `menu_selected_bg` | = `hover_overlay` (High Contrast: Highlight) | = `hover_overlay` |
| `menu_selected_text` | = `text` (High Contrast: HighlightText) | = `text` |
| `undo_bar_bg` | `surface` darkened 10% (each channel × 0.90) | `#E6E6E6` |
| `warning_icon` | `#FFD27A` | `#9A6400` |
| `danger_text` (Remove items) | `#FFB3B3` | `#B42318` |
| `missing_opacity` | 0.55 (applied to the whole missing tile) | 0.55 |

### Label pill tokens (fixed on every surface)
Bright background + very dark text (*Sabique's choice, 2026-12-18, F1, "Bright", from three drawn options; it replaces the pale pastels*). Every accent surface is dark enough for white text, so a bright pill always stands out from it (at least 2:1, tested); the pill text is at least 7:1 on its background.
| Label | Background | Text | Text contrast |
|---|---|---|---|
| Live | `#3DDC74` | `#063A18` | 7.2:1 |
| In Progress | `#FFB224` | `#4A2A00` | 7.2:1 |
| Completed | `#A7BBD1` | `#1B2937` | 7.5:1 |

### Size and spacing tokens
| Token | Value | Used for |
|---|---|---|
| `panel_width` | 420 | Panel width |
| `panel_padding` | 10 | Inner padding of the panel |
| `panel_gap_to_taskbar` | 8 | Gap from taskbar and screen edge |
| `header_height` | 32 | Header row |
| `search_height` | 30 | Search box |
| `gap_section` | 8 | Space between header, search, grid |
| `grid_columns` | 3 | Tiles per row |
| `tile_height` | 84 | Fixed tile height (also when flipped) |
| `tile_padding` | 9 | Inside a tile |
| `visible_rows` | 5 | Rows before scrolling |
| `hairline_width` | 1 | Grid lines, panel border |
| `focus_width` | 2 | Keyboard highlight (inner border) |
| `pressed_width` | 3 | Pressed inner border |
| `hover_width` | 1 | Hover inner border |
| `radius` | 0 | Every corner, everywhere |
| `undo_bar_height` | 32 | Undo bar |
| `message_height` | 32 | Message pop-up |
| `message_gap` | 4 | Gap between panel and message pop-up |
| `icon_header` | 18 | +, gear, × |
| `icon_tile` | 16 | Folder / warning icon |
| `icon_small` | 13 | Pin, saved-IDE icon |
| `pill_padding` | 1 × 6 | Label pill (vertical × horizontal) |

### Typography
- Font: Windows system font — Segoe UI Variable (Windows 11) / Segoe UI (Windows 10). Nothing bundled. *Why: same as the taskbar and Start.*
| Style | Size | Weight | Used for |
|---|---|---|---|
| `title` | 15 | Semibold (600, rendered by Segoe UI) | "NavDeck", screen titles |
| `tile_name` | 13 | Medium (500) | Project names |
| `body` | 13 | Regular | Settings rows, menus, messages |
| `small` | 11 | Regular | Label pills, "Folder not found", hints, footer |

### Motion tokens
| Token | Value |
|---|---|
| `panel_show` | 200 ms, ease-out (OutCubic), slide 12 px from the taskbar side + fade 0→1 |
| `panel_hide` | 150 ms, ease-in (InCubic), slide 12 px back + fade 1→0 |
| `tile_hover` | 100 ms, ease-out |
| `tile_press` | 80 ms, ease-out |
| `tile_flip` | 200 ms total: squash horizontally to 0 (100 ms), swap content, expand back (100 ms) |
| `undo_bar` | slide up 150 ms; auto-hide after 5000 ms |
| `message_popup` | slide out 150 ms (ease-out) away from the panel; stays 4000 ms; slides back 150 ms |
| Reduced motion | When Windows "Show animations" is off: no slides, no flip squash (content swaps instantly), no fades |

### Icons
- UI icons: **Fluent UI System Icons** (MIT, by Microsoft), regular style, as SVG files in `assets/icons/`: `add`, `settings`, `dismiss`, `search`, `folder`, `warning`, `pin`, `pin-off`, `tag`, `open`, `folder-open`, `delete`, `arrow-left`, `checkmark`, `chevron-right`.
- IDE icons: read from each IDE's `.exe` at runtime (Qt file icon provider). No brand logos are stored in the repository.
- Icons take the `text` or `text_secondary` colour of the current mode.

### NavDeck icon
- **Tray glyph:** a 3×3 grid of small squares, outline style, one square (top-left) filled; single colour white; 16×16 and 32×32 (plus 20/24 for scaling). *Why white: matches other tray icons on a dark taskbar.* In Windows light taskbar mode, a dark version is used.
- **App/installer icon:** the same glyph, white, on a filled square of `#2B2B2B`; sizes 16–256 in one `.ico`.
- Files: `assets/navdeck.svg` (source), `assets/navdeck.ico`, `assets/tray-light.svg`, `assets/tray-dark.svg`.
- Drawing (decided 2026-12-11, C8): on a 16 × 16 grid, nine 4 px squares with 1 px outlines and 1 px gaps. The tray uses `tray-light.svg` (white) and `tray-dark.svg` when Windows' taskbar is light (built in W3): in light mode, and in a High Contrast theme whose Window colour is light (e.g. High Contrast White). It changes live with the panel.

## 4. Screens and wireframes

### 4.1 Project screen (normal)
```
┌──────────────────────────────────────────── 420 ─┐
│ NavDeck                              [+] [⚙] [×] │  header 32
│ ┌──────────────────────────────────────────────┐ │
│ │ 🔍 Search projects                            │ │  search 30
│ └──────────────────────────────────────────────┘ │
│ ┌──────────────┬──────────────┬──────────────┐   │
│ │ 📁        📌 │ 📁     ⓥ 📌 │ 📁           │   │  tile 84
│ │ auth-service │ craftednear  │ adbms-site   │   │
│ │ [Live]       │ [In Progress]│ [Completed]  │   │
│ ├──────────────┼──────────────┼──────────────┤   │
│ │ 📁           │ 📁           │ ⚠            │   │  (dimmed)
│ │ navdeck      │ pearl-pdf    │ old-shop     │   │
│ │ [In Progress]│              │ Folder not   │   │
│ │              │              │ found        │   │
│ └──────────────┴──────────────┴──────────────┘   │
└──────────────────────────────────────────────────┘
```
- Grid: one continuous grid, 3 equal columns, shared 1 px `hairline` lines; outer grid border also `hairline`.
- A tile exists only for a real project. In an unfinished last row, empty cells have **no** border and **no** fill.
- Tile content (top to bottom): row 1 = folder icon (or warning icon) left; saved-IDE icon (if any) and pin icon (if pinned) right. Row 2 = project name, one line, truncated with "…". Row 3 = label pill, or "Folder not found" for missing tiles, or empty.
- Hovering a tile shows the pin icon even when unpinned (click toggles pin).
  Decided 2026-12-10 (C6): the pin's click area is 16 × 16 (the icon is 13); its space is kept while hidden, so a saved-IDE icon never shifts when the pin appears.
- Tooltip on hover/keyboard highlight: full name + newline + full path.
- Grid scrolls vertically after 5 rows; scroll bar is the thin Windows overlay style, `text_secondary` colour.
  Decided 2026-12-10 (C5): a 6 px bar with a `text_secondary` handle and no arrows, placed beside the grid (the columns get 6 px narrower while it shows) rather than floating over it — far simpler in Qt and looks the same.

### 4.2 Project screen — empty state (first launch or all removed)
```
│ NavDeck                              [+] [⚙] [×] │
│ [ 🔍 Search projects                           ] │
│                                                  │
│            Add your first project                │  title
│   Choose a folder or drag one here. It opens     │  body
│   in your IDE with one click.                    │
│                [ Add project ]                   │  button
│   Tip: press Ctrl+Alt+P to open NavDeck.         │  small
```
- Uses the current hotkey in the tip.

### 4.3 Project screen — no search results
```
│ [ 🔍 xyz                                       ] │
│        No projects match "xyz"                   │
│              Clear search                        │  link style
```

### 4.4 Undo bar
```
│ pearl-pdf removed                         Undo   │  32 high, bottom of panel
```
- Background: `surface` darkened 10% (light mode: `#E6E6E6`); full panel width; "Undo" is a text button in `text`, underlined on hover.
  Decided 2026-12-10 (C6): token `undo_bar_bg` (§3). The bar sits inside the panel's 1 px border and the panel grows by 32 while it shows (nothing is covered); a name longer than 280 px is cut with "…" before " removed".
  Decided 2026-12-11 (C8): the slide is the bar growing from 0 to 32 px; the panel grows with it, its tray corner staying put.

### 4.5 Missing tile — flipped
```
┌──────────────┐
│ [Locate folder…] │  two stacked text buttons, each ~30 high,
│ [Remove       ]  │  same tile size (84), danger_text for Remove
└──────────────┘
```

Decided 2026-12-11 (C7): the buttons are shown at full strength (only the missing tile's front is dimmed). Keyboard focus starts on *Locate folder…*; Tab or the arrow keys switch between the two. A click anywhere else, including beside the buttons, flips the tile back.

### 4.6 IDE picker screen (first launch)
```
│ Choose your default IDE                          │  title (no +/⚙ in header; × hides)
│ NavDeck opens projects in this IDE.              │
│ You can change it later in Settings.             │
│ ┌──────────────────────────────────────────────┐ │
│ │ ◉ [icon] VS Code                              │ │  radio list, 36 per row
│ │ ○ [icon] IntelliJ IDEA Ultimate 2026.2        │ │
│ │ ○ [icon] PyCharm Community 2026.3             │ │
│ └──────────────────────────────────────────────┘ │
│ Browse for IDE…                                  │  link
│                                     [ Continue ] │
```
- None found: list replaced by "No IDEs found. Browse for your IDE, or skip for now." and buttons *Browse for IDE…* and *Skip for now* (Continue hidden).
- Decided 2026-12-15 (C9): the screen stays until *Continue* or *Skip for now*, also when the panel is hidden and opened again; the header shows only its title and × (the title is the screen's "Choose your default IDE"). Rows are 36 px radio buttons with the IDE's icon (20 px) and a 1 px `hairline` frame around the list; the radio is a ring with a dot. *Browse for IDE…* adds the program as a custom IDE (saved at once) and selects it. Nothing is added to the project list from this screen (the + button, the tray's *Add project…* and drops do nothing until it is finished).
- Decided 2026-12-15 (W1): VS Code is named "VS Code" here too, as in every notification. Row spacing: the ring starts **12 px** from the list's outer edge, **8 px** to the icon (20 px), **8 px** to the name; a name too long for the row is cut with "…" (full name in its tooltip), keeping at least 12 px free on the right. Every row has a 2 px transparent border at rest, so the 2 px focus border moves nothing.

### 4.7 Settings screen
```
│ [←] Settings                                 [×] │
│ Start with Windows                     [ ■ On ]  │  toggle
│ Default IDE                 [ Visual Studio ▾ ]  │  dropdown
│ Global hotkey             [ Ctrl + Alt + P    ]  │  recorder
│                           Reset to Ctrl+Alt+P    │  link
│ Reset all settings                     [ Reset ] │
│ ──────────────────────────────────────────────── │
│ NavDeck v1.0.1                                   │  small
│ NavDeck 1.1.0 is available · Download            │  only when available
```
- Rows 44 high, label left, control right, `hairline` between rows.
- Default IDE dropdown items: each IDE with icon; custom IDEs have a × at the right of the item (removes it); last item *Browse for IDE…*.
- Recorder: shows the current hotkey; click → shows "Press your shortcut…"; Esc cancels recording. Messages appear under it in `small`.
- Toggle, dropdown and buttons are square, 1 px `hairline` border, `hover_overlay` on hover.
- Decided 2026-12-15 (C9): the toggle is a button reading *On* or *Off*; *On* is filled with `text` and its words are in `surface`. The recorder shows the hotkey as stored (`Ctrl+Alt+P`, no spaces around the +) and *Reset to Ctrl+Alt+P* is a link right-aligned under it, the message line (`small`, right-aligned) below that. "Settings reset" is a `small` line under the Reset row, gone the next time Settings opens. The dropdown button shows the default IDE's icon and name (cut with "…" when long, the full name in its tooltip); with none chosen it shows the first IDE (what a click would open), and with no IDE at all it reads *Browse for IDE…*. Its list is a menu of rows: icon, name, a ✓ on the current one and a × on custom IDEs only (tooltip "Remove `<ide>`"), then a line and *Browse for IDE…* (which makes the browsed IDE the default). ↑/↓ move a `hover_overlay` highlight down the list and Enter chooses; the × is mouse-only. Rows are 30 px; the list is as wide as the button (260).
- Spacing (decided 2026-12-15, W1; the same rule as the menus, §4.9). **Dropdown button:** the icon starts **12 px** from the button's left edge, **8 px** to the name, and the ▾ (Fluent `chevron-right` turned down, drawn 16 px, about 10 × 5) ends **13 px** from the right edge; the name is cut with "…" at 192 px, leaving at least 9 px before the ▾; height unchanged (29). On focus the padding shrinks by the 1 px the 2 px border takes, so nothing moves. *Why it is drawn by NavDeck:* Qt's own ▾ can't be moved by a style sheet without Qt then ignoring the button's padding (found in W1). **List:** icons 12 px from the menu's edge, names at 36 px; *Browse for IDE…* starts at 36 px too; the ✓ and × columns are 24 px wide with the 16 px icon centred, the ✓ ending 13 px from the edge; when any custom IDE is listed every row keeps an (empty) × column, so all ✓s line up. **Icon gap:** Qt always leaves 4 px between a button's icon and its text, so icons get 4 transparent pixels on their right (8 px in total). Toggle, recorder and *Reset* centre their text and keep the C9 padding (checked in W1: even at rest, hover and focus). A name too long for 260 px makes the list wider (Qt menus grow to fit; real IDE names fit).
- Decided 2026-12-18 (C10): the update line sits under the version line in `small`, as "NavDeck 1.1.0 is available ·" followed by a *Download* link button (also `small`, the theme rule `#linkButton[small="true"]`) that opens the releases page in the browser; it is hidden until the update check finds a newer release (R26).
- Decided 2026-12-15 (C9): every link button (*Clear search*, *Undo*, *Browse for IDE…*, *Reset to …*) has a 2 px transparent border at rest, so its keyboard focus border no longer cuts the text.

### 4.8 Tray menu
```
 Open NavDeck
 Add project…
 Settings
 ─────────────
 Quit NavDeck
```

### 4.9 Tile right-click menu
```
 ▶  Open
 ▢  Open with              ▸   (IDEs with icons, ✓ current, ─, Browse for IDE…)
 ★  Always open with       ▸   (IDEs, ✓ current, ─, Use default IDE)
 ─────────────────────────
 📌 Pin / Unpin
 🏷  Label                  ▸   (Live, In Progress, Completed, ─, No label; ✓ current)
 ─────────────────────────
 📂 Open folder in File Explorer
 ─────────────────────────
 🗑  Remove from NavDeck          (danger_text)
```
- Missing project menu: *Locate folder…*, *Remove from NavDeck*, ─, *Pin/Unpin*, *Label ▸*.
- Decided 2026-12-10 (C6): icons are the Fluent `pin` / `pin-off`, `tag` and `delete`; the current label is ticked with the `checkmark` icon in the icon column. Qt style sheets can't colour one menu item's text, so *Remove from NavDeck* shows its `delete` icon in `danger_text` and its text in `text`. Menu key / Shift+F10 opens the menu below the highlighted tile's bottom-left corner.
- Decided 2026-12-11 (C7): *Open* has the Fluent `open` icon, *Locate folder…* `folder`, *Open folder in File Explorer* `folder-open`; the two IDE submenus have no icon. In the IDE lists each IDE shows its own icon, so the current one is ticked with a ✓ on the right (also on *Use default IDE*). With no IDE at all, *Open with* holds only *Browse for IDE…*.
- Menus (tray and right-click) use the panel's `surface`, `text`, square corners, 1 px `hairline` border, item height 30, `hover_overlay` on hover. *Why: one consistent look; Qt style sheet, no extra code.*
- Spacing in every menu and submenu (decided 2026-12-11, C8): icons are 16 px and sit **12 px** from the menu's left edge, then **8 px** to the text. All text in a menu starts in one column, rows without an icon included (about 33 px from the edge; a menu with no icons at all, like the tray menu, starts its text at 12 px and keeps about the same space on the right). The IDE tick ✓ and the submenu arrow (10 × 10) both end **13 px** from the right edge. In the style sheet: item padding `7px 8px 6px 12px`, icon `left: 10px`, arrow `right: 8px`. *Why: without a rule for the icon, Qt draws it on the menu's very edge.*

### 4.10 Message pop-up
```
┌──────────────────────────────────────────── 420 ─┐
│ pearl-pdf is already in NavDeck                  │  32 high, one line, body text
└──────────────────────────────────────────────────┘
        ↕ 4 px gap
┌──────────────────────────────────────────────────┐
│ NavDeck                              [+] [⚙] [×] │  ← the panel
```
- A separate small frameless strip, same width (420), same `surface`, material and 1 px `hairline` border as the panel, square corners.
- Sits **above** the panel's top edge with a 4 px gap. When the taskbar is at the **top** of the screen (panel at the top), it sits **below** the panel instead.
- Slides out from the panel (`message_popup`), stays 4 s, slides back. A new message replaces the current one and restarts the 4 s. Hidden immediately when the panel hides.
- Not focusable; screen readers announce its text.
- Used only for the `msg_…` texts (§9). Tray notifications (`n_…`) stay separate.
- Decided 2026-12-11 (C8): "slides out" is a 12 px move away from the panel with a fade; "slides back" is the reverse.

## 5. States

| Element | Rest | Hover | Pressed (on mouse-down) | Keyboard focus | Disabled |
|---|---|---|---|---|---|
| Tile | `surface`, hairlines | + `hover_overlay`, 1 px `hover_border` inside | + `pressed_overlay`, 3 px `pressed_border` inside | 2 px `focus_border` inside | — (missing = 0.55 opacity, still interactive) |
| Header icon buttons | `text_secondary` | `text` + `hover_overlay` square 28×28 | `pressed_overlay` | 2 px `focus_border` | — |
| Text buttons / links | `text`, underline on hover | underline | `pressed_overlay` | 2 px `focus_border` | — |
| Search box | `search_bg`, placeholder `search_text` | — | — | 1 px `focus_border` outline | — |
| Menu item | transparent | `menu_selected_bg` + `menu_selected_text` | `pressed_overlay` | `menu_selected_bg` + `menu_selected_text` | not used |

*Why no disabled controls:* we keep controls enabled and respond with a message instead (simpler, clearer).

## 6. Motion details

- Panel show: starts 12 px towards the taskbar, opacity 0 → final position, opacity 1, `panel_show`. Hide reverses with `panel_hide`.
- Tile hover / press (decided 2026-12-11, C8): only the see-through wash fades (`tile_hover`, `tile_press`); the inner borders change at once, so a press still feels instant.
- Clicks and typing work immediately during any animation; a new show/hide reverses the running animation from its current value.
- Tile flip: horizontal scale 1 → 0 (100 ms), content swaps, 0 → 1 (100 ms). Tile size in the layout never changes.
- Undo bar slides up from the panel bottom (150 ms), stays 5 s, slides down.
- No looping or decorative animation anywhere.

## 7. Keyboard behaviour (summary of R21)

| Key | Where | Result |
|---|---|---|
| (typing) | anywhere on Project screen | goes into the search box |
| ↓ | search box | highlight first tile |
| ← → ↑ ↓ | grid | move highlight in 2-D; ↑ from top row → search box |
| Enter | highlighted tile | open (or flip if missing) |
| Enter | flipped tile | activates focused button (Tab or an arrow switches between the two) |
| Menu / Shift+F10 | highlighted tile | right-click menu |
| Esc | Project screen | flip back → clear search → hide |
| Esc | Settings screen | back to Project screen |
| Tab / Shift+Tab | Settings, IDE picker | move between controls |

## 8. Accessibility

- Screen-reader names (Qt accessible names):
  - Tile: "`<name>`, `<label or 'no label'>`, `<'pinned' if pinned>`, `<'folder not found' if missing>`" e.g. "pearl-pdf, Live, pinned".
  - Header buttons: "Add project", "Settings", "Hide NavDeck". Search: "Search projects".
  - Flipped tile buttons: "Locate folder for pearl-pdf", "Remove pearl-pdf from NavDeck".
- Contrast ≥ 4.5:1 for all text (checked by `test_theme`). Exception (decided 2026-12-11, C7): the faded missing tile (`missing_opacity`), about 2.6:1 on a mustard accent and 3.8:1 on light.
- High Contrast mode: system colours, solid surface, 1 px borders in WindowText; keyboard focus and the chosen menu item in Highlight (decided 2026-12-18, W3).
- Respect "Show animations" and "Transparency effects".

## 9. Copy (every string)

Rules: sentence case; plain; verb first for actions; no "please", no "successfully", no exclamation marks; errors say what happened and what to do; always "NavDeck". `<x>` = filled in at runtime.

### Panel and Project screen (`msg_…` keys appear in the message pop-up, §4.10)
| Key | Text |
|---|---|
| title | NavDeck |
| btn_add_tooltip | Add project |
| btn_settings_tooltip | Settings |
| btn_hide_tooltip | Hide NavDeck |
| search_placeholder | Search projects |
| empty_title | Add your first project |
| empty_body | Choose a folder or drag one here. It opens in your IDE with one click. |
| empty_button | Add project |
| empty_tip | Tip: press `<hotkey>` to open NavDeck. |
| no_results | No projects match "`<query>`" |
| clear_search | Clear search |
| missing_text | Folder not found |
| flip_locate | Locate folder… |
| flip_remove | Remove |
| undo_text | `<name>` removed |
| undo_button | Undo |
| msg_duplicate | `<name>` is already in NavDeck |
| msg_drop_file | Drop a folder, not a file |
| msg_locate_duplicate | That folder is already in NavDeck |
| browse_filter | Programs (*.exe) |
| tooltip_tile | `<name>`⏎`<path>` |

### Menus
| Key | Text |
|---|---|
| tray_open | Open NavDeck |
| tray_add | Add project… |
| tray_settings | Settings |
| tray_quit | Quit NavDeck |
| tray_tooltip | NavDeck — `<hotkey>` |
| menu_open | Open |
| menu_open_with | Open with |
| menu_always_open_with | Always open with |
| menu_use_default | Use default IDE |
| menu_browse_ide | Browse for IDE… |
| menu_pin / menu_unpin | Pin / Unpin |
| menu_label | Label |
| label_live / label_in_progress / label_completed / label_none | Live / In Progress / Completed / No label |
| menu_explorer | Open folder in File Explorer |
| menu_remove | Remove from NavDeck |
| menu_locate | Locate folder… |

### IDE picker
| Key | Text |
|---|---|
| picker_title | Choose your default IDE |
| picker_body | NavDeck opens projects in this IDE. You can change it later in Settings. |
| picker_none | No IDEs found. Browse for your IDE, or skip for now. |
| picker_browse | Browse for IDE… |
| picker_continue | Continue |
| picker_skip | Skip for now |

### Settings
| Key | Text |
|---|---|
| settings_title | Settings |
| settings_back_tooltip | Back |
| set_startup | Start with Windows |
| set_default_ide | Default IDE |
| set_hotkey | Global hotkey |
| set_hotkey_recording | Press your shortcut… |
| set_hotkey_reset | Reset to Ctrl+Alt+P |
| set_hotkey_invalid | Use Ctrl or Alt with one letter, number or F-key. |
| set_hotkey_taken | That shortcut is in use by another app. Try another. |
| set_reset | Reset all settings |
| set_reset_button | Reset |
| set_reset_done | Settings reset |
| set_remove_custom_tooltip | Remove `<ide>` |
| footer_version | NavDeck v`<version>` |
| footer_update | NavDeck `<version>` is available · Download |

### Notifications (title is always "NavDeck")
| Key | Text |
|---|---|
| n_first_launch | NavDeck is running in your tray. Press `<hotkey>` to open it. |
| n_opening | Opening `<name>` in `<ide>`… |
| n_saved_ide_missing | `<saved ide>` was not found. Opening in `<default ide>` (default) instead. |
| n_default_ide_missing | `<default ide>` was not found. Opened in `<other ide>` instead. Change your default IDE in Settings. |
| n_no_ide | No IDE found. Choose one in Settings. |
| n_launch_failed | Couldn't open `<name>` in `<ide>`. Try Open with, or check the IDE. |
| n_hotkey_taken | `<hotkey>` is used by another app. Choose a different shortcut in Settings. |
| n_data_broken | Your NavDeck data couldn't be read, so NavDeck started fresh. The old file was kept in the NavDeck data folder. |
| n_update | NavDeck `<version>` is available |

## 10. What is deliberately not designed (v1)
Themes or colour pickers, custom labels, drag-to-reorder visuals, rounded corners, onboarding tours, a full app window, an in-app help link.
