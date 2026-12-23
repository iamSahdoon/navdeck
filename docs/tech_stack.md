# NavDeck — Tech stack

**Purpose:** Lists every tool and library NavDeck uses, what each one is (in beginner words), why we need it, and how they fit together.
**Owns:** Language and library versions, dependency files, the virtual environment, linting/formatting, testing tools, logging, packaging, how Windows APIs are called, threading rules, and what is deliberately deferred.
**Depends on:** `requirements.md` (what must be built), decision log. Used by: `architecture.md`, `project_structure.md`, `development_approach.md`, `CLAUDE.md`.
**Authority:** For any question of "which tool/library/version", this document wins.

---

## 1. Simplicity first

> Work as if you were 100 times more capable — and show it through simplicity: the simplest code that fully meets the requirement; no unwanted complexity; simple, readable code is always better.

What that means for the stack:
- **Use the standard library first.** Python ships with tools for JSON, files, starting programs, logging, the registry and calling Windows. We add a library only when the standard library can't do the job well.
- **One UI toolkit** (PySide6). No second GUI library, no web views.
- **No library "just in case".** Every dependency below has a job we need today.

## 2. Language and runtime

| Item | Choice | What it is | Why |
|---|---|---|---|
| Python | **3.14.x** (64-bit, from python.org) | The programming language. Like Node.js is the runtime for JavaScript. | Newest version all our tools support. Only developers need it — the installer bundles Python, so users install nothing. |
| Virtual environment | `venv` (built in), folder `.venv/` | A private folder of libraries for this project only. Like a project's own `node_modules`. | Keeps NavDeck's libraries separate from other projects. |
| pip | built in | The package installer. Like `npm`. | Installs the libraries listed in `pyproject.toml`. |

## 3. Dependencies

All are listed in **one file, `pyproject.toml`** (like `package.json`: dependencies + tool settings). Version rule: S0 installs the latest release that matches the range below, then pins it with `~=` (compatible-release, like `^` in npm) so builds are repeatable.

### Runtime (shipped inside NavDeck)
| Library | Range | What it is | Why we need it |
|---|---|---|---|
| **PySide6** | `>=6.12,<6.13` | The official Python version of Qt, a toolkit for desktop windows, menus, tray icons and animations. Think "React's job, but for native windows". | Draws the panel, tiles, tray icon, menus; gives us the event loop, signals/slots, animations, the Windows accent colour and app-data paths. 6.12 is a long-term-support release. |

That's the only runtime library.

### Development only (not shipped)
| Library | Range | What it is | Why |
|---|---|---|---|
| **pytest** | latest 8.x or newer at S0 | Test runner. Like Vitest. | Runs `tests/`. |
| **pytest-qt** | latest 4.x or newer at S0 | pytest add-on that creates Qt windows in tests and "clicks"/types into them. | Tests the panel without a real screen ("offscreen"). |
| **Ruff** | latest at S0 | Linter + formatter in one tool. Like ESLint + Prettier. | Keeps code tidy and catches mistakes. |
| **PyInstaller** | `>=6.15,<7` | Turns the Python app into a folder with `NavDeck.exe` that runs without Python installed. | Packaging (stage F1). 6.15 added Python 3.14 support. |
| **setuptools** | pip's choice at install time (named in `[build-system]`) | The **build backend**: the tool `pip install -e .` uses to turn `src/navdeck/` into an installable package. Like naming your bundler in a JS project. | Without one, `pip install -e .` can't install NavDeck. Python's long-standing standard; used only while installing, never shipped. |

### Separate tool (installed on Windows, not via pip)
| Tool | Version | What it is | Why |
|---|---|---|---|
| **Inno Setup** | 6.x | A free Windows installer builder. | Wraps the PyInstaller folder into `NavDeck-Setup.exe` (Start menu entry, uninstaller, install over older versions, per-user, no admin). |

### Install commands (PowerShell, from the repo folder)
```powershell
py -3.14 -m venv .venv          # create the virtual environment
.\.venv\Scripts\Activate.ps1    # activate it (prompt shows (.venv))
python -m pip install --upgrade pip
pip install -e ".[dev]"         # NavDeck in editable mode + dev tools
```
*`-e` (editable) means code changes take effect without reinstalling — like `npm link`.*

