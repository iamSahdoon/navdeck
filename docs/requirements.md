# NavDeck — Requirements

**Purpose:** Defines *what* NavDeck does: every feature, its exact behaviour, acceptance criteria and edge cases, plus non-functional needs and what is out of scope.
**Owns:** Feature behaviour, acceptance criteria, settings, non-functional targets, out-of-scope list, glossary.
**Depends on:** The approved decision log (Phase 2). Other documents depend on this one: `product_design_system.md` (how it looks), `architecture.md` (which module does it), `data_model.md` (what is stored).
**Authority:** If another document disagrees about *behaviour*, this document wins (see `project_structure.md` → "Which document wins").

---

## 1. Vision

NavDeck is a small Windows tray app that makes switching between development projects instant. Instead of File → Open Folder → browsing drives, you press a hotkey (or click the tray icon), see all your projects as tiles in a panel that looks like part of Windows, and open any of them in your IDE with one click — in a new window, so a reference project can sit next to the one you are working on.

**Why it exists:** Opening a different project is slow and irritating; every developer does it many times a day.

**Guiding principle:** Do what regular small desktop apps do. Add only what prevents real errors. Always the simplest design that fully meets the requirement.

## 2. Users

| User | Description |
|---|---|
| Primary | Sabique — a Windows 10 developer (MERN, Java, learning Python) who uses NavDeck every day. |
| Secondary | Any Windows 10/11 developer who installs NavDeck from GitHub and uses it **without help**. |

## 3. Glossary (use these exact terms everywhere)

