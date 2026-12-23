# NavDeck — User manual

NavDeck is a small Windows tray app for opening your development projects quickly. Press a hotkey (or click the tray icon), see your projects as tiles, and click one to open it in your IDE, always in a new window.

Works on Windows 10 (21H2 or newer) and Windows 11.

---

## 1. Install

1. Download `NavDeck-Setup-1.0.1.exe` from the project's **Releases** page on GitHub.
2. Double-click it. NavDeck installs for your Windows user only, so it needs **no administrator rights**. It goes to `%LOCALAPPDATA%\Programs\NavDeck` and gets a Start menu entry.
3. On the last page, leave **Start NavDeck** ticked and click **Finish**.

**"Windows protected your PC" (SmartScreen).** NavDeck isn't code-signed (signing certificates cost money), so Windows may warn about a new, unknown app. Click **More info**, then **Run anyway**. You only see this for the installer.

## 2. First launch

1. The panel opens on **Choose your default IDE**. NavDeck lists the IDEs it found (VS Code, Cursor, IntelliJ IDEA, PyCharm, Android Studio). Pick one and click **Continue**.
   - Your IDE isn't listed? Click **Browse for IDE…** and choose its `.exe`.
   - No IDE yet? Click **Skip for now** and choose one later in Settings.
2. A notification says **NavDeck is running in your tray. Press Ctrl+Alt+P to open it.**
3. NavDeck now starts with Windows. You can turn that off in Settings.

## 3. Opening the panel

- Press **Ctrl+Alt+P** in any app, or **left-click the tray icon** (the 3×3 grid near the clock; it may be hidden under the **^** arrow).
- The same hotkey or click hides it again. **Esc** and the **×** button hide it too.
- The panel stays open after you open a project, so you can open several in a row.

**Tray menu** (right-click the tray icon): **Open NavDeck**, **Add project…**, **Settings**, **Quit NavDeck**. *Quit NavDeck* is the only way to close NavDeck completely.

## 4. Projects

### Add a project
- Click **+** in the panel header (or **Add project…** in the tray menu) and choose a folder, or
- **drag one or more folders** from File Explorer onto the panel.

The tile is named after the folder. Adding a folder that is already in NavDeck shows **"<name> is already in NavDeck"** and highlights its tile. Dropping a file shows **Drop a folder, not a file**.

### Open a project
- **Click a tile** (or highlight it and press **Enter**). A notification says **Opening <name> in <IDE>…** and the IDE opens the folder in a **new window**.
- **Right-click → Open with ▸** opens it once in another IDE.
- **Right-click → Always open with ▸** remembers an IDE for that project (its icon appears on the tile). **Use default IDE** forgets it again.

### Pin, label, remove
- **Pin:** hover a tile and click the pin icon, or right-click → **Pin**. Pinned projects come first. Everything is sorted A→Z.
- **Label:** right-click → **Label ▸ Live / In Progress / Completed / No label**. The label shows as a small coloured pill (green, amber, blue-grey).
- **Remove:** right-click → **Remove from NavDeck**. The folder on your disk is **never** touched. For 5 seconds a bar says **"<name> removed · Undo"**. Click **Undo** to bring it back exactly as it was.
- **Open folder in File Explorer:** right-click → **Open folder in File Explorer**.

### Search and keyboard
- Start typing to filter tiles by name. The first match is highlighted; **Enter** opens it.
- **↓** moves from the search box into the tiles; the **arrow keys** move between tiles; **↑** from the top row goes back to search.
- **Menu key** or **Shift+F10** opens the right-click menu of the highlighted tile.
- **Esc** first flips back a flipped tile, then clears the search, then hides the panel.

## 5. Missing folders

If a project's folder was moved, renamed, deleted, or is on a drive that isn't plugged in, its tile is dimmed and says **Folder not found** (NavDeck checks every time the panel opens). Clicking it flips the tile to two buttons:

- **Locate folder…** — choose where the folder is now. Name, pin, label and saved IDE are kept.
- **Remove** — removes the project from NavDeck (with Undo).

