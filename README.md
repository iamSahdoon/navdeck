<div align="center">
  <img src="assets/navdeck.svg" alt="NavDeck app icon" width="96">
  <h1>NavDeck</h1>
  <p><strong>Every project, one click away.</strong></p>
  <p>A small Windows tray app that opens your development projects in your IDE. No account, no ads, no telemetry.</p>

  <p>
    <a href="https://github.com/iamSahdoon/navdeck/releases/latest"><img src="https://img.shields.io/github/v/release/iamSahdoon/navdeck?style=flat-square&color=C74F08" alt="Latest release"></a>
    <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-333?style=flat-square" alt="Platform: Windows 10 and 11">
    <img src="https://img.shields.io/badge/built%20with-Python%20%2B%20Qt-333?style=flat-square" alt="Built with Python and Qt">
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-333?style=flat-square" alt="License: GPL-3.0"></a>
    <a href="https://ko-fi.com/saboo22"><img src="https://img.shields.io/badge/Ko--fi-support-C74F08?style=flat-square&logo=kofi&logoColor=white" alt="Support NavDeck on Ko-fi"></a>
  </p>

  <p>
    <a href="https://github.com/iamSahdoon/navdeck/releases/latest">Download</a> ·
    <a href="#features">Features</a> ·
    <a href="#installation">Installation</a> ·
    <a href="docs/user_manual.md">User manual</a> ·
    <a href="#building-from-source">Build from source</a> ·
    <a href="https://github.com/iamSahdoon/navdeck/issues">Issues</a> ·
    <a href="#support-navdeck">Support</a>
  </p>
</div>

<p align="center">
  <img src="docs/images/demo.webp" alt="Animation: pressing Ctrl+Alt+P opens the NavDeck panel above the Windows tray; clicking the moon-bakery project opens it in a code editor" width="100%">
</p>

## Why NavDeck

Opening another project usually means *File → Open Folder*, then clicking through a few drives' worth of folders. Developers do that many times a day.

With NavDeck you press **Ctrl+Alt+P** in any app and click the project. It always opens in a **new window**, so a reference project can sit next to the one you're working on.

