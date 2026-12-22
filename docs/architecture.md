# NavDeck — Architecture

**Purpose:** Explains how NavDeck is put together: the modules, what each one is responsible for, how they talk to each other, the platform layer contract, threading, error handling and the start-up sequence.
**Owns:** Module list and responsibilities, dependencies between modules, the platform layer contract, the hotkey and background-work patterns, error handling and logging rules, start-up and key flows.
**Depends on:** `requirements.md`, `product_design_system.md`, `tech_stack.md`, `data_model.md`. Used by: `project_structure.md`, `MASTER_PROMPT.md`, `CLAUDE.md`.
**Authority:** For "which module does what" and "how parts communicate", this document wins.

---

## 1. Shape of the app (simplest design that works)

- **One process, one UI thread, one window (the panel) + one tray icon.**
- **Plain-Python logic, thin Qt UI.** Data rules (store, sorting, search, choosing an IDE, parsing hotkeys, version compare, theme maths) live in modules that **don't import Qt**, so they are easy to test and to understand. UI modules only display things and forward user actions.
- **One thin platform layer** for everything Windows-specific.
- No frameworks, no dependency-injection containers, no event buses, no base classes "for later".

## 2. Modules (one job each)

All in `src/navdeck/`.

| Module | Qt? | Responsibility (single job) |
|---|---|---|
| `__init__.py` | no | Holds `__version__`, the app's version. Change it together with `pyproject.toml`, `packaging/version_info.txt` and `packaging/navdeck.iss`. |
| `__main__.py` | no | Lets `python -m navdeck` start the app: calls `app.main()`. |
| `app.py` | yes | **Start-up and wiring.** Creates the QApplication, enforces a single copy, finds the data folder, sets up logging, creates the store, tray, panel, hotkey, theme updates and update check, and connects their signals. Contains no business rules. |
| `models.py` | no | **Data shapes.** Dataclasses `Project`, `Settings`, `CustomIde`, `IdeInfo`, `Appearance`, and label constants. |
| `project_store.py` | no | **The data and its rules.** Load/save `navdeck.json` (safe save, tolerant read, broken-file handling); add, remove, undo, pin, label, locate, saved IDE, settings changes, reset; duplicate check; `sorted_projects()` and `search()`. |
| `folder_check.py` | partly | **Folder-exists checks.** A plain function that checks paths with a 2 s limit each, plus a small Qt helper that runs it in the background and emits the result. |
| `ide_launcher.py` | no | **IDEs.** Name what IDE detection found (`exe_from_uninstall_entry`, `make_detected_ide`, `remove_duplicates`: pure text handling, so it is tested without Windows); merge detected + custom IDEs into one ordered list; choose the IDE for a project with all fallbacks (R10); build the exact command; start it with `subprocess.Popen`. `choose_ide()` returns the notice *key* (not text); `ide_name_from_id()` names an IDE that is no longer in the list. |
| `hotkey.py` | no | **Hotkey text.** Parse, validate and format hotkey strings like `"Ctrl+Alt+P"` (R18). |
| `theme.py` | no | **Colours.** Turn an `Appearance` into the design tokens (accent darkening, contrast ≥ 4.5:1) and produce the Qt style sheet text. |
| `update_check.py` | partly | **Update check.** Compare versions; fetch the latest GitHub release tag (`urllib`); a small Qt helper with a daily timer that runs the fetch in the background. |
| `tray.py` | yes | **Tray icon.** Icon, tooltip, tray menu, left-click toggle, notifications. |
| `panel.py` | yes | **The panel window.** Frameless, always-on-top window; header; search box; screen switching (Project / Settings / IDE picker); empty and no-results states; Undo bar; message pop-up (small strip above the panel); positioning near the tray; show/hide animation; Esc order; Windows' blur via the platform layer. |
| `tile_grid.py` | yes | **Tiles and the grid.** The tile widget (states, pin on hover, label pill, IDE icon, missing look, flip), the seamless 3-column grid, 2-D keyboard navigation, and building the right-click menu. |
| `ide_picker_view.py` | yes | **First-launch IDE picker screen.** |
| `settings_view.py` | yes | **Settings screen.** Toggle, default IDE dropdown (with custom-IDE ×), hotkey recorder, reset, version/update footer. It never touches Windows: `start_with_windows_changed` is a signal, and a new hotkey goes through the `change_hotkey(text) -> bool` hook that `app.py` gives the panel (W2 registers it there; False = taken). |
| `platform_support/` | — | **All OS-specific code** (see §5). |

13 small modules + the platform folder. *Why not fewer:* each file stays short enough for a beginner to read in one sitting. *Why not more:* every module above has a real, separate job.

## 3. How the modules depend on each other

