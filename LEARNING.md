# NavDeck — Learning journal

**Purpose:** Your Python and Qt textbook, written about your own app: one page on how it all works, then one chapter per stage.
**Owns:** The concept and library index; one section per stage.
**Depends on:** `docs/development_approach.md` §6 (teaching standard). Chapters C2 onward were written in the final walkthrough, from the finished code.

How to use it: read "How NavDeck works" first, then one chapter at a time. Run the "Try it yourself" commands, do the exercise, and answer "Check yourself" before looking at the answers. If you can't explain something, ask in a new session. The code snippets are NavDeck's own, sometimes shortened: `...` marks left-out lines, and a few leave out type hints.

---

## Concept and library index

Filled in as concepts appear. Format: `Concept — one-line meaning — JS comparison — first stage`.

| Concept / library | What it is (one line) | Like in JavaScript | First used |
|---|---|---|---|
| Python launcher (`py`) | Starts any installed Python by version: `py -3.14` | `nvm use 20` | S0 |
| PATH | The folders Windows searches when you type a command | same idea (global npm bin) | S0 |
| Virtual environment (`venv`, `.venv`) | A project's own private Python + libraries; activate it per terminal window | `node_modules` | S0 |
| pip | Installs Python libraries | npm | S0 |
| `pyproject.toml` | Project info, dependencies, dev tools and tool settings in one file | `package.json` | S0 |
| Editable install (`pip install -e`) | Installs a pointer to your code, so changes apply without reinstalling | `npm link` | S0 |
| `~=` version pin | "Compatible release": bug fixes allowed, no bigger jumps | `^` / `~` in npm | S0 |
| Package and `__init__.py` | A folder you can `import`; `__init__.py` loads when it's imported | a folder with `index.js` | S0 |
| Docstring | A `"""text"""` description at the top of a file or function | JSDoc comment | S0 |
| Functions and indentation | `def name():` — the body is the indented block, no `{ }` | `function name() { }` | S0 |
| Type hints | `-> QLabel` says what goes in/comes out; not enforced | JSDoc `@returns` | S0 |
| `import` / `from … import` | Load code from another module | `import { x } from "./y.js"` | S0 |
| `python -m` | Run a module/package by name (runs its `__main__.py`) | `npm run dev` / `npx` | S0 |
| `QApplication` and the event loop | The one app object; `app.exec()` waits for events until the window closes | the browser's event loop | S0 |
| Widget (`QLabel`) | A piece of UI; a widget with no parent is its own window | a React component | S0 |
| pytest | Test runner; finds `test_*.py` files and `test_*` functions | Vitest | S0 |
| `assert` | Built-in check; pytest shows both sides when it fails | `expect(a).toBe(b)` | S0 |
| Fixture (`qtbot`) | A helper pytest passes in when you name it as a parameter | `beforeEach` setup | S0 |
| `conftest.py` | Shared test setup pytest loads automatically | `setupFiles` in Vitest | S0 |
| Offscreen Qt | Qt draws windows in memory only, so tests show nothing | jsdom | S0 |
| Ruff (`format`, then `check`) | Formatter, then linter | Prettier, then ESLint | S0 |
| `.gitignore` | Files Git must never save | same | S0 |
| Dataclass (`@dataclass`) | A class made from a list of fields; Python writes the constructor and printing | a TypeScript `interface` that also builds the object | C1 |
| `field(default_factory=…)` | A default computed fresh for every new object | `id: crypto.randomUUID()` run each time | C1 |
| Constants and dict | `UPPER_SNAKE_CASE` names; `{"live": "Live"}` lookup table | `const`; object / `Map` | C1 |
| `None` | "Nothing here"; written `str \| None` in hints | `null` | C1 |
| `uuid` and `datetime` | Random ids; current time as ISO text | `crypto.randomUUID()`; `toISOString()` | C1 |
| String methods | `split`, `strip`, `upper`, `capitalize`, `"+".join(list)` | `split`, `trim`, `toUpperCase`, `join` | C1 |
| List comprehension | `[f(x) for x in items]` builds a new list | `items.map(x => f(x))` | C1 |
| Slicing | `parts[-1]` last item, `parts[:-1]` all but the last | `at(-1)`, `slice(0, -1)` | C1 |
| Set | Unordered, no repeats; `in`, `<=` subset, `\|` union | `Set` | C1 |
| `pytest.mark.parametrize` | Run one test for many examples | `it.each([...])` | C1 |
| Class, `__init__`, `self` | A type you write; `__init__` builds it; `self` is the object | `class`, `constructor`, `this` | C2 |
| `pathlib.Path` | Paths as objects: `folder / "file.json"` | `path.join`, `fs` | C2 |
| `json` | Text ↔ data | `JSON.parse` / `JSON.stringify` | C2 |
| `with` | Opens something and always closes it | `try/finally` | C2 |
| `os.replace` (safe save) | Swaps a finished file in, all at once | `fs.renameSync` | C2 |
| `try/except` | Catch only the errors you expect | `try/catch` | C2 |
| `isinstance` | Checks a value's type | `typeof` | C2 |
| `sorted` with a key | Sort by what a function returns | `toSorted((a, b) => …)` | C2 |
| Tuple | A fixed group of values, compared item by item | a small array | C2 |
| `logging` | Messages with a level | `console.info/warn/error` | C2 |
| `subprocess.Popen` | Starts a program without waiting | `child_process.spawn` | C3 |
| `lambda` | A nameless one-line function | `x => …` | C3 |
| Thread (`threading.Thread`) | Runs a function at the same time | a Worker | C3 |
| Signal and slot | An event an object sends; the function connected to it | `emit` / `on` | C3 |
| `QThreadPool`, `QRunnable` | Jobs on Qt's background threads | a worker pool | C3 |
| Regular expressions (`re`) | Patterns in text | `RegExp` | C3 |
| Platform layer | One folder that knows the operating system | an adapter module | C4 |
| Fake and `monkeypatch` | A stand-in for one test | a mock, `vi.spyOn` | C4 |
| f-string | Text with values: `f"{size}px"` | `` `${size}px` `` | C4 |
| Qt style sheet | CSS-like text for widgets | CSS | C4 |
| Layouts (`QVBoxLayout`, `QHBoxLayout`, `QGridLayout`) | Place widgets automatically | flexbox, CSS grid | C5 |
| Event methods and focus | Qt calls `keyPressEvent` on the focused widget | `onKeyDown`, focus | C5 |
| `paintEvent`, `QPainter` | Draw a widget yourself | canvas | C5 |
| `QStackedWidget` | Pages, one visible at a time (not used in NavDeck, see C5) | tabs without the tab bar | C5 |
| Single source of truth | Change the data, then redraw from it | React state | C6 |
| `QFileDialog` | Windows' file and folder pickers | `showDirectoryPicker()` | C6 |
| `QMenu`, `QAction` | Menus and their items | a context menu | C6 |
| `QTimer` | Do something later, or again and again | `setTimeout`, `setInterval` | C6 |
| `ide=ide` in a lambda | Keep this loop's value | `let` in a loop | C7 |
| `QVariantAnimation`, easing | A number that moves over time | `requestAnimationFrame` | C7 |
| Event filter | See other widgets' events too | a listener on `document` | C7 |
| `QSystemTrayIcon` | Tray icon and notifications | Electron's `Tray` | C8 |
| `QScreen` | The screen, with and without the taskbar | `screen.availWidth` | C8 |
| `QLockFile`, `QLocalServer` | Only one running copy | a lock file, a named pipe | C8 |
| `sys.excepthook` | Called for uncaught errors | `window.onerror` | C8 |
| Function passed in (hook) | The app decides what really happens | a callback prop | C9 |
| `f(*values)` | Spread into separate arguments | `f(...values)` | C9 |
| `super()` | The parent class's version | `super` | C3 |
| Registry and `winreg` | Windows' settings database | — | W1 |
| `glob` | Find files by pattern | `fast-glob` | W1 |
| `ctypes` | Call Windows' C functions | native addons | W2 |
| Bit flags | Several yes/no options in one number | same | W2 |
| Native event filter | See Windows' messages in Qt's event loop | middleware | W2 |
| `ctypes.Structure` | A "form" a C function fills in | — | W3 |
| `ThemeChange` event | Windows' look changed | `matchMedia` change event | W3 |
| `urllib.request` | HTTP from the standard library | `fetch` | C10 |
| Comparing versions as tuples | `(1, 10, 0) > (1, 9, 0)` | the `semver` package | C10 |
| PyInstaller | Bundles the app with Python | electron-builder | F1 |
| `sys.frozen` | "I am the packaged app" | `app.isPackaged` | F1 |
| Inno Setup | Makes the Windows installer | electron-builder's installer | F1 |

---

## How NavDeck works (one page)

NavDeck is one program that waits in the tray. Everything it does follows the same three steps: **something happens → a module decides → the result is saved and shown.**

| Module | Its one job |
|---|---|
| `app.py` | Starts everything and connects the parts (C8) |
| `models.py`, `hotkey.py` | The shapes of the data; the rules for shortcuts (C1) |
| `project_store.py` | Your projects and settings: load, change, save (C2) |
| `ide_launcher.py` | Which IDE, which command, start it (C3, W1) |
| `folder_check.py` | Which folders are missing, without freezing (C3) |
| `theme.py` | Windows' look → colours and style sheet (C4, W3) |
| `panel.py`, `tile_grid.py` | The panel and its tiles (C5–C8) |
| `settings_view.py`, `ide_picker_view.py` | The two other screens (C9) |
| `tray.py` | Tray icon, menu, notifications (C8) |
| `update_check.py` | Is there a newer release? (C10) |
| `platform_support/` | The only place that talks to Windows directly (C4, W1–W3) |

**One click, from start to end:** you press Ctrl+Alt+P → Windows sends a message → `windows.py` calls `panel.toggle` → the panel slides in and checks the folders in the background → you click a tile → the tile sends `open_requested` → `panel.open_project` checks the folder and asks `ide_launcher.choose_ide` → `launch` starts VS Code → the `notify` signal → the tray shows "Opening pearl-pdf in VS Code…".

---

## Stage chapters

Each chapter uses this template:

### <Stage ID> — <Stage name>
1. **What we built**
2. **File by file** — what each file does and how they connect
3. **Key code walkthrough** — 2–4 snippets, explained line by line
4. **Concepts and libraries** — new ideas, in simple words
5. **Why these decisions** — and what would break otherwise
6. **Try it yourself** — commands to run, plus one small exercise
7. **Check yourself** — 3–5 questions (answers at the end of the chapter)

---

### S0 — Setup and "Hello NavDeck"

#### 1. What we built
A working Python project on your PC: Python 3.14 next to your existing 3.15, a private toolbox for NavDeck (`.venv`) with PySide6 and the dev tools installed and pinned, a tiny window that says **Hello NavDeck**, two tests that pass, Ruff keeping the code tidy, and Git tracking it all on the branch `claude/s0-setup`.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `.gitignore` | Lists what Git must never save (`.venv/`, caches, builds, logs, secrets). | Git reads it on every `git add`. |
| `pyproject.toml` | The project card: name, version, Python version, dependencies, dev tools, Ruff and pytest settings. | pip reads it on `pip install -e ".[dev]"`; Ruff and pytest read their sections. |
| `src/navdeck/__init__.py` | Makes `navdeck` an importable package; holds `__version__ = "0.1.0"`. | Imported by the tests (`import navdeck`). |
| `src/navdeck/__main__.py` | Runs when you type `python -m navdeck`; calls `main()`. | Imports `main` from `app.py`. |
| `src/navdeck/app.py` | `create_hello_window()` builds the window; `main()` starts Qt and the event loop. | Used by `__main__.py` and by the tests. |
| `tests/conftest.py` | Loaded by pytest first; switches Qt to offscreen. | Applies to every test. |
| `tests/test_smoke.py` | Two tests: the version, and the window title. | Imports `navdeck` and `create_hello_window`. |
| `README.md` | A one-line placeholder (the real one comes in F1). | — |

The chain when you run the app: `python -m navdeck` → `__main__.py` → `app.main()` → `QApplication` → `create_hello_window()` → `window.show()` → `app.exec()` (waits) → you close the window → `exec()` returns → `sys.exit(...)`.

#### 3. Key code walkthrough

**a) Building the window** (`app.py`)
```python
def create_hello_window() -> QLabel:
    window = QLabel("Hello NavDeck")
    window.setWindowTitle("NavDeck")
    window.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.resize(320, 120)
    return window
```
- `def … -> QLabel:` — a function; `-> QLabel` is a type hint ("returns a QLabel"). The indented lines are its body.
- `QLabel("Hello NavDeck")` — a text widget. With no parent widget it becomes its own window.
- `setWindowTitle` / `setAlignment` / `resize` — title bar text, centred text, 320×120 pixels.
- `return window` — give the window back, so both `main()` and the tests can use it.

**b) Starting the app** (`app.py`)
```python
def main() -> int:
    app = QApplication(sys.argv)
    window = create_hello_window()
    window.show()
    return app.exec()
```
- `QApplication(sys.argv)` — the one app object every Qt program needs, created before any window. `sys.argv` = command-line arguments (`process.argv`).
- `window.show()` — put it on screen.
- `app.exec()` — the event loop: wait for events (redraw, drag, close) and handle them. Returns only when the last window closes; the number it returns is the exit code.

**c) The entry point** (`__main__.py`)
```python
from navdeck.app import main

sys.exit(main())
```
- Import `main` from the `app` module of the `navdeck` package (`import { main } from "./app.js"`).
- Run it and hand its exit code to Windows (0 = fine).

**d) A Qt test** (`test_smoke.py`)
```python
def test_hello_window_title_is_navdeck(qtbot):
    window = create_hello_window()
    qtbot.addWidget(window)
    assert window.windowTitle() == "NavDeck"
```
- The name starts with `test_`, so pytest finds it. The name says *what* and *expected result*.
- `qtbot` — a fixture: pytest-qt hands it in because the parameter has that name.
- `qtbot.addWidget(window)` — qtbot cleans the window up after the test.
- `assert … == "NavDeck"` — passes silently, or fails showing both sides. No `exec()` here — the event loop would wait forever.