## 4. Standard library modules we use (no install needed)

| Module | What it is | Used for |
|---|---|---|
| `json` | Reads/writes JSON. Like `JSON.parse` / `JSON.stringify`. | The data file. |
| `pathlib` | Paths as objects (`Path("D:/Code") / "app"`). | Every file and folder path. |
| `os` | Operating-system helpers. | `os.replace` (safe save swap). |
| `dataclasses` | A short way to define record classes. | `Project`, `Settings`, `CustomIde`. |
| `uuid` | Random unique ids. | Project ids. |
| `datetime` | Dates and times. | Added date, broken-file names. |
| `subprocess` | Starts other programs. Like Node's `child_process.spawn`. | Launching IDEs. |
| `logging` + `logging.handlers` | Writes log messages to a file. Like a saved `console.log`. | `navdeck.log` (rotating, ~1 MB). |
| `threading` | Runs small jobs in background threads. | Folder-exists checks with a 2 s limit. |
| `urllib.request` | Makes HTTP requests. Like `fetch`. | Daily update check (no extra library needed). |
| `winreg` *(Windows only)* | Reads the Windows registry (a built-in settings database). | Installed-programs list, accent-on-taskbar, light/dark, Transparency, startup entry. Used **only** in `platform_support/windows.py`. |
| `ctypes` *(used on Windows only)* | Lets Python call functions inside Windows' own DLLs. | Global hotkey (`RegisterHotKey`), window blur, square corners, High Contrast check. Used **only** in `platform_support/windows.py`. |
| `sys`, `platform` | Info about Python and the OS. | Choosing the platform module; Windows version. |

## 5. Which Qt parts we use

| Qt class | What it does in NavDeck |
|---|---|
| `QApplication` | The app object; runs the **event loop**. |
| `QSystemTrayIcon`, `QMenu` | Tray icon, tray menu, notifications (`showMessage`), right-click menus. |
| `QWidget`, `QFrame`, `QGridLayout`, `QVBoxLayout`, `QHBoxLayout`, `QLabel`, `QLineEdit`, `QPushButton`, `QToolButton`, `QRadioButton`, `QScrollArea` | Building the panel and its three screens (Projects, Settings, IDE picker), which are simply shown and hidden. The toggle and the Default IDE dropdown are our own small widgets (the dropdown is a button with a `QMenu`). |
| `QPainter`, `QSvgRenderer` | Draw the parts style sheets can't, and the SVG icons in the theme's colours. |
| `QVariantAnimation`, `QEasingCurve` | Panel slide/fade, tile flip, Undo bar. |
| `QFileDialog` | Folder picker, "Browse for IDE…" file picker. |
| `QFileIconProvider` | Reads an IDE's icon from its `.exe`. |
| `QScreen` (`geometry`, `availableGeometry`) | Finds the taskbar edge (the part of the screen not "available") and the monitor under the mouse. No Windows API needed. |
| `QPalette` (Accent role) | Current accent colour (light/dark comes from the registry, §6). |
| `QLockFile`, `QLocalServer`, `QLocalSocket` | Single-copy check and "open your panel" message from a second copy. |
| `QAbstractNativeEventFilter` | Receives the Windows hotkey message inside Qt's event loop. |
| `QDesktopServices` | Opens the release page in the browser. |
| `QThreadPool`, `QRunnable`, signals | Run the slow jobs (folder checks, update check) in the background and hand their results back to the UI safely. |

## 6. How Windows APIs are called (and why `ctypes`)

- Some things only Windows can tell us or do: register a global hotkey, turn on the window blur, keep corners square, read the installed-programs list.
- Python's built-in `ctypes` calls those Windows functions directly; `winreg` reads registry values. *Why not a library (e.g. pywin32)?* Each call is only a few lines with `ctypes`, so an extra dependency would add size and learning without benefit.
- **Rule:** `winreg` and `ctypes` are imported **only** in `src/navdeck/platform_support/windows.py`. The rest of the app calls the small functions described in `architecture.md` → "Platform layer contract".

