# NavDeck — Data model

**Purpose:** Describes exactly what NavDeck stores, in which file, in what shape, and how it is read and saved safely.
**Owns:** The data file schema (field names, types, defaults), the example file, the `version` field, tolerant reading, safe writing, broken-file handling, data folder location, log file location.
**Depends on:** `requirements.md` (R05–R14, R18, R24, R26, R27), `tech_stack.md` (json, pathlib, os, QStandardPaths). Used by: `architecture.md` (`models.py`, `project_store.py`).
**Authority:** For anything about stored data, this document wins.

---

## 1. Files and where they live

| File | Purpose |
|---|---|
| `navdeck.json` | The **data file**: settings, custom IDEs, projects. |
| `navdeck.json.tmp` | Temporary file used only during a save; normally not present. |
| `navdeck.broken-<YYYY-MM-DD-HHMMSS>.json` | A data file that couldn't be read, kept for the user (R24). |
| `navdeck.log`, `navdeck.log.1` | Log file (~1 MB) and one older copy. |

**Data folder**
| How NavDeck runs | Data folder | How it's found |
|---|---|---|
| Installed (`NavDeck.exe`, PyInstaller "frozen") | `%LOCALAPPDATA%\NavDeck\` e.g. `C:\Users\Sabique\AppData\Local\NavDeck\` | `project_store.get_data_folder()`: the `LOCALAPPDATA` environment variable + `NavDeck` (same folder Qt's `QStandardPaths` would give; plain Python keeps `project_store` free of Qt) |
| From source (`python -m navdeck`) | `<repo>\dev-data\` (in `.gitignore`) | `sys.frozen` is not set → use the repo folder |
| Tests | a temporary folder (`tmp_path`) | passed in by the test |

*Why Local, not Roaming:* project paths like `D:\Code\pearl-pdf` only make sense on this PC; Roaming can sync to other PCs on company networks.
*Why `dev-data/` from source:* your test data never mixes with the NavDeck you use every day.

The folder is created if missing.

## 2. Schema (version 1)

The file is UTF-8 JSON with 2-space indentation (readable if opened by hand).

```text
root
├── version: int                      # always 1 in v1
├── settings: object
│   ├── start_with_windows: bool      # default true
│   ├── default_ide: string | null    # an IDE id (see §3); null = none chosen / skipped
│   ├── hotkey: string                # default "Ctrl+Alt+P"
│   └── notified_update: string | null  # last version announced by the update check; default null
├── custom_ides: list of object
│   ├── exe_path: string              # absolute path to the .exe; also its IDE id
│   └── name: string                  # file name without .exe, e.g. "notepad++"
└── projects: list of object
    ├── id: string                    # uuid4 hex, e.g. "3f2c9a…"; never shown
    ├── name: string                  # folder name when added; never changed by NavDeck
    ├── path: string                  # absolute folder path as chosen, Windows separators
    ├── pinned: bool                  # default false
    ├── label: string | null          # "live" | "in_progress" | "completed" | null
    ├── saved_ide: string | null      # an IDE id; null = use default IDE
    └── added_at: string              # ISO 8601 local time, e.g. "2026-12-05T10:15:00"