#### 4. Concepts and libraries
- **Python launcher `py` and PATH** — `python` runs whichever Python is first on PATH (your 3.15). `py -3.14` asks the launcher for a specific version, so we didn't need to change PATH.
- **Virtual environment** — NavDeck's own toolbox (`.venv`). `Activate.ps1` puts it at the front of PATH *for that window only*; `(.venv)` in the prompt shows it's active. `deactivate` puts it down. Every new terminal starts without it.
- **pip and `pyproject.toml`** — pip (≈ npm) reads the project card (≈ `package.json`). `-e` = editable (≈ `npm link`); `.[dev]` = also the dev tools. `~=` pins versions (≈ `^`).
- **Packages** — a folder with `__init__.py` can be imported. The src layout (`src/navdeck/`) makes tests use the installed package, never a stray copy.
- **`python -m navdeck`** — run the package; Python runs its `__main__.py` (≈ `npm run dev`).
- **PySide6 / Qt** — `QApplication` (the app + event loop) and widgets such as `QLabel` (≈ components).
- **pytest + pytest-qt** — tests are plain `test_*` functions using `assert`; fixtures like `qtbot` arrive by parameter name; `conftest.py` is shared setup; offscreen Qt draws in memory.
- **Ruff** — `ruff format .` (≈ Prettier) first, then `ruff check .` (≈ ESLint).

#### 5. Why these decisions
- **Python 3.14, not your 3.15** — PySide6 6.12 and PyInstaller are set up for 3.14; mixing versions would risk installs that fail or break later.
- **"Add to PATH" left unticked** — otherwise `python` might have switched from 3.15 to 3.14 for all your other projects.
- **`.gitignore` before the first commit** — anything committed stays in Git history; the 300 MB `.venv` or a secret would be very hard to remove later.
- **A venv** — without it, PySide6 and the tools would go into your global Python and could clash with other projects.
- **Pinned versions (`~=`)** — the same versions install next month as today; a surprise new version can't break the build.
- **`create_hello_window()` as its own function** — tests can build the window without `app.exec()`, which would block forever.
- **Offscreen tests** — no windows pop up, and tests behave the same on any machine.
- **setuptools as build tool** — the standard; only used while installing, never shipped.

#### 6. Try it yourself
In your `navdeck` folder, in PowerShell or VS Code's terminal:
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
python -m navdeck
```
```powershell
pytest
```
```powershell
ruff format .
```
```powershell
ruff check .
```
**Exercise:** add a third test to `tests/test_smoke.py` that checks the window's **text** is `"Hello NavDeck"` (hint: a `QLabel` has a `.text()` method, just like `.windowTitle()`). Name it `test_hello_window_text_is_hello_navdeck`. Run `pytest` → `3 passed`. Then change the text in `app.py` to `"Hi NavDeck"`, run the app and `pytest` again (one test should now fail — read why). Finally undo all your practice changes with `git restore .` (it throws away uncommitted edits in tracked files).

#### 7. Check yourself
1. What does activating `.venv` change?
2. Why do we install with `-e`?
3. What does `app.exec()` do?
4. Where is the PySide6 version written down?
5. Why is `.gitignore` created before the first commit?

<details><summary>Answers</summary>

1. It puts `.venv\Scripts` at the front of PATH for that terminal window only, so `python` and `pip` mean the project's Python 3.14 and its libraries (the prompt shows `(.venv)`).
2. Editable mode installs a pointer to `src/navdeck`, so code changes take effect immediately without reinstalling (like `npm link`).
3. It starts Qt's event loop: it waits for events (redraws, clicks, closing) and handles them, and returns only when the last window closes. Its return value is the exit code.
4. In `pyproject.toml` under `[project]` → `dependencies` (`PySide6~=6.12.1`); `pip list` shows the installed version (6.12.1).
5. Because anything committed stays in Git's history; ignoring `.venv`, caches and secrets *before* the first commit means they can never sneak in.

</details>

---

### C1 — Data shapes and hotkey text

#### 1. What we built
The two small "vocabulary" files NavDeck's later stages will use: `models.py` (the shapes of a project, the settings, an IDE and the Windows look, plus the three labels) and `hotkey.py` (reading, checking and writing hotkey text like `Ctrl+Alt+P`). Neither imports Qt or touches a file. 28 tests pass: the 2 from S0, 6 for the models and 20 for the hotkey rules.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/models.py` | Dataclasses `Project`, `Settings`, `CustomIde`, `IdeInfo`, `Appearance`; label constants (`LABEL_LIVE`…); `LABEL_NAMES` (display text); `DEFAULT_HOTKEY`. | `project_store.py` (C2) saves and loads these; `ide_launcher.py` (C3) uses `IdeInfo`; `theme.py` (C4) uses `Appearance`. |
| `src/navdeck/hotkey.py` | `parse_hotkey`, `is_valid_hotkey`, `format_hotkey`. | The settings screen (C9) checks what the user records; the Windows hotkey code (W2) parses the text before registering it. |
| `tests/test_models.py` | Checks the defaults match `docs/data_model.md`. | Imports `models.py`. |
| `tests/test_hotkey_parse.py` | Valid and invalid hotkeys, tolerance for case and spaces, fixed modifier order. | Imports `hotkey.py`. |

#### 3. Key code walkthrough

**a) A dataclass with fresh defaults** (`models.py`)
```python
@dataclass
class Project:
    name: str
    path: str
    id: str = field(default_factory=_new_id)
    pinned: bool = False
    label: str | None = None
```
- `@dataclass` — a decorator: Python writes the constructor, the printing and the comparison from the field list.
- `name: str` / `path: str` — fields with no default, so you must give them: `Project(name="a", path="C:\\a")`. They come first because fields with defaults can't be followed by fields without.
- `id: str = field(default_factory=_new_id)` — "call `_new_id()` for every new project". A plain default would give every project the same id.
- `pinned: bool = False` — pre-filled answer when left out.
- `label: str | None = None` — text or nothing; `None` means "No label".

**b) Splitting hotkey text** (`hotkey.py`)
```python
parts = [part.strip() for part in text.split("+")]
key = parts[-1].upper()
modifiers = [part.capitalize() for part in parts[:-1]]
```
- `text.split("+")` — `"ctrl + alt + p"` becomes `["ctrl ", " alt ", " p"]`.
- The `[... for part in ...]` list comprehension trims each part (`.map(p => p.trim())` in JavaScript).
- `parts[-1]` is the last part (the key); `parts[:-1]` is everything before it (the modifiers).
- `.upper()` makes the key `"P"`; `.capitalize()` makes `"ctrl"` into `"Ctrl"`.

**c) The rules as early exits** (`hotkey.py`)
```python
if key not in VALID_KEYS:
    return None
if len(set(modifiers)) != len(modifiers):
    return None
if not set(modifiers) <= set(MODIFIER_ORDER):
    return None
if "Ctrl" not in modifiers and "Alt" not in modifiers:
    return None
return set(modifiers), key
```
- Each `if` rejects one kind of bad hotkey and gives back `None` straight away ("early return"). If nothing rejected it, the last line returns the result.
- `len(set(modifiers)) != len(modifiers)` — a set drops repeats, so a shorter set means a repeat (`Ctrl+Ctrl+P`).
- `<=` on sets means "is a subset of": rejects `Win+P` and `Ctrl+P+Q`.
- The last `if` rejects `P` and `Shift+P` (Ctrl or Alt is required).

**d) Writing it back in a fixed order** (`hotkey.py`)
```python
ordered = [name for name in MODIFIER_ORDER if name in modifiers]
return "+".join(ordered + [key])
```
- A set has no order, so we walk the ordered list `["Ctrl", "Alt", "Shift"]` and keep only the names that are in the set.
- `ordered + [key]` joins two lists; `"+".join(...)` glues the items with `+`.

**e) Many cases, one test** (`test_hotkey_parse.py`)
```python
@pytest.mark.parametrize("text", INVALID_HOTKEYS)
def test_invalid_hotkey_is_rejected(text):
    assert not is_valid_hotkey(text)
```
- pytest runs the test once for every item in the list, each reported on its own (`it.each` in Vitest).

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| Dataclass | A class made from a list of fields; Python writes the boring parts. | a TypeScript `interface` that also builds the object |
| `field(default_factory=…)` | A default computed fresh for every new object. | `id: crypto.randomUUID()` run each time |
| Type hints on fields | `name: str`, `label: str \| None` — labels for you, your editor and tools; Python doesn't enforce them. | TypeScript types, without the compiler |
| Constants | `UPPER_SNAKE_CASE` names that mean "don't change". | `const LABEL_LIVE = "live"` |
| Dict | A lookup table: `{"live": "Live"}`. | an object or `Map` |
| `None` | "Nothing here". | `null` |
| `uuid4().hex` | A random 32-character id. | `crypto.randomUUID()` |
| `datetime.now().isoformat()` | Current time as text. | `new Date().toISOString()` |
| String methods | `split`, `strip`, `upper`, `capitalize`, `"+".join(list)`. | `split`, `trim`, `toUpperCase`, `list.join("+")` |
| List comprehension | `[f(x) for x in items]` builds a new list. | `items.map(x => f(x))` |
| Slicing | `parts[-1]` last item; `parts[:-1]` all but the last. | `parts.at(-1)`; `parts.slice(0, -1)` |
| Set | Unordered, no repeats; `in`, `<=` (subset), `\|` (union). | `Set` |
| Early return | Leave a function as soon as a rule fails. | same |
| `pytest.mark.parametrize` | Run one test for many examples. | `it.each([...])` |

#### 5. Why these decisions
- **Dataclasses, not dicts** — a typo like `project["pined"]` silently makes a new key and the bug shows up much later. With `project.pined` you get an error right away.
- **Stored words vs. display names** (`"in_progress"` vs `"In Progress"`) — you can reword the UI without breaking saved files. Adding a label later means editing only `models.py`.
- **Hotkey parsing tolerates case and spaces** — matches the tolerant-reading rule for the data file: a hand-edited `ctrl+alt+p` still works, and `format_hotkey` writes it back tidily.
- **F1–F12 only** — the keys on a normal keyboard; simpler to explain and test than F1–F24.
- **Fixed modifier order** — a set has no order. Without a fixed order the same hotkey could be written as `Alt+Ctrl+P` one day and `Ctrl+Alt+P` the next, so comparing saved text would break.
- **`parse_hotkey` returns `None` instead of raising an error** — "not valid" is a normal answer here (the user pressed a bad shortcut), not a crash.
- **No Qt in these files** — they can be tested instantly with plain pytest, and they stay readable.

#### 6. Try it yourself
In your `navdeck` folder, in PowerShell or VS Code's terminal:
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest
```
```powershell
python
```
Then type these lines at the `>>>` prompt (the `r` before the quote means "take backslashes literally"):
```python
from navdeck.models import Project

print(Project(name="pearl-pdf", path=r"D:\Code\pearl-pdf"))
from navdeck.hotkey import parse_hotkey, format_hotkey

parse_hotkey("ctrl + alt + p")
format_hotkey({"Shift", "Ctrl"}, "K")
parse_hotkey("Win+P")
exit()
```
**Exercise:** add a fourth label, "Paused". In `models.py` add `LABEL_PAUSED = "paused"` and one line in `LABEL_NAMES`. In `tests/test_models.py` update `test_label_names_cover_every_label` so it also expects `"Paused"`. Run `pytest` → all pass. Notice you edited only one source file. Finally undo your practice changes with `git restore .`.

#### 7. Check yourself
1. Why a dataclass instead of a dict?
2. What does `-> bool` mean?
3. Why does `format_hotkey` fix the modifier order?
4. Which file would you edit to add a new label later?
5. What does `parse_hotkey("Win+P")` give back, and which line of the function decides it?

<details><summary>Answers</summary>

1. The fields are listed once, so a misspelled field is an error straight away instead of a silent new key; it comes with defaults and prints readably.
2. A type hint: "this function gives back `True` or `False`". Python doesn't enforce it; it helps you, your editor and tools.
3. A set has no order, so the same hotkey could be written two ways. A fixed order (Ctrl, Alt, Shift) means the saved text is always the same.
4. `models.py`: add a `LABEL_…` constant and one line in `LABEL_NAMES`.
5. `None`. The modifiers set `{"Win"}` is not a subset of `Ctrl`, `Alt`, `Shift`, so the `if not set(modifiers) <= set(MODIFIER_ORDER)` line returns `None`.

</details>

---

### C2 — Project store (saving, rules, sorting, search)

#### 1. What we built
`project_store.py`: the one place that holds your projects, settings and custom IDEs, and saves them to `navdeck.json` after every change. It reads the file tolerantly (bad values get defaults), keeps an unreadable file aside instead of losing it, saves so the file is never half-written, and sorts and searches the projects. Think of it as a tiny Mongoose model plus its save logic, stored in one JSON file. Still no Qt.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/project_store.py` | `get_data_folder()`; `LoadResult`; the `ProjectStore` class (`load`, `save`, one method per change, `sorted_projects`, `search`); private `_read_…` helpers for tolerant reading. | Uses `models.py` (C1) and `hotkey.py` (C1). The panel (C5–C9) calls its methods; `app.py` creates it with the data folder. |
| `tests/test_project_store.py` | Adding, duplicates, remove + undo, persistence after "restart", tolerant reading, broken files, failed saves. | Uses pytest's `tmp_path`, so it never touches `dev-data\`. |
| `tests/test_sorting.py`, `tests/test_search.py` | Display order (pinned → normal → missing, A–Z) and search, including 50 projects quickly. | `sorted_projects`, `search`. |

The data flow: `app.py` → `ProjectStore(get_data_folder())` → `store.load()` → the panel shows `store.sorted_projects(...)` → you pin a tile → `store.set_pinned(id, True)` → `store.save()` → `navdeck.json`.

