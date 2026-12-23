# NavDeck — Project structure

**Purpose:** Shows the complete folder and file tree, what each file is for, the naming conventions, what must never change, and which document wins when two disagree.
**Owns:** The repository layout, file purposes, naming rules, fixed decisions, document authority.
**Depends on:** `architecture.md` (modules), `tech_stack.md` (tools), `data_model.md` (data folder). Used by: `CLAUDE.md`, `MASTER_PROMPT.md`, every coding session.
**Authority:** For "where does a file go" and "what is it called", this document wins.

---

## 1. Folder tree

```
navdeck/                              ← repository root (folder on your PC, private GitHub repo)
├── CLAUDE.md                         ← rulebook every coding session reads first
├── MASTER_PROMPT.md                  ← the build plan: stages S0 … F1
├── PROGRESS.md                       ← stage tracker, decisions, departures, open questions
├── LEARNING.md                       ← your Python/Qt learning journal (filled each stage)
├── README.md                         ← what NavDeck is, demo, screenshots, install, usage, building from source, support link (redesigned 2026-12-23)
├── LICENSE                           ← GPL-3.0 (since 2026-12-23; 1.0.0 and 1.0.1 were MIT)
├── CONTRIBUTING.md                   ← how to report bugs and send changes (F1)
├── .github/
│   └── FUNDING.yml                   ← the Ko-fi page behind GitHub's "Sponsor" button
├── pyproject.toml                    ← dependencies + Ruff + pytest settings (like package.json)
├── .gitignore                        ← .venv/, dev-data/, build/, dist/, *.exe, __pycache__/, caches, *.log, .env, local settings (full list: MASTER_PROMPT.md Part C3)
├── docs/
│   ├── requirements.md               ← WHAT NavDeck does (features R01–R28)
│   ├── product_design_system.md      ← HOW it looks, moves and reads (tokens, screens, copy)
│   ├── tech_stack.md                 ← WHICH tools and libraries, and why
│   ├── data_model.md                 ← WHAT is stored (navdeck.json)
│   ├── architecture.md               ← HOW the code is organised (modules, platform contract)
│   ├── project_structure.md          ← WHERE files go (this file)
│   ├── development_approach.md       ← HOW we build (stages, rules, testing, PRs)
│   ├── how_this_project_is_organised.md ← plain-language one-pager for you
│   ├── user_manual.md                ← for NavDeck users (written in F1)
│   └── images/                       ← README pictures: demo.webp (animation), looks.webp, features.webp
├── src/
│   └── navdeck/                      ← the Python package (import name: navdeck)
│       ├── __init__.py               ← __version__
│       ├── __main__.py               ← entry point for `python -m navdeck`
│       ├── app.py                    ← start-up and wiring
│       ├── models.py                 ← dataclasses: Project, Settings, CustomIde, IdeInfo, Appearance
│       ├── project_store.py          ← load/save navdeck.json + all project/settings rules
│       ├── folder_check.py           ← folder-exists checks (2 s limit, background)
│       ├── ide_launcher.py           ← IDE list, choosing with fallbacks, commands, launching
│       ├── hotkey.py                 ← parse/validate/format hotkey text
│       ├── theme.py                  ← Windows appearance → tokens + Qt style sheet
│       ├── update_check.py           ← daily GitHub release check
│       ├── tray.py                   ← tray icon, tray menu, notifications
│       ├── panel.py                  ← the panel window, screens, positioning, animation
│       ├── tile_grid.py              ← tiles, seamless grid, keyboard navigation, flip, right-click menu
│       ├── ide_picker_view.py        ← first-launch IDE picker screen
│       ├── settings_view.py          ← Settings screen
│       └── platform_support/
│           ├── __init__.py           ← picks windows.py or unsupported.py
│           ├── base.py               ← the contract: documented function stubs + CONTRACT_FUNCTIONS
│           ├── windows.py            ← the ONLY place for winreg/ctypes
│           └── unsupported.py        ← safe fallback for other operating systems
├── tests/
│   ├── conftest.py                   ← offscreen Qt setting (S0) + shared fixtures: temp data folder, fake platform (C4), `ides` and `launcher` (C9)
│   ├── test_smoke.py                 ← the same version number in every file that names it
│   ├── test_models.py                ← default values match data_model.md
│   ├── test_project_store.py         ← add/remove/undo/pin/label/locate/saved IDE/settings, safe save, broken file
│   ├── test_sorting.py               ← pinned → others → missing, A→Z
│   ├── test_search.py                ← contains, case-insensitive, order kept
│   ├── test_folder_check.py          ← existing/missing/timeout paths
│   ├── test_ide_launcher.py          ← ordering, fallbacks, command building
│   ├── test_hotkey_parse.py          ← valid/invalid shortcuts, formatting
│   ├── test_theme.py                 ← accent darkening, contrast ≥ 4.5:1, mode selection
│   ├── test_update_check.py          ← version comparison, offline = silent
│   ├── test_platform_contract.py     ← windows.py and unsupported.py define every contract function
│   ├── test_panel.py                 ← offscreen: tiles appear, search filters, keys, Esc order, Undo bar
│   ├── test_tray_panel.py            ← offscreen: panel position and motion, tray menu, single copy, menu spacing
│   ├── test_native_look.py           ← offscreen: blur, live Windows look changes, tray glyph
│   ├── test_first_launch.py          ← offscreen: IDE picker → empty state
│   └── test_settings.py              ← offscreen: settings changes saved, reset keeps projects
├── assets/
│   ├── navdeck.svg                   ← app icon source (3×3 grid glyph)
│   ├── navdeck.ico                   ← app/installer icon (16–256 px)
│   ├── tray-light.svg                ← white tray glyph (dark taskbar)
│   ├── tray-dark.svg                 ← dark tray glyph (light taskbar)
│   └── icons/                        ← Fluent UI System Icons (MIT) used by the UI, + LICENSE file
├── packaging/
│   ├── navdeck.spec                  ← PyInstaller build recipe (one-folder, windowed, icon, version)
│   ├── version_info.txt              ← Windows file version info for NavDeck.exe
│   ├── navdeck.iss                   ← Inno Setup installer script
│   └── licenses/                     ← installed with the app: THIRD_PARTY_NOTICES.txt, LGPL-3.0.txt (Qt), Python.txt
├── dev-data/                         ← (not in Git) data folder when running from source
├── .venv/                            ← (not in Git) virtual environment
├── build/, dist/                     ← (not in Git) PyInstaller output
└── brainstorms/                      ← (optional) the Phase 1 grill notes, kept for history
```