```
                    __main__.py
                         │
                      app.py  ── creates & wires everything ─────────────┐
       ┌──────────┬──────┼──────────────┬───────────────┬───────────────┐ │
       ▼          ▼      ▼              ▼               ▼               ▼ │
   tray.py    panel.py  project_store  ide_launcher   update_check   platform_support
                 │          │    ▲          ▲              │          (hotkey, appearance,
       ┌─────────┼──────────┐    │          │              │           startup, IDE detection,
       ▼         ▼          ▼    │          │              │           material, explorer)
 tile_grid  settings_view  ide_picker_view  │              │
       │         │                          │              │
       └────► theme.py ◄── panel.py         │              │
                                            │              │
 (pure, no Qt:) models.py ◄── project_store, ide_launcher, folder_check, theme, hotkey
```

Rules:
- **Pure modules** (`models`, `project_store`, `ide_launcher`, `hotkey`, `theme`, plain parts of `folder_check`/`update_check`) never import Qt or UI modules.
- **UI modules** never touch the data file or `subprocess` directly; they call `project_store` / `ide_launcher` (through signals wired in `app.py` or direct calls on objects passed in).
- **Only `platform_support/windows.py`** imports `winreg` or `ctypes`.
- `platform_support/windows.py` may use `ide_launcher`'s naming helpers (both are pure of Qt): it only *reads* Windows; turning what it read into `IdeInfo` is tested in `test_ide_launcher` (decided 2026-12-15, W1).
- Nothing imports `app.py` except `__main__.py`.

## 4. Qt basics used here (beginner explanation)

- **Event loop:** `app.exec()` starts Qt's main loop. It waits for events — clicks, keys, timers, Windows messages — and calls our code for each one, then goes back to waiting. Like the browser's event loop: our code must return quickly, never block it.
- **Signals and slots:** a *signal* is an event a widget announces (e.g. `clicked`); a *slot* is any function connected to it. `button.clicked.connect(self.on_add)` ≈ `button.addEventListener("click", onAdd)`. Our own classes declare custom signals, e.g. `TileGrid.open_requested = Signal(str)` (project id).
- **Widgets and layouts:** widgets are the building blocks (labels, buttons, text boxes); layouts arrange them (grids, rows, columns) — like JSX components inside flexbox/grid containers.
- **Style sheets:** Qt understands a CSS-like syntax; `theme.py` produces it from the tokens.

## 5. Platform layer contract

Folder: `src/navdeck/platform_support/`

| File | Role |
|---|---|
| `base.py` | Documents the contract: one stub per function with its docstring (inputs, outputs, behaviour) and `CONTRACT_FUNCTIONS`, the list of names every platform module must provide. |
| `windows.py` | The Windows implementation (`winreg`, `ctypes`, `os.startfile`). |
| `unsupported.py` | Safe fallback for any other OS: returns "nothing found"/defaults and never crashes, so the app still runs (and tests can use it on any machine). |
| `__init__.py` | Picks the module: `windows` when `sys.platform == "win32"`, otherwise `unsupported`, and re-exports its functions. The rest of the app writes `from navdeck import platform_support as platform` and calls `platform.detect_ides()`. |

A test (`tests/test_platform_contract.py`) checks that both `windows.py` and `unsupported.py` define every name in `CONTRACT_FUNCTIONS`.

### Contract functions