| Need | Windows function / value |
|---|---|
| Global hotkey | `user32.RegisterHotKey` / `UnregisterHotKey`; `WM_HOTKEY` message |
| Window blur (Windows 10 and 11) | `user32.SetWindowCompositionAttribute` with the plain blur accent policy `ACCENT_ENABLE_BLURBEHIND` (decided 2026-12-18, W3: one call for both; Windows 11's `DWMWA_SYSTEMBACKDROP_TYPE` doesn't draw behind Qt's see-through frameless window; C10: blur instead of acrylic, Sabique's choice) |
| Square corners (Windows 11) | `DwmSetWindowAttribute(DWMWA_WINDOW_CORNER_PREFERENCE = do not round)` |
| Accent on taskbar | Registry `HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize\ColorPrevalence` |
| Light/dark | Registry `...\Personalize\SystemUsesLightTheme` (and Qt colour scheme) |
| Transparency effects | Registry `...\Personalize\EnableTransparency` |
| High Contrast | `user32.SystemParametersInfoW(SPI_GETHIGHCONTRAST)`; its colours with `user32.GetSysColor` |
| Show animations | `user32.SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION)` |
| Accent colour | Qt `QPalette` Accent role (Qt reads it from Windows) |
| Look changed | Qt's `ThemeChange` event (Qt hears Windows' `WM_SETTINGCHANGE "ImmersiveColorSet"`, `WM_SYSCOLORCHANGE`, `WM_DWMCOLORIZATIONCOLORCHANGED`) |
| Start with Windows | Registry `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`, value `NavDeck` |
| Installed programs | Registry `HKCU`/`HKLM` `...\Windows\CurrentVersion\Uninstall\*` (`DisplayName`, `DisplayVersion`, `InstallLocation`, `DisplayIcon`) |
| IDE versions outside that list (JetBrains Toolbox) | `product-info.json` in the IDE's install folder (`version`), read with `json` |
| Open folder in Explorer | `os.startfile(folder)` |

## 7. Threads — kept to a minimum

- **What the event loop is:** Qt's main loop waits for events (clicks, keys, timers, Windows messages) and calls our code for each one — like the browser's event loop. All UI code runs on this one thread.
- **Global hotkey:** no thread. Windows sends `WM_HOTKEY` to our app; a native event filter receives it inside the event loop. *Why: no thread-safety problems at all.*
- **Folder checks and the update check:** they can be slow (network drives, internet), so they run in background threads. The **only** rule: background code never touches widgets; it sends its result back with a Qt **signal**, and Qt delivers it on the UI thread. *Why: this is the one safe pattern; we use it in exactly two places.*
- Launching an IDE uses `subprocess.Popen`, which returns immediately — no thread needed.

## 8. Linting, formatting, type hints

- **Ruff** settings live in `pyproject.toml`: default rules + import sorting (`I`), line length 100. Commands: `ruff format .` first, then `ruff check .`.
- **Type hints** on function inputs and outputs only (e.g. `def add_project(path: Path) -> Project:`). No strict type checker. *Why: they help a beginner read "what goes in, what comes out" without extra tools.*

## 9. Testing tools

- `pytest` runs everything in `tests/`. `pytest-qt` provides a `qtbot` helper to create widgets and simulate clicks/keys.
- Tests that need Qt run "offscreen" (`QT_QPA_PLATFORM=offscreen`, set once in `tests/conftest.py`), so no windows pop up while tests run and they behave the same on any machine.
- Windows-only code is replaced in tests by a **fake platform** (a tiny class with the same functions returning fixed values). See `development_approach.md` → testing.

## 10. Logging

- Built-in `logging` with a `RotatingFileHandler`: file `navdeck.log` in the data folder, max ~1 MB, 1 old file kept (`navdeck.log.1`). Levels used: INFO (start, open project, detection results), WARNING (fallbacks), ERROR (failures with details).
- Running from source also prints logs to the terminal.

