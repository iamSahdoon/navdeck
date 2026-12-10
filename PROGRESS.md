# NavDeck — Progress

**Purpose:** The living tracker: stage status, what's next, and every decision, departure and open question recorded during the build.
**Owns:** Current status; decisions made after planning; departures from the plan; open questions.
**Depends on:** `MASTER_PROMPT.md` (stage list). Updated at the end of every session.

---

## Next stage
**C5 — The panel and the tile grid** · Local (Windows) · Opus · branch `claude/c5-panel-grid`

## Stages

All stages run **locally (Windows)**.

| ID | Name | Model | Status |
|---|---|---|---|
| S0 | Setup and "Hello NavDeck" | Opus | Done — 2026-12-05 · branch `claude/s0-setup`, the repo's first PR [#1](https://github.com/iamSahdoon/navdeck/pull/1), merged (private repo https://github.com/iamSahdoon/navdeck) |
| C1 | Data shapes and hotkey text | Sonnet | Done — 2026-12-09 · branch `claude/c1-models-hotkey`, PR [#2](https://github.com/iamSahdoon/navdeck/pull/2), merged |
| C2 | Project store (saving, rules, sorting, search) | Sonnet | Done — 2026-12-09 · branch `claude/c2-project-store`, PR [#3](https://github.com/iamSahdoon/navdeck/pull/3), merged |
| C3 | IDE choosing, launching and folder checks | Sonnet | Done — 2026-12-09 · branch `claude/c3-ide-launcher`, PR [#4](https://github.com/iamSahdoon/navdeck/pull/4), merged |
| C4 | Platform layer skeleton and theme | Opus | Done — 2026-12-09 · branch `claude/c4-platform-theme` (PR link is added to this row in C5) |
| C5 | The panel and the tile grid | Opus | Not started |
| C6 | Managing projects in the panel | Sonnet | Not started |
| C7 | Opening projects, IDE menus and missing folders | Sonnet | Not started |
| C8 | Tray, positioning, motion, single copy, notifications | Opus | Not started |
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

## Departures
Changes from the plan, and ideas deliberately deferred. Format: `YYYY-MM-DD · Stage · What changed / idea · Why`.

- (none yet)

## Open questions
Questions waiting for Sabique. Format: `YYYY-MM-DD · Stage · Question · Options`.

- (none)