| Function | Input | Output | Windows behaviour | Unsupported behaviour |
|---|---|---|---|---|
| `detect_ides()` | — | `list[IdeInfo]` (VS Code, Cursor, IntelliJ IDEA, PyCharm, Android Studio; every version/edition; `.exe` must exist) | Reads `Uninstall` registry keys (HKCU + HKLM, 64- and 32-bit views) and checks known folders: `%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe`, `%LOCALAPPDATA%\Programs\cursor\Cursor.exe`, `%PROGRAMFILES%\JetBrains\*\bin\{idea64,pycharm64}.exe`, `%PROGRAMFILES%\Android\Android Studio\bin\studio64.exe`, JetBrains Toolbox `%LOCALAPPDATA%\Programs\*\bin\*.exe`. *Built in W1:* an Uninstall entry's program is its `DisplayIcon` (without `,0`), else `InstallLocation` + the IDE's exe when `DisplayName` names the IDE; a folder find's version comes from `product-info.json`; only `Code.exe`, `Cursor.exe`, `idea64.exe`, `pycharm64.exe`, `studio64.exe` count; one entry per exe path (newest version wins). Takes about 40 ms. | `[]` |
| `get_appearance()` | — | `Appearance(accent: str \| None, accent_on_taskbar: bool, dark_mode: bool, transparency: bool, high_contrast: bool, animations: bool, contrast_colors: dict \| None)` | Registry `Personalize` values + `SystemParametersInfoW(SPI_GETHIGHCONTRAST)` + `SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION)` (Show animations). The accent colour itself is read by `app.py` from Qt's palette and filled in. *Built in W3:* `dark_mode` = `SystemUsesLightTheme` is 0 (the taskbar's mode, not the apps' mode); `accent_on_taskbar` = `ColorPrevalence` is 1 **and** dark mode (Windows ignores it in light mode); missing values count as Windows' defaults (dark, accent off, transparency on); with High Contrast on, `contrast_colors` holds Window, WindowText, GrayText, Highlight and HighlightText from `GetSysColor`. | `Appearance(None, False, False, False, False, True)` (`contrast_colors` None) |
| `apply_window_material(hwnd: int, translucent: bool)` | native window id, whether to enable the blur | `bool` (True if the blur is on) | Square corners on Windows 11 (`DWMWA_WINDOW_CORNER_PREFERENCE`); plain blur via `SetWindowCompositionAttribute` with `ACCENT_ENABLE_BLURBEHIND` (3) on Windows 10 **and** 11 (decided 2026-12-18, W3: Windows 11's `DWMWA_SYSTEMBACKDROP_TYPE` does not draw behind Qt's see-through frameless windows, which Windows treats as layered windows; C10 changed acrylic (4) to plain blur by Sabique's choice). `translucent=False` turns it off. Any failure → returns False (panel draws solid). | `False` |
| `start_hotkey(hotkey: str, on_pressed: Callable[[], None])` | `"Ctrl+Alt+P"`, callback | `bool` (False = taken/failed) | `RegisterHotKey(NULL, id, mods, vk)` + installs a `QAbstractNativeEventFilter` that calls `on_pressed` when `WM_HOTKEY` with that id arrives. *Built in W2:* a new call replaces the previous hotkey; the text → numbers mapping is `hotkey.windows_codes()` (pure); `MOD_NOREPEAT` so holding the keys toggles once. | `False` |
| `stop_hotkey()` | — | `None` | `UnregisterHotKey`, remove the filter. | no-op |
| `set_start_with_windows(enabled: bool, exe_path: Path \| None)` | on/off, path of NavDeck.exe (None when running from source) | `None` | Writes/deletes `HKCU\...\Run\NavDeck = "<exe_path>"` (the path in quotes; only that one value is touched; a registry error is logged). If `exe_path` is None: logs "not installed; skipped" and changes nothing, on or off. | logs and does nothing |
| `open_in_file_manager(folder: Path)` | folder | `None` | `os.startfile(folder)`; an error (folder gone) is logged | `QDesktopServices.openUrl` on the folder |

`IdeInfo` (in `models.py`): `id` (normalised exe path), `name` (e.g. "IntelliJ IDEA Ultimate 2026.2"), `kind` (`"vscode" | "cursor" | "intellij" | "pycharm" | "android_studio" | "custom"`), `version` (string, may be empty), `exe_path`.

## 6. Background work and the hotkey (thread-safety)

- **Hotkey:** no thread. Windows posts `WM_HOTKEY` to our thread; Qt's event loop receives it; the native event filter calls `on_pressed` → `panel.toggle()` on the UI thread.
- **Folder checks:** `folder_check.FolderChecker.check(projects)` submits one job to `QThreadPool`. Inside the job, one daemon thread per path starts its `Path.is_dir()` check at once and all share one 2 s wait (so each path gets the full 2 s); a timeout or error counts as missing. A hung path is left behind and, being a daemon thread, never delays *Quit NavDeck*. The job emits `finished(set_of_missing_ids)`; Qt delivers it on the UI thread, where the panel updates tiles. A check started while another runs replaces its result (latest wins).
- **Update check (built in C10):** `UpdateChecker`'s `QTimer` (first run after 60 s, then every 24 h) starts one `QRunnable` on the pool that calls `fetch_latest_version()`; the answer comes back through the private `_done` signal on the UI thread, which emits `update_available(version)` only if `is_newer(latest, current)`. `app.announce_update()` then shows the Settings line and, if `settings.notified_update` differs, saves it and calls `tray.notify(n_update)`. The fetch never raises: any failure is logged at INFO and gives `None`.
- **Rule:** background code never touches widgets or `project_store`; it only emits a signal with plain data.

## 7. Error handling and logging

- **Expected problems** (missing folder, missing IDE, hotkey taken, broken data file, no internet, save failure) are handled where they happen, with the notification/copy from the design system, and logged (WARNING or INFO).
- **Unexpected errors:** `app.py` installs `sys.excepthook` that logs the full traceback at ERROR. NavDeck keeps running when possible. No crash dialogs.
- **Never** show raw exception text to the user.
- Log lines include the module name, e.g. `2026-12-05 10:15:02 INFO ide_launcher: opening pearl-pdf with Code.exe`.

## 8. Start-up sequence

1. `__main__.py` → `app.main()`.
2. Create `QApplication`; set application name "NavDeck", empty organisation name; `setQuitOnLastWindowClosed(False)` (closing the panel never quits).
3. **Single copy:** take a `QLockFile` named `NavDeck-<windows username>.lock` in the temp folder (it decides who is first, even when two start together). If another copy holds it → connect to its `QLocalServer` of the same name and exit; connecting is the whole message. Otherwise start the server; a new connection → `panel.show_panel()`.
4. Find the data folder (frozen → `%LOCALAPPDATA%\NavDeck`, source → `dev-data/`); create it.
5. Set up logging (`navdeck.log` + terminal when running from source).
6. Create `ProjectStore(data_folder)` and `load()` → returns whether this is a first launch and whether the file was broken.
7. `platform.detect_ides()` → `ide_launcher.build_ide_list(detected, store.custom_ides)`.
8. Read appearance (`platform.get_appearance()` + Qt accent) → `theme.build_theme()` (`app.current_theme()`); connect `panel.look_changed` to `app.update_look` to rebuild the theme (§9).
9. Create `Panel` (with `TileGrid`, `SettingsView`, `IdePickerView`) and `Tray`; connect signals (§9).
10. Start the hotkey: `platform.start_hotkey(settings.hotkey, panel.toggle)`; if False → `tray.notify(n_hotkey_taken, click_opens_settings=True)` (a click on that notification opens Settings). A new hotkey from Settings goes through `app.switch_hotkey(new, old, panel.toggle)`: if the new one is taken, the old one is registered again. On *Quit NavDeck*, `platform.stop_hotkey()`.
11. If the data file was broken → `tray.notify(n_data_broken)`.
12. If first launch → `panel.show_ide_picker()` and `panel.show_panel()`. After *Continue*/*Skip* the panel saves the default IDE (the data file now exists), shows the empty state and emits `first_launch_done`; `app.py` then calls `apply_start_with_windows(settings.start_with_windows)` and `tray.notify(n_first_launch)`.
13. Otherwise apply `apply_start_with_windows(settings.start_with_windows)` so the registry matches the setting. (`apply_start_with_windows(enabled)` passes `sys.executable` when frozen and `None` from source to `platform.set_start_with_windows`; Settings' toggle and *Reset* reach it through `SettingsView.start_with_windows_changed`.)
14. Start the update-check timer.
15. `app.exec()` — the event loop runs until *Quit NavDeck*.

## 9. Key flows

**Open a project (click or Enter)**
`TileGrid.open_requested(id)` → `Panel.open_project(id)` → re-check that one folder (fast path, 2 s limit) → missing? → `grid.set_missing(id, True)` and `grid.flip(id)` → else `ide_launcher.choose_ide(project, settings, ides)` returns `(ide, notice_key)` (a notice → `platform.detect_ides()` again and choose again) → `ide_launcher.launch(ide, project.path)` → `Panel.notify(text)` signal with the opening/fallback/failure text → `app` shows it (`tray.notify` from C8; logged until then) → panel stays open. *Open with* calls the same method with the chosen IDE.

**Add a project**
`Panel.add_requested` (+ button / tray item / drop) → `QFileDialog` (or dropped paths) → `store.add_project(path)` returns the new project or a "duplicate" result → panel refreshes the grid / highlights the existing tile / shows the message → store has already saved.

**Remove + Undo**
Menu → `store.remove_project(id)` (returns the removed project) → panel shows the Undo bar with a 5 s `QTimer` → *Undo* → `store.restore_project(project)`.

**Windows accent changes** (built in W3)
Windows announces a colour change (accent, dark/light, accent on taskbar, Transparency, High Contrast) → Qt refreshes its palette and sends a `ThemeChange` event → `Panel.changeEvent` emits `look_changed`; `show_panel()` emits it too on every opening (for settings Windows doesn't announce, e.g. Show animations) → `app.update_look(panel, tray)` builds `current_theme()` (`get_appearance()` + Qt's accent → `theme.build_theme()`) → only if it differs from the panel's theme: `panel.apply_theme(theme)` (style sheet, icons, tiles redrawn, material) and `tray.apply_theme(theme)` (glyph for a light taskbar, menu colours).

**Panel show**
`panel.show_panel()` → compute position from `QScreen` under the cursor (`geometry` vs `availableGeometry` tells where the taskbar is) → apply material → start show animation → focus search → `FolderChecker.check(all projects)`.

## 10. What is deliberately not in the architecture

No database, no plugin system, no MVC framework, no global event bus, no abstract base classes, no async/await, no separate hotkey thread, no auto-updater, no macOS/Linux modules (only the `unsupported.py` fallback).