```

### Field rules
| Field | Type | Default if missing/invalid | Notes |
|---|---|---|---|
| `version` | int | file treated as v1 if missing | Higher than 1 → broken-file rule (§6). |
| `settings.start_with_windows` | bool | `true` | |
| `settings.default_ide` | string or null | `null` | If it points to an IDE that no longer exists, R10 fallback applies at launch time; the value is not changed automatically. |
| `settings.hotkey` | string | `"Ctrl+Alt+P"` | Format: modifiers then key, joined by `+`, in the order Ctrl, Alt, Shift. Capitals and spaces are accepted when reading (`hotkey.parse_hotkey`) and tidied when written back. Invalid → default. |
| `settings.notified_update` | string or null | `null` | Prevents the same update notification on every start. |
| `custom_ides[].exe_path` | string | entry dropped | Normalised like every IDE id (§3) when read. |
| `custom_ides[].name` | string | file name without `.exe` | |
| `projects[].id` | string | a new uuid4 hex | An id already used by an earlier entry also gets a new one. |
| `projects[].name` | string | last part of `path` | |
| `projects[].path` | string | **entry dropped** (a project without a path is useless) | |
| `projects[].pinned` | bool | `false` | |
| `projects[].label` | string or null | `null` | Unknown values → `null` in v1. Stored as a string so custom labels can be added later without changing the format. |
| `projects[].saved_ide` | string or null | `null` | |
| `projects[].added_at` | string | now | |

Unknown extra keys are ignored when reading and not written back.

## 3. IDE ids

- An **IDE id** is the IDE's `.exe` path, normalised (absolute, `os.path.normcase` → lower case on Windows), e.g. `c:\users\sabique\appdata\local\programs\microsoft vs code\code.exe`.
- *Why the exe path:* it is stable across restarts, unique per installed version/edition, and works the same for detected and custom IDEs — no separate id scheme to maintain.
- Detected IDEs are **not stored**; they are found again at every start (R12). Only `custom_ides` are stored.

## 4. Example file

```json
{
  "version": 1,
  "settings": {
    "start_with_windows": true,
    "default_ide": "c:\\users\\sabique\\appdata\\local\\programs\\microsoft vs code\\code.exe",
    "hotkey": "Ctrl+Alt+P",
    "notified_update": null
  },
  "custom_ides": [
    {
      "exe_path": "c:\\program files\\notepad++\\notepad++.exe",
      "name": "notepad++"
    }
  ],
  "projects": [
    {
      "id": "3f2c9a1b7e4d4c0a9b8e6f5d4c3b2a10",
      "name": "pearl-pdf",
      "path": "D:\\Code\\pearl-pdf",
      "pinned": true,
      "label": "live",
      "saved_ide": null,
      "added_at": "2026-12-05T10:15:00"
    },
    {
      "id": "9a8b7c6d5e4f40312a1b2c3d4e5f6a7b",
      "name": "auth-service",
      "path": "\\\\nas\\work\\auth-service",
      "pinned": false,
      "label": null,
      "saved_ide": "c:\\program files\\jetbrains\\intellij idea 2026.2.1\\bin\\idea64.exe",
      "added_at": "2026-12-05T10:16:30"
    }
  ]
}
```

## 5. Safe saving

Every change saves immediately (R24):
1. Build the whole JSON text in memory.
2. Write it to `navdeck.json.tmp` in the same folder, then flush it to disk (`f.flush()` + `os.fsync`).
3. `os.replace("navdeck.json.tmp", "navdeck.json")` — replaces the old file in one step. It either fully happens or not at all, so `navdeck.json` is never half-written.

A folder name with a lone surrogate (half a character, which Windows allows but UTF-8 can't write) is written as its JSON escape `\udXXX` and reads back unchanged.

If saving fails (disk full, no permission): log an ERROR, keep running with the data in memory, and try again on the next change. *Why: never crash; the next successful save brings the file up to date.*

## 6. Reading and broken files

At start:
1. **No data file** → first launch (R20). Nothing is created until the user finishes the IDE picker (then the first save happens).
2. **File exists** → `json.loads` (a UTF-8 BOM at the start is accepted). Then read **tolerantly** using §2's defaults.
3. **Broken** if any of these happen: the file can't be opened; invalid JSON (or nested absurdly deep); the root is not an object; `projects` exists but is not a list; `version` is greater than 1.
   - Rename the file to `navdeck.broken-<YYYY-MM-DD-HHMMSS>.json` (same folder). If the rename fails too, the file stays and **nothing is saved** in this run (`ProjectStore.can_save`), so it is never overwritten.
   - Start with empty data → first-launch flow.
   - Show notification `n_data_broken` (see design system copy).
   - Log a WARNING with the reason.

*Why tolerant reading instead of migrations:* what regular small apps do — an older or partly edited file still loads; missing values just get defaults.

## 7. Future changes to the format

- Adding a new optional field → give it a default in §2; old files still load. `version` stays 1.
- A change that old NavDeck versions can't read safely → bump `version` to 2. Old NavDeck versions will then treat the file as broken and keep it (never damage it). No migration code is planned; decide then.

## 8. Path rules

- Stored exactly as chosen (absolute, Windows separators).
- **Duplicate check:** compare `os.path.normcase(os.path.abspath(path))` of the new path against every existing project.
- Allowed: spaces, Unicode, network shares, mapped drives, USB drives.
- Existence check (R09): done at runtime by `folder_check.py`; the result is **not** stored.

## 9. What is deliberately not stored

Detected IDEs, folder-missing status, last-opened time, window position, backups, usage statistics.