| Term | Meaning |
|---|---|
| **NavDeck** | The app. Always written exactly like this. |
| **Tray** | The Windows notification area at the right of the taskbar. |
| **Tray icon** | NavDeck's icon in the tray (a 3×3 grid glyph). |
| **Tray menu** | The menu shown when right-clicking the tray icon. |
| **Panel** | NavDeck's floating window above the tray. It has three **screens**: Project screen, Settings screen, IDE picker screen. |
| **Project** | A folder the user added to NavDeck. Shown as a **tile**. |
| **Tile** | The square cell that represents one project in the **grid**. |
| **Grid** | The seamless 3-column arrangement of tiles on the Project screen. |
| **Pinned project** | A project marked to appear first. Shows a pin icon. |
| **Label** | An optional status on a project: *Live*, *In Progress* or *Completed*. One or none. |
| **Missing project** | A project whose folder does not exist, cannot be read, or did not answer within 2 seconds. |
| **Tile flip** | The short animation that swaps a missing project's tile to show the *Locate folder…* and *Remove* buttons. |
| **IDE** | A program that opens a project folder (VS Code, Cursor, IntelliJ IDEA, PyCharm, Android Studio, or a custom one). |
| **Detected IDE** | An IDE NavDeck found automatically. |
| **Custom IDE** | An IDE the user added with *Browse for IDE…*. |
| **Default IDE** | The IDE used when a project has no saved IDE. Chosen on first launch, changeable in Settings. |
| **Saved IDE** | An IDE stored on one project via *Always open with ▸*. |
| **Open with** | A one-time choice of IDE from the right-click menu. Saves nothing. |
| **Hotkey** | The global keyboard shortcut that toggles the panel (default Ctrl+Alt+P). |
| **Notification** | A Windows tray notification (small pop-up near the tray) shown by NavDeck. |
| **Undo bar** | The strip at the bottom of the panel shown for 5 seconds after removing a project. |
| **Message pop-up** | A one-line strip that pops out above the panel (below it when the taskbar is at the top) for 4 seconds, for short in-panel messages such as duplicates. |
| **Data file** | `navdeck.json`, where NavDeck stores settings, custom IDEs and projects. |
| **Data folder** | `%LOCALAPPDATA%\NavDeck\` for the installed app; `dev-data\` in the repository when running from source. |
| **Windows surface** | The colour/material Windows uses for its own flyouts (accent, dark or light), which the panel copies. |

## 4. Features

Each feature lists: behaviour, acceptance criteria (Given/When/Then), and edge cases. IDs are referenced by tests (`tests/…`) and manual checks (`M-xx`, listed in `MASTER_PROMPT.md`).

### R01 — Start with Windows
**Behaviour**
- When enabled, NavDeck starts automatically when the user signs in to Windows, straight into the tray (panel hidden).
- Enabled by default after first launch.
- Uses the current user's startup list (no admin rights).
- Only applies to the installed NavDeck. When running from source, the toggle is shown but has no effect, and the log notes this.

**Acceptance criteria**
- Given the installed NavDeck with *Start with Windows* on, when the user signs in to Windows, then NavDeck's tray icon appears and the panel stays hidden.
- Given *Start with Windows* is turned off in Settings, when the user signs in, then NavDeck does not start.

**Edge cases**
- NavDeck moved or uninstalled → the startup entry points to a missing file; the uninstaller removes it (Inno Setup).

### R02 — Tray icon and tray menu
**Behaviour**
- NavDeck shows one tray icon while running.
- **Left-click** toggles the panel (shown → hidden, hidden → shown).
- **Right-click** shows the tray menu: *Open NavDeck*, *Add project…*, *Settings*, separator, *Quit NavDeck*.
- Tooltip: `NavDeck — <current hotkey>` (e.g. `NavDeck — Ctrl+Alt+P`).
- *Quit NavDeck* exits immediately, no confirmation.

**Acceptance criteria**
- Given the panel is hidden, when the user left-clicks the tray icon, then the panel opens on the Project screen with focus in an empty search box.
- Given the panel is open, when the user left-clicks the tray icon, then the panel hides.
- When the user chooses *Add project…* from the tray menu, then the Windows folder picker opens.
- When the user chooses *Settings*, then the panel opens on the Settings screen.
- When the user chooses *Quit NavDeck*, then NavDeck exits and the tray icon disappears.

### R03 — Panel
**Behaviour**
- **Size:** 420 px wide (at 100% Windows scaling). Height grows with the grid up to 5 rows of tiles (~540 px total); beyond that the grid scrolls. Never taller than the space above the taskbar. Not resizable.
- **Position:** the panel's corner nearest the tray sits 8 px from the taskbar and 8 px from the screen edge, on the side where the taskbar is (bottom, top, left or right). Opens on the monitor that has the mouse cursor; if that monitor has no taskbar, uses its bottom-right corner. Position is recalculated every time the panel opens.
- **Scaling:** follows Windows display scaling automatically.
- **Always on top while open.** It does **not** hide when another window becomes active.
- **Hides only on:** Esc (see R21 for Esc order), the × button, a tray icon click, or the hotkey.
- **Stays open after a project is opened**, so several projects can be opened in a row.
- **On show:** Project screen (unless opened via *Settings*), search box focused and cleared.
- **Header:** title "NavDeck", + (Add project), gear (Settings), × (Hide).
- **Animation:** slides ~12 px from the taskbar direction and fades in over ~0.2 s (ease-out); hides in ~0.15 s. No animation when Windows "Show animations" is off. Input is never blocked during an animation.
- Details (decided 2026-12-11, C8): Alt+F4 hides the panel like ×; only *Quit NavDeck* exits. On a screen too small for the panel, the grid gets shorter and scrolls (never less than one row). Choosing *Settings* in the tray menu only opens the panel until the Settings screen exists (C9).

**Acceptance criteria**
- Given a bottom taskbar on a 1920×1080 screen at 100%, when the panel opens, then its bottom-right corner is 8 px above the taskbar and 8 px from the right edge, and it is 420 px wide.
- Given 20 projects, when the panel opens, then 5 rows are visible and the grid scrolls.
- Given the panel is open and the user opens a project, then the panel stays visible on top of the IDE window.
- Given the panel is open, when the user clicks another window, then the panel stays visible.
- Given the panel is open and focused, when the user presses Esc with an empty search and no flipped tile, then the panel hides.
- Given the panel opens, then it is visible within 0.2 s of the click or hotkey press.

**Edge cases**
- Taskbar on top/left/right → panel attaches to that edge in the corner nearest the tray.
- Taskbar auto-hide → position uses the screen's available area.
- Very small screen → height capped to available space.

### R04 — Global hotkey
**Behaviour**
- Default **Ctrl+Alt+P**. Works from any app.
- **Toggles:** panel hidden → show (focus search); panel open but not focused → bring to front and focus search; panel open and focused → hide.
- The hotkey only opens/hides the panel. Opening a project is done from the panel.
- If the hotkey is already used by another app when NavDeck starts: NavDeck starts normally and shows **one** notification per start: "Ctrl+Alt+P is used by another app. Choose a different shortcut in Settings." Clicking the notification opens the Settings screen.
- Changeable in Settings (R18).
- Details (decided 2026-12-16, W2): holding the keys down toggles once (no auto-repeat). Only a click on the clash notification opens Settings; clicks on other notifications do nothing. Hiding the panel also closes a menu that is open (decided 2026-12-22, fix-edge-cases).

**Acceptance criteria**
- Given NavDeck is running and the panel is hidden, when the user presses Ctrl+Alt+P in any app, then the panel opens with focus in the search box.
- Given the panel is open and focused, when the user presses the hotkey, then the panel hides.
- Given another app owns Ctrl+Alt+P, when NavDeck starts, then NavDeck runs, the tray icon works, and exactly one notification explains the clash.

### R05 — Add project
**Behaviour**
- Three ways: the **+** button in the panel header, **drag-and-drop** of one or more folders from File Explorer onto the panel, or tray menu → *Add project…*.
- The + button and tray item open the standard Windows folder picker (single folder).
- A new project is added **instantly**: name = folder name, unpinned, no label, no saved IDE, added date = now. A new tile appears in its sorted position. Saved immediately (R24).
- **Duplicates** (same path, compared case-insensitively after normalising) are not added; the existing tile is highlighted briefly and the message pop-up shows "pearl-pdf is already in NavDeck" (using the existing project's name).
- Dropping **files** (not folders): ignored, and the message pop-up shows "Drop a folder, not a file". If a drop contains folders and files, the folders are added and the message is shown.

- Details (decided 2026-12-10, C6): adding clears the search box, so the new or existing tile is surely in the grid; a new tile is scrolled into view; the duplicate's tile gets the keyboard highlight (and is scrolled to) for the 4 s the message shows, unless the user starts using the keyboard. In a drop with several kinds of items, the message pop-up shows "Drop a folder, not a file" if anything was not a folder (it replaces the duplicate message), otherwise the last duplicate's message. Anything that isn't a local folder (a file, a web link) counts as "not a folder". A very long name in the duplicate message is cut with "…", so the whole sentence fits (decided 2026-12-22, fix-edge-cases).

**Acceptance criteria**
- Given an empty list, when the user adds `D:\Code\pearl-pdf`, then a tile named "pearl-pdf" appears and `navdeck.json` contains it.
- Given "pearl-pdf" exists, when the user adds the same folder again, then no new tile appears and the message is shown.
- When the user drops three folders, then three tiles appear (minus duplicates).
- When the user drops a file, then nothing is added and "Drop a folder, not a file" is shown.

**Edge cases**
- Paths with spaces, Unicode, network shares (`\\server\share\app`), mapped drives and USB drives are all accepted.
- Cancelling the folder picker adds nothing.
- A folder whose name is very long → stored in full; tile truncates (R03/design).

### R06 — Remove project
**Behaviour**
- Right-click a tile → *Remove from NavDeck* (or highlight with the keyboard and press the Menu key / Shift+F10).
- Removed **instantly**, no confirmation. The folder on disk is **never** touched.
- The Undo bar shows "pearl-pdf removed · Undo" for 5 seconds. *Undo* restores the project exactly (same id, name, path, pin, label, saved IDE, added date).
- Removing another project while the Undo bar shows replaces it; only the latest removal can be undone.
- If the folder was added again before *Undo* is clicked, *Undo* changes nothing: a folder is never in the list twice (decided 2026-12-22, fix-edge-cases).

**Acceptance criteria**
- When the user removes "pearl-pdf", then its tile disappears, the Undo bar appears, and `navdeck.json` no longer contains it.
- When the user clicks *Undo* within 5 s, then the tile returns in the same sorted place with all its properties.
- After 5 s, the Undo bar disappears and the removal is final.

### R07 — Pin projects
**Behaviour**
- Hovering a tile shows a pin icon; clicking it toggles pinned. Also via right-click → *Pin* / *Unpin*.
- Pinned tiles always show a small pin icon. No limit. No headings.
- **Sort order:** (1) pinned projects A→Z — a pinned missing project stays here, dimmed; (2) unpinned, not missing, A→Z; (3) unpinned missing A→Z. A→Z is case-insensitive by name.

**Acceptance criteria**
- Given projects "zeta" and "alpha", when the user pins "zeta", then "zeta" appears first.
- Given a pinned project whose folder is deleted, then it stays in the pinned group, dimmed.
- Given an unpinned project whose folder is deleted, then it moves to the end of the grid.

### R08 — Labels
**Behaviour**
- Fixed list: **Live** (green), **In Progress** (amber), **Completed** (blue-grey). One or none per project.
- Set via right-click → *Label ▸* → *Live* / *In Progress* / *Completed* / *No label*. The current one is ticked.
- Shown as a small pill on the tile.
- Labels are not searchable or filterable (v1).

**Acceptance criteria**
- When the user sets *Live* on a project, then a green "Live" pill appears and is saved.
- When the user chooses *No label*, then the pill disappears.

### R09 — Missing folder warning
**Behaviour**
- NavDeck checks that each project folder exists **every time the panel opens** and **when a project is clicked**. The check runs in the background so the panel appears instantly; each folder gets up to 2 seconds. A timeout or "access denied" counts as missing.
- A missing project's tile is dimmed, shows a warning icon and the text "Folder not found".
- Clicking a missing tile does **not** launch an IDE. It performs a **tile flip** (~0.2 s, tile and grid size unchanged) to show two stacked buttons: *Locate folder…* and *Remove*. Clicking elsewhere or pressing Esc flips it back.
- *Locate folder…* opens the folder picker; the chosen path replaces the old path; name, pin, label and saved IDE are kept. If the chosen folder is already another project: the message pop-up shows "That folder is already in NavDeck" and nothing changes.
- *Remove* behaves exactly like R06 (with Undo).
- When a folder comes back (e.g. a USB drive is plugged in), the next check shows the tile as normal again.
- Details (decided 2026-12-11, C7): a folder found missing on click is dimmed and flipped where it is; it moves to the end of the grid the next time the grid is redrawn (search, any change, panel opening). Clicking a dimmed tile whose folder has come back opens it. Only one tile is flipped at a time. A check that finds a change while a menu is open leaves the menu alone and runs again when it closes (decided 2026-12-22, fix-edge-cases).

**Acceptance criteria**
- Given a project whose folder was deleted, when the panel opens, then within 2 s its tile is dimmed with "Folder not found".
- When the user clicks that tile, then no IDE starts and the tile flips to *Locate folder…* / *Remove*.
- When the user locates the folder at a new path, then the tile returns to normal with the same name.
- Given a network folder that does not answer, then the panel still opens within 0.2 s and the tile becomes "Folder not found" after 2 s.

### R10 — Open project in the default IDE
**Behaviour**
- Left-click (or Enter on the highlighted tile) opens the project in its **saved IDE** if it has one, otherwise in the **default IDE**.
- Before launching, NavDeck re-checks that the folder exists (R09).
- A notification shows "Opening pearl-pdf in VS Code…".
- **Fallbacks:**
  - Saved IDE not found → open in the default IDE; notification "IntelliJ IDEA was not found. Opening in VS Code (default) instead." The saved IDE stays saved.
  - Default IDE not found → NavDeck re-detects IDEs, opens in the first available by the fixed order (VS Code → Cursor → IntelliJ IDEA → PyCharm → Android Studio → custom IDEs, newest version first); notification "VS Code was not found. Opened in Cursor instead. Change your default IDE in Settings." The default is not changed automatically.
  - Saved IDE **and** default IDE both not found → handled like "Default IDE not found" (first available by the fixed order, same notification).
  - No default IDE chosen (e.g. after *Reset all settings*) but IDEs exist → the first available by the fixed order opens the project, with no notification.
  - No IDE at all (or user skipped the picker) → nothing opens; notification "No IDE found. Choose one in Settings."
  - The IDE program fails to start → notification "Couldn't open pearl-pdf in VS Code. Try Open with, or check the IDE." and details in the log. NavDeck cannot detect an IDE that starts and then crashes (accepted).

- Details (decided 2026-12-11, C7): an IDE counts as "found" only while its `.exe` exists, custom IDEs included. When a saved or default IDE isn't found, NavDeck looks for IDEs again right then, before choosing the fallback. A double-click on a tile counts as one click, and so does holding Enter down (decided 2026-12-22, fix-edge-cases).

**Acceptance criteria**
- Given VS Code is the default and the project has no saved IDE, when the user clicks the tile, then VS Code starts with that folder and the notification appears.
- Given the saved IDE was uninstalled, when the user clicks, then the default IDE opens it and the fallback notification appears.

### R11 — Each project opens in a new window
**Behaviour**
- Every open uses a new IDE window: VS Code and Cursor are started with `--new-window`; IntelliJ IDEA, PyCharm and Android Studio open each project in its own window by default; custom IDEs are started as `<exe> "<folder>"`.
- A VS Code or Cursor added with *Browse for IDE…* (file name `Code.exe` or `Cursor.exe`) is still VS Code or Cursor, so it also gets `--new-window` (decided 2026-12-11, C7).
- If the project is already open, the IDE's own behaviour applies (VS Code and JetBrains IDEs bring the existing window to the front). Verified manually per IDE.

**Acceptance criteria**
- Given VS Code has project A open, when the user opens project B from NavDeck, then a second VS Code window shows B and A's window is unchanged.

### R12 — Multiple IDEs: detection, Browse, custom IDEs
**Behaviour**
- **Detected IDEs (v1):** VS Code, Cursor, IntelliJ IDEA (Community, Ultimate), PyCharm (Community, Professional), Android Studio.
- **Detection:** reads the Windows installed-programs list and checks known install folders (including JetBrains Toolbox). An IDE counts only if its `.exe` exists. Runs at every NavDeck start, and again when a saved or default IDE isn't found (see R10). No manual refresh. A custom IDE whose `.exe` is gone stays saved but isn't listed in the right-click menus.
- **Multiple versions/editions:** each is listed separately with edition and version, e.g. "IntelliJ IDEA Ultimate 2026.2". When NavDeck pre-selects or falls back, the newest wins.
- **Browse for IDE…:** opens a file picker for an `.exe`. The chosen program becomes a **custom IDE**, named by its file name without `.exe` (e.g. "notepad++"), saved permanently, and listed in Open with, Always open with and Settings.
- **Removing a custom IDE:** the × next to it in the Settings Default IDE dropdown. Detected IDEs cannot be removed. If the removed IDE was the default or a project's saved IDE, the R10 fallback rules apply from then on.

**Acceptance criteria**
- Given VS Code and PyCharm are installed, when NavDeck starts, then both appear in the IDE lists with their names.
- Given two IntelliJ IDEA versions, then both are listed and the newer one is pre-selected where NavDeck chooses automatically.
- When the user browses to `notepad++.exe`, then "notepad++" appears in every IDE list and survives a restart.

**Decided 2026-12-15 (W1)**
- Names: VS Code and Cursor are listed as "VS Code" and "Cursor" (they update in place, so there is one of each; their version only sorts). JetBrains IDEs and Android Studio show the edition and version **as JetBrains writes them**: "IntelliJ IDEA 2026.2.1", "IntelliJ IDEA Community 2025.2", "PyCharm Professional 2024.3.5" ("Community Edition" is shortened to "Community"). Recent IntelliJ IDEA and PyCharm are one product and carry no edition word, so none is added.
- The same program found several times (both registry views, an old entry left by an update, a known folder) is listed once, with the newest version.
- Re-detection after a missing saved/default IDE (and when no IDE was found) runs in the panel's open flow (C7); `app.py` detects once at start.

### R13 — Open with (one-time)
**Behaviour**
- Right-click → *Open with ▸* lists every detected and custom IDE (name + icon), with a tick on the IDE this project would use now, then a separator and *Browse for IDE…*.
- Choosing an IDE opens the project once in it. Nothing is saved.
- Choosing *Browse for IDE…* adds a custom IDE (R12) and opens the project in it once.

**Acceptance criteria**
- Given the default is VS Code, when the user chooses *Open with ▸ PyCharm*, then PyCharm opens the project and the next left-click still uses VS Code.

### R14 — Saved IDE per project
**Behaviour**
- Right-click → *Always open with ▸* lists the same IDEs plus *Use default IDE*. Choosing an IDE saves it on the project; *Use default IDE* clears it. The current choice is ticked.
- A project with a saved IDE shows that IDE's small icon on its tile.

**Acceptance criteria**
- When the user chooses *Always open with ▸ PyCharm*, then the PyCharm icon appears on the tile and left-clicks open PyCharm, also after a restart.
- When the user chooses *Use default IDE*, then the icon disappears.

### R15 — Search
**Behaviour**
- The search box sits under the panel header. Filtering is a case-insensitive "contains" match on project names, updated on every keystroke. Sort order (R07) is kept.
- The first matching tile is highlighted automatically while typing; Enter opens it.
- No matches → "No projects match "xyz"" and a *Clear search* link.
- Labels and paths are not searched.

**Acceptance criteria**
- Given "pearl-pdf" and "weekly-report", when the user types "PDF", then only "pearl-pdf" is shown and highlighted.
- When the user types "zzz", then the no-results message and *Clear search* appear.

### R16 — Settings: Start with Windows
- A toggle on the Settings screen, on by default (see R01). Changing it applies immediately and is saved.

### R17 — Settings: Default IDE
- A dropdown listing all detected and custom IDEs (custom ones with a × to remove), plus *Browse for IDE…*. Changing it applies immediately and is saved. *Browse for IDE…* adds the program as a custom IDE and makes it the default (decided 2026-12-15, C9).

### R18 — Settings: Hotkey
**Behaviour**
- A "click and press your shortcut" recorder showing the current hotkey, and a *Reset to Ctrl+Alt+P* link.
- Valid: at least one of Ctrl or Alt (Shift optional) plus exactly one normal key (letter, number or F1–F12). Win-key combinations and repeated modifiers (e.g. `Ctrl+Ctrl+P`) are not allowed.
- Text is read leniently: capitals and spaces don't matter (`ctrl + alt + p` is `Ctrl+Alt+P`); it is always written back in the standard form.
- Invalid combination → "Use Ctrl or Alt with one letter, number or F-key." and the old hotkey stays.
- Combination used by another app → "That shortcut is in use by another app. Try another." and the old hotkey stays.
- A valid new hotkey replaces the old one immediately and is saved.
- Details (decided 2026-12-16, W2): Windows gives a shortcut another app has registered straight to that app, so the recorder never sees it; "in use" therefore shows mainly for *Reset to Ctrl+Alt+P* and *Reset all settings* while another app has Ctrl+Alt+P. Pressing NavDeck's own current hotkey while recording just ends recording (nothing changes, the panel stays open). Digits with Shift (Ctrl+Shift+1) and keys on other keyboard layouts are read by their physical key (decided 2026-12-22, fix-edge-cases).

**Acceptance criteria**
- When the user records Ctrl+Shift+K, then the old hotkey stops working, the new one toggles the panel, and the tray tooltip updates.
- When the user records "P" alone, then the invalid-combination message appears and nothing changes.

### R19 — Native Windows look
**Behaviour**
- The panel copies the **Windows surface** of the moment:
  - "Show accent colour on Start and taskbar" **on** → panel uses the accent-coloured surface (as Windows' Start/tray flyouts do) with light text.
  - Accent on taskbar **off** + Windows dark mode → dark grey surface, light text.
  - Accent on taskbar **off** + light mode → light surface, dark text.
- Updates **live** when Windows changes (e.g. wallpaper rotation changes the accent).
- Text contrast is always at least 4.5:1; the surface is adjusted if needed. The one exception is the faded missing tile (see R28).
- **Material:** Windows' plain blur behind the surface at 90% opacity (91% light), so the panel shows a little of what is behind it (Sabique's choice, 2026-12-18, F1: less see-through than C10's 80% / 81%, which replaced acrylic at ~94%); text stays ≥ 4.5:1 with a bright window behind (the accent is darkened further for that); fully solid when Windows "Transparency effects" is off or the blur is unavailable.
- **Corners:** square on Windows 10 and Windows 11.
- **High Contrast mode:** no blur, no accent; Windows high-contrast colours with solid borders. Windows' own colours are read; as in Windows' High Contrast look, Highlight marks the keyboard focus and the chosen menu item (decided 2026-12-18, W3).
- **Live (built in W3):** accent, dark/light, accent on taskbar, Transparency and High Contrast change the open panel at once (Windows announces them); Show animations is re-read each time the panel opens. The tray glyph turns dark on a light taskbar.
- Exact tokens, sizes and states: `product_design_system.md`.

**Acceptance criteria**
- Given accent on taskbar is on with a mustard accent, when the panel opens, then its surface is the mustard flyout colour with white text.
- When Windows changes the accent to teal while the panel is open, then the panel changes to teal without restarting.
- Given Transparency effects is off, then the panel surface is solid.

### R20 — First launch
**Behaviour**
- First launch = no data file exists.
- NavDeck detects IDEs, then opens the panel on the **IDE picker screen**: "Choose your default IDE", the detected IDEs with icons, *Browse for IDE…*, and *Continue*.
  - Several IDEs → VS Code pre-selected, else the first by the fixed order (newest version first).
  - One IDE → shown pre-selected.
  - None → "No IDEs found", *Browse for IDE…* and *Skip for now*. Skipping means opening a project later shows "No IDE found. Choose one in Settings."
- The picker stays until *Continue* or *Skip for now* (decided 2026-12-15, C9): hiding the panel and opening it again shows it again, the tray's *Settings* only opens the panel, and no project can be added meanwhile. *Browse for IDE…* saves the custom IDE at once, so quitting before *Continue* leaves a data file and the picker is not shown at the next start (the default IDE is then unset and the first IDE is used until one is chosen in Settings).
- After *Continue* (or *Skip for now*): the Project screen's empty state ("Add your first project", a one-line explanation, an *Add project* button and the hotkey tip), and one notification: "NavDeck is running in your tray. Press Ctrl+Alt+P to open it."
- Start with Windows is turned on at this point (installed app only).

**Acceptance criteria**
- Given no data file, when NavDeck starts, then the IDE picker screen appears with the detected IDEs.
- After *Continue*, then the empty state and the tray notification appear, and the data file exists with the chosen default IDE.

### R21 — Keyboard use
**Behaviour**
- On panel show: focus in the search box.
- ↓ from the search box → first tile. Arrow keys move between tiles in 2-D. ↑ from the top row → search box. Typing any character while a tile is highlighted → back to the search box with that character typed.
- Enter → open the highlighted tile (or flip it if missing). Menu key / Shift+F10 → right-click menu for the highlighted tile.
- **Esc order:** (1) flip back a flipped tile; (2) clear non-empty search text; (3) hide the panel.
- On the Settings and IDE picker screens: Tab moves between controls; Esc on Settings returns to the Project screen.
- Details (decided 2026-12-15, C9): Settings opens with the keyboard on its first control (the picker on the chosen IDE); Esc while the hotkey recorder is recording only cancels the recording; a panel hidden while on Settings opens on the Project screen next time (the first-launch picker is kept until finished). The Default IDE list opens with Space or Alt+↓ on its button; ↑/↓ then Enter choose an IDE (the × on a custom IDE is mouse-only).
- Details (decided 2026-12-10, C5): the highlight shows on the first tile while the search box has text (R15), and wherever the arrow keys put it; with an empty search box and the cursor in it, no tile is highlighted. ← / → go to the previous / next tile and continue on the row above / below. ↓ with no tile right below (unfinished last row) goes to the last tile. ↑ from the top row returns to the search box (the first match is highlighted again if there is search text).

**Acceptance criteria**
- Given 6 tiles, when the user presses ↓ then → then ↓, then the highlight is on the 5th tile.
- Given search text "pe", when the user presses Esc, then the text clears and the panel stays; a second Esc hides it.

### R22 — Open folder in File Explorer
- Right-click → *Open folder in File Explorer* opens the project folder in Explorer.
- For a missing project, the item is not shown (its right-click menu starts with *Locate folder…* and *Remove from NavDeck*, matching the tile flip).

### R23 — Notifications
- NavDeck uses Windows tray notifications for: first-launch hint (R20), opening a project (R10), fallbacks and failures (R10), hotkey clash (R04), broken data file (R24), and update available (R26).
- Notifications never stack repeatedly for the same event during one session (one per event occurrence).
- Short messages about something the user just did inside the panel (duplicate, dropped file, locate duplicate) use the **message pop-up** instead (see design system §4.10): it pops out above the panel, shows one line for 4 seconds, and a new message replaces the old one.

### R24 — Saving data safely
**Behaviour**
- Every change (add, remove, undo, pin, label, saved IDE, locate, setting) is saved **immediately**. No Save button.
- Saving writes a temporary file then swaps it into place, so the data file is never half-written.
- Reading is tolerant: missing fields get their default values.
- If the data file cannot be read (invalid JSON, wrong structure, or a newer `version` than this NavDeck understands): NavDeck renames it to `navdeck.broken-<YYYY-MM-DD-HHMMSS>.json`, starts with empty data (first-launch flow), and shows "Your NavDeck data couldn't be read, so NavDeck started fresh. The old file was kept in the NavDeck data folder."
- If the unreadable file can't be renamed either (another program is holding it), it stays where it is and NavDeck saves nothing until it is started again, so a good project list is never overwritten (decided 2026-12-22, fix-edge-cases).
- Data folder: `%LOCALAPPDATA%\NavDeck\` (installed) or `dev-data\` in the repository (running from source).
- Details: `data_model.md`.

**Acceptance criteria**
- When the user pins a project and NavDeck is killed immediately after, then on restart the project is still pinned.
- Given a data file containing `{ broken`, when NavDeck starts, then it does not crash, the broken file is kept with a new name, and the message appears.

### R25 — Single copy
- Only one NavDeck runs per Windows user. Starting it again tells the running copy to open its panel, then the second copy exits.
- Acceptance: given NavDeck is running with the panel hidden, when the user starts NavDeck.exe again, then the panel opens and there is still one tray icon.

### R26 — Update check
**Behaviour**
- While running, NavDeck checks GitHub's latest release for `<owner>/navdeck` (owner = Sabique's GitHub username, confirmed in S0 and kept as one constant) once per day (first check ~1 minute after start, then every 24 hours).
- If the latest release version is newer than the running version (semantic versioning): one notification (shown once per new version, not on every start) "NavDeck 1.1.0 is available" and, on the Settings screen, the line "NavDeck 1.1.0 is available · Download". *Download* opens the release page in the browser.
- No internet, a private repository, or any error → silent (logged at info level).
- Installing a new version = running the new installer over the old one; the data folder is untouched.
- Details (decided 2026-12-18, C10): a version is `x.y.z`, with an optional leading "v" (`v1.10.0` is newer than `1.9.0`; numbers, not text). A tag that isn't a plain version (e.g. `1.2.0-beta`, `nightly`) is ignored. The Settings line shows whenever the check has found a newer release in this run; the notification is shown once per version (`notified_update` is saved at once), so the next start's check shows only the Settings line again. A still newer release is announced again. The request sends only a fixed User-Agent name (`NavDeck-update-check`), never any user data.

**Acceptance criteria**
- Given the running version is 1.0.0 and the latest release is 1.1.0, when the check runs, then the notification and the Settings line appear.
- Given no internet, then nothing is shown and NavDeck keeps working.

### R27 — Reset all settings
- *Reset all settings* on the Settings screen restores Start with Windows (on), hotkey (Ctrl+Alt+P) and default IDE (re-chosen by the fixed order). Projects and custom IDEs are kept. No confirmation dialog; the Settings screen shows "Settings reset".
- If another app has Ctrl+Alt+P (decided 2026-12-16, W2): the other two settings are reset, the current hotkey stays (it still works) and the "That shortcut is in use by another app. Try another." line shows under the recorder.

### R28 — Accessibility
- Full keyboard use (R21).
- Every tile and button has a screen-reader name, e.g. "pearl-pdf, Live, pinned" or "Add project".
- Text contrast ≥ 4.5:1 on every surface (R19). Exception (decided 2026-12-11, C7): a missing project's tile is faded as a whole (`missing_opacity` 0.55), name and "Folder not found" included, even though that is below 4.5:1 on some surfaces; its warning icon, tooltip and screen-reader name carry the state too.
- Respects Windows "Show animations", "Transparency effects" and High Contrast mode.

## 5. Settings summary

| Setting | Default | Where |
|---|---|---|
| Start with Windows | On (installed app) | Settings screen (R16) |
| Default IDE | Chosen on first launch | Settings screen (R17) |
| Hotkey | Ctrl+Alt+P | Settings screen (R18) |
| Reset all settings | — | Settings screen (R27) |

Footer: "NavDeck vX.Y.Z" (+ update line when available, R26).

## 6. Non-functional requirements

| ID | Need | Target | How checked |
|---|---|---|---|
| N01 | Panel open time | ≤ 0.2 s from click/hotkey to visible | Manual check with 50 projects |
| N02 | Search speed | Filtering feels instant (≤ 50 ms) with 50 projects | Unit test timing + manual |
| N03 | Start-up | Tray icon ready ≤ 3 s after starting NavDeck.exe | Manual |
| N04 | Memory | ≤ 100 MB while idle in the tray | Task Manager, manual |
| N05 | Capacity | Designed and tested for ~50 projects; works beyond | Unit test with 50+ |
| N06 | Reliability | Never crashes on bad data, missing folders, missing IDEs or a hotkey clash | Unit tests + manual "try to break it" |
| N07 | No admin | Installs and runs without administrator rights | Manual install check |
| N08 | Supported OS | Windows 10 21H2+ and Windows 11 (designed for 11, tested on 10) | Manual on Windows 10 |
| N09 | Privacy | No network use except the daily update check; no telemetry | Code review |
| N10 | Code quality | Ruff clean, pytest green, beginner-readable, docstrings on files and public functions | Every stage |

## 7. Out of scope (v1)

Git branch/status · recent files · last-opened time · auto-scan for projects · tech-stack icons · quick actions (terminal, run command) · rename · drag-to-reorder · custom labels · label filter · cloud sync · theme switcher · macOS/Linux builds (code is structured so they can be added; since 2026-12-23 contributions are welcome, see `CONTRIBUTING.md`) · fully automatic updates · full app window · multi-language UI · in-app Help link · data backups · data migrations.

## 8. Traceability

| Req | Design system section | Module(s) | Test / manual check |
|---|---|---|---|
| R01 | Settings screen | `platform_support/windows.py`, `settings_view.py` | `test_settings` (fake platform), M-startup |
| R02 | Tray menu | `tray.py` | M-tray |
| R03 | Panel layout, motion | `panel.py` | `test_panel` (offscreen), M-panel-position |
| R04 | — | `hotkey.py`, `platform_support/windows.py`, `app.py` | `test_hotkey_parse`, M-hotkey |
| R05 | Project screen, messages | `project_store.py`, `panel.py` | `test_project_store`, `test_panel`, M-add |
| R06 | Undo bar | `project_store.py`, `panel.py` | `test_project_store`, M-remove |
| R07 | Tile states | `project_store.py`, `tile_grid.py` | `test_sorting`, M-pin |
| R08 | Label pills | `models.py`, `tile_grid.py` | `test_project_store`, M-labels |
| R09 | Missing tile, tile flip | `folder_check.py`, `tile_grid.py` | `test_folder_check`, M-missing |
| R10 | Notifications copy | `ide_launcher.py` | `test_ide_launcher`, M-open |
| R11 | — | `ide_launcher.py` | `test_ide_launcher`, M-new-window |
| R12 | Settings screen, menus | `platform_support/windows.py`, `ide_launcher.py` | `test_ide_launcher` (fake detection), M-ide-detect |
| R13 | Right-click menu | `tile_grid.py`, `ide_launcher.py` | M-open-with |
| R14 | Tile (IDE icon) | `project_store.py`, `tile_grid.py` | `test_project_store`, M-saved-ide |
| R15 | Search, empty results | `project_store.py`, `panel.py` | `test_search`, `test_panel` |
| R16–R18 | Settings screen | `settings_view.py`, `hotkey.py` | `test_hotkey_parse`, M-settings |
| R19 | Surfaces, tokens | `theme.py`, `platform_support/windows.py` | `test_theme` (contrast), M-look |
| R20 | IDE picker, empty state | `ide_picker_view.py`, `app.py` | `test_first_launch` (offscreen), M-first-launch |
| R21 | Keyboard behaviour | `panel.py`, `tile_grid.py` | `test_panel` (key presses) |
| R22 | Right-click menu | `tile_grid.py`, `platform_support/windows.py` | M-explorer |
| R23 | Copy: notifications, §4.10 message pop-up | `tray.py`, `panel.py` | M-notifications, M-add |
| R24 | Error copy | `project_store.py` | `test_project_store` (broken file, safe save), M-break |
| R25 | — | `app.py` | M-single-instance |
| R26 | Settings footer | `update_check.py` | `test_update_check` (version compare), M-update |
| R27 | Settings screen | `settings_view.py`, `project_store.py` | `test_project_store` |
| R28 | Accessibility | all UI modules | M-keyboard, M-high-contrast |