#### 3. Key code walkthrough

**a) A class with methods** (`project_store.py`)
```python
class ProjectStore:
    def __init__(self, data_folder: Path):
        self.data_folder = data_folder
        self.file_path = data_folder / DATA_FILE_NAME
        self.projects: list[Project] = []

    def set_pinned(self, project_id: str, pinned: bool) -> None:
        project = self._find(project_id)
        if project is not None:
            project.pinned = pinned
            self.save()
```
- `class ProjectStore:` is a class you write by hand (C1's dataclasses were written for you).
- `__init__` is the constructor (JS `constructor`). `self` is Python's `this`, but written out as the first parameter of every method. You still call `store.set_pinned("abc", True)`, and Python passes `self` for you.
- `data_folder / DATA_FILE_NAME`: with `pathlib`, `/` joins paths (`path.join(dataFolder, "navdeck.json")`).
- `_find` starts with `_`, so it's a private helper. This is a convention; Python doesn't enforce it.
- Every change method follows the same pattern: **find → change → `self.save()`**. That's how "every change is saved immediately" works.

**b) The safe save** (`save()`)
```python
with open(temp_path, "w", encoding="utf-8", newline="\n") as file:
    file.write(text)
    file.flush()
    os.fsync(file.fileno())
os.replace(temp_path, self.file_path)
```
- `with open(...) as file:` opens the file and **always closes it** when the block ends, even after an error (like a `try/finally` around `fs.open`/`close`).
- The text goes into `navdeck.json.tmp`, not the real file. `flush` + `fsync` push the bytes all the way to the disk.
- `os.replace` swaps the temp file in, and Windows does it in one step. So `navdeck.json` is always either the old complete file or the new complete one, never half of each. If the power fails mid-write, only the `.tmp` is damaged.
- The whole thing sits in `try: … except OSError: log.exception(...); return False`, so a full disk is logged and NavDeck carries on.

**c) Loading, and keeping a broken file** (`load()`)
```python
try:
    data = json.loads(self.file_path.read_text(encoding="utf-8"))
except (OSError, ValueError) as error:
    self._keep_broken_file(str(error))
    return LoadResult(first_launch=True, was_broken=True)
```
- `json.loads` is `JSON.parse`, and `json.dumps` (in `save`) is `JSON.stringify`.
- `try/except` is `try/catch`, but you name **which** errors you expect. `{ broken` raises `ValueError` and is caught. A real bug of another kind still crashes loudly, which is what you want.
- `_keep_broken_file` renames the file to `navdeck.broken-2026-12-09-153000.json` (so your data isn't thrown away) and starts empty.

**d) Tolerant reading** (`_read_projects`)
```python
path = entry.get("path") if isinstance(entry, dict) else None
if not isinstance(path, str) or not path:
    continue  # a project without a path is useless
...
if isinstance(entry.get("pinned"), bool):
    project.pinned = entry["pinned"]
```
- `dict.get("path")` returns `None` if the key is missing (JS `obj.path` → `undefined`); `dict["path"]` would raise an error.
- `isinstance(x, bool)` is `typeof x === "boolean"`. A value is used only if it has the right type; otherwise the default from the dataclass stays.
- `continue` skips to the next entry, as in JS.

**e) Sorting with a key** (`sorted_projects`)
```python
def sort_key(project: Project) -> tuple[int, str, str]:
    if project.pinned:
        group = 0
    elif project.id in missing_ids:
        group = 2
    else:
        group = 1
    return (group, project.name.casefold(), project.path.casefold())


return sorted(self.projects, key=sort_key)
```
- `sorted(list, key=f)` calls `f` once per item and sorts by what it returns. In JS you write a compare function `(a, b) => …`; in Python you only say *what to compare*.
- The key is a **tuple** `(group, name, path)`, and tuples compare item by item, like sorting by several columns: group first, then name, then path.
- `casefold()` is a stronger `toLowerCase()` for any language, so "apple" and "Apple" sort together.
- A function defined inside another (`sort_key`) can read the outer function's variables (`missing_ids`), just like a JS closure.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| Class, `__init__`, `self` | A class you write; `__init__` builds it; `self` is the object itself | `class`, `constructor`, `this` |
| Private by convention (`_name`) | "Only used inside this file/class" | `#private` fields, but not enforced |
| `pathlib.Path` | Paths as objects: `folder / "file.json"`, `.exists()`, `.read_text()` | `path.join`, `fs.existsSync`, `fs.readFileSync` |
| `json.loads` / `json.dumps` | Text → data / data → text | `JSON.parse` / `JSON.stringify` |
| `dataclasses.asdict` | A dataclass → a plain dict, ready for JSON | `{ ...object }` |
| `with open(...) as f` | Open a file and always close it | `try/finally` around open/close |
| `os.replace` (atomic save) | Swap a finished temp file in, all at once | `fs.renameSync` |
| `try/except SomeError` | Catch only the errors you expect | `try/catch` (plus a type check) |
| `isinstance(x, str)` | Check a value's type | `typeof x === "string"` |
| `dict.get(key)` | Read a key, `None` if missing | `obj.key` → `undefined` |
| `sorted(items, key=f)` | Sort by what `f` returns | `items.toSorted((a, b) => …)` |
| Tuple | A fixed group of values, `(0, "a")`, compared item by item | a small array used as a record |
| `casefold()` | Case-insensitive text for comparing | `toLowerCase()` (stronger) |
| `logging` | Messages with a level (INFO, WARNING, ERROR) | `console.info/warn/error` |
| pytest `tmp_path` | A fresh empty folder for each test | a temp dir made in `beforeEach` |

#### 5. Why these decisions
- **Temp file + `os.replace`**: writing straight into `navdeck.json` could leave half a file if NavDeck or Windows stopped mid-write, and every project would be lost.
- **Tolerant reading**: a hand-edited file with one wrong value (say `"pinned": "yes"`) loses only that value, not the whole list.
- **A broken file is renamed, never deleted**: you can open it later and copy your projects back (the user manual explains how).
- **A newer `version` counts as broken**: an old NavDeck must not "repair" a file from a newer NavDeck and drop fields it doesn't know.
- **Duplicates are compared with `os.path.normcase(os.path.abspath(...))`**: on Windows `D:\Code\App` and `d:\code\app\` are the same folder.
- **`add_project` returns `(project, was_added)`**: the panel needs both "which tile" (to highlight it) and "was it new" (to show "already in NavDeck").
- **Equal names are ordered by path**: otherwise Undo could put two same-named projects back in a different order.
- **No Qt here**: the tests run in milliseconds and need no window.

#### 6. Try it yourself
In your `navdeck` folder, in PowerShell or VS Code's terminal:
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_project_store.py tests/test_sorting.py tests/test_search.py
```
```powershell
python
```
Then type these lines at the `>>>` prompt. They use a throw-away folder, not your real data:
```python
from pathlib import Path
from navdeck.project_store import ProjectStore

store = ProjectStore(Path("practice-data"))
store.load()
store.add_project(r"D:\Code\pearl-pdf")
store.add_project(r"d:\code\PEARL-PDF")
print(Path("practice-data/navdeck.json").read_text())
exit()
```
The second `add_project` gives back the same project and `False`. The printed file shows one project.

**Exercise:** open `practice-data\navdeck.json` in VS Code, change `"pinned": false` to `"pinned": "yes"`, save, and load it again in a new `python` prompt (`store = ProjectStore(Path("practice-data")); store.load(); print(store.projects)`). The project is still there with `pinned=False`: tolerant reading. Then replace the whole file content with `{ broken` and load again: `was_broken=True`, and a `navdeck.broken-….json` file appears. Finally delete the practice folder:
```powershell
Remove-Item -Recurse practice-data
```

#### 7. Check yourself
1. Why write to `.tmp` first?
2. What does tolerant reading mean?
3. How is "already in NavDeck" detected for `D:\code\App` vs `d:\Code\app`?
4. What happens if `navdeck.json` contains `{ broken`?
5. In `sorted_projects`, why is the key a tuple?

<details><summary>Answers</summary>

1. So the real `navdeck.json` is never half-written. The new text goes into `navdeck.json.tmp`, and `os.replace` swaps it in all at once. If anything fails before that, the old complete file is still there.
2. Each value is used only if it has the right type; wrong or missing values get their defaults, unknown labels become "No label", and a project without a path is dropped. One bad value never loses the whole file.
3. `_find_by_path` compares `os.path.normcase(os.path.abspath(path))` for both: `abspath` tidies the path (drops a trailing `\`) and `normcase` makes it lower case on Windows, so both become `d:\code\app`.
4. `json.loads` raises a `ValueError`; `load()` catches it, renames the file to `navdeck.broken-<date-time>.json`, starts with empty data and returns `first_launch=True, was_broken=True` (the app then shows the first-launch picker and a notice).
5. Tuples compare item by item, so `(group, name, path)` sorts by group first (pinned, normal, missing), then by name, then by path, like sorting by several columns at once.

</details>

---

### C3 — IDE choosing, launching and folder checks

#### 1. What we built
Two modules. `ide_launcher.py` puts the IDEs in a fixed order, picks the right IDE for a project (with every fallback from R10), builds the exact command and starts the IDE without waiting for it. `folder_check.py` checks whether project folders exist, giving each folder at most 2 seconds, so a network drive that never answers can't freeze the panel. The result comes back through a Qt **signal**, the first Qt piece outside the UI.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/ide_launcher.py` | `KIND_ORDER`; `build_ide_list`, `usable_ides`, `choose_ide`, `build_command`, `launch`, `ide_name_from_id`. (W1 later added the detection helpers.) | Uses `models.py`. The panel (C7) calls `choose_ide` and `launch` when you click a tile. |
| `src/navdeck/folder_check.py` | `find_missing()` (plain Python with threads) and `FolderChecker` (a Qt object that runs it in the background and emits `finished`). | The panel starts a check every time it opens and greys out missing tiles when `finished` arrives (C7). |
| `tests/test_ide_launcher.py` | Order, newest first, each fallback and its notice key, commands per IDE, a launch that fails. | Uses fake `IdeInfo`s and an exe path that doesn't exist. |
| `tests/test_folder_check.py` | Existing folder, missing folder, a fake slow check that runs over the time limit. | `find_missing`, `FolderChecker`. |

#### 3. Key code walkthrough

**a) Starting an IDE without waiting** (`launch`)
```python
command = build_command(ide, folder)
try:
    subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
except OSError as error:
    log.warning("could not start %s: %s", ide.exe_path, error)
    return False
return True
```
- `subprocess.Popen` starts a program and **returns at once**, like Node's `child_process.spawn`. (`subprocess.run` would wait until VS Code closed, like `execSync`.)
- The command is a **list**: program first, then each argument, like `["…\\Code.exe", "--new-window", "D:\\My Code\\app"]`. No shell is involved, so a folder called `D:\My Code\app & more` is passed as one argument exactly as it is. With a shell (one long string) the space or the `&` would split or break the command.
- `DEVNULL` gives the IDE empty input/output streams. The installed NavDeck has no console window, and Windows can refuse to start a program that inherits streams that don't exist.
- If the `.exe` is missing, `Popen` raises `OSError`; we log it and return `False` so the panel can show a message.

**b) Returning two things: a tuple** (`choose_ide`)
```python
def choose_ide(project, settings, ides) -> tuple[IdeInfo | None, str | None]:
    if not ides:
        return None, NOTICE_NO_IDE
    by_id = {ide.id: ide for ide in ides}
    saved = by_id.get(project.saved_ide)
    if saved:
        return saved, None
    ...
```
- `return saved, None` returns a **tuple** of two values. The caller unpacks it: `ide, notice = choose_ide(...)`, the same as JS `const [ide, notice] = chooseIde(...)`.
- `{ide.id: ide for ide in ides}` is a **dict comprehension**: it builds a lookup table, like `Object.fromEntries(ides.map(i => [i.id, i]))`.
- The fallbacks go top to bottom with early returns: saved IDE → default IDE → first IDE in the list → nothing. The second value is a **key** like `"n_default_ide_missing"`, never the sentence itself; the panel looks up the text in the design copy. That keeps UI text out of this module.

**c) Ordering with two sorts** (`build_ide_list`)
```python
ides = sorted(detected, key=_version_key, reverse=True)
ides.sort(key=lambda ide: KIND_ORDER.index(ide.kind))
```
- `lambda ide: …` is a small nameless function: `ide => KIND_ORDER.indexOf(ide.kind)`.
- `sorted(...)` returns a new list; `.sort(...)` sorts the same list in place (like `toSorted` vs `sort`).
- Python's sort is **stable**: equal items keep their earlier order. So sort by version (newest first), then by kind. Inside each kind, newest-first survives.

**d) Folder checks with a time limit** (`find_missing`)
```python
threads = [
    threading.Thread(target=check_one, args=item, daemon=True) for item in paths_by_id.items()
]
for thread in threads:
    thread.start()
deadline = time.monotonic() + timeout
for thread in threads:
    thread.join(max(0, deadline - time.monotonic()))
```
- A **thread** runs a function at the same time as the rest of the program. JavaScript has one thread and uses `await` for slow things; checking a folder in Python is a *blocking* call, so we give each check its own thread.
- All threads start together, then we wait (`join`) only until one shared deadline: 2 seconds in total, not 2 seconds per folder.
- `daemon=True` means "don't keep the program alive for this thread". A folder that never answers is simply left behind, even when NavDeck quits.
- A folder that didn't answer in time has no entry in `found`, so it counts as missing.