## 11. Packaging

- **PyInstaller one-folder** build (`dist/NavDeck/NavDeck.exe` + its files) via a spec file `packaging/navdeck.spec`, windowed (no console), with `assets/navdeck.ico` and version info.
  *Why one-folder, not one-file:* starts faster and triggers fewer antivirus false alarms.
- **Inno Setup** script `packaging/navdeck.iss` → `NavDeck-Setup-<version>.exe`: installs per-user to `%LOCALAPPDATA%\Programs\NavDeck\`, Start menu shortcut, uninstaller (removes the startup entry too), installs over an older version, keeps the data folder.
- **Licences (2026-12-23):** NavDeck is GPL-3.0 (`LICENSE`). The installer puts `LICENSE.txt` and the `licenses` folder (`packaging/licenses/`: notices, LGPL-3.0 for Qt, Python's licence) next to `NavDeck.exe`. A new library means a new entry in `THIRD_PARTY_NOTICES.txt`; a new Python version, a fresh `Python.txt` from its install folder.
- Code signing: not in v1 (costly). The user manual explains a possible Windows SmartScreen warning.
- **Built in F1 (2026-12-19):** Inno Setup **6.7.4**, installed "for me only", so the compiler is `%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe` (the download page now recommends Inno Setup 7; NavDeck stays on 6 as decided). Build steps: `pyinstaller packaging/navdeck.spec --noconfirm`, then `ISCC.exe packaging\navdeck.iss` → `dist\NavDeck-Setup-<version>.exe` (about 35 MB; the app folder is about 117 MB). Inside the bundle the `assets` folder is found through `sys._MEIPASS` (`tile_grid.ASSETS_FOLDER`).
- **No OpenSSL for Qt (2026-12-23, from 1.0.2):** `navdeck.spec` leaves out Qt's OpenSSL plugin and its two DLLs. PyInstaller took them from any program on the PC's `PATH` (here MySQL). NavDeck uses `QtNetwork` only for the single-copy check; the update check uses Python's own OpenSSL.
- Installer details: a fixed `AppId` (how an upgrade finds the old install); the old `_internal` folder is deleted before copying, so files a newer build no longer has don't linger; a running NavDeck is closed by Setup (`CloseApplications=force`) and by the uninstaller (`taskkill`); the uninstaller deletes only the `HKCU\…\Run\NavDeck` value; Windows 10 21H2 (`MinVersion=10.0.19044`) or newer, 64-bit.
- A new version: change it in `src/navdeck/__init__.py`, `pyproject.toml`, `packaging/version_info.txt` and `packaging/navdeck.iss`, rebuild both, and attach the installer to a GitHub release tagged `v<version>`.

## 12. JavaScript → Python comparison

| You know (JS world) | NavDeck uses (Python world) |
|---|---|
| Node.js | Python 3.14 |
| `node_modules` per project | `.venv` virtual environment |
| npm | pip |
| `package.json` | `pyproject.toml` |
| `npm install` | `pip install -e ".[dev]"` |
| `npm run dev` | `python -m navdeck` |
| Vitest / Jest | pytest |
| React Testing Library | pytest-qt |
| ESLint + Prettier | Ruff |
| JSDoc types | type hints |
| `child_process.spawn` | `subprocess.Popen` |
| `fetch` | `urllib.request` |
| `addEventListener` | Qt signals and slots |
| Browser event loop | Qt event loop |
| `JSON.parse/stringify` | `json.loads/dumps` |
| `console.log` | `logging` |
| electron-builder | PyInstaller + Inno Setup |

## 13. Deliberately deferred / not used

- No pywin32, keyboard/pynput (hotkey), requests (HTTP), pydantic (validation), SQLite (database), QML, Nuitka, auto-update frameworks, code signing.
- macOS/Linux platform modules (structure ready; not built; help wanted in the [macOS](https://github.com/iamSahdoon/navdeck/issues/25) and [Linux](https://github.com/iamSahdoon/navdeck/issues/26) issues).
- *Why:* each would add size, learning or moving parts without a v1 need.