*Why `src/navdeck/` instead of `navdeck/` at the root:* tests then always import the installed package (`pip install -e .`), so "works on my machine because of the current folder" bugs can't happen. Common best practice.

## 2. Naming conventions

| Thing | Style | Example |
|---|---|---|
| Files and modules | `snake_case.py` | `project_store.py` |
| Functions and variables | `snake_case` | `add_project`, `default_ide` |
| Classes | `PascalCase` | `ProjectStore`, `TileGrid` |
| Constants | `UPPER_SNAKE_CASE` | `LABEL_LIVE`, `MAX_VISIBLE_ROWS` |
| Qt signals | `snake_case`, past tense or request | `open_requested`, `theme_changed` |
| Private helpers (inside a module) | leading underscore | `_normalise_path` |
| Tests | `test_<what>_<expected>` | `test_add_duplicate_is_rejected` |
| Design tokens | same names as `product_design_system.md` §3 | `tile_height`, `hover_overlay` |
| Copy keys | same keys as `product_design_system.md` §9 | `n_opening`, `msg_duplicate` |
| Git branches | `claude/<stage-id>-<short-kebab-name>` | `claude/c2-project-store` |

Every file starts with a docstring (what it does, in 1–3 lines). Every public function/class has a docstring. Short "why" comments on non-obvious lines.

## 3. What must never change (without a recorded decision)

1. Display name **NavDeck**; repo/folder/package **navdeck**.
2. OS-specific imports (`winreg`, `ctypes`, Windows APIs) **only** in `platform_support/windows.py`.
3. Pure modules (`models`, `project_store`, `ide_launcher`, `hotkey`, `theme`) **never import Qt**.
4. One data file `navdeck.json` with a `version` field; data folder `%LOCALAPPDATA%\NavDeck\` (installed) / `dev-data\` (source).
5. One runtime dependency: PySide6.
6. Every change is saved immediately with the safe-save method.
7. Square corners, Windows-surface matching, and the copy rules.
8. The stage workflow: one stage per session → branch → one commit → PR → you review, test and merge.

Changing any of these requires asking you, then recording it in `PROGRESS.md` → Decisions and in the owning document.

## 4. Which document wins (authority by subject)

| Subject | Winning document |
|---|---|
| Feature behaviour, acceptance criteria, glossary | `docs/requirements.md` |
| Look, sizes, colours, motion, every UI string | `docs/product_design_system.md` |
| Tools, libraries, versions | `docs/tech_stack.md` |
| Stored data and file locations | `docs/data_model.md` |
| Modules, responsibilities, platform contract, flows | `docs/architecture.md` |
| File locations and names | `docs/project_structure.md` |
| Workflow, testing standard, PR/commit rules, session format | `docs/development_approach.md` |
| Order and content of stages | `MASTER_PROMPT.md` |
| Session rules summary | `CLAUDE.md` (it points to the documents above; if it disagrees with them, they win and CLAUDE.md is fixed) |
| Current status and recorded decisions | `PROGRESS.md` (newest decision wins over older text; the owning document must then be updated) |

**Conflict rule:** if two documents disagree, or a document is silent on something a stage needs: stop, ask you (clickable question), record the answer in the owning document and in `PROGRESS.md` → Decisions.