**e) Handing the result back to Qt** (`FolderChecker`)
```python
class FolderChecker(QObject):
    finished = Signal(set)
    _done = Signal(int, set)

    def check(self, projects):
        self._latest += 1
        paths_by_id = {project.id: project.path for project in projects}
        QThreadPool.globalInstance().start(_CheckJob(self, self._latest, paths_by_id))

    def _on_done(self, number, missing):
        if number == self._latest:
            self.finished.emit(missing)
```
- A **signal** is an event a Qt object can send: `finished.emit(missing)` is like `emitter.emit("finished", missing)` in Node, and `checker.finished.connect(handler)` is like `emitter.on("finished", handler)`. The handler is called a **slot**.
- `QThreadPool` runs the `_CheckJob` on a background thread. The job never touches widgets; it only emits `_done`. Qt delivers a signal from another thread **on the main thread**, so the panel's handler can safely change tiles.
- Each check gets a number. If you open the panel twice quickly, only the newest check's answer is used ("latest wins").

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| `subprocess.Popen(list)` | Start a program and don't wait | `child_process.spawn(cmd, args)` |
| Command list, no shell | Each argument passed as is; spaces can't break it | `spawn` with an args array (not `exec` with a string) |
| `subprocess.DEVNULL` | Empty input/output for the started program | `stdio: "ignore"` |
| Tuple return + unpacking | `return a, b` → `x, y = f()` | `return [a, b]` → `const [x, y] = f()` |
| Dict comprehension | `{k: v for item in items}` | `Object.fromEntries(items.map(...))` |
| `lambda` | A one-line nameless function | `x => …` |
| `sorted` vs `.sort`, stable sort | New list vs in place; equal items keep their order | `toSorted` vs `sort` (also stable) |
| `threading.Thread`, `start`, `join(timeout)` | Run a function at the same time; wait for it, but not forever | a Worker; `Promise.race` with a timeout |
| Daemon thread | A thread that doesn't keep the program alive | an `unref()`'d timer |
| `time.monotonic()` | A clock that only goes forward, for measuring waits | `performance.now()` |
| `QObject` and `Signal` | A Qt object that can send named events | `EventEmitter` |
| `signal.connect(slot)` / `.emit(...)` | Subscribe / send | `.on(...)` / `.emit(...)` |
| `QRunnable` + `QThreadPool` | A job run on Qt's ready-made background threads | a worker pool |
| `super().__init__()` | Run the parent class's constructor | `super()` |
| `re` (regular expressions) | `re.findall(r"\d+", "2026.2")` → `["2026", "2"]` | `"2026.2".match(/\d+/g)` |

#### 5. Why these decisions
- **No waiting for the IDE**: NavDeck would freeze until you closed VS Code.
- **A list, never a shell string**: paths with spaces, `&` or Unicode would break or, worse, run something else.
- **Notice keys instead of sentences**: the texts live in one place (`product_design_system.md` §9) and this module stays free of UI wording.
- **Each folder in its own daemon thread, one shared 2 s**: with 10 unreachable network folders, checking one after another would take 20 seconds. (C3 first used a `ThreadPoolExecutor`; C8 replaced it because Python waited for those threads at quit, which kept NavDeck alive for 12 s in a test.)
- **Background threads never touch widgets**: Qt widgets may only be changed on the main thread. The result travels by signal, and Qt moves it to the main thread.
- **"Latest wins" numbering**: an old, slow check can't overwrite a newer answer.

#### 6. Try it yourself
In your `navdeck` folder:
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_ide_launcher.py tests/test_folder_check.py
```
```powershell
python
```
At the `>>>` prompt (nothing is started; this only builds the command):
```python
from navdeck.models import IdeInfo
from navdeck.ide_launcher import build_command

vscode = IdeInfo("id1", "VS Code", "vscode", r"C:\Apps\Code.exe")
pycharm = IdeInfo("id2", "PyCharm 2026.3", "pycharm", r"C:\Apps\pycharm64.exe")
build_command(vscode, r"D:\My Code\app")
build_command(pycharm, r"D:\My Code\app")

from navdeck.folder_check import find_missing

find_missing({"a": r"C:\Windows", "b": r"C:\does-not-exist"})
exit()
```
You should see `--new-window` only for VS Code, and `{'b'}` as the missing set.

**Exercise:** in `tests/test_ide_launcher.py`, find a test of `choose_ide`. Write one more test: a project whose `saved_ide` is `"gone"`, settings with `default_ide=None`, and a list with one IDE. What should `choose_ide` return? (Read the function first and predict, then run `pytest tests/test_ide_launcher.py`.) The answer: that one IDE, with the key `n_saved_ide_missing`. Undo your practice changes with `git restore .`.

#### 7. Check yourself
1. Why pass the command as a list?
2. Why doesn't NavDeck wait for the IDE?
3. What happens to a network folder that never answers?
4. Where do the notice texts come from?
5. Why may `_CheckJob.run` emit a signal but not change a tile?

<details><summary>Answers</summary>

1. With a list and no shell, every argument reaches the program exactly as it is, so spaces, `&` or other characters in a folder path can't split the command or run something else.
2. Because it uses `Popen`, which returns as soon as the program has started. Waiting (`subprocess.run`) would freeze NavDeck until the IDE was closed.
3. Its check runs in a daemon thread. After the shared 2-second deadline the folder has no answer, so it counts as missing; the thread is left behind and can't keep NavDeck running.
4. From `docs/product_design_system.md` §9. `choose_ide` returns only a key (like `n_saved_ide_missing`); the panel turns it into the sentence.
5. It runs on a background thread, and Qt widgets may only be changed on the main thread. A signal is safe: Qt delivers it on the main thread, where the panel's slot updates the tiles.

</details>

---

### C4 — Platform layer skeleton and theme

#### 1. What we built
Two foundations. The **platform layer** (`platform_support/`) is a small folder that hides Windows from the rest of the app: everyone calls `platform.detect_ides()` and never touches the registry themselves. The **theme** (`theme.py`) turns Windows' current look into named colours and a Qt style sheet, and makes sure white text is always readable on your accent colour.

(In C4 the Windows functions were only placeholders. W1–W3 filled them in; the code below is the finished version.)

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `platform_support/base.py` | The **contract**: the names, inputs and meaning of the 7 functions every platform must have. Documentation that a test can check. | `test_platform_contract.py` compares both modules with it. |
| `platform_support/windows.py` | The real Windows versions. The only file allowed to import `winreg` and `ctypes`. | Chosen on Windows. |
| `platform_support/unsupported.py` | Safe answers for any other system: "no IDEs", "hotkey not available". | Chosen everywhere else. |
| `platform_support/__init__.py` | Picks one of the two and offers its functions. | Everyone writes `from navdeck import platform_support as platform`. |
| `src/navdeck/theme.py` | Colours per mode, sizes, contrast maths, `build_theme()`, `style_sheet()`. | Gets an `Appearance` (C1) from the platform; the panel and tray use the result. |
| `tests/conftest.py` | `FakePlatform` and the `fake_platform` / `data_folder` fixtures. | Every later UI test. |

#### 3. Key code walkthrough

**a) Choosing the platform once** (`platform_support/__init__.py`)
```python
if sys.platform == "win32":
    from navdeck.platform_support import windows as _chosen
else:
    from navdeck.platform_support import unsupported as _chosen

detect_ides = _chosen.detect_ides
```
- An `import` is a normal statement in Python, so it can sit inside an `if`. On a Mac, `windows.py` is never loaded, so its `import winreg` can't fail.
- `sys.platform` is `"win32"` on all Windows versions, also 64-bit (`process.platform` in Node, with the same value).
- A module is an object, and its functions are values. `detect_ides = _chosen.detect_ides` gives the package its own name for the chosen function, like `export const detectIdes = chosen.detectIdes`.

**b) Is white text readable on this colour?** (`theme.py`)
```python
def darken_until_readable(accent: str, opacity: float = 1.0) -> str:
    red, green, blue = _to_rgb(accent)
    while contrast_ratio(WHITE, show_through(_to_hex((red, green, blue)), opacity, WHITE)) < (
        MIN_CONTRAST
    ):
        red = int(red * DARKEN_STEP)
        ...
    return _to_hex((red, green, blue))
```
- `contrast_ratio` gives 1 (same colour) to 21 (black on white). Accessibility rules ask for at least 4.5 for normal text.
- The loop makes the colour 5% darker until it passes. Mustard `#C9A227` has only 2.42 with white text; it becomes `#896E19` with 4.87.
- `show_through` asks "what if a white window is behind the slightly see-through panel?" and tests that worst case.
- All three channels shrink by the same factor, so mustard stays mustard, only darker.

**c) Building CSS as text** (`style_sheet`)
```python
return f"""
QLineEdit {{
    background: {theme["search_bg"]};
    ...
}}
"""
```
- An **f-string** fills in `{...}`, like a template literal with `${...}`. Triple quotes allow many lines, like backticks.
- CSS needs real `{` and `}`; inside an f-string you write them doubled: `{{` and `}}`.
- Qt style sheets look like CSS, but the selectors are widget types (`QLineEdit`) and object names (`#title`, like an HTML `id`).

**d) A fake Windows for tests** (`conftest.py`)
```python
class FakePlatform:
    def start_hotkey(self, hotkey, on_pressed) -> bool:
        if not self.hotkey_free:
            return False
        self.hotkey = hotkey
        self.on_hotkey = on_pressed
        return True
```
```python
monkeypatch.setattr(platform, "detect_ides", fake_platform.detect_ides)
```
- The fake has the same functions as the contract, with answers the test chooses (`fake_platform.hotkey_free = False`).
- `monkeypatch.setattr` swaps one function for the length of one test and puts the original back afterwards, like `vi.spyOn(...).mockImplementation(...)` with an automatic restore.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| Platform layer | One small folder that knows the operating system; the rest doesn't | an adapter module |
| `sys.platform` | Which system we run on | `process.platform` |
| Conditional import | `import` inside an `if` | dynamic `await import()` |
| Import with a new name | `import x as y` | `import { x as y }` |
| Contract test | A test that both modules have the same functions and inputs | checking two classes against one interface |
| Fake | A stand-in object with chosen answers | a mock |
| `monkeypatch` | Swap something for one test only | `vi.spyOn` / `vi.mock` |
| f-string | `f"{size}px"`; `{{` for a real brace | `` `${size}px` `` |
| Qt style sheet | CSS-like text for widgets | CSS |
| Design tokens | Named colours in a dict: `theme["surface"]` | CSS variables |
| `int(text, 16)` | Read a hexadecimal number: `int("C9", 16)` → 201 | `parseInt("C9", 16)` |
| Contrast ratio | How readable one colour is on another, 1 to 21 | same rule (WCAG) on the web |

#### 5. Why these decisions
- **One folder for Windows code**: if the registry were read all over the app, no test could run without a real Windows setup, and supporting another system would mean editing every file.
- **`unsupported.py` instead of an error**: a missing feature gives a quiet "no", so the app still starts.
- **The fake follows the same contract test**: otherwise the fake could drift away from the real functions and tests would pass while the app is broken.
- **Darken the accent, keep the text white**: Windows does the same for Start and its flyouts, so NavDeck matches them, and one text colour works for every accent.
- **Colours only in `theme.py`**: when Windows' look changes, building one new dict recolours the whole app (W3).

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_platform_contract.py tests/test_theme.py
```
```powershell
python
```
```python
from navdeck import platform_support as platform

platform.get_appearance()

from navdeck.theme import contrast_ratio, darken_until_readable

contrast_ratio("#FFFFFF", "#000000")
contrast_ratio("#FFFFFF", "#C9A227")
darken_until_readable("#C9A227")
exit()
```
You see your own Windows settings (`accent=None` is normal: the app takes the accent from Qt), then `21.0`, about `2.42`, and `'#896E19'`.

**Exercise:** try `darken_until_readable` with your favourite bright colour, then check the result with `contrast_ratio("#FFFFFF", ...)`. It must be at least 4.5. Which colours come back unchanged?

#### 7. Check yourself
1. Why may only `windows.py` import `winreg`?
2. What does `unsupported.py` give the app on a non-Windows system?
3. How does a test replace the platform?
4. Why darken the accent instead of changing the text colour?

<details><summary>Answers</summary>

1. `winreg` exists only on Windows. Keeping it in one file means the rest can be loaded and tested anywhere, and everything about Windows is in one place.
2. Safe answers: no IDEs, a light solid look, "no" to the hotkey and the blur. The app starts instead of crashing.
3. With a `FakePlatform` object that has the same functions, put in place by `monkeypatch.setattr(platform, "detect_ides", fake_platform.detect_ides)`. pytest restores the original after the test.
4. Windows' own Start and flyouts do it, so NavDeck looks like part of Windows. White text and icons then work on every accent colour, by one simple rule.

</details>

---

### C5 — The panel and the tile grid

#### 1. What we built
The first real screen: the panel with a header, a search box and the seamless 3-column grid of square tiles. It filters while you type, shows a message when there is nothing to show, and works with the arrow keys.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/panel.py` | The `Panel` window: header, `SearchBox`, grid, empty state, "no results". Later stages add much more here. | Reads projects from the store; receives the grid's signals. |
| `src/navdeck/tile_grid.py` | `Tile` (one project, paints itself) and `TileGrid` (places tiles, keyboard highlight, scrolling), plus icon helpers. | Colours and sizes from `theme.py`. Announces what the user did; decides nothing. |
| `assets/icons/*.svg` | Microsoft's Fluent icons (MIT licence), one colour-free file each. | `colored_icon()` paints them in a theme colour. |
| `tests/test_panel.py` | Tiles match the store, search, arrow keys, Esc. | Runs offscreen. |

If you think in React: `Panel` is the parent component, `Tile` the child. Data goes down (`show_projects(projects)`), events come up (signals). There is no virtual DOM: you create widgets and change them yourself.

#### 3. Key code walkthrough

**a) A layout places the widgets** (`panel.py`)
```python
content_layout = QVBoxLayout()
content_layout.setSpacing(SIZES["gap_section"])
content_layout.addWidget(self._build_header())
content_layout.addWidget(self.search)
content_layout.addWidget(self.grid)
```
- `QVBoxLayout` stacks widgets top to bottom (`flex-direction: column`); `QHBoxLayout` is a row; `addStretch()` is an empty flexible gap (`flex: 1`), used in the header to push the buttons to the right.
- `self.grid` in a method means "keep it on the object", so other methods can reach it later.

