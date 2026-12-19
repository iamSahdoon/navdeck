# NavDeck

A small Windows tray app for opening your development projects quickly.

Press **Ctrl+Alt+P** (or click the tray icon), see your projects as tiles in a panel that looks like part of Windows, and click one to open it in your IDE, always in a **new window**, so a reference project can sit next to the one you're working on.

| Accent colour | Dark | Light |
|---|---|---|
| ![NavDeck on an accent-coloured taskbar](docs/images/panel-accent.png) | ![NavDeck in dark mode](docs/images/panel-dark.png) | ![NavDeck in light mode](docs/images/panel-light.png) |

**Why:** opening a different project through *File → Open Folder* and a few drives' worth of folders is slow, and developers do it many times a day.

## Features

- **Instant panel** above the tray: global hotkey or tray click; stays open while you open several projects.
- **Seamless 3-column grid** of square tiles; search as you type; full keyboard use.
- **One click opens a project** in your IDE: VS Code, Cursor, IntelliJ IDEA, PyCharm, Android Studio (found automatically, with versions) or any program you browse to.
- **Open with ▸** (once) and **Always open with ▸** (per project).
- **Pin** projects to the top; **labels**: Live, In Progress, Completed.
- **Missing folders** are dimmed and can be located again or removed.
- **Add** by the + button or by dragging folders onto the panel; **remove** with Undo.
- **Native look:** follows Windows' accent, dark/light mode, transparency, animations and High Contrast, live.
- **Start with Windows**, single copy, a daily update check, and everything saved immediately and safely.
- Private: no account, no telemetry; the only network use is the daily check for a new release.

## Install

1. Download `NavDeck-Setup-1.0.0.exe` from **[Releases](https://github.com/iamSahdoon/navdeck/releases/latest)**.
2. Run it. It installs for your user only (no administrator rights).
3. If Windows shows "Windows protected your PC": **More info → Run anyway** (NavDeck isn't code-signed).

Everything else, from first launch to uninstalling, is in the **[user manual](docs/user_manual.md)**.

Requirements: Windows 10 21H2 or newer, or Windows 11, 64-bit. **Designed for Windows 11, tested on Windows 10.**

## Run from source

You need **Python 3.14** and Git. In PowerShell:

```powershell
git clone https://github.com/iamSahdoon/navdeck.git
cd navdeck
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m navdeck
```

From source NavDeck keeps its data in `dev-data\` inside the repository, never in the installed app's data folder.

Checks:

```powershell
ruff format .
ruff check .
pytest
```

Build the app and the installer (needs [Inno Setup 6](https://jrsoftware.org/isdl.php)):

```powershell
pyinstaller packaging/navdeck.spec --noconfirm
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" packaging\navdeck.iss
```

This gives `dist\NavDeck\NavDeck.exe` and `dist\NavDeck-Setup-<version>.exe`.

## Project structure

```
src/navdeck/          the app (Python 3.14 + PySide6 6.12)
  app.py              start-up and wiring
  panel.py            the panel window and its screens
  tile_grid.py        tiles, grid, keyboard, right-click menu
  settings_view.py    Settings screen
  ide_picker_view.py  first-launch IDE picker
  tray.py             tray icon, menu, notifications
  project_store.py    navdeck.json: loading, rules, safe saving
  ide_launcher.py     choosing and starting IDEs
  folder_check.py     background "does this folder exist?" checks
  update_check.py     daily GitHub release check
  theme.py            Windows look -> colours and style sheet
  hotkey.py, models.py
  platform_support/   everything Windows-specific (see below)
tests/                pytest + pytest-qt (offscreen)
assets/               icons (Fluent UI System Icons, MIT)
packaging/            PyInstaller spec, version info, Inno Setup script
docs/                 requirements, design system, architecture, data model, user manual
```

The design documents in `docs/` describe every behaviour, colour and text in detail; `docs/architecture.md` explains how the modules fit together.

## Adding a new platform

NavDeck runs on Windows, but everything system-specific sits behind one small contract in `src/navdeck/platform_support/base.py`. The rest of the app only calls these functions:

| Function | What it does |
|---|---|
| `detect_ides()` | Find installed IDEs. |
| `get_appearance()` | Read the system look (dark mode, transparency, contrast, animations). |
| `apply_window_material(hwnd, translucent)` | Blur behind the panel; return False if not possible. |
| `start_hotkey(hotkey, on_pressed)` / `stop_hotkey()` | Register / remove the global hotkey. |
| `set_start_with_windows(enabled, exe_path)` | Start at sign-in, or not. |
| `open_in_file_manager(folder)` | Show a folder in the file manager. |

To add macOS or Linux: create `platform_support/<system>.py` with these functions (copy `unsupported.py`, which keeps the app running with safe defaults), choose it in `platform_support/__init__.py`, and run `tests/test_platform_contract.py`. Only that file may import system-specific modules.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE). Icons: [Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons) by Microsoft, MIT (`assets/icons/LICENSE`).