When the folder comes back (for example you plug the USB drive in again), the tile is normal again the next time the panel opens.

## 6. IDEs

- **Detected IDEs:** VS Code, Cursor, IntelliJ IDEA, PyCharm and Android Studio, found automatically each time NavDeck starts. Several versions are listed separately, with their version.
- **Custom IDEs:** any other program, added with **Browse for IDE…** (in Settings, *Open with ▸* or *Always open with ▸*). It is named after its file, e.g. "notepad++". Remove one with the **×** next to it in Settings → *Default IDE*.
- **An IDE was uninstalled?** NavDeck falls back to your default IDE, or to the first IDE it finds, and tells you in a notification. With no IDE at all it says **No IDE found. Choose one in Settings.**

## 7. Settings

Open with the **gear** in the panel header or **Settings** in the tray menu. Every change is saved immediately.

- **Start with Windows** — on or off.
- **Default IDE** — the IDE used for projects without a saved IDE.
- **Global hotkey** — click it and press a new shortcut: **Ctrl** or **Alt** (Shift optional) plus one letter, number or F-key. **Reset to Ctrl+Alt+P** restores the default.
- **Reset all settings** — restores Start with Windows (on), the hotkey and the default IDE. Your projects and custom IDEs are kept.

**Hotkey clash.** If another app already uses your hotkey when NavDeck starts, NavDeck still runs and shows **"Ctrl+Alt+P is used by another app. Choose a different shortcut in Settings."** Click that notification (or use the tray icon) and record another shortcut. If you choose a shortcut that's taken, Settings says **That shortcut is in use by another app. Try another.** and your old one keeps working.

## 8. Look

NavDeck copies the look of Windows' own flyouts and follows changes live:

- **Show accent colour on Start and taskbar** on → accent-coloured panel (darkened if needed so text stays readable).
- Off → dark or light panel, matching Windows' mode.
- A light blur lets a little of what's behind the panel show through. With **Transparency effects** off it is solid.
- **High Contrast** themes use Windows' high-contrast colours.
- **Show animations** off → no slides or fades.

## 9. Updates

Once a day NavDeck checks GitHub for a newer release. If there is one, you get one notification (**NavDeck 1.1.0 is available**) and Settings shows **NavDeck 1.1.0 is available · Download**. Click **Download**, get the new installer and run it **over the old one**. Your projects and settings are kept. NavDeck sends nothing about you; with no internet it simply stays quiet.

## 10. Your data

Everything is stored in one file in your **data folder**:

`%LOCALAPPDATA%\NavDeck\navdeck.json` (for example `C:\Users\<you>\AppData\Local\NavDeck\navdeck.json`)

To open the folder, press **Win+R**, type `%LOCALAPPDATA%\NavDeck` and press **Enter**. The same folder has `navdeck.log`, which is useful when something goes wrong.

**"Your NavDeck data couldn't be read, so NavDeck started fresh."** This means `navdeck.json` was damaged (for example after a hand edit with a typo). NavDeck didn't delete it. It renamed it to `navdeck.broken-<date-time>.json` and started with an empty list. To get your projects back:

1. Quit NavDeck (tray menu → **Quit NavDeck**).
2. Open the data folder and the `navdeck.broken-….json` file in a text editor, and fix the mistake (often a missing comma, quote or bracket).
3. Delete the new `navdeck.json`, rename the fixed file to `navdeck.json`, and start NavDeck again.

## 11. Uninstall

**Settings → Apps → NavDeck → Uninstall** (Windows 10: *Settings → Apps & features*). This removes the program, its Start menu entry and its start-up entry. Your data folder `%LOCALAPPDATA%\NavDeck` is kept, so a later reinstall finds your projects. Delete that folder yourself if you want everything gone.

## 12. Licence

NavDeck is free, open-source software under the **GNU General Public License v3.0**: you may use, change and share it. If you share a changed version, share its source code under the same licence. NavDeck comes without any warranty. The full text and the licences of the software inside NavDeck (Qt, Python and others) are in the program folder: `LICENSE.txt` and `licenses`. Versions 1.0.0 and 1.0.1 were released under the MIT License.