**b) Signals and slots** (`tile_grid.py`, `panel.py`)
```python
class Tile(QWidget):
    clicked = Signal(str)  # the project's id
    ...
    self.clicked.emit(self.project.id)
```
```python
self.search.textChanged.connect(self.refresh)
self.grid.open_requested.connect(self.open_project)
```
- A **signal** is an event a widget sends; a **slot** is the function connected to it. `connect` is `addEventListener`, `emit` is `dispatchEvent`.
- `Signal(str)` says what travels with it: here one text, the project id. (You met signals in C3; here they connect the whole UI.)
- Note `self.refresh`, without `()`: you hand over the function itself, exactly like `onClick={refresh}`.

**c) From a list to rows and columns** (`show_projects`)
```python
for index, project in enumerate(projects):
    tile = Tile(project, self.theme)
    grid.addWidget(tile, index // columns, index % columns)
...
rows = -(-len(projects) // columns)  # rounds up: 7 tiles -> 3 rows
```
- `enumerate` gives position and item together, like `projects.forEach((project, index) => …)`.
- `//` divides and rounds down: the row. `%` is the remainder: the column. Index 7 (the eighth tile) → row 2, column 1, counting from 0.
- `//` always rounds *down*, also below zero, so negating twice rounds *up*: `Math.ceil(n / columns)`.

**d) A tile paints itself** (`paintEvent`)
```python
painter.fillRect(0, 0, width, hairline, line)  # top
painter.fillRect(0, 0, hairline, height, line)  # left
if self.draw_right:
    painter.fillRect(width - hairline, 0, hairline, height, line)
if self.draw_bottom:
    painter.fillRect(0, height - hairline, width, hairline, line)
```
- Qt calls `paintEvent` when the tile must be drawn, and `QPainter` works like a canvas `ctx` with `fillRect`. You never call it yourself; you call `self.update()`, which means "please repaint me soon".
- Every tile draws only its top and left line. Right and bottom are drawn only where there is no neighbour. So lines are never doubled, and empty cells in the last row have no border.

**e) Handling a key** (`TileGrid.keyPressEvent`)
```python
if key in steps and self.tiles:
    self.flip_back()
    self._move(steps[key])
...
else:
    event.ignore()  # e.g. Esc: the panel handles it
```
- Qt calls methods with fixed names for events: `keyPressEvent`, `enterEvent`, `mousePressEvent`. You **override** them in your class.
- The key goes to the widget that has the **focus**. `event.ignore()` passes it to the parent, like an event bubbling up in the DOM.
- `steps` is a dict: left −1, right +1, up −3, down +3. One table instead of four `if`s.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| `QWidget` | The base of everything visible | an element / component |
| Inheritance: `class Tile(QWidget)` | Our class is a widget plus our own behaviour | `class Tile extends HTMLElement` |
| `QVBoxLayout`, `QHBoxLayout`, `QGridLayout` | Place children automatically | flex column, flex row, CSS grid |
| `QLabel`, `QLineEdit`, `QToolButton`, `QScrollArea` | Text, text input, icon button, scrolling area | `<span>`, `<input>`, `<button>`, `overflow: auto` |
| Signal / slot / `connect` / `emit` | Events between objects | `dispatchEvent` / `addEventListener` |
| Event methods (`keyPressEvent`, …) | Qt calls them; you override them | `onKeyDown` |
| `event.ignore()` | Let the parent handle it | bubbling |
| Focus | Which widget gets the keys | same |
| `paintEvent` + `QPainter`, `update()` | Draw yourself; ask for a redraw | canvas `ctx`; `requestAnimationFrame` |
| `setObjectName("title")` | A name for style rules (`#title`) | `id="title"` |
| `enumerate` | Position and item in a loop | `forEach((x, i) => …)` |
| `//` and `%` | Whole division and remainder | `Math.floor(a / b)` and `%` |
| `QPixmapCache` | Keep drawn pictures and reuse them | memoising |

#### 5. Why these decisions
- **The grid only announces, the panel decides**: the grid needs no store and no IDE code, so it stays simple and easy to test.
- **Three widgets shown or hidden, not a `QStackedWidget`**: a `QStackedWidget` is a box of pages that shows one at a time (like tabs without the tab bar), but it is always as tall as its tallest page. The panel's height must follow the grid.
- **One SVG per icon, coloured when drawn**: the same file works on accent, dark, light and High Contrast.
- **Names cut with "…" and a tooltip**: a long name must never make one tile wider than the others.
- **Old tiles go with `deleteLater()`**: a tile may still be handling its own click while the grid is redrawn; deleting it at once could crash.

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_panel.py
```
```powershell
python -m navdeck
```
The panel is in the tray (click the icon, or press Ctrl+Alt+P). If the installed NavDeck is running, quit it first from its tray menu; only one copy runs at a time. Type a letter, press ↓, then move with the arrows. Press Esc twice and watch: first the search clears, then the panel hides.

**Exercise:** in `theme.py`, change `"tile_height": 84` to `110`, quit NavDeck from the tray and start it again. Everything still fits together, because the size lives in one place. `pytest` still passes too, since the tests read the same `SIZES`. Undo with `git restore .`.

#### 7. Check yourself
1. What is a signal and what is a slot?
2. How does the grid avoid borders on empty cells?
3. What does `QStackedWidget` do, and why doesn't NavDeck use it?
4. Where do tile colours come from?
5. Why `connect(self.refresh)` and not `connect(self.refresh())`?

<details><summary>Answers</summary>

1. A signal is an event an object sends (`clicked.emit(id)`); a slot is a function connected to it (`clicked.connect(handler)`) that runs when it is sent.
2. Lines belong to tiles, not to cells: each tile paints its top and left line, and its right or bottom line only where no tile sits next to it. An empty cell has no tile, so nothing paints there.
3. It holds several pages and shows one. It is always as tall as its tallest page, but the panel must be exactly as tall as what it shows, so NavDeck shows one widget and hides the others.
4. From the theme dict built by `theme.build_theme()`: the tile reads tokens such as `theme["hairline"]`. Label pill colours are in `LABEL_COLORS`.
5. Without `()` you pass the function, to be called later. With `()` you would call it now and pass its result (`None`).

</details>

---

### C6 — Managing projects in the panel

#### 1. What we built
Everything you do *to* projects: add them (+ button, or drag folders in), pin, label, and remove with a 5-second Undo. Plus the right-click menu and the small message strip next to the panel. Each change is saved at once.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/panel.py` | `ask_for_folder`, `add_folders`, `dropEvent`, `_toggle_pin`, `_set_label`, `remove_project`, `undo_remove`, and the `MessagePopup` class. | Calls the store, then `refresh()`. |
| `src/navdeck/tile_grid.py` | `build_menu()` and the pin icon; sends `pin_toggled`, `label_chosen`, `remove_requested`. | The panel listens. |
| `src/navdeck/project_store.py` | Already had every rule since C2; nothing new was needed. | — |

#### 3. Key code walkthrough

**a) Change the store, then redraw** (`panel.py`)
```python
def _toggle_pin(self, project_id: str) -> None:
    project = self._project(project_id)
    if project is not None:
        self.store.set_pinned(project_id, not project.pinned)
        self.refresh()
```
- This is NavDeck's version of React state: change the data, then draw everything again from the data. The panel never moves a tile by hand.
- Compare: `setState(...)` → render. Here: `store.set_pinned(...)` → `refresh()`.

**b) Undo with a timer** (`remove_project`, `undo_remove`)
```python
removed = self.store.remove_project(project_id)
...
self.removed_project = removed
self.undo_timer.start()
```
```python
self.store.restore_project(self.removed_project)
```
- The store hands back the whole `Project` object it removed. The panel keeps it for 5 seconds. Undo puts the same object back, so id, pin, label and saved IDE are all still there.
- `undo_timer` is a **single-shot** `QTimer` (`setTimeout`). Calling `start()` again restarts the 5 seconds (`clearTimeout` + `setTimeout`).

**c) Dropping folders** (`dropEvent`)
```python
paths = [url.toLocalFile() for url in event.mimeData().urls()]
folders = [path for path in paths if path and os.path.isdir(path)]
if folders:
    self.add_folders(folders)
if len(folders) < len(paths):  # at least one thing was not a folder
    self.message.show_message(COPY["msg_drop_file"])
```
- `event.mimeData()` is the browser's `event.dataTransfer`. Before a drop, `dragEnterEvent` must accept the drag (like `preventDefault()` in `dragover`).
- The second comprehension has an `if`: that is `.filter(...)`.

**d) A menu item** (`tile_grid.py`)
```python
action = self._add_item(menu, MENU_COPY["menu_pin"], "pin")
action.triggered.connect(lambda: self.pin_toggled.emit(project.id))
```
- A `QMenu` contains `QAction`s. `triggered` is sent when the item is chosen, with mouse or keyboard.
- `lambda: ...` is `() => ...`; it remembers `project` from the surrounding method (a closure).

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| Single source of truth | The store has the data; the UI is redrawn from it | React state / Redux |
| `QFileDialog.getExistingDirectory` | Windows' folder picker; `""` if cancelled | `showDirectoryPicker()` |
| `dragEnterEvent`, `dropEvent`, `mimeData()` | Drag-and-drop | `dragover`, `drop`, `dataTransfer` |
| `QMenu`, `QAction`, submenu | Right-click menu and its items | `contextmenu` with your own menu |
| `QTimer` (single shot) | Run something once, later | `setTimeout` |
| Comprehension with `if` | `[x for x in items if ok(x)]` | `items.filter(ok)` |
| `text.format(name=…)` | Fill a stored text: `"{name} removed"` | a template function |
| `Qt.WindowType.Tool` | A small helper window that belongs to another window | a pop-over |

#### 5. Why these decisions
- **Always refresh from the store**: if the tile and the file were changed separately, one mistake would make the screen show something that isn't saved.
- **Remove at once with Undo, no "Are you sure?"**: faster, and a mistake is still harmless. Your folder on disk is never touched.
- **Only the latest removal can be undone**: one bar and one timer keep it simple.
- **Adding clears the search**: otherwise the new tile could be hidden by the filter and you'd think adding failed.
- **Texts live in one `COPY` dict**: wording can change without searching through code.

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
python -m navdeck
```
Drag a folder from File Explorer into the panel, then drag the same folder again: "… is already in NavDeck". Drag a file: "Drop a folder, not a file". Remove a project and click **Undo** within 5 seconds.

**Exercise:** in `panel.py`, change `UNDO_MS = 5000` to `1000` and start NavDeck again. Is one second enough to notice your mistake? Undo with `git restore .`.

#### 7. Check yourself
1. Why does the UI ask the store and then refresh instead of changing tiles directly?
2. How does Undo get everything back?
3. What happens if you drop a file?
4. What happens to the Undo timer when you remove a second project after 3 seconds?

<details><summary>Answers</summary>

1. The store is the single source of truth. Redrawing from it means the screen always shows exactly what is saved, in the right order.
2. `store.remove_project` returns the removed `Project` object. The panel keeps it, and `restore_project` puts that same object back with its id, pin, label and saved IDE.
3. Nothing is added, and the message "Drop a folder, not a file" shows. In a mixed drop the folders are still added.
4. `start()` on the running timer starts 5 new seconds, and `removed_project` is now the second project. The first removal can no longer be undone.

</details>

---

### C7 — Opening projects, IDE menus and missing folders

#### 1. What we built
The heart of NavDeck: click a tile and the project opens in its IDE, in a new window. Plus *Open with ▸*, *Always open with ▸*, *Browse for IDE…*, and what happens when a folder is gone: the tile is dimmed, and a click flips it over to *Locate folder…* and *Remove*.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/panel.py` | `open_project` runs the whole open flow; `check_folders`, `_folder_is_there`, `locate_folder`. | Calls `ide_launcher` (C3), `folder_check` (C3) and the store (C2). |
| `src/navdeck/tile_grid.py` | `FlipSide` (the two buttons), `Tile.set_flipped` (the animation), the IDE submenus. | Sends `open_requested`, `open_with_requested`, `saved_ide_chosen`, `locate_requested`. |
| `src/navdeck/theme.py` | `MOTION`: how long things move. | Used by every animation. |

The open flow: click → `open_requested(id)` → folder still there? → `choose_ide` → `launch` → notification text.

#### 3. Key code walkthrough

**a) The open flow** (`panel.py`)
```python
project = self._project(project_id)
if project is None or not self._folder_is_there(project):
    return
notice = None
if ide is None:
    ide, notice = self._choose_ide(project)
    if notice is not None:  # an IDE wasn't found: look again (R12), then choose again
        self.detected_ides = platform.detect_ides()
        ide, notice = self._choose_ide(project)
if ide is None:
    self.notify.emit(COPY["n_no_ide"])
elif not ide_launcher.launch(ide, project.path):
    self.notify.emit(COPY["n_launch_failed"].format(name=project.name, ide=ide.name))
else:
    self.notify.emit(self._opened_text(project, ide, notice))
```
- It reads like the rule itself: folder there? which IDE? start it, then say what happened.
- The hard decisions are in C3's pure functions. The panel only calls them in the right order.
- `ide` is filled in when you used *Open with*. Then nothing is chosen and nothing is saved.
- `notify` is a signal: the panel doesn't know that a tray icon shows the text (C8).

**b) The loop trap** (`_add_open_with_menu`)
```python
for ide in ides:
    action.triggered.connect(
        lambda _checked=False, ide=ide: self.open_with_requested.emit(project.id, ide)
    )
```
- A Python lambda looks up `ide` when it **runs**, not when it is made. Without `ide=ide`, every menu item would open the *last* IDE in the list.
- `ide=ide` stores the current value as a default argument. This is the same trap as `var` in an old JavaScript loop; `let` solved it there, `ide=ide` solves it here.
- `_checked` catches a value Qt sends along that we don't need.

