# NavDeck — Progress

**Purpose:** The living tracker: stage status, what's next, and every decision, departure and open question recorded during the build.
**Owns:** Current status; decisions made after planning; departures from the plan; open questions.
**Depends on:** `MASTER_PROMPT.md` (stage list). Updated at the end of every session.

---

## Next stage
**C9 — IDE picker, Settings and first launch** · Local (Windows) · Sonnet · branch `claude/c9-settings-first-launch`

## Stages

All stages run **locally (Windows)**.

| ID | Name | Model | Status |
|---|---|---|---|
| S0 | Setup and "Hello NavDeck" | Opus | Done — 2026-12-05 · branch `claude/s0-setup`, the repo's first PR [#1](https://github.com/iamSahdoon/navdeck/pull/1), merged (private repo https://github.com/iamSahdoon/navdeck) |
| C1 | Data shapes and hotkey text | Sonnet | Done — 2026-12-09 · branch `claude/c1-models-hotkey`, PR [#2](https://github.com/iamSahdoon/navdeck/pull/2), merged |
| C2 | Project store (saving, rules, sorting, search) | Sonnet | Done — 2026-12-09 · branch `claude/c2-project-store`, PR [#3](https://github.com/iamSahdoon/navdeck/pull/3), merged |
| C3 | IDE choosing, launching and folder checks | Sonnet | Done — 2026-12-09 · branch `claude/c3-ide-launcher`, PR [#4](https://github.com/iamSahdoon/navdeck/pull/4), merged |
| C4 | Platform layer skeleton and theme | Opus | Done — 2026-12-09 · branch `claude/c4-platform-theme`, PR [#5](https://github.com/iamSahdoon/navdeck/pull/5), merged |
| C5 | The panel and the tile grid | Opus | Done — 2026-12-10 · branch `claude/c5-panel-grid`, PR [#6](https://github.com/iamSahdoon/navdeck/pull/6), merged |
| C6 | Managing projects in the panel | Sonnet | Done — 2026-12-10 · branch `claude/c6-manage-projects`, PR [#7](https://github.com/iamSahdoon/navdeck/pull/7), merged |
| C7 | Opening projects, IDE menus and missing folders | Sonnet | Done — 2026-12-11 · branch `claude/c7-open-projects`, PR [#8](https://github.com/iamSahdoon/navdeck/pull/8), merged |
| C8 | Tray, positioning, motion, single copy, notifications | Opus | Done — 2026-12-11 · branch `claude/c8-tray-panel` (PR link is added to this row in C9) |
| C9 | IDE picker, Settings and first launch | Sonnet | Not started |
| W1 | Windows IDE detection | Opus | Not started |
| W2 | Global hotkey, start with Windows, Explorer | Opus | Not started |
| W3 | Native Windows look | Opus | Not started |
| C10 | Update check | Sonnet | Not started |
| F1 | Packaging, verification and release | Opus | Not started |

Status values: **Not started** · **In progress — stopped at step N: <what's next>** (so a new session can resume) · **Done** (with PR link and date).

## Decisions
Decisions made during the build (newest at the bottom). Format: `YYYY-MM-DD · Stage · Decision · Reason · Doc updated`.

- 2026-12-04 · Planning · All planning decisions approved (Phase 2 decision log, 50 decisions) · — · all docs
- 2026-12-04 · Planning · All stages run locally on Windows; cloud sessions optional, later · Learn one new thing at a time; every stage needs Windows testing anyway · MASTER_PROMPT Part D/E, CLAUDE.md §9, development_approach §3
- 2026-12-04 · S0 · Build backend for `pyproject.toml` is **setuptools** · Docs were silent; it's Python's standard, install-time only (not shipped), handles the src layout simply · tech_stack §3
- 2026-12-04 · S0 · Install Python 3.14 **without** "Add python.exe to PATH" · Python 3.15 is already the PC's default `python`; NavDeck only needs `py -3.14` + its venv, so other projects stay unchanged · MASTER_PROMPT Part A4
- 2026-12-04 · S0 · Git identity kept as already set (GitHub username as name; real email chosen over noreply) · Sabique's choice; revisit before going public in F1 · —
- 2026-12-04 · S0 · `.gitignore` approved exactly as MASTER_PROMPT Part C3; `brainstorms/` is committed while the repo is private · Keeps the planning reasoning next to the code; decide again in F1 · —
- 2026-12-05 · S0 · Installed and pinned: PySide6 `~=6.12.1`, pytest `~=9.2`, pytest-qt `~=4.5`, ruff `~=0.17.6`, pyinstaller `~=6.22` (installed 6.12.1 / 9.2.0 / 4.5.0 / 0.17.6 / 6.22.3) · All within the documented ranges; pinned for repeatable installs · pyproject.toml
- 2026-12-05 · S0 · No Claude attribution in commits or PR bodies (no `Co-Authored-By: Claude` / "Generated with Claude Code" lines) · Sabique's choice: commits credited to his account only · development_approach §4, CLAUDE.md §7
- 2026-12-05 · S0 · Added `*.egg-info/` to `.gitignore` · `pip install -e` creates `src/navdeck.egg-info/` (generated install info); it slipped into the first S0 commit and was removed before pushing · .gitignore, MASTER_PROMPT Part C3
- 2026-12-09 · C1 · Every session ending lists every step Sabique must follow in full (testing, review/merge clicks, next-session routine, the prompt) — never "same as before" · Sabique's request at the end of S0 · development_approach §10, CLAUDE.md §15
- 2026-12-09 · C2 · **Build first, teach at the end.** From C2 on: no concept explanations, no learning checkpoints, no per-stage `LEARNING.md` chapter, plan stated in 1–2 lines, questions only when necessary. After F1 a teaching walkthrough explains the whole app and writes the remaining `LEARNING.md` chapters (C2 onward) · Sabique: the explaining takes too long; wants the app first · CLAUDE.md §1/§11/§12/§13/§15, development_approach §2/§5/§6/§7/§10, MASTER_PROMPT B4/B5/B6
- 2026-12-09 · C2 · `load()` returns `LoadResult(first_launch, was_broken)` (a broken file counts as a first launch too); `add_project()` returns `(project, was_added)` — a duplicate gives the existing project and `False`; `relocate_project()` returns `False` when another project uses that folder · Docs said only "result" · project_store.py
- 2026-12-09 · C2 · Data folder found with the `LOCALAPPDATA` environment variable (frozen) or the repo's `dev-data/` (source), not `QStandardPaths` · C2 spec says keep Qt out of `project_store`; same folder · data_model §1
- 2026-12-09 · C2 · `reset_settings()` sets `default_ide` to `None` and keeps `notified_update`; the app re-picks the default IDE by the fixed order once IDE detection exists (C3/C9) · R27 needs the IDE list, which the store doesn't have · project_store.py
- 2026-12-09 · C2 · `make_ide_id()` (normcase + abspath) lives in `models.py` so the store (C2) and the IDE launcher (C3) share it; custom IDEs are stored by that id · data_model §3 · models.py
- 2026-12-09 · C2 · Search trims spaces around the query; equal names are ordered by path so Undo never reshuffles them · Docs silent · project_store.py
- 2026-12-09 · C1 · Hotkey text is read leniently: capitals and spaces don't matter (`ctrl + alt + p` is valid); `format_hotkey` always writes the standard form `Ctrl+Alt+P` · Matches the tolerant-reading rule; a hand-edited file still works · requirements R18, data_model §2
- 2026-12-09 · C1 · Allowed hotkey keys: A–Z, 0–9 and F1–F12 (not F13–F24) · The keys on a normal keyboard; simplest rule to explain and test · requirements R18
- 2026-12-09 · C1 · A repeated modifier (`Ctrl+Ctrl+P`) is invalid · Docs were silent; a repeat is almost certainly a mistake · requirements R18
- 2026-12-09 · C1 · `DEFAULT_HOTKEY = "Ctrl+Alt+P"` lives in `models.py` (used by `Settings`); `Project` lists `name` and `path` first because dataclass fields without defaults must come before fields with defaults · Docs silent; keeps `hotkey.py` free of settings knowledge · models.py
- 2026-12-09 · C3 · `choose_ide()` returns `(ide, notice_key)` with the keys `n_saved_ide_missing`, `n_default_ide_missing`, `n_no_ide` (or `None` for a normal open); the tray (C7) builds the sentence from the design copy · The module stays free of UI text; `n_opening` is the caller's job when the key is `None` · ide_launcher.py
- 2026-12-09 · C3 · Saved IDE missing **and** default IDE missing → first IDE in the list with `n_default_ide_missing` · R10 covered each fallback alone, not both together · requirements R10
- 2026-12-09 · C3 · No default chosen (`default_ide` is `None`, e.g. after "Reset all settings") but IDEs exist → the first IDE in the list, no notice · Nothing was "not found", so no warning; R10's "no IDE" notice is only for an empty list · requirements R10
- 2026-12-09 · C3 · `ide_name_from_id(id)` gives the short name ("VS Code", "IntelliJ IDEA", …) from the exe file name, for "was not found" notices about an IDE that is no longer in the list · The notices name an IDE that isn't listed, so the list can't supply its name · ide_launcher.py
- 2026-12-09 · C3 · A custom IDE that is the same program as a detected IDE is listed once (the detected one) · Browsing to `Code.exe` would otherwise show VS Code twice · ide_launcher.py
- 2026-12-09 · C3 · `launch()` starts the program with stdin/stdout/stderr set to `DEVNULL` · The installed app has no console, and Windows can refuse to start a program that inherits streams that don't exist · ide_launcher.py
- 2026-12-09 · C3 · `find_missing()` starts all folder checks at once and waits one shared 2 s (each folder still gets the full 2 s); the pool is shut down without waiting · Waiting for each folder in turn would take 2 s × the number of unreachable folders; a hung network folder must not block the panel · folder_check.py, architecture §6
- 2026-12-09 · C4 · Windows stubs log "not implemented yet" and call the matching `unsupported.py` function, so the default answers live in one place (and "Open in File Explorer" already works through Qt until W2) · C4 said "return the unsupported default" · windows.py
- 2026-12-09 · C4 · The accent is darkened in 5% steps (each colour channel × 0.95, rounded down), which keeps the hue · Design said only "step by step" · product_design_system §2
- 2026-12-09 · C4 · Accent on taskbar with an unknown accent colour → Dark or Light by the dark-mode setting; "Fallback" is the Light result of the default `Appearance`, not a separate token set · Docs silent · product_design_system §2
- 2026-12-09 · C4 · High Contrast: borders, lines, warning/danger and search text use WindowText, search box uses Window, overlays are `transparent`; until W3 reads Windows' real colours, the default "High Contrast Black" values are used (`#000000` / `#FFFFFF` / `#3FF23F`). W3 also checks the menu highlight in this mode · Design gave only surface, text and secondary text; the platform reports `high_contrast=False` until W3 anyway · product_design_system §2
- 2026-12-09 · C4 · `build_theme()` returns the colour tokens plus `mode` and `surface_opacity`; size, typography and label-pill tokens are fixed constants in `theme.py` (`SIZES`, `TYPOGRAPHY`, `LABEL_COLORS`); motion tokens come with C8 · Colour depends on Windows, the rest never changes · product_design_system §2, theme.py
- 2026-12-09 · C4 · Colour tokens keep the design doc's `rgba(…)` text exactly; Qt style sheets read it as written (checked) · Values match the doc one-to-one · theme.py
- 2026-12-09 · C4 · `style_sheet()` holds only the shared basics (text colour and size, search box, menus); each later stage adds rules for its own widgets · Widget names don't exist yet · theme.py
- 2026-12-09 · C4 · `FakePlatform` lives in `tests/conftest.py`; tests set attributes (`ides`, `appearance`, `hotkey_free`, `material_works`) and read what the app asked for (`hotkey`, `on_hotkey`, `start_with_windows`, `opened_folders`); `data_folder` is an empty `NavDeck` folder in pytest's temp folder · development_approach §8 described it in outline · conftest.py
- 2026-12-10 · C5 · **Claude tests, Sabique only merges.** Claude verifies every stage itself: ruff, pytest (offscreen pytest-qt for UI), offscreen renders with `QWidget.grab()` looked at as PNGs, and `python -m navdeck` run only in the background with `dev-data\` sample projects, its window captured, then stopped; at least one "try to break it" check. The PR body says How Claude tested it and Not verified. Guided steps are now only for merging and anything Sabique must do on GitHub or his system; the session ending has two parts (Review and merge · Next session) · Sabique's decision · CLAUDE.md §8/§12/§13/§14/§15, development_approach §2/§3/§4/§5/§7/§8/§9/§10, MASTER_PROMPT 0.3/B3/B6/B7/B9/Part F/Manual checks, how_this_project_is_organised
- 2026-12-10 · C5 · Fluent UI System Icons downloaded (Sabique approved) from Microsoft's official repo: the 15 icons the design lists, 20 px "regular" style, saved as `assets/icons/<name>.svg` with the MIT `LICENSE`; recoloured at run time to `text` / `text_secondary` (Qt "source in" painting) · One colour-free file per icon works on every surface · assets/icons, tile_grid.py
- 2026-12-10 · C5 · Keyboard highlight: shown on the first tile while there is search text, and wherever the arrows put it; none with an empty search. ←/→ continue across rows; ↓ with no tile below goes to the last tile; ↑ from the top row returns to search · R15/R21 didn't say when the highlight shows or what happens at row ends · requirements R21
- 2026-12-10 · C5 · The grid, empty state and no-results message are swapped by showing one and hiding the others, not with a `QStackedWidget` · A `QStackedWidget` is as tall as its tallest page, but the panel's height must follow the grid (R03); switching whole screens (Settings, IDE picker) is C9's job · panel.py
- 2026-12-10 · C5 · Seamless grid: every tile paints its top and left hairline, and its right/bottom one only where no tile sits next to it · No doubled lines, and empty cells get no border without extra widgets · tile_grid.py
- 2026-12-10 · C5 · Scroll bar: 6 px, `text_secondary` handle, beside the grid rather than floating over it · Much simpler in Qt; looks the same · product_design_system §4.1
- 2026-12-10 · C5 · Scope kept to C5: tile states change instantly (the 100/80 ms motion comes with C8's motion tokens); pin-on-hover and the + / gear / "Add project" buttons are wired in C6/C9; the missing look in C7; × and the final Esc close the window, which quits the app until C8 makes it a tray app; the saved-IDE icon already shows the IDE's real icon (`QFileIconProvider`) · Stage boundaries in MASTER_PROMPT Part G · —
- 2026-12-10 · C5 · Logging goes to the terminal only for now (format from architecture §7); the `navdeck.log` file comes with C8's logging setup · C5 needed logging for `open_requested`; the log file belongs with the excepthook work · app.py
- 2026-12-10 · C5 · Empty-state body and tip use `text_secondary`; the search box height comes from `setFixedHeight(30)` (a style-sheet min-height plus its 1 px border made it 32) · Design gave sizes, not these colours · theme.py, panel.py
- 2026-12-10 · C5 · In tests, text with non-ASCII characters is put in the search box with `setText`: Qt's `keyClicks` test helper crashes the test process on characters like "é" or "项" (the app itself handles them; checked in a real run) · Test-tool limit · test_panel.py

- 2026-12-10 · C6 · **"Try it yourself (after merging)".** Every session ending now has three parts: A. Review and merge · B. Try it yourself (after merging) · C. Next session. Part B is optional, for seeing the stage work: numbered PowerShell steps (cd, `git branch` → `* main`, activate `.venv`, `pip install -e ".[dev]"` only if `pyproject.toml` changed, `python -m navdeck`, what to try for each new feature, how to close it), with what he should see after each step · Sabique's decision · CLAUDE.md §15, development_approach §10, MASTER_PROMPT B6/B7, how_this_project_is_organised
- 2026-12-10 · C6 · The panel asks the store, then redraws the whole grid from the store (`refresh()`); the grid only announces what the user asked for with signals (`pin_toggled`, `label_chosen`, `remove_requested`, `open_requested`) and builds the right-click menu (architecture §2) · One way data flows; tiles never drift from what's saved · panel.py, tile_grid.py
- 2026-12-10 · C6 · Adding clears the search box (so the new or existing tile is in the grid) and scrolls to the new tile; a duplicate gets the keyboard highlight for the 4 s its message shows, unless the user starts using the keyboard. In a mixed drop, "Drop a folder, not a file" wins over a duplicate message; anything not a local folder (file, web link) counts as "not a folder" · R05 said "highlighted briefly" without details · requirements R05
- 2026-12-10 · C6 · Undo bar: new colour token `undo_bar_bg` (dark/accent: `surface` × 0.90 per channel; light `#E6E6E6`; High Contrast: Window); the bar spans the panel inside its 1 px border and the panel grows by 32 while it shows (nothing is covered); names longer than 280 px are cut with "…" · Design gave "surface darkened 10%" only · product_design_system §3/§4.4, theme.py
- 2026-12-10 · C6 · Message pop-up: a frameless `Tool` window owned by the panel (stays in front of it, never takes focus), 4 px above the panel's title bar while the panel is a normal window; no motion until C8 · Design §4.10 describes the C8 panel · product_design_system §4.10
- 2026-12-10 · C6 · Right-click menu: Fluent icons `pin`/`pin-off`, `tag`, `delete`; the current label is ticked with the `checkmark` icon; *Remove from NavDeck* gets its icon in `danger_text` (text stays `text`) because Qt style sheets can't colour one menu item's text. Menu key / Shift+F10 open it below the highlighted tile · Qt limit; keeps the code simple · product_design_system §4.9
- 2026-12-10 · C6 · Hover pin: 16 × 16 click area (13 px icon), space kept while hidden so the saved-IDE icon never shifts · Design silent on the hit area · product_design_system §4.1
- 2026-12-10 · C6 · The grid deletes its old tiles with `deleteLater()` when it redraws, and each right-click menu is freed after use · Pinning from a tile's own menu or pin icon redraws the grid while that tile is still handling the click; deleting it at once could crash · tile_grid.py
- 2026-12-11 · C7 · The panel itself runs the open flow (it calls `ide_launcher`, as architecture §3 allows) and announces notification texts with a `notify` signal; `app.py` logs them until C8 adds the tray · Simpler to follow and test than a handler in `app.py` · architecture §9, panel.py
- 2026-12-11 · C7 · A browsed `Code.exe` / `Cursor.exe` also gets `--new-window` · A browsed IDE is "custom", but R11 says every open uses a new window · requirements R11, ide_launcher.py
- 2026-12-11 · C7 · An IDE is used and listed only while its `.exe` exists; when a saved or default IDE isn't found, detection runs again directly (no background thread) before the fallback · Makes the R10 fallbacks work for an IDE removed while NavDeck runs; threads stay limited to the two modules in CLAUDE.md §5 · requirements R10/R12
- 2026-12-11 · C7 · A folder found missing on click is dimmed and flipped in place; it moves to the end at the next redraw. A folder that came back opens on that click. A double-click opens once · Moving the tile away from under the mouse would be confusing · requirements R09/R10
- 2026-12-11 · C7 · Flip details: only the front of a missing tile is dimmed; arrows switch between the two buttons like Tab (Qt's normal button behaviour); the squash is a picture of the tile's content, so grid lines stay still · product_design_system §4.5/§7, tile_grid.py
- 2026-12-11 · C7 · Menu icons: `open`, `folder`, `folder-open`; IDE lists tick with ✓ on the right because the icon column holds the IDE's icon; new string `browse_filter` "Programs (*.exe)" · product_design_system §4.9/§9
- 2026-12-11 · C7 · The theme dictionary also carries `animations`; `theme.MOTION` holds `tile_flip` (C8 adds the other motion tokens) · The grid needs both and already gets the theme · theme.py
- 2026-12-11 · C7 · A missing tile is faded as a whole (name and "Folder not found" too), although that text is below 4.5:1 on some surfaces (about 2.6:1 on mustard) · Sabique's choice after seeing three options · requirements R19/R28, product_design_system §8
- 2026-12-11 · C8 · Menu spacing look "tick at the right": 12 px before icons, 8 px to the text, ✓ and arrows ending 13 px from the right edge. Cause: the style sheet had no `QMenu::icon` rule, so Qt drew icons on the menu's edge · Sabique's choice from three drawn looks · product_design_system §4.9, theme.py
- 2026-12-11 · C8 · The tray click hides an open panel even without focus (R02); `toggle()`, for W2's hotkey, brings a panel behind another window forward instead (R04). Alt+F4 only hides. *Quit NavDeck* is the one way out · Clicking the tray takes the focus away, so one method can't do both · panel.py
- 2026-12-11 · C8 · Single copy: a `QLockFile` decides who is first (two copies started together could both open a `QLocalServer` on Windows), and connecting to the server is the whole "show" message · Simpler and no race · architecture §8, app.py
- 2026-12-11 · C8 · Until C9 builds the screen, the tray's *Settings* only opens the panel; a first launch starts quietly in the tray · The picker, Settings and first-launch notification are C9 · —
- 2026-12-11 · C8 · The tray icon is the white glyph; `tray-dark.svg` is ready for W3, which will read whether the taskbar is light · `Appearance` has no taskbar-light value yet; Windows 10's default taskbar is dark · product_design_system §3, tray.py
- 2026-12-11 · C8 · Motion: tile hover/press fades only the wash (borders at once); the Undo bar grows from 0 to 32 px with the panel; the message pop-up moves 12 px and fades · Docs gave durations, not the exact movement · product_design_system §4.4/§4.10/§6
- 2026-12-11 · C8 · On a screen too small for the panel the grid gets shorter and scrolls (never less than one row) · R03 "height capped to available space" · panel.py
- 2026-12-11 · C8 · Tile and IDE icons are drawn once and kept in Qt's `QPixmapCache` · Opening the panel with 50 projects took about 280 ms; now about 110 ms (N01: ≤ 200 ms) · tile_grid.py
- 2026-12-11 · C8 · Folder checks use daemon threads instead of a `ThreadPoolExecutor` · After *Quit*, the process stayed alive until a hung network folder answered (12 s in the test); Python waits for pool threads at exit · architecture §6, folder_check.py
- 2026-12-11 · C8 · Ctrl+C ends NavDeck at once (`signal.SIGINT` set to the default); C8 has a second commit for it, as an exception to one commit per stage · Python's own handling never ran while Qt waited, and closing the panel no longer quits; Sabique chose a second commit over rewriting the pushed one · app.py

## Departures
Changes from the plan, and ideas deliberately deferred. Format: `YYYY-MM-DD · Stage · What changed / idea · Why`.

- 2026-12-11 · C8 · Not wired yet, by design: `n_hotkey_taken` (W2), `n_first_launch` (C9), `n_update` (C10); window material and live theme changes (W3) · Each needs what its own stage builds
- 2026-12-11 · C8 · For W3: in High Contrast the menu highlight is invisible (`hover_overlay` is `transparent`) · Seen again in C8's menu renders; check with the real system colours
- 2026-12-10 · C5 · For W3: in High Contrast the search box (Window colour on a Window-coloured surface, no border at rest) has no visible edge until it is focused; check it with the real system colours · Seen in C5's High Contrast render; the design gives the search box no rest border

## Open questions
Questions waiting for Sabique. Format: `YYYY-MM-DD · Stage · Question · Options`.

- (none)
