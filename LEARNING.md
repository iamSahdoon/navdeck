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
| *(empty — S0 adds the first entries)* | | | |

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

*(No chapters yet — S0 writes the first one.)*