**c) The flip** (`Tile`)
```python
self._animation = QVariantAnimation(self)
self._animation.setDuration(MOTION["tile_flip"])
self._animation.setStartValue(0.0)
self._animation.setEndValue(1.0)
self._animation.valueChanged.connect(self._flip_step)
```
```python
self._squash = abs(1 - 2 * progress)
```
- The animation only counts from 0.0 to 1.0 in 200 ms and sends every step. We decide what a step means.
- `abs(1 - 2 * progress)` goes 1 → 0 → 1: the content gets narrow, then wide again. At 0 the front is swapped for the back.
- Only a *picture* of the content is squashed. The tile keeps its size, so the grid and its lines never move.

**d) Checking folders when the panel opens**
```python
def check_folders(self) -> None:
    self.checker.check(self.store.projects)


def _on_folders_checked(self, missing: set) -> None:
    if missing == self.missing_ids:
        return
```
- `check` returns at once; the answer arrives later through the `finished` signal (C3). It is `fetch().then(...)` in Qt style.
- If nothing changed, nothing is redrawn.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| Default argument in a lambda (`ide=ide`) | Keep this loop's value | `let` in a loop |
| `QVariantAnimation` | Counts from a start to an end value over time | `requestAnimationFrame` with a timer |
| Easing curve | The speed over time: soft start, soft end | `ease-in-out` |
| `QGraphicsOpacityEffect` | Makes a widget see-through | `opacity: 0.55` |
| Event filter | See events of other widgets too: a click elsewhere flips the tile back | a listener on `document` |
| `QFileIconProvider` | The icon inside an `.exe` | — |
| Optional parameter | `ide: IdeInfo \| None = None` | `ide = null` |
| `set.add` / `set.discard` | Put in / take out; `discard` never fails | `Set.add` / `Set.delete` |

#### 5. Why these decisions
- **Check the folder again on click**: the check at opening may be minutes old. Opening a folder that is gone would start an IDE with an error or an empty window.
- **Look for IDEs again before giving up**: you may have installed or updated an IDE while NavDeck was running.
- **Always tell the user about a fallback**: opening in another IDE without a word would look like a bug.
- **The tile flips in place**: a dialog would be heavier, and moving the tile away under your mouse would be confusing.
- **A double-click opens once**: many people double-click by habit.

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
python -m navdeck
```
Make an empty folder, for example `D:\practice-folder`, and add it to NavDeck. Rename the folder in File Explorer, then click its tile: it flips. Choose **Locate folder…** and pick the renamed folder: the tile is normal again and keeps its old name.

**Exercise:** in a `python` prompt, see the loop trap yourself:
```python
wrong = [lambda: n for n in range(3)]
right = [lambda n=n: n for n in range(3)]
[f() for f in wrong]
[f() for f in right]
exit()
```
You see `[2, 2, 2]` and `[0, 1, 2]`.

#### 7. Check yourself
1. Why re-check the folder on click?
2. How does the flip keep the tile size?
3. Which module decides the fallback IDE?
4. What would *Open with ▸ PyCharm* do if the lambda had no `ide=ide`?

<details><summary>Answers</summary>

1. The last check ran when the panel opened. The folder may have been moved, deleted or unplugged since then.
2. The tile widget is never resized. While flipping, it draws a picture of its content narrower and wider, centred inside the same tile.
3. `ide_launcher.choose_ide()`. The panel only calls it and shows the notice.
4. It would open the last IDE in the list, because every lambda would look up `ide` after the loop had ended.

</details>

---

### C8 — Tray, positioning, motion, single copy, notifications

#### 1. What we built
NavDeck became a real tray app: an icon by the clock with a menu, a frameless panel that slides out at the tray corner and stays on top, notifications, a log file, and only one running copy.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/tray.py` | The tray icon, its menu, tooltip and notifications. Decides nothing; sends signals. | `app.py` connects its signals to the panel. |
| `src/navdeck/app.py` | `main()`: single copy → logging → load data → build tray and panel → connect everything → event loop. | Connects every module; the only place that knows them all. |
| `src/navdeck/panel.py` | `panel_position()`, `show_panel()`, `hide_panel()`, `show_or_hide()`, `toggle()`. | Called by tray clicks and (W2) the hotkey. |
| `src/navdeck/tile_grid.py` | `Glide`: a number that moves smoothly and can turn round. | Used by the panel, the message strip, the Undo bar and tiles. |

#### 3. Key code walkthrough

**a) Wiring** (`app.py`)
```python
panel.notify.connect(tray.notify)
tray.clicked.connect(panel.show_or_hide)
tray.settings_requested.connect(panel.show_settings)
tray.quit_requested.connect(app.quit)
```
- The tray doesn't know the panel and the panel doesn't know the tray. `app.py` introduces them, like a top-level `App.jsx` that passes callbacks to its children.

**b) Where is the taskbar?** (`panel.py`)
```python
def taskbar_edge(screen: QRect, available: QRect) -> str:
    if available.top() > screen.top():
        return "top"
    if available.left() > screen.left():
        return "left"
    if available.right() < screen.right():
        return "right"
    return "bottom"
```
- Qt gives two rectangles: the whole screen, and the part that is free. The side where something is missing is the taskbar's side.
- It is a pure function: numbers in, answer out. Tests can try all four edges without moving a real taskbar.

**c) Only one NavDeck** (`claim_single_copy`)
```python
lock = QLockFile(str(Path(tempfile.gettempdir()) / f"{name}.lock"))
if not lock.tryLock(0):  # 0 = don't wait
    socket = QLocalSocket()
    socket.connectToServer(name)
    socket.waitForConnected(CONNECT_MS)
    return None
server = QLocalServer()
server.listen(name)
return lock, server
```
- The first copy gets the lock and opens a small local server (inside your PC only, no network port).
- A second copy can't get the lock. It connects to that server and quits. The connection itself is the message "show your panel".

**d) An animation that can turn round** (`Glide.go`)
```python
self.stop()
...
self.setStartValue(float(self.position))
self.setEndValue(float(target))
self.start()
```
- `position` always holds where the panel is *now*. If you hide it halfway through sliding in, the new animation starts from there, so nothing jumps.

**e) Staying alive and noting errors** (`main`)
```python
app.setQuitOnLastWindowClosed(False)
sys.excepthook = _log_unexpected_error
```
- Qt normally quits when the last window closes. For a tray app that would be wrong.
- `sys.excepthook` is called for every error nobody caught, like `window.onerror`. We write it to `navdeck.log` and carry on.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| `QSystemTrayIcon`, `showMessage` | Tray icon and notifications | Electron's `Tray` and `Notification` |
| Window flags (`Tool \| Frameless… \| StaysOnTop…`) | Options combined with `\|` (bit flags) | options in Electron's `BrowserWindow` |
| `QScreen.geometry` / `availableGeometry` | The screen / the screen without the taskbar | `screen.width` / `screen.availWidth` |
| `QLockFile` | A file only one program can hold | a lock file |
| `QLocalServer`, `QLocalSocket` | Two programs on one PC talk to each other | Node's `net` over a named pipe |
| `sys.excepthook` | Called for uncaught errors | `window.onerror` / `process.on("uncaughtException")` |
| `RotatingFileHandler` | A log file that starts anew at 1 MB | a rotating logger |
| Wiring / composition root | One place builds and connects everything | `App.jsx` / `server.js` |

#### 5. Why these decisions
- **Closing only hides**: a launcher must be ready at all times. *Quit NavDeck* in the tray menu is the one way out.
- **The panel stays open after opening a project**: you often open several in a row.
- **A lock *and* a server**: on Windows two copies started at the same moment could both open the server. The lock decides who is first.
- **A tray click and the hotkey behave a little differently** (`show_or_hide` and `toggle`): clicking the tray takes the focus away from the panel, so "is it in front?" can only be asked for the hotkey.
- **`setWindowOpacity` and a 12 px slide, 200 ms**: enough to see where the panel comes from, short enough to feel instant. With Windows' animations off it simply appears.

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_tray_panel.py
```
```powershell
python -m navdeck
```
Leave it running, open a second PowerShell window in the same folder, activate `.venv` there too, and run `python -m navdeck` again. The second one ends at once and the panel opens. Then look at the log:
```powershell
Get-Content dev-data\navdeck.log -Tail 5
```
Quit NavDeck from its tray menu.

**Exercise:** in a `python` prompt, place the panel for a taskbar on the left:
```python
from PySide6.QtCore import QRect, QSize
from navdeck.panel import panel_position

panel_position(QRect(0, 0, 1920, 1080), QRect(40, 0, 1880, 1080), QSize(420, 500))
exit()
```
Predict first: 8 px from the taskbar, 8 px from the bottom. The answer is `QPoint(48, 572)`.

#### 7. Check yourself
1. How does NavDeck know where the taskbar is?
2. Why doesn't closing the panel quit the app?
3. What happens when you start NavDeck twice?
4. Why does `Glide` remember its `position`?

<details><summary>Answers</summary>

1. It compares the whole screen (`geometry`) with the free part (`availableGeometry`). The side that is cut off is the taskbar's.
2. `setQuitOnLastWindowClosed(False)` turns Qt's normal rule off, and closing (Alt+F4) or × only hides the panel. The app ends with *Quit NavDeck*.
3. The second copy can't get the lock file. It connects to the first copy's local server, which opens its panel, and then the second copy ends.
4. So an interrupted animation continues from where it is. Otherwise the panel would jump to the start or the end.

</details>

---

### C9 — IDE picker, Settings and first launch

#### 1. What we built
The two other screens of the panel: the first-launch picker ("Choose your default IDE") and Settings (Start with Windows, default IDE, hotkey recorder, reset). And the first-launch flow around them.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/ide_picker_view.py` | Radio buttons, *Browse*, *Continue* / *Skip for now*. Sends `finished(ide id or None)`. | The panel saves the choice. |
| `src/navdeck/settings_view.py` | The settings rows, `HotkeyRecorder`, `DropdownButton` and its list. | Saves through the store; asks the app for anything about Windows. |
| `src/navdeck/panel.py` | `_show_screen()` switches between "project", "settings" and "picker". | Header, title and buttons change with it. |
| `src/navdeck/app.py` | Starts the first launch when `load()` says so. | `loaded.first_launch` (C2). |

#### 3. Key code walkthrough

**a) Switching screens** (`panel.py`)
```python
self.current_screen = name
self.title_label.setText(SCREEN_TITLES[name])
self.back_button.setVisible(name == "settings")
self.search.setVisible(name == "project")
self.settings_view.setVisible(name == "settings")
self.picker.setVisible(name == "picker")
```
- One text says which screen is on, and every part is shown or hidden from it: `{screen === "settings" && <Settings />}`. There is no router.

**b) Recording a shortcut** (`HotkeyRecorder`)
```python
if not self.recording:
    super().keyPressEvent(event)
elif event.key() == Qt.Key.Key_Escape:
    self._stop()
elif event.key() not in MODIFIER_KEYS and event.key() != Qt.Key.Key_unknown:
    self._stop()
    self.recorded.emit(shortcut_text(event.modifiers(), event.key()))
```
- Not recording: do what a button normally does. `super()` means "the version of my parent class".
- Pressing Ctrl alone is not a shortcut yet, so modifier keys are ignored until a real key follows.
- The recorder only reports text. Whether it is allowed is decided by C1's `parse_hotkey`.

**c) Three steps before a hotkey is saved** (`_hotkey_recorded`)
```python
parsed = parse_hotkey(text)
if parsed is None:
    self._say_hotkey(COPY["set_hotkey_invalid"])
    return
hotkey = format_hotkey(*parsed)
if not self.change_hotkey(hotkey):  # the old hotkey stays
    self._say_hotkey(COPY["set_hotkey_taken"])
    return
self.store.set_hotkey(hotkey)
```
- Allowed? Free in Windows? Only then save.
- `format_hotkey(*parsed)`: the `*` spreads the tuple into separate arguments, like `formatHotkey(...parsed)`.
- `self.change_hotkey` is a function the app handed in, like a prop `onChangeHotkey`. The screen knows nothing about Windows.

**d) Setting a control without "the user did it"** (`refresh`)
```python
self.toggle.blockSignals(True)
self.toggle.setChecked(self.store.settings.start_with_windows)
self.toggle.blockSignals(False)
```
- `setChecked` sends the same signal as a click. While only *showing* the saved value, signals are turned off, or showing the screen would count as a change.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| Screen switching by one value | Show and hide parts from `current_screen` | conditional rendering |
| `QRadioButton`, checkable `QPushButton` | Choose one; on/off | `<input type="radio">`, a toggle button |
| `QMenu` with `QWidgetAction` | A menu whose rows are your own widgets | a custom dropdown |
| `Callable[[str], bool]` | Type hint: a function that takes a text and returns yes/no | `(text: string) => boolean` |
| Function passed in ("hook") | The app decides what really happens | a callback prop |
| `*args` in a call | Spread a tuple or list | `f(...args)` |
| `super().method()` | The parent class's version | `super.method()` |
| `blockSignals` | Change a control silently | setting `.value` (no event) |
| `QKeySequence(key).toString()` | A key's name: "P", "F5" | `event.key` |