## Table of contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Installation](#installation)
- [Usage](#usage)
- [Building from source](#building-from-source)
- [Project structure](#project-structure)
- [Adding a new platform](#adding-a-new-platform)
- [Contributing](#contributing)
- [Support NavDeck](#support-navdeck)
- [License](#license)

## Features

**Opening projects**
- **Instant panel:** a global hotkey or a click on the tray icon opens it above the tray. It stays open, so you can open several projects in a row.
- **Your IDEs, found automatically:** VS Code, Cursor, IntelliJ IDEA, PyCharm and Android Studio, or any other program you browse to.
- **Open with:** open a project once in another IDE, or choose one IDE that this project always uses.
- **Search as you type** and full keyboard use, from the first letter to Enter.

**Keeping order**
- **Pins and labels:** keep favourites at the top and mark projects as Live, In Progress or Completed.
- **Quick to fill:** add projects with the + button or drop folders onto the panel. Removing one has Undo and never touches the folder on your disk.
- **Missing folders** are dimmed. Point NavDeck to the new place, and the name, pin, label and IDE stay.

**Part of Windows**
- **Native look:** follows your accent colour, dark or light mode, transparency, animations and High Contrast, live.
- **Starts with Windows** if you want it to, and tells you when a new version is out.
- **Private:** your data stays in one file on your PC. The only network use is a daily check for a new release on GitHub.

## Screenshots

<p align="center">
  <img src="docs/images/looks.webp" alt="The NavDeck panel in three looks: Windows accent colour, dark and light" width="100%">
</p>

<p align="center">
  <img src="docs/images/features.webp" alt="Four NavDeck screens: searching projects, the right-click menu with Open with and a list of IDEs, a missing folder with a Locate folder button, and Settings" width="100%">
</p>

## Installation

1. Download `NavDeck-Setup-<version>.exe` from the [latest release](https://github.com/iamSahdoon/navdeck/releases/latest).
2. Run it. It installs for your user only, without administrator rights.
3. Choose your default IDE on the first start. NavDeck then waits in the tray, next to the clock.

> [!NOTE]
> NavDeck isn't code-signed yet, so Windows may show "Windows protected your PC". Click **More info**, then **Run anyway**.

**Requirements:** Windows 10 (21H2 or newer) or Windows 11, 64-bit. Designed for Windows 11, tested on Windows 10.

To update, run the new installer over the old version. Your projects and settings are kept.

## Usage

| To… | Do this |
| --- | --- |
| **Open the panel** | Press **Ctrl+Alt+P** or click the tray icon. The same again, or **Esc**, hides it. |
| **Add a project** | Click **+**, or drag folders from File Explorer onto the panel. |
| **Open a project** | Click its tile, or type a few letters and press **Enter**. |
| **Use another IDE** | Right-click the tile, then **Open with** (once) or **Always open with**. |
| **Pin or label** | Right-click the tile, then **Pin** or **Label**. |
| **Change the hotkey** | Click the gear, then the shortcut next to **Global hotkey**, and press a new one. |

Everything else, from first launch to uninstalling, is in the **[user manual](docs/user_manual.md)**.

## Building from source

You need **Python 3.14** and Git. In PowerShell:

```powershell
git clone https://github.com/iamSahdoon/navdeck.git
cd navdeck
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m navdeck
```

From source, NavDeck keeps its data in `dev-data\` inside the repository, never in the installed app's data folder.

<details>
<summary><b>Run the checks</b></summary>

```powershell
ruff format .
ruff check .
pytest
```

</details>

<details>
<summary><b>Build the app and the installer</b></summary>

This also needs [Inno Setup 6](https://jrsoftware.org/isdl.php).

```powershell
pyinstaller packaging/navdeck.spec --noconfirm
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" packaging\navdeck.iss
```

You get `dist\NavDeck\NavDeck.exe` and `dist\NavDeck-Setup-<version>.exe`.

</details>

## Project structure

NavDeck is written in Python 3.14 with PySide6 (Qt), its only runtime dependency. The documents in `docs/` describe every behaviour, colour and text; [docs/architecture.md](docs/architecture.md) explains how the modules fit together.

<details>
<summary><b>Show the folders</b></summary>

```
src/navdeck/          the app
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
packaging/            PyInstaller spec, version info, Inno Setup script, license texts
docs/                 requirements, design system, architecture, data model, user manual
```

</details>

## Adding a new platform

NavDeck runs only on Windows today. Most system-specific code sits behind one small contract in `src/navdeck/platform_support/base.py`, so support for [macOS](https://github.com/iamSahdoon/navdeck/issues/25) or [Linux](https://github.com/iamSahdoon/navdeck/issues/26) starts with one new file.

<details>
<summary><b>What a macOS or Linux version needs</b></summary>

The rest of the app only calls these functions:

| Function | What it does |
| --- | --- |
| `detect_ides()` | Find installed IDEs. |
| `get_appearance()` | Read the system look (dark mode, transparency, contrast, animations). |
| `apply_window_material(hwnd, translucent)` | Blur behind the panel; return False if not possible. |
| `start_hotkey(hotkey, on_pressed)` / `stop_hotkey()` | Register or remove the global hotkey. |
| `set_start_with_windows(enabled, exe_path)` | Start at sign-in, or not. |
| `open_in_file_manager(folder)` | Show a folder in the file manager. |

Create `platform_support/<system>.py` with these functions (copy `unsupported.py`, which has safe defaults for all of them), choose it in `platform_support/__init__.py`, and add it to `tests/test_platform_contract.py`. Only that file may import system-specific modules.

A few other places are still made for Windows:

- **IDEs:** program names such as `code.exe` in `ide_launcher.py`, and the `.exe` filter of *Browse for IDE…* in `panel.py`.
- **Data folder** of the installed app: `get_data_folder()` in `project_store.py`.
- **Texts** such as "File Explorer" and "Start with Windows".
- **Tests:** `tests/test_platform_contract.py` loads `windows.py`, so it only runs on Windows.
- **Installer:** everything in `packaging/`.

To run NavDeck from source on macOS or Linux, clone it as above, then:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m navdeck
```

</details>

## Contributing

Bug reports and ideas are welcome in the [issues](https://github.com/iamSahdoon/navdeck/issues). To change the code, read [CONTRIBUTING.md](CONTRIBUTING.md) first.

**Help wanted: NavDeck for macOS and Linux.** NavDeck runs only on Windows today. If you use a Mac or Linux and know some Python, you can help bring it to your system. Leave a comment in the [macOS](https://github.com/iamSahdoon/navdeck/issues/25) or [Linux](https://github.com/iamSahdoon/navdeck/issues/26) issue first, so two people don't build the same thing. [Adding a new platform](#adding-a-new-platform) shows where to start.

## Support NavDeck

NavDeck is free and open source, for everyone. Donations help keep it going: new features, bug fixes and improvements. The first goals are a code-signing certificate, so Windows can see who made the app when you install it, and a Mac version.

<a href="https://ko-fi.com/saboo22"><img src="https://img.shields.io/badge/Support%20NavDeck%20on%20Ko--fi-C74F08?style=for-the-badge&logo=kofi&logoColor=white" alt="Support NavDeck on Ko-fi"></a>

A star on GitHub helps too: it makes NavDeck easier to find.

## License

NavDeck is free software under the [GNU General Public License v3.0](LICENSE). Copyright © 2026 Sabique.

You may use, change and share it. If you share your own version, it must stay open: same license, with its source code. Versions 1.0.0 and 1.0.1 were released under the MIT License.

NavDeck includes [Qt and PySide6](https://doc.qt.io/qt-6/licensing.html) (LGPL-3.0, Qt Virtual Keyboard GPL-3.0), [Python](https://www.python.org/) (PSF License), [OpenSSL](https://www.openssl.org/) (Apache-2.0) and Microsoft's [Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons) (MIT). Their notices and license texts are in [packaging/licenses](packaging/licenses).
