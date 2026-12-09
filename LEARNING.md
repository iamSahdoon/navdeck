# NavDeck — Learning journal

**Purpose:** Your Python and Qt textbook, written about your own app. Every stage adds one chapter; the index grows as new concepts appear.
**Owns:** The concept and library index; one section per stage.
**Depends on:** `docs/development_approach.md` §6 (teaching standard). Updated at the end of every session.

How to use it: after each stage, read its chapter, run the "Try it yourself" commands, do the exercise, and answer "Check yourself" before looking at the answers. If you can't explain something, ask in the next session.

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

Planned (from the decision log), so you know what's coming:
virtual environment · pip · `pyproject.toml` · modules and packages · `python -m` · classes · dataclasses · type hints · `pathlib` · `json` · `os.replace` · `uuid` · `datetime` · `try/except` · list comprehensions · `sorted` with a key · `subprocess` · `ThreadPoolExecutor` · `logging` · `urllib.request` · `winreg` · `ctypes` · `QApplication` and the event loop · widgets and layouts · signals and slots · style sheets · `QStackedWidget` · `QMenu` · `QFileDialog` · `QSystemTrayIcon` · `QPropertyAnimation` · `QScreen` · `QStandardPaths` · `QLocalServer` · native event filters · pytest · pytest-qt · Ruff · PyInstaller · Inno Setup.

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