#### 5. Why these decisions
- **"First launch" means "no data file"**: no extra flag that could be wrong. *Continue* or *Skip* saves for the first time, which creates the file.
- **Settings asks through a hook**: the screen can be tested without registering a real hotkey.
- **Reset keeps projects and custom IDEs**: the button says "settings". Losing your project list would be a nasty surprise.
- **No Save button**: every change applies at once, like in Windows' own Settings.
- **Own dropdown instead of Qt's `QComboBox`**: a combo box can't hold a × for each item.

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_first_launch.py tests/test_settings.py
```
```powershell
python -m navdeck
```
Open Settings (the gear), click the hotkey button and press only `P`: "Use Ctrl or Alt with one letter, number or F-key." and nothing changes. Click it again and press Esc: recording stops.

**Exercise:** in `test_settings.py`, read `test_an_invalid_shortcut_is_refused_and_the_old_hotkey_stays`. Which line proves that Windows was never asked? (`assert hook.asked == []`.) Then read the next test, where the fake hook says "no" (`hook.free = False`): what must stay the same?

#### 7. Check yourself
1. What marks a "first launch"?
2. Why does Reset keep projects?
3. How is an invalid shortcut rejected?
4. Why does `refresh()` block the toggle's signals?

<details><summary>Answers</summary>

1. There is no usable `navdeck.json`: the file is missing, or it was broken and has been kept aside. `store.load()` reports it as `first_launch=True`.
2. "Reset all settings" is about the three settings only. Projects are your data, and rebuilding the list would be a lot of work.
3. The recorder sends the text, `parse_hotkey` returns `None`, the line under the recorder explains what is allowed, and nothing is registered or saved.
4. Setting the toggle in code sends the same signal as a click. Without blocking, opening Settings would save and write to Windows although you changed nothing.

</details>

---

### W1 — Windows IDE detection

#### 1. What we built
NavDeck finds your IDEs by itself: VS Code, Cursor, IntelliJ IDEA, PyCharm and Android Studio, every installed version. It reads Windows' own list of installed programs and looks in the usual folders.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `platform_support/windows.py` | `detect_ides()`: **reads** the registry, the known folders and `product-info.json`. | Called by `app.py` at start and by the panel when an IDE isn't found. |
| `src/navdeck/ide_launcher.py` | **Understands** what was read: `exe_from_uninstall_entry`, `make_detected_ide`, `remove_duplicates`. | Pure functions, tested with sample text. |
| `tests/test_ide_launcher.py` | Feeds in entries like the ones real PCs have. | Needs no registry. |

The **registry** is Windows' built-in settings database. It is a tree: *keys* are like folders, *values* are like files in them. `HKCU` (current user) and `HKLM` (whole computer) are two of its top folders. You can look at it with `regedit` (look only: a wrong change there can break programs).

#### 3. Key code walkthrough

**a) Walking through the list** (`windows.py`)
```python
for hive, view in _UNINSTALL_PLACES:
    try:
        uninstall = winreg.OpenKey(hive, _UNINSTALL_KEY, 0, winreg.KEY_READ | view)
    except OSError:  # this list doesn't exist on this PC
        continue
    with uninstall:
        for index in range(winreg.QueryInfoKey(uninstall)[0]):  # [0] = number of sub-keys
            sub_key = winreg.EnumKey(uninstall, index)
```
(In the file, the inner part has its own `try/except` too, for one unreadable entry.)
- Four places are read: for you or for everyone, each in the 64-bit and the 32-bit view.
- `winreg` works like files: open, read, close. `with` closes the key.
- `range(n)` counts 0 to n − 1, like `for (let i = 0; i < n; i++)`.

**b) Turning text into an IDE** (`ide_launcher.py`)
```python
icon = re.sub(r",\s*-?\d+$", "", display_icon.strip()).strip('"')  # drop ",0" and quotes
if PureWindowsPath(icon).name.lower() in _KINDS_BY_EXE:
    return icon
```
- Windows stores the icon as `"C:\...\Code.exe,0"`. The **regular expression** removes the `,0` at the end: a comma, maybe spaces, maybe a minus, digits, end of text.
- What remains is usually the program itself. Its file name tells which IDE it is: `code.exe` → VS Code.

**c) Searching folders with a pattern** (`windows.py`)
```python
os.path.join(program_files, "JetBrains", "*", "bin", "*64.exe")
...
for exe in glob.glob(pattern):
```
- `*` means "anything", as in `.gitignore`. It finds every JetBrains IDE and version.

**d) The same IDE found three times** (`remove_duplicates`)
```python
unique: dict[str, IdeInfo] = {}
for ide in sorted(ides, key=_version_key, reverse=True):
    unique.setdefault(ide.id, ide)  # the first (newest) one stays
return list(unique.values())
```
- `setdefault` stores a value only if the key isn't there yet. With the newest version first, the newest one wins.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| Registry, key, value | Windows' settings database | — (like one big nested JSON object) |
| `winreg` | Python's module to read and write it | an npm package would be needed |
| HKCU / HKLM | Settings for you / for the whole PC | user config / system config |
| 32- and 64-bit views | Two separate lists for old and new programs | — |
| `re.sub`, `re.search`, `re.fullmatch` | Replace / find / match the whole text | `replace`, `match`, `^…$` |
| `glob` | Find files by pattern | `glob` / `fast-glob` |
| `dict.setdefault` | Store only if missing | `obj[key] ??= value` |
| `next((x for x in items if …), "")` | First match, or a default | `items.find(…) ?? ""` |
| `PureWindowsPath` | Works with a Windows path as text, on any system | `path.win32` |

#### 5. Why these decisions
- **Reading and understanding are separate**: reading works only on a real Windows PC; understanding is plain text work, tested with samples from any PC.
- **Every `.exe` must exist**: Windows' list often keeps entries of removed or updated programs.
- **Version numbers in JetBrains names, not for VS Code**: JetBrains IDEs can be installed side by side; VS Code updates itself, so there is only one.
- **Skip an unreadable entry, keep going**: one strange program must not hide all your IDEs.

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
python
```
```python
from navdeck import platform_support as platform

for ide in platform.detect_ides():
    print(ide.name, "|", ide.exe_path)
```
Press Enter once more on an empty line to run the loop: you see your own IDEs. Then the "understanding" part with made-up text:
```python
from navdeck.ide_launcher import make_detected_ide

make_detected_ide(r"C:\JB\PyCharm\bin\pycharm64.exe", "PyCharm Community Edition 2025.1", "")
exit()
```
The name is `PyCharm Community 2025.1`, although no such file exists.

**Exercise:** what does `make_detected_ide(r"C:\Apps\notepad++.exe", "Notepad++", "8")` give back, and which line decides it?

#### 7. Check yourself
1. Why check both HKCU and HKLM?
2. Why must the `.exe` exist?
3. Which part of W1 can be tested without the real registry?
4. What does `*64.exe` find?

<details><summary>Answers</summary>

1. A program can be installed only for you (listed in HKCU) or for everyone (HKLM). VS Code, for example, offers both.
2. Old entries stay in Windows' list after an update or a removal. Without the check NavDeck would offer an IDE it can't start.
3. Everything in `ide_launcher.py`: finding the exe in an entry, making the name and version, removing duplicates. It only needs text.
4. Every file whose name ends in `64.exe`, such as `idea64.exe` and `pycharm64.exe`.

(Exercise: `None`. `notepad++.exe` isn't in `_KINDS_BY_EXE`, so `kind is None` returns early. You can still add it with *Browse for IDE…*.)

</details>

---

### W2 — Global hotkey, start with Windows, Explorer

#### 1. What we built
Ctrl+Alt+P opens NavDeck from any program. The installed app starts with Windows if you want, and *Open folder in File Explorer* works.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `platform_support/windows.py` | `start_hotkey`, `stop_hotkey`, `_HotkeyFilter`, `set_start_with_windows`, `open_in_file_manager`. | Calls Windows through `ctypes` and `winreg`. |
| `src/navdeck/hotkey.py` | `windows_codes()`: "Ctrl+Alt+P" → Windows' numbers. | Pure, tested anywhere. |
| `src/navdeck/app.py` | `switch_hotkey()`, `apply_start_with_windows()`. | Links Settings (C9) to Windows. |

#### 3. Key code walkthrough

**a) Calling a Windows function from Python** (`windows.py`)
```python
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
_user32.RegisterHotKey.restype = wintypes.BOOL
```
- `user32.dll` is part of Windows: a library of functions written in C. `ctypes` lets Python call them without an extra package.
- C needs to know the exact type of each number. `argtypes` and `restype` say what goes in and what comes out.

**b) Registering the hotkey**
```python
if not _user32.RegisterHotKey(None, _HOTKEY_ID, modifiers | _MOD_NOREPEAT, key):
    log.warning("hotkey %s is in use (Windows error %d)", hotkey, ctypes.get_last_error())
    return False
_hotkey_filter = _HotkeyFilter(on_pressed)
QCoreApplication.instance().installNativeEventFilter(_hotkey_filter)
```
- `None` means "no window: send it to this program's thread".
- `modifiers | _MOD_NOREPEAT` combines **bit flags**. Ctrl is 2 and Alt is 1, so Ctrl+Alt is 3; each flag is one bit in the same number.
- Windows says 0 (false) when another program already has the shortcut.

**c) Hearing the key press**
```python
def nativeEventFilter(self, event_type, message):
    if event_type == b"windows_generic_MSG":
        msg = wintypes.MSG.from_address(int(message))
        if msg.message == _WM_HOTKEY and msg.wParam == _HOTKEY_ID:
            self.on_pressed()
            return True, 0
    return False, 0
```
- Windows talks to programs with **messages** ("mouse moved", "key pressed", "hotkey 1 pressed"). Qt's event loop already receives them all.
- Our filter looks at each one, like middleware in Express: ours → handle it; not ours → pass it on.
- `b"..."` is **bytes**, not text, because Qt hands it over that way.

**d) Never without a hotkey** (`app.py`)
```python
if platform.start_hotkey(new, on_pressed):
    return True
platform.start_hotkey(old, on_pressed)
return False
```
- `start_hotkey` gives up the old hotkey first. If the new one is taken, the old one is registered again.

**e) Start with Windows**
```python
winreg.SetValueEx(run, _RUN_VALUE, 0, winreg.REG_SZ, f'"{exe_path}"')
```
- Windows starts every program listed in the `Run` key when you sign in. We write one value named "NavDeck", or delete it.
- The quotes keep a path with spaces in one piece.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| `ctypes` | Call C functions in a DLL | Node native addons / `ffi` |
| DLL | A library file of compiled code | a `.node` file |
| Bit flags and `\|` | Several yes/no options in one number | same (`flags \| 4`) |
| Hexadecimal `0x0312` | A number in base 16, as Windows' documentation writes it | same |
| Windows message | A small note from Windows to a program | a DOM event |
| Native event filter | See Windows' messages inside Qt's event loop | middleware |
| `global name` | Let a function change a module-level variable | assigning to a module-level `let` |
| `ord("P")` | A character's number: 80 | `"P".charCodeAt(0)` |
| `bytes` (`b"…"`) | Raw bytes instead of text | `Uint8Array` / `Buffer` |
| `os.startfile` | Open like a double-click | `shell.openPath` in Electron |

#### 5. Why these decisions
- **No thread and no extra package**: Qt's event loop already receives Windows' messages, so listening costs nothing.
- **`RegisterHotKey`, not a keyboard listener**: a listener would see *every* key you type in every program. That is slower and bad for privacy, and antivirus programs dislike it.
- **`MOD_NOREPEAT`**: holding the keys would otherwise open and close the panel again and again.
- **From source, nothing is written to `Run`**: Windows would try to start something that isn't an installed app.
- **`HKCU`, not `HKLM`**: only your account is changed, so no administrator rights are needed.

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_hotkey_parse.py
```
```powershell
python
```
```python
from navdeck.hotkey import windows_codes

windows_codes("Ctrl+Alt+P")
windows_codes("Ctrl+F5")
windows_codes("Win+P")
exit()
```
You see `(3, 80)`, `(2, 116)` and nothing (`None`).

**Exercise:** work out `windows_codes("Ctrl+Alt+Shift+A")` on paper, then check. (Flags 2 + 1 + 4 = 7; the letter A is 65.)

#### 7. Check yourself
1. What does `RegisterHotKey` return when the shortcut is taken?
2. How does the Windows message reach Python?
3. Why does start-with-Windows do nothing when running from source?
4. Why not listen to the whole keyboard instead?

<details><summary>Answers</summary>

1. 0, which counts as false. NavDeck then returns `False`, and the app shows a notification (at start) or a line in Settings.
2. Windows puts `WM_HOTKEY` in the thread's message queue. Qt's event loop picks it up and shows it to our native event filter, which calls `panel.toggle`.
3. There is no `NavDeck.exe` to start: `apply_start_with_windows` passes `None` as the path, and the Windows function only logs that it was skipped.
4. It would see everything you type. `RegisterHotKey` tells us about one shortcut and nothing else.

</details>

---

### W3 — Native Windows look

#### 1. What we built
The panel looks like part of Windows: your accent colour, dark or light, a slight blur behind it, square corners. It follows changes at once, and respects High Contrast, "Transparency effects" and "Show animations".

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `platform_support/windows.py` | `get_appearance()` reads Windows' settings; `apply_window_material()` turns on the blur. | Returns an `Appearance` (C1). |
| `src/navdeck/app.py` | `current_theme()` adds the accent colour from Qt; `update_look()` recolours only if something changed. | Panel and tray. |
| `src/navdeck/panel.py` | `changeEvent` notices a change; `apply_theme` puts on the new look; `paintEvent` paints see-through or solid. | `theme.py` (C4). |

The flow: Windows' setting changes → Qt sends `ThemeChange` → `look_changed` → `update_look()` → `apply_theme()`.

#### 3. Key code walkthrough

**a) Reading the look** (`windows.py`)
```python
dark_mode = _read_personalize("SystemUsesLightTheme", 0) == 0
...
return Appearance(
    accent_on_taskbar=dark_mode and _read_personalize("ColorPrevalence", 0) == 1,
    transparency=_read_personalize("EnableTransparency", 1) == 1,
    ...,
)
```
- Three numbers in the registry, each with a default for when Windows hasn't written it yet.
- Windows shows the accent on the taskbar only in dark mode, so NavDeck checks both.

**b) Asking Windows to fill in a form** (`_high_contrast_on`)
```python
class _HighContrast(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwFlags", wintypes.DWORD),
        ("lpszDefaultScheme", wintypes.LPWSTR),
    ]
```
```python
info = _HighContrast()
info.cbSize = ctypes.sizeof(_HighContrast)
if not _user32.SystemParametersInfoW(_SPI_GETHIGHCONTRAST, info.cbSize, ctypes.byref(info), 0):
    return False
return bool(info.dwFlags & _HCF_HIGHCONTRASTON)
```
- C functions often don't return an object. You hand them an empty form (a **structure**) and they fill it in.
- `ctypes.byref(info)` gives the form's address in memory, so Windows can write into it.
- `flags & X` asks "is this bit set?": the opposite of combining with `|`.

**c) A fallback for everything** (`apply_window_material`)
```python
worked = _set_composition is not None and bool(_set_composition(hwnd, ctypes.byref(data)))
if translucent and not worked:
    log.warning("window blur is not available; the panel is drawn solid")
return translucent and worked
```
- The blur uses a Windows function that isn't officially documented. It could disappear one day.
- So the code asks whether it exists and whether it worked. If not, the panel is painted solid: less pretty, fully usable.

**d) Recolour only when needed** (`app.py`)
```python
theme = current_theme()
if theme == panel.theme:
    return
```
- Windows often announces one change several times. Two dicts are equal when all their contents are equal (in JavaScript you would need a deep-equal function), so repeated announcements cost nothing.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| `ctypes.Structure`, `byref` | A C "form" and its address | — |
| `&` with flags | Is this option on? | same (`flags & 1`) |
| `hwnd` / `winId()` | Windows' number for a window | — |
| `QPalette` accent colour | The accent, read by Qt | CSS `AccentColor` |
| `changeEvent` / `ThemeChange` | Qt says the look changed | `matchMedia(...).addEventListener("change", …)` |
| `dataclasses.replace(obj, x=…)` | A copy with one field changed | `{ ...obj, x }` |
| `==` on dicts | Compares the contents | deep equal |
| Graceful fallback | Less pretty, never broken | progressive enhancement |

#### 5. Why these decisions
- **Every step may fail quietly**: a colour or a blur must never stop you from opening a project.
- **The panel paints its own surface over the blur (90% solid)**: text stays readable whatever is behind the panel.
- **High Contrast uses Windows' own colours, solid**: people who need it chose those colours; NavDeck must not mix in its own.
- **The look is read again at every opening too**: Windows doesn't announce every setting ("Show animations", for example).

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_native_look.py
```
```powershell
python -m navdeck
```
Open the panel. In Windows' Settings → Personalisation → Colours, switch **Transparency effects** off: the open panel turns solid. Switch it on again.

**Exercise:** in a `python` prompt, compare three looks without touching Windows:
```python
from navdeck.models import Appearance
from navdeck.theme import build_theme

build_theme(Appearance(dark_mode=True, transparency=True))["surface_opacity"]
build_theme(Appearance(dark_mode=True, transparency=False))["surface_opacity"]
build_theme(Appearance(high_contrast=True, transparency=True))["surface_opacity"]
exit()
```
You see `0.9`, `1.0` and `1.0`.

#### 7. Check yourself
1. Which three Windows values decide the surface?
2. What happens if the blur fails?
3. How does the panel know the accent changed?
4. Why does `update_look` compare the themes first?

<details><summary>Answers</summary>

1. High Contrast (on → its own colours), the accent on the taskbar (`ColorPrevalence`, only in dark mode), and dark or light mode (`SystemUsesLightTheme`), checked in that order. "Transparency effects" then decides how solid it is.
2. `apply_window_material` returns `False`, and the panel paints its surface fully solid. Everything else works as before.
3. Qt sends the panel a `ThemeChange` event. `changeEvent` emits `look_changed`, and `app.py` builds the theme again. It is also checked at every opening.
4. Windows announces one change several times. Comparing first avoids redrawing everything for nothing.

</details>

---

### C10 — Update check

#### 1. What we built
Once a day NavDeck asks GitHub for the newest release. If there is a newer one, you get one notification and a *Download* link in Settings. If anything goes wrong, it stays silent.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `src/navdeck/update_check.py` | `is_newer`, `fetch_latest_version`, and `UpdateChecker` (timer + background job). | Emits `update_available(version)`. |
| `src/navdeck/app.py` | `announce_update()`: Settings line always, notification once per version. | Store, panel, tray. |
| `src/navdeck/settings_view.py` | `show_update()` and the *Download* button. | Opens the release page in your browser. |
| `tests/test_update_check.py` | Versions, odd answers, no internet, all with a fake opener. | Never uses the network. |

#### 3. Key code walkthrough

**a) Asking GitHub** (`fetch_latest_version`)
```python
request = urllib.request.Request(
    LATEST_RELEASE_API,
    headers={"User-Agent": "NavDeck-update-check", "Accept": "application/vnd.github+json"},
)
try:
    with opener(request, timeout=timeout) as answer:
        tag = json.load(answer)["tag_name"]
    ...
except Exception as problem:
    log.info("update check: no answer (%s)", problem)
    return None
```
- `urllib.request` is Python's built-in `fetch`. It **blocks** until the answer comes, so it runs on a background thread.
- `timeout=10`: without it, a dead connection could wait for a very long time.
- Unlike `fetch`, a 404 raises an error here.
- `except Exception` catches everything. That is normally a bad habit; here every problem really means the same thing: "don't know, stay silent".

**b) Versions are numbers** (`is_newer`)
```python
_VERSION = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")
...
return latest_numbers > current_numbers
```
- As text, `"1.10.0" > "1.9.0"` is false, because "1" comes before "9". As tuples, `(1, 10, 0) > (1, 9, 0)` is true.

**c) A minute first, then daily** (`UpdateChecker`)
```python
def _timer_fired(self) -> None:
    self.timer.setInterval(DAILY_MS)
    self.check()
```
- The timer starts with 60 seconds, so checking never slows down the start. The first time it fires, it changes its own interval to 24 hours.

**d) Tell the user once** (`app.py`)
```python
panel.settings_view.show_update(version)
if store.settings.notified_update != version:
    store.set_notified_update(version)
    tray.notify(COPY["n_update"].format(version=version))
```
- The announced version is saved in `navdeck.json`, so a restart doesn't repeat the notification. A still newer version is announced again.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| `urllib.request` | HTTP from the standard library | `fetch` |
| `Request(url, headers=…)` | A request with headers | `fetch(url, { headers })` |
| `timeout` | Give up after n seconds | `AbortSignal.timeout(ms)` |
| `json.load(file)` | Read JSON straight from a file or answer | `await response.json()` |
| Comparing tuples | Number by number, left to right | the `semver` package |
| Repeating `QTimer` | Runs again and again | `setInterval` |
| Passing in `opener` | Tests hand in a fake instead of the network | dependency injection |
| `raise ValueError(...)` | Report a problem yourself | `throw new Error(...)` |

#### 5. Why these decisions
- **Silent on every problem**: being offline is normal; a launcher must not complain about it.
- **It only tells you, it doesn't install**: updating itself would need much more code and more trust. You download the installer and run it over the old version.
- **Nothing about you is sent**: only the app's name, because GitHub requires a `User-Agent`.
- **Pre-releases like `1.2.0-beta` are ignored**: only finished versions are offered.
- **`urllib`, not the `requests` package**: one small request doesn't need another dependency.

#### 6. Try it yourself
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pytest tests/test_update_check.py
```
```powershell
python
```
```python
from navdeck.update_check import fetch_latest_version, is_newer

fetch_latest_version()
is_newer("v1.10.0", "1.9.0")
"1.10.0" > "1.9.0"
exit()
```
The first line asks the real GitHub and gives `'1.0.0'` (or a newer release, if you have published one). Then `True` and `False`: numbers versus text.

**Exercise:** switch your internet off and call `fetch_latest_version()` again. You get nothing (`None`) and no error. Switch it on again.

#### 7. Check yourself
1. Why did the check fail silently while the repo was private?
2. How do we avoid repeating the notification?
3. What does `1.10.0 > 1.9.0` need to compare correctly?
4. Why does the fetch run on a background thread?

<details><summary>Answers</summary>

1. GitHub answers 404 for a private repository. `urllib` raises an error, the function logs it and returns `None`, and nothing is shown. Since the repository is public, the answer arrives.
2. The announced version is saved as `notified_update`. The notification shows only if the new version is a different one.
3. The parts must be numbers: `(1, 10, 0) > (1, 9, 0)`. As text, "1.10.0" comes before "1.9.0".
4. The call waits for the network. On the main thread the panel would freeze for up to 10 seconds.

</details>

---

### F1 — Packaging, verification and release

#### 1. What we built
A real product: `NavDeck-Setup-1.0.0.exe`, which installs NavDeck on a PC without Python, plus the user manual, the README, the licence, a public repository and release v1.0.0.

#### 2. File by file
| File | What it does | Connects to |
|---|---|---|
| `packaging/navdeck.spec` | PyInstaller's recipe: your code + Python + PySide6 + icons → `dist/NavDeck/`. | Starts from `src/navdeck/__main__.py`. |
| `packaging/version_info.txt` | The details Windows shows under Properties → Details. | Used by the spec. |
| `packaging/navdeck.iss` | Inno Setup's recipe: `dist/NavDeck/` → one installer file. | Per-user install, Start menu, uninstaller. |
| `src/navdeck/__init__.py` | `__version__ = "1.0.0"`. | Settings footer and update check. |
| `docs/user_manual.md`, `README.md`, `LICENSE`, `CONTRIBUTING.md` | For users and for other developers. | — |

Two steps: **PyInstaller** makes a folder that runs without Python, then **Inno Setup** packs that folder into an installer. For Electron, electron-builder does both.

#### 3. Key code walkthrough

**a) What goes in** (`navdeck.spec`)
```python
a = Analysis(
    ["../src/navdeck/__main__.py"],
    pathex=["../src"],
    datas=[("../assets", "assets")],
)
```
- A spec file is Python. `Analysis` starts at `__main__.py` and follows every `import`, like a bundler following imports from `index.js`.
- Icons are not imported, so PyInstaller can't find them by itself. `datas` adds them.

**b) "Am I installed or running from source?"**
```python
if getattr(sys, "frozen", False):
    ...
    return Path(local_app_data) / "NavDeck"
return Path(__file__).resolve().parents[2] / "dev-data"
```
```python
ASSETS_FOLDER = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2])) / "assets"
```
- PyInstaller sets `sys.frozen` in the finished app. `getattr(sys, "frozen", False)` means "that value, or `False` if it doesn't exist" (`sys.frozen ?? false`).
- So your practice projects (`dev-data\`) and your real ones (`%LOCALAPPDATA%\NavDeck\`) never mix.
- `sys._MEIPASS` is the folder where the installed app keeps its bundled files.

**c) Installing safely** (`navdeck.iss`)
```
AppId={{6F3C2A51-8B7E-4D19-9C2E-1A5B7D3E9F40}
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\NavDeck
CloseApplications=force
```
- `AppId` is the app's identity card. It never changes, so a newer installer finds the old version and replaces it.
- `PrivilegesRequired=lowest`: installed for you only, no administrator password.
- A running NavDeck is closed first, because Windows can't replace files that are in use.

#### 4. Concepts and libraries
| Concept | What it is | In JavaScript |
|---|---|---|
| PyInstaller | Bundles your code with Python itself | a bundler + the Node runtime |
| Spec file | PyInstaller's recipe | `webpack.config.js` |
| `sys.frozen`, `sys._MEIPASS` | "I am the packaged app" and where its files are | `app.isPackaged`, `process.resourcesPath` in Electron |
| `getattr(obj, "name", default)` | Read an attribute that may not exist | `obj.name ?? default` |
| Inno Setup | Makes the Windows installer | electron-builder's NSIS step |
| Semantic versioning | major.minor.patch | same |
| GitHub release and tag | A version people can download | same |
| Code signing | Proves who made the program; without it SmartScreen warns | same |

#### 5. Why these decisions
- **One folder, not one file**: a one-file app unpacks itself at every start. That is slower, and antivirus programs suspect it more often.
- **Program and data in different folders**: the installer replaces `…\Programs\NavDeck`; your projects are in `…\NavDeck`, which it never touches.
- **The uninstaller keeps your data too**: reinstalling brings everything back.
- **No code signing yet**: it costs money or an application process. The user manual explains the SmartScreen warning instead.
- **The version is written in four files** (`__init__.py`, `pyproject.toml`, `version_info.txt`, `navdeck.iss`): each is read by a different tool, so change all four for a new release.

#### 6. Try it yourself
Look at what an installed NavDeck consists of (nothing is changed):
```powershell
Get-ChildItem "$env:LOCALAPPDATA\Programs\NavDeck"
```
```powershell
Get-ChildItem "$env:LOCALAPPDATA\NavDeck"
```
The first shows `NavDeck.exe`, the `_internal` folder and the uninstaller; the second your `navdeck.json` and the log. (If NavDeck isn't installed, PowerShell says the path doesn't exist.)

Build the app folder yourself, if you like (it takes a few minutes and writes only to `build\` and `dist\`, which Git ignores):
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pyinstaller packaging/navdeck.spec --noconfirm
```

**Exercise:** find the version number in all four files. Search for `1.0.0` in VS Code (Ctrl+Shift+F). Where is it written as `(1, 0, 0, 0)`, and why four numbers? (`version_info.txt`: Windows' file versions always have four parts.)

#### 7. Check yourself
1. Why one-folder instead of one-file?
2. Where does the installed app keep your projects, and why does an upgrade not lose them?
3. What must be true before making the repo public?
4. Why must the icons be listed in the spec file?

<details><summary>Answers</summary>

1. It starts faster, because nothing has to be unpacked first, and it causes fewer false antivirus alarms.
2. In `%LOCALAPPDATA%\NavDeck\navdeck.json`. The installer only replaces the program folder, `%LOCALAPPDATA%\Programs\NavDeck`, and never touches the data folder.
3. No secrets anywhere, also not in the Git history; you have decided which personal notes stay; there is a licence. History can't be taken back once others have copied it.
4. PyInstaller finds Python code by following imports. Files that are opened by path, like SVGs, must be named in `datas`.

</details>

---

## Where to go from here

Pick one small change and carry it through yourself: a fourth label (C1's exercise, for real), a different Undo time, a new text. Find the module with the table in "How NavDeck works", change it, run `pytest`, look at it with `python -m navdeck`, and make a branch and a PR. If you can say *which file* and *why there*, you understand your app.
