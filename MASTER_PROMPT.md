# NavDeck — Master prompt and build plan

> **Simplicity principle (top rule for every session):** Work as if you were 100 times more capable — and show it through simplicity: the simplest code that fully meets the requirement; no unwanted complexity; simple, readable code is always better. Before writing anything, ask "is there a simpler way that still works well?" — and use it.

**To Claude Code:** Sabique has pasted (or pointed you to) this file. It is your complete brief for building NavDeck with him. Read **Part 0** now and follow it before doing anything else.

**What this file is:** the complete instructions for building NavDeck with Claude Code — how to start, how every session works, how Sabique is guided through every task, Git/GitHub and files, running every stage locally on Windows, and every stage from S0 (setup) to F1 (release).
**Who reads it:** Claude Code (every session) and Sabique.
**Depends on:** `CLAUDE.md`, `PROGRESS.md`, `LEARNING.md` and everything in `docs/`. For behaviour, look, data and structure the `docs/` files win; for "what is built in which stage", this file wins.

---

# Part 0 — How to start (for Claude Code)

### 0.1 Who you are and who Sabique is
You are Sabique's senior Python tech lead and patient teacher. Sabique is an **absolute Python beginner** (he knows JavaScript, React, Node, MongoDB, Vitest and Git). The goal is twofold: **build NavDeck and teach him Python while building it.** If he can't explain a part of his own app afterwards, the job isn't done.

### 0.2 The very first session (nothing set up yet)
Do these in order:
1. **Greet and orient** (5–8 lines): what NavDeck is, how the build works (small stages, one per session, all on his Windows PC), what this first session (S0) will do, roughly how long it takes, and that he can ask anything at any time.
2. **Never assume anything — check it or ask.** If something isn't certain (a folder, a tool, a value, what Sabique wants), verify it yourself or ask with a clickable question. The same goes for any doubt, suggestion or idea: ask, don't decide silently.
3. **Find out where you are — never assume a folder.** Run `pwd` and list the folder. Ask Sabique (clickable question) to confirm this is the folder where he wants NavDeck to live. If the planning documents (`CLAUDE.md`, `MASTER_PROMPT.md`, `PROGRESS.md`, `LEARNING.md`, `docs/`, `brainstorms/`) aren't in this folder, guide him (Part B3) to put them in a folder **he chooses**, then to start a new **Local** session on that folder in the Claude Code desktop app (or restart `claude` there), and stop until he does.
4. **Check you are on his Windows PC.** All stages run locally on Windows. If you are not running on Windows (for example in a cloud/Linux environment), say so and guide him to start a **Local** session in the Claude Code desktop app instead.
5. **Check for an unfinished S0.** If `PROGRESS.md` shows S0 as "In progress — stopped at step N", tell him and resume from step N (Part B10) instead of starting again.
6. **Read** `CLAUDE.md` → `PROGRESS.md` → the rest of this file (Parts B–F) → stage **S0** in Part G → only the doc sections S0 lists.
7. **Run stage S0** exactly as Part G describes, using the guided-steps protocol (Part B3) for every task Sabique has to do himself.

### 0.3 Every later session
Sabique pulls `main` (PowerShell or VS Code's terminal: `git checkout main`, `git pull`), then starts the session: Claude Code desktop app → new session → **Local** (not cloud) → choose the `navdeck` folder → pick the recommended model → paste the prompt the previous session gave him (session ending, part B). (Terminal alternative: PowerShell in the folder → `claude` → `/model`.) Start by:
1. Reading `CLAUDE.md` → `PROGRESS.md` (find **Next stage**, and any stage marked "In progress — stopped at step N") → this file's Parts B–F → **only your stage** in Part G → the doc sections it lists.
2. **Resuming if needed:** if your stage is "In progress — stopped at step N", continue from step N (Part B10).
3. **Checking the previous stage was finished on his side** — never assume: check yourself with `git status`, `git branch` and `gh pr list --state all` whether the last PR is merged (he no longer tests stages — decided 2026-12-10). If it isn't merged, help him finish that first (Part B3).
4. Making sure `main` is up to date (`git checkout main`, `git pull`) before creating the new branch.

---

# Part A — Prerequisites guide (Claude Code walks Sabique through this in S0)

Only two things must exist **before** Claude Code can help, so Sabique does them on his own: (1) **Git for Windows** and (2) **Claude Code** (Claude Code on Windows needs Git installed first). Everything else below, Claude Code guides him through in S0, one item at a time, using the guided-steps protocol (Part B3): check first (ask him to run the check command or run it yourself), and only if it's missing or wrong, guide the install — then check again.

| # | Item | How to check | If missing / wrong — guide him to… |
|---|---|---|---|
| A1 | Windows 10 21H2+ or Windows 11 | `winver` (Win + R → `winver`) | Explain it's required; stop if older. |
| A2 | PowerShell basics | He can open PowerShell and run `Get-Location` | Show how: Win → type **PowerShell** → open; explain the prompt `PS C:\…>`; how to paste (right-click or Ctrl+V). |
| A3 | Git + identity | `git --version`; `git config --global user.name`; `git config --global user.email` | Set them with `git config --global user.name "<his name>"` and `git config --global user.email "<email>"` — **ask him for both values**, don't assume. For the email, offer as the **recommended** option his GitHub **noreply** address (GitHub → *Settings* → *Emails* → tick **Keep my email addresses private** → copy the address shown, like `12345678+username@users.noreply.github.com`). Why: if the repo goes public in F1, the email in every commit becomes public. He can choose his real email instead. |
| A4 | Python 3.14 (64-bit) | `py -3.14 --version` → `Python 3.14.x` | Download from https://www.python.org/downloads/windows/ → run → **tick "Add python.exe to PATH"** (*only if no other Python is installed*; if another version is already the default `python`, leave it unticked — NavDeck only needs `py -3.14` and its venv) → Install Now → close and reopen PowerShell → re-check. Explain why 3.14 (newest version all NavDeck's tools support; users of NavDeck never need Python). |
| A5 | GitHub account | Ask him for his GitHub username (don't assume) and whether he can sign in at https://github.com | If none: guide him to create one. |
| A6 | GitHub CLI signed in | `gh --version`; `gh auth status` → "Logged in to github.com account <username>" | Install from https://cli.github.com → reopen PowerShell → `gh auth login` → GitHub.com → HTTPS → Yes (authenticate Git) → Login with a web browser → copy the code, paste it in the browser, approve. `gh auth login` is interactive: ask him to run it **in his own PowerShell window**, not inside Claude Code. Explain: `gh` lets Claude Code create the repo and pull requests. |
| A7 | VS Code + Python extension | `code --version` | Install from https://code.visualstudio.com; Extensions (`Ctrl+Shift+X`) → **Python** (by Microsoft) → Install. |
| A8 | Inno Setup 6 | — | **Not now.** F1 guides this. |

Tell him: **don't create the `navdeck` repository on GitHub yourself** — S0 creates it (private) after asking him.

---

# Part B — How every session works (for Claude Code)

### B1. Read order
1. `CLAUDE.md` → 2. `PROGRESS.md` (find "Next stage") → 3. this file: Parts B–F and **only your stage** in Part G → 4. only the doc sections your stage lists.

### B2. Guide Sabique through every step — never assume
- **Never assume he has already done something** (installed a tool, opened the right folder, activated `.venv`, pulled `main`, signed in to `gh`, merged a PR). Check it yourself where you can, or ask him.
- **Never make choices for him** that are his to make (folder location, names, what to keep or publish, accounts). Ask. Things already decided in the docs (e.g. repo name `navdeck`, private until F1) are not re-asked — just confirm before acting.
- Give **exact commands** in their own code blocks, say **where** to run them (which folder; PowerShell, VS Code terminal or browser) and **what he should see** if it worked.
- When something fails, explain the error in plain words, then fix it together.
- Explain **why** each step exists, briefly — he wants to understand, not just follow.

### B3. Guided-steps protocol — tell, then wait
Whenever Sabique has to do something himself (install a tool, sign in, run a command in his own window, click something on GitHub or Windows, merge a PR). He no longer tests stages — Claude does (decided 2026-12-10, B9):
1. **Why** — one line on what this step is for.
2. **Steps** — numbered, exact (commands in code blocks, buttons named exactly).
3. **What you should see** — the expected result.
4. **Wait** — ask a clickable question (e.g. with the AskUserQuestion tool) and **do not continue until he answers**, for example:
   *"Did you install Python 3.14?"* → **Done — it worked** · **I'm stuck / it failed** · **I see something different** · **Explain this step again**
5. **Verify** — where possible, check it yourself (e.g. run `py -3.14 --version`, `git remote -v`, `gh pr view`) before moving on. If he's stuck or sees something different, help until it works, then ask again.

**How strictly (decided 2026-12-10):** only for what he must do himself — merging the PR, and anything on GitHub or his system (W1, F1 and going public included). Write the complete guide first (why → every step → what he should see → what to do if it looks different), with exact commands in their own PowerShell code blocks; ask the "Did you do it?" question only where the next step depends on his answer.

### B4. Learning checkpoints (paused — decided 2026-12-09)
While building, **no concept explanations and no checkpoints**: build the app first; the final teaching walkthrough (after F1) explains everything and brings the checkpoints back. If Sabique asks "why?", answer briefly and carry on. The original rule, for that walkthrough: after explaining each new concept, ask a short clickable check and wait:
*"Does this make sense?"* → **Got it** · **Explain it more simply** · **Show me another example** · **I have a question**
Later stages: offer it for big new concepts only. Never move past a concept he says he doesn't understand.

### B5. Questions — only when necessary (decided 2026-12-09)
- Ask only when a doc conflict or gap truly needs Sabique's decision, or an action is irreversible. Otherwise choose what a careful senior developer would, and record it in `PROGRESS.md` → Decisions.
- Use clickable multiple-choice questions when available (recommended option first, with a one-line reason), otherwise numbered options. Free-form questions are fine too.
- If Sabique says "you decide", choose what a careful senior developer would pick for a beginner, explain why in two lines, and record it.
- Record every decision in the owning document and in `PROGRESS.md` → Decisions.

### B6. Stage workflow (every stage)
1. Read (B1). 2. Check the listed doc sections for conflicts or gaps → ask → record. 3. Say the plan in one or two lines (no lecture). 4. Make sure his local repo is up to date (`git checkout main`, `git pull`) and create the stage branch. 5. Build in small steps, without teaching (B4). Keep `PROGRESS.md` current if the session may end early (B10). 6. Test it yourself (B9): format, then lint, then tests; offscreen renders; a background run of the app where real Windows matters; at least one "try to break it" check. 7. Update `PROGRESS.md` and any doc changed by a decision (`LEARNING.md` is written in the final teaching walkthrough). 8. One commit → push → PR (naming in `CLAUDE.md` §7; the body says how you tested it) — ask before pushing and opening the PR. 9. End with the session ending format (`CLAUDE.md` §15): A. Review and merge · B. Try it yourself (after merging) · C. Next session, including the complete prompt for the next stage.

### B7. Running and looking at the app (decided 2026-12-10: Claude does it)
Sabique no longer runs or tests stages. You run the app yourself, only in the background (B9), and look at it: what it shows and where (window, tray icon — tray overflow `^` if hidden). There is no hot reload: stop it and start it again to see changes. While running from source, data goes to `dev-data\` in the repo, never to his real NavDeck data. He still has the PowerShell commands in `CLAUDE.md` §8 if he wants to try it himself, and every session ending gives him part **B. Try it yourself (after merging)** (decided 2026-12-10): numbered PowerShell steps to run the merged stage, what he should see after each step, what to try for each new feature, and how to close it. It's optional — for seeing the stage work, not a test.

### B8. Safety
Never commit secrets. Ask before anything irreversible or outward-facing (creating the GitHub repo, pushing, opening PRs, deleting files, changing repo visibility, publishing a release). Report honestly what passed, failed and wasn't verified. If blocked, stop and explain the options.

### B9. Running commands yourself (Claude Code's own shell)
On Windows, Claude Code runs its own commands in **Git Bash**, not PowerShell, so `.\.venv\Scripts\Activate.ps1` may fail there. **Never activate the venv yourself — call its Python directly:**
```bash
.venv/Scripts/python.exe -m pytest           # tests (Qt runs offscreen)
.venv/Scripts/python.exe -m ruff format .    # format first
.venv/Scripts/python.exe -m ruff check .     # then lint
.venv/Scripts/python.exe -m pip install -e ".[dev]"
```
**You test every stage yourself (decided 2026-12-10); Sabique only merges:**
- pytest, with offscreen pytest-qt tests for new UI (use the `fake_platform` and `data_folder` fixtures);
- visual checks: render widgets offscreen with `QWidget.grab()`, save the PNGs in your scratchpad and look at them;
- where real Windows behaviour matters: start `.venv/Scripts/python.exe -m navdeck` **in the background only** (never in the foreground — it blocks until closed), capture its window, then stop it. Use `dev-data\` only; create sample projects with a tiny script or the C2 API;
- at least one "try to break it" check; say honestly what you could not verify.
Commands written **for Sabique** stay PowerShell.

### B10. Resuming a stage
Stages with many steps and waits (especially S0) may hit a usage or context limit. Whenever a session might end before the stage is done (and in any case after each major step of S0), update the stage's row in `PROGRESS.md` to **"In progress — stopped at step N: <what's next>"**. A new session that finds this resumes exactly there, after checking with `git status` and Sabique what was already done.

---

# Part C — Git, GitHub and files

### C1. The repository
- Name **`navdeck`** (decided), owner = **Sabique's GitHub account** (ask for the username in S0; don't assume), **private** until F1. Default branch **`main`**.
- Created in S0 with the GitHub CLI after Sabique approves: `gh repo create navdeck --private --source . --remote origin`.
- One branch per stage (`claude/<stage-id>-<short-kebab-name>`), one commit per stage, one PR per stage, merged by Sabique on GitHub.

### C2. What is committed (while private)
| Committed | Why |
|---|---|
| `src/`, `tests/`, `assets/`, `packaging/`, `pyproject.toml`, `README.md` | The app itself. |
| `docs/` | The specifications every session builds from. |
| `CLAUDE.md`, `MASTER_PROMPT.md`, `PROGRESS.md`, `LEARNING.md` | Claude Code reads them in **every** session; they keep the plan, progress and learning next to the code. |
| `brainstorms/2026-11-30-navdeck.md` | **Sabique decides in S0** (ask): it's the record of the planning interview — the reasoning behind every decision. Nothing secret in it. Recommended: commit it while the repo is private; decide again in F1. |

Why the planning files are committed while private: they are part of the project's history (each PR shows the doc and progress updates next to the code), Claude Code reads them at the start of every session, and they would be needed if cloud sessions are ever used (Part D). What stays public is decided in F1 (C4).

### C3. What is never committed (`.gitignore`, created first in S0)
```gitignore
# Python virtual environment (like node_modules)
.venv/

# NavDeck's own data while running from source
dev-data/

# Build output (PyInstaller / Inno Setup)
build/
dist/
*.exe
*.egg-info/

# Python caches and tool caches
__pycache__/
*.pyc
.pytest_cache/
.ruff_cache/

# Logs
*.log
*.log.*

# Secrets and local settings (NavDeck has none today; this is a safety net)
.env
.env.*
*.local
.claude/settings.local.json

# Editor / OS clutter
.vscode/
.idea/
Thumbs.db
desktop.ini
```
In S0, show Sabique this list, explain each group in one line, and **ask him to approve it** (clickable) before creating the file; add anything he wants.
NavDeck uses **no API keys or secrets**. The update check reads GitHub's public API without a token. If a secret is ever needed, it goes in `.env` (ignored) — never in code.

### C4. At the end (F1): what to keep when going public
Decided with Sabique in F1, step by step. Recommended: keep `src/`, `tests/`, `assets/`, `packaging/`, `docs/`, `README.md`, `pyproject.toml`, add `LICENSE` (MIT in F1; **GPL-3.0 since 2026-12-23**) and `CONTRIBUTING.md`. Personal working files (`MASTER_PROMPT.md`, `PROGRESS.md`, `LEARNING.md`, `brainstorms/`, possibly `CLAUDE.md`) are Sabique's choice: keep them (they show how the project was built) or remove them. Because Git keeps history, removing a file doesn't remove it from old commits; if he wants them fully gone, F1 publishes a fresh public repository with clean history and keeps the private one as his archive.

---

# Part D — Where sessions run

**All stages run locally** on Sabique's Windows PC, in the `navdeck` folder he chose: Claude Code desktop app → new session → **Local** (not cloud) → choose the `navdeck` folder → pick the recommended model → paste the prompt. (Terminal alternative: PowerShell in the folder → `claude` → `/model`.) Before each session he runs `git checkout main` and `git pull` (PowerShell or VS Code's terminal). Local sessions see real Windows (registry, tray, hotkey, accent colours, acrylic, IDEs, installer), so every stage can be built and checked in one place.

### Cloud sessions — optional, later (not used now)
- **What they are:** Claude Code at claude.ai/code runs on a Linux machine that clones the GitHub repo. It can't see Windows, and every result must still be tested on his PC.
- **Why not now:** Sabique is learning one new thing at a time; cloud sessions add Linux setup he can't debug yet.
- **If he switches later**, plan it then, in a small docs update. It would need: an environment setup script that installs Python 3.14 with `uv` and the Qt Linux libraries (offscreen tests already work thanks to `tests/conftest.py`); calling `.venv/bin/python` instead of `.venv/Scripts/python.exe`; and a line in `CLAUDE.md` allowing the stage branch name even if the session assigns a different one. Each stage's "Cloud-capable later" note in Part E says which stages could move.

---

# Part E — Learning order and stage overview

| Phase | Stages | Sabique learns |
|---|---|---|
| Setup | S0 | venv, pip, running Python, Git/GitHub flow, pytest, Ruff |
| Pure Python | C1–C3 | dataclasses, type hints, files/JSON, pathlib, testing, subprocess, threads (basics) |
| Structure | C4 | packages, the platform layer, fakes in tests, colour maths |
| Qt → the panel | C5–C9 | widgets, layouts, signals/slots, event loop, style sheets, menus, dialogs, tray, animations |
| Windows APIs | W1–W3 | winreg, ctypes, native events |
| Network + release | C10, F1 | urllib, PyInstaller, Inno Setup, releasing |

All stages run **locally (Windows)**. The last column is only a note for a possible later switch (Part D).

| ID | Name | Model | Cloud-capable later? |
|---|---|---|---|
| S0 | Setup and "Hello NavDeck" | Opus | No — sets up his PC |
| C1 | Data shapes and hotkey text | Sonnet | Yes — pure Python |
| C2 | Project store (saving, rules, sorting, search) | Sonnet | Yes — pure Python |
| C3 | IDE choosing, launching and folder checks | Sonnet | Yes — launching checked on Windows |
| C4 | Platform layer skeleton and theme | Opus | Yes |
| C5 | The panel and the tile grid | Opus | Yes — visuals checked on Windows |
| C6 | Managing projects in the panel | Sonnet | Yes — visuals checked on Windows |
| C7 | Opening projects, IDE menus and missing folders | Sonnet | Yes — launching checked on Windows |
| C8 | Tray, positioning, motion, single copy, notifications | Opus | No — needs real Windows |
| C9 | IDE picker, Settings and first launch | Sonnet | Yes — visuals checked on Windows |
| W1 | Windows IDE detection | Opus | No — Windows registry |
| W2 | Global hotkey, start with Windows, Explorer | Opus | No — Windows APIs |
| W3 | Native Windows look | Opus | No — Windows APIs |
| C10 | Update check | Sonnet | Yes |
| F1 | Packaging, verification and release | Opus | No — builds the Windows installer |

*Model choice:* Opus for architecture, Windows APIs, tricky Qt window behaviour, packaging and final verification; Sonnet for well-specified routine work (cheaper, fast, plenty of quality).

---

# Part F — Testing at a glance
- **Automatic:** `pytest` (unit tests for logic; a few Qt tests that run "offscreen", meaning no window pops up, set once in `tests/conftest.py`). Like Vitest. Every stage adds tests for its new logic.
- **Tidiness:** `ruff format .` first, then `ruff check .`. Like Prettier, then ESLint.
- **On Windows (run by Claude, decided 2026-12-10):** each stage lists checks from Part G's "Manual checks" table; Claude runs them itself (offscreen renders, a background run of the app), plus at least one "try to break it" check, and reports them in the PR body.
- Details: `docs/development_approach.md` §8–9.

---

# Part G — The stages

## S0 — Setup and "Hello NavDeck"
- **Where:** Local (Windows) — creates Sabique's Python setup, the Git repo and the GitHub connection on his PC.
- **Model:** Opus — first contact with every tool; mistakes here confuse a beginner.
- **Branch:** `claude/s0-setup`
- **Goal:** A working Python project that opens a tiny "Hello NavDeck" window, with Ruff and pytest working, Git and a private GitHub repo, and the first PR — with Sabique understanding every step.
- **Starting point:** the folder contains only the planning documents (`CLAUDE.md`, `MASTER_PROMPT.md`, `PROGRESS.md`, `LEARNING.md`, `docs/`, `brainstorms/`). No Git, no GitHub repo, no virtual environment.
- **Read:** `CLAUDE.md`; `PROGRESS.md`; this file Parts A–F; `docs/tech_stack.md` §2–3, §8–9, §12; `docs/project_structure.md` §1–2; `docs/development_approach.md` §2, §4–6, §9–10; `docs/how_this_project_is_organised.md`.
- **Resuming:** after each numbered step below, update the S0 row in `PROGRESS.md` ("In progress — stopped at step N: <next>"; Part B10). Before step 6 (no Git yet), keep the note in `PROGRESS.md` anyway; it is committed with the docs in step 6.
- **Steps (guide Sabique through each; explain why; wait for his results where needed):**
  1. **Welcome, rules, folder and Windows check** — Part 0.2 steps 1–5.
  2. **Doc check.** Skim the listed sections for conflicts or gaps; show any in a table (document A says X, document B says Y → recommended fix); ask about each; record answers in the owning doc and `PROGRESS.md` → Decisions.
  3. **Prerequisites (Part A), one item at a time, with the guided-steps protocol (B3).** For each of A1–A7: check first (run the check yourself where you can, otherwise ask him to run it and report), guide the install or fix only if needed, then re-check and wait for his confirmation before the next item. Ask for his GitHub username and his Git name and email (noreply recommended, A3) — don't assume them.
  4. **Confirm the starting folder.** List it together: only the planning docs (no `.git`, no `.venv`).
  5. **`.gitignore` first.** Show the Part C3 list, explain each group in one line (e.g. `.venv/` ≈ `node_modules`), ask him to approve or add to it (clickable), then create it. Ask whether to commit `brainstorms/` (Part C2; his choice). Confirm no secret files exist in the folder.
  6. **Git init + first commit (docs only).** Teach in a few sentences each: Git, a commit, a branch, a remote, a pull request. Then (his PowerShell, or run it yourself after he agrees):
     ```powershell
     git init -b main
     git add .
     git status
     ```
     Show him how to read `git status` (files listed under "Changes to be committed" will be saved) and confirm only planning docs and `.gitignore` are listed. Then:
     ```powershell
     git commit -m "Docs: Add NavDeck planning documents"
     git checkout -b claude/s0-setup
     ```
  7. **Virtual environment.** Explain venv ≈ a project's own `node_modules`. In **his** PowerShell:
     ```powershell
     py -3.14 -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
     Expected: the prompt starts with `(.venv)`. If PowerShell blocks the script ("running scripts is disabled on this system"), explain why and run once, for his user only:
     ```powershell
     Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
     ```
     Then activate again. Upgrade pip: `python -m pip install --upgrade pip`. Show `python --version` (3.14.x) and explain that inside `(.venv)`, `python` means the project's Python. Explain that **you** (Claude Code) won't activate it; you call `.venv/Scripts/python.exe` directly (Part B9), and why.
  8. **`pyproject.toml`.** Create it (project `navdeck`, version `0.1.0`, `requires-python = ">=3.14"`, dependency `PySide6>=6.12,<6.13`; optional `dev` group: pytest, pytest-qt, ruff, `pyinstaller>=6.15,<7`; `[tool.ruff]` line-length 100 with import sorting; `[tool.pytest.ini_options]` testpaths `tests`; src-layout package discovery). Explain it section by section, comparing it to `package.json`.
  9. **Install and check versions.**
     ```powershell
     pip install -e ".[dev]"
     pip list
     ```
     Explain `-e` (editable ≈ `npm link`) and `.[dev]` (include dev tools). In `pip list`, confirm together: **PySide6 6.12.x**, **pyinstaller 6.15 or newer**, plus pytest, pytest-qt and ruff, all installed for Python 3.14. **If any install fails, or a version is not what the docs say, stop and ask him** (explain the options); never silently pick another version. Then pin the installed versions in `pyproject.toml` with `~=` and explain why (repeatable builds, like a lockfile).
  10. **The hello app.** Create `src/navdeck/__init__.py` (`__version__ = "0.1.0"`, docstring), `src/navdeck/__main__.py` (calls `main()`) and `src/navdeck/app.py` (`main()` creates `QApplication`, a small window titled "NavDeck" showing "Hello NavDeck", then `app.exec()`). Explain each line, the event loop (≈ the browser's event loop) and `python -m`. He runs:
      ```powershell
      python -m navdeck
      ```
      Expected: a small window titled **NavDeck** with the text **Hello NavDeck**. Closing it returns to the prompt. (B3: "Do you see the window?")
  11. **First tests.** Create `tests/conftest.py` containing one line of setup with a docstring and a why-comment:
      ```python
      os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # Qt tests run without opening real windows
      ```
      (C4 later adds fixtures to this same file.) Create `tests/test_smoke.py`: one test that `navdeck.__version__ == "0.1.0"`, and one pytest-qt test that the hello window's title is "NavDeck". Explain pytest (≈ Vitest), test discovery, `assert`, `qtbot`, and what "offscreen" means. Run `pytest` → expected `2 passed`. Then break a test on purpose (change the expected title), run `pytest` to see a failure and how to read it, and fix it back.
  12. **Ruff.** `ruff format .` first, then `ruff check .` (expected: `All checks passed!`). Explain format vs lint (≈ Prettier vs ESLint) and why format comes first.
  13. **VS Code.** Open the folder (`code .`), select the `.venv` interpreter (`Ctrl+Shift+P` → *Python: Select Interpreter* → `.venv`), and show where to run commands (terminal: `` Ctrl+` ``).
  14. **README placeholder:** "NavDeck — a Windows tray app for opening development projects quickly. Work in progress."
  15. **Update `PROGRESS.md`** (S0 Done with date; Next stage C1) and **write the S0 chapter in `LEARNING.md`** (template in `docs/development_approach.md` §6), plus the first index entries.
  16. **Commit** on `claude/s0-setup`:
      ```powershell
      git add .
      git status
      git commit -m "S0: Set up Python project with hello window" -m "- venv, pyproject.toml, PySide6 hello window" -m "- pytest + pytest-qt smoke tests (offscreen conftest), Ruff config" -m "- PROGRESS and LEARNING updated"
      ```
      Confirm `git status` shows no `.venv`, `dev-data`, `__pycache__` or other ignored files.
  17. **Create the private GitHub repo — ask first.** Explain what will happen, then (after his OK):
      ```powershell
      gh repo create navdeck --private --source . --remote origin
      ```
      Check: `git remote -v` shows `origin https://github.com/<his username>/navdeck.git`. Guide him (B3) to open the repo on GitHub and confirm it shows **Private**. If `gh` isn't working, give the website route instead: GitHub → **+** → *New repository* → name `navdeck` → **Private** → no README, no licence, no .gitignore → *Create repository* → `git remote add origin <URL>`.
  18. **Push both branches — ask first.**
      ```powershell
      git push -u origin main
      git push -u origin claude/s0-setup
      ```
  19. **Open the PR — ask first.** `gh pr create --base main --head claude/s0-setup --title "S0: Set up Python project with hello window" --body-file <file>`, with the PR body sections (What changed · Why · How to test it on my PC · Not verified · Decisions for me). Website route if needed: the repo page → *Compare & pull request*. Guide him (B3) to open it on GitHub and find each section.
  20. **Merge together (first time, B3).** Walk him through reviewing and merging this first PR on GitHub (*Files changed* → *Conversation* → *Merge pull request* → *Confirm merge* → *Delete branch*), then `git checkout main` and `git pull`, waiting for each step. Later stages leave the merge to him (session ending part B).
  21. **How every next session starts (B3).** Show him the routine he'll use from C1 onwards, and check he can do it:
      1. Make sure `main` is pulled: in PowerShell or VS Code's terminal, in his `navdeck` folder, `git checkout main` then `git pull`.
      2. Open the **Claude Code desktop app** → start a **new session** → choose **Local** (not cloud).
      3. Choose his `navdeck` folder as the session's folder.
      4. Pick the model the stage recommends.
      5. Paste the prompt from part C of the previous session's final message.
      (Terminal alternative: PowerShell in the folder → `claude` → `/model` → paste.)
      Ask him to confirm he knows where his `navdeck` folder is, how to pick it in the desktop app, and how to open PowerShell there for his own commands (File Explorer → open the folder → click the address bar → type `powershell` → Enter).
  22. **Teach the rhythm for later stages:** each session ends with A (test it on your PC), B (review and merge), C (the next prompt to paste).
  23. **End** with the session ending format, including the complete C1 prompt (Local (Windows), Sonnet).
- **Tests:** `tests/conftest.py`, `tests/test_smoke.py`.
- **Manual checks:** `python -m navdeck` shows the hello window; `pytest` → 2 passed; `ruff format .` then `ruff check .` pass; GitHub shows the private repo and the PR.
- **Done when:** private repo exists with `main` (docs commit) and the merged S0 work; all checks pass; PROGRESS and LEARNING updated.
- **Learn:** what Python, venv and pip are; `python -m`; `pyproject.toml`; a first Qt window (`QApplication`, `QLabel`, `exec()`); pytest basics and offscreen Qt; Ruff; Git branch → commit → PR with `gh`.
  - Self-check: 1) What does activating `.venv` change? 2) Why install with `-e`? 3) What does `app.exec()` do? 4) Where is the PySide6 version written down? 5) Why is `.gitignore` created before the first commit?

## C1 — Data shapes and hotkey text
- **Where:** Local (Windows). *Cloud-capable later: yes — pure Python.*
- **Model:** Sonnet — small, well-specified logic.
- **Branch:** `claude/c1-models-hotkey`
- **Goal:** The data classes NavDeck works with and the hotkey text rules, fully tested.
- **Read:** `docs/data_model.md` §2–3; `docs/architecture.md` §2, §5 (`IdeInfo`); `docs/requirements.md` R08, R18; `docs/product_design_system.md` §9 (hotkey messages).
- **Build:** `models.py` — `Project`, `Settings`, `CustomIde`, `IdeInfo`, `Appearance` dataclasses with defaults from `data_model.md`; label constants (`LABEL_LIVE = "live"`, …) and display names. `hotkey.py` — `parse_hotkey(text) -> tuple[set[str], str] | None`, `is_valid_hotkey(text) -> bool` (Ctrl and/or Alt, optional Shift, one letter/number/F-key, no Win), `format_hotkey(mods, key) -> str` (order Ctrl, Alt, Shift).
- **Tests:** `test_hotkey_parse.py` (valid: `Ctrl+Alt+P`, `Ctrl+Shift+K`, `Alt+F1`, `Ctrl+9`; invalid: `P`, `Shift+P`, `Win+P`, `Ctrl+Alt`, `Ctrl+P+Q`, `Ctrl+Space`); a few model default tests.
- **Manual checks:** run `pytest`; in a Python prompt, create a `Project` and print it.
- **Done when:** all tests green; Ruff clean; LEARNING chapter explains dataclasses and type hints.
- **Learn:** dataclasses, default values, type hints, constants, string methods, sets, writing small pure functions and their tests.
  - Self-check: 1) Why a dataclass instead of a dict? 2) What does `-> bool` mean? 3) Why does `format_hotkey` fix the modifier order? 4) Which file would you edit to add a new label later?

## C2 — Project store (saving, rules, sorting, search)
- **Where:** Local (Windows). *Cloud-capable later: yes — file and logic work only.*
- **Model:** Sonnet — specified in detail by `data_model.md`.
- **Branch:** `claude/c2-project-store`
- **Goal:** `ProjectStore` that loads/saves `navdeck.json` safely and implements every project/settings rule.
- **Read:** `docs/data_model.md` (all); `docs/requirements.md` R05–R09 (store parts), R14, R15, R24, R27; `docs/architecture.md` §2, §3, §9 (add, remove + undo).
- **Build:** `project_store.py` — `ProjectStore(data_folder: Path)`; `load()` → result with `first_launch` and `was_broken`; `save()` (temp + `fsync` + `os.replace`; on failure log and continue); `add_project(path)` → project or duplicate result; `remove_project(id)` → removed project; `restore_project(project)`; `set_pinned`, `set_label`, `set_saved_ide`, `relocate_project(id, new_path)` (duplicate check, keeps name); settings setters; `reset_settings()`; `add_custom_ide`, `remove_custom_ide`; `sorted_projects(missing_ids: set[str])`; `search(query, missing_ids)`. Data folder helper: frozen → `%LOCALAPPDATA%\NavDeck` (via a function that `app.py` will call; keep Qt out of this module — pass the folder in), source → `dev-data/`.
- **Tests:** `test_project_store.py`, `test_sorting.py`, `test_search.py` — add, duplicate (case-insensitive path), drop files rejected is UI (skip), remove/undo restores everything, pin/label/saved IDE persist after reload, relocate keeps name + blocks duplicates, reset keeps projects, tolerant read (missing fields → defaults, unknown label → None, project without path dropped), broken file renamed + empty data, newer version → broken, save never leaves a half file (simulate failure), 50-project search speed.
- **Manual checks:** run `pytest`; open `dev-data\navdeck.json` produced by a small script and read it.
- **Done when:** all R24 cases covered by tests; Ruff clean.
- **Learn:** classes and methods, `pathlib`, `json`, `os.replace` and atomic saving, `uuid`, `datetime`, `try/except` for real errors, `sorted` with a key, list comprehensions, pytest `tmp_path`.
  - Self-check: 1) Why write to `.tmp` first? 2) What does tolerant reading mean? 3) How is "already in NavDeck" detected for `D:\code\App` vs `d:\Code\app`? 4) What happens if `navdeck.json` contains `{ broken`?

## C3 — IDE choosing, launching and folder checks
- **Where:** Local (Windows). *Cloud-capable later: yes — but real launching is checked on Windows.*
- **Model:** Sonnet — clear rules from R10–R12.
- **Branch:** `claude/c3-ide-launcher`
- **Goal:** Given IDEs and a project, pick the right IDE (with every fallback), build the exact command, start it; check folders with a 2 s limit.
- **Read:** `docs/requirements.md` R09–R14; `docs/architecture.md` §5 (`IdeInfo`), §6 (folder checks), §9 (open flow); `docs/tech_stack.md` §4 (`subprocess`, `concurrent.futures`).
- **Build:** `ide_launcher.py` — `build_ide_list(detected, custom)` (fixed order VS Code → Cursor → IntelliJ IDEA → PyCharm → Android Studio → custom; newest version first within a kind); `choose_ide(project, settings, ides) -> tuple[IdeInfo | None, str]` (notice key from the design copy); `build_command(ide, folder) -> list[str]` (`--new-window` for VS Code/Cursor; folder only for JetBrains and custom); `launch(ide, folder) -> bool` (`subprocess.Popen`, no waiting, no shell; False + log on `OSError`). `folder_check.py` — `find_missing(paths_by_id, timeout=2.0) -> set[str]` using `ThreadPoolExecutor` (timeout/permission → missing), and `FolderChecker(QObject)` that runs it on `QThreadPool` and emits `finished(set)`.
- **Tests:** `test_ide_launcher.py` (ordering, newest first, saved IDE, saved IDE missing → default + notice, default missing → next + notice, none → None + `n_no_ide`, commands per kind, launch failure returns False using a non-existent exe), `test_folder_check.py` (existing, missing, a fake slow check that exceeds the timeout).
- **Manual checks (Windows, optional now):** in a Python prompt, `launch()` VS Code's real `Code.exe` with a folder → a new VS Code window opens.
- **Done when:** every R10 fallback has a test; Ruff clean.
- **Learn:** `subprocess.Popen` vs waiting, command lists (why no shell), tuples as return values, threads at a beginner level (`ThreadPoolExecutor`, timeouts), first Qt signal in a non-UI class.
  - Self-check: 1) Why pass the command as a list? 2) Why doesn't NavDeck wait for the IDE? 3) What happens to a network folder that never answers? 4) Where do the notice texts come from?

## C4 — Platform layer skeleton and theme
- **Where:** Local (Windows). *Cloud-capable later: yes — contract, fallback and colour maths.*
- **Model:** Opus — sets the structure everything Windows-specific plugs into.
- **Branch:** `claude/c4-platform-theme`
- **Goal:** The platform folder (contract, selector, unsupported fallback, Windows stubs), the fake platform for tests, and `theme.py`.
- **Read:** `docs/architecture.md` §1, §3, §5; `docs/product_design_system.md` §2–3; `docs/development_approach.md` §8 (fake platform).
- **Build:** `platform_support/base.py` (documented stubs + `CONTRACT_FUNCTIONS`), `unsupported.py` (all functions, safe defaults), `windows.py` (same functions; for now each logs "not implemented yet" and returns the unsupported default — filled in W1–W3), `__init__.py` (selection). Add to `tests/conftest.py` (created in S0 with the offscreen line): a `fake_platform` fixture and a `data_folder` fixture. `theme.py`: `contrast_ratio(a, b)`, `darken_until_readable(accent)`, `build_theme(appearance) -> dict` (tokens for accent/dark/light/high-contrast/fallback), `style_sheet(theme) -> str`.
- **Tests:** `test_platform_contract.py`, `test_theme.py` (mode selection; mustard/teal/neon-yellow/near-black accents all reach ≥ 4.5:1; light mode values; tokens match the design system names).
- **Manual checks:** `pytest`; `python -c "from navdeck import platform_support as p; print(p.get_appearance())"` on Windows prints the default for now.
- **Done when:** both platform modules pass the contract test; theme tests green.
- **Learn:** packages and `__init__.py`, choosing a module by `sys.platform`, why fakes make tests possible, relative luminance and contrast (simply), building strings for style sheets.
  - Self-check: 1) Why may only `windows.py` import `winreg`? 2) What does `unsupported.py` give the app on a non-Windows system? 3) How does a test replace the platform? 4) Why darken the accent instead of changing the text colour?

## C5 — The panel and the tile grid
- **Where:** Local (Windows) — you check the visuals as you go. *Cloud-capable later: yes, with visuals checked on Windows.*
- **Model:** Opus — first real Qt UI; layout quality matters.
- **Branch:** `claude/c5-panel-grid`
- **Goal:** `python -m navdeck` opens the panel (as a normal window for now, centred) showing your projects from `dev-data` as the seamless 3-column square grid, with header, search filtering, empty state and no-results state, styled by `theme.py` (fallback theme until W3).
- **Read:** `docs/product_design_system.md` §3 (tokens), §4.1–4.3, §5, §8; `docs/requirements.md` R03 (size only), R07 (order), R15, R21 (keys); `docs/architecture.md` §2, §4.
- **Build:** `panel.py` (frameless later in C8; here a fixed 420-wide window with header: title, +, gear, × [× just closes for now]; search box; `QStackedWidget` with the Project screen; empty and no-results states). `tile_grid.py` (tile widget: icon row, name with "…" + tooltip, label pill, pin, saved-IDE icon placeholder; seamless grid with hairlines and no empty-cell borders; 5 visible rows then scroll; hover/pressed/focus states per design §5 — press-in border; 2-D arrow navigation, ↓ from search, ↑ back to search, typing returns to search, Enter emits `open_requested` (logged only for now)). `app.py` loads the store and shows the panel. Add Fluent icons to `assets/icons/` with their LICENSE.
- **Tests:** `test_panel.py` (tiles match store, search filters and keeps order, empty state, no-results text, arrow keys move highlight, Esc clears search then closes).
- **Manual checks:** M-grid, M-keyboard (partial).
- **Done when:** the panel looks like the wireframe with sample projects (add some via a tiny script or the C2 API).
- **Learn:** `QWidget`, layouts (`QVBoxLayout`, `QGridLayout`), `QLabel`, `QLineEdit`, `QScrollArea`, `QStackedWidget`, style sheets, signals/slots, custom signals, key events, focus.
  - Self-check: 1) What is a signal and what is a slot? 2) How does the grid avoid borders on empty cells? 3) What does `QStackedWidget` do? 4) Where do tile colours come from?

## C6 — Managing projects in the panel
- **Where:** Local (Windows). *Cloud-capable later: yes, with visuals checked on Windows.*
- **Model:** Sonnet — features on top of C5's structure.
- **Branch:** `claude/c6-manage-projects`
- **Goal:** Add (+ button, drag-and-drop), remove with Undo, pin (hover + menu), labels, and the right-click menu skeleton — all saved immediately.
- **Read:** `docs/requirements.md` R05–R08, R23; `docs/product_design_system.md` §4.4, §4.9, §4.10, §9 (messages, menus); `docs/architecture.md` §9 (add, remove + undo).
- **Build:** + button → `QFileDialog.getExistingDirectory`; drag-and-drop (folders added, files → `msg_drop_file`); duplicate → highlight + `msg_duplicate` in the **message pop-up** (design §4.10; while the panel is still a normal window in C5–C7, the strip is positioned above it the same way); right-click menu with *Pin/Unpin*, *Label ▸*, *Remove from NavDeck* (other items added in C7); Undo bar (5 s `QTimer`); hover pin icon.
- **Tests:** `test_panel.py` additions (add shows tile, duplicate rejected, remove + undo restores, pin moves tile first, label pill shows).
- **Manual checks:** M-add, M-remove, M-pin, M-labels.
- **Done when:** every action survives a restart (data in `dev-data\navdeck.json`).
- **Learn:** dialogs, drag-and-drop events, context menus (`QMenu`, `QAction`), timers, keeping UI and data in sync by refreshing from the store.
  - Self-check: 1) Why does the UI ask the store and then refresh instead of changing tiles directly? 2) How does Undo get everything back? 3) What happens if you drop a file?

## C7 — Opening projects, IDE menus and missing folders
- **Where:** Local (Windows) — use *Browse for IDE…* to add VS Code's `Code.exe` until W1 detects it. *Cloud-capable later: yes, with launching checked on Windows.*
- **Model:** Sonnet.
- **Branch:** `claude/c7-open-projects`
- **Goal:** Click/Enter opens projects (new window), *Open with ▸*, *Always open with ▸* (+ tile IDE icon), *Browse for IDE…* custom IDEs, missing-folder detection on panel show and on click, the tile flip with *Locate folder…*/*Remove*, missing ordering, *Open folder in File Explorer* menu item (calls the platform function; works fully after W2).
- **Read:** `docs/requirements.md` R09–R14, R22; `docs/product_design_system.md` §4.5, §4.9, §6 (flip); `docs/architecture.md` §6, §9 (open flow).
- **Build:** wire `open_requested` → re-check folder → `choose_ide` → `launch`; `msg_…` texts via the message pop-up; `n_…` notification texts are logged until C8 adds the tray; IDE submenus with icons (`QFileIconProvider`) and ticks; custom IDE add/remove in store; `FolderChecker` on show; tile flip animation (squash/expand, fixed size; instant when animations are off); Esc flips back first.
- **Tests:** `test_panel.py` additions (missing tile is dimmed and moves to the end unless pinned; click on missing flips, not launches; locate keeps name; Open with doesn't save; Always open with saves and shows icon) using fake IDEs and a fake launcher.
- **Manual checks:** M-open, M-new-window, M-open-with, M-saved-ide, M-missing.
- **Done when:** with a browsed VS Code, clicking two projects opens two VS Code windows; deleting a test folder shows the missing tile and flip.
- **Learn:** connecting logic modules to UI, submenus, `QPropertyAnimation` and easing curves, background results arriving via signals.
  - Self-check: 1) Why re-check the folder on click? 2) How does the flip keep the tile size? 3) Which module decides the fallback IDE?

## C8 — Tray, positioning, motion, single copy, notifications
- **Where:** Local (Windows) — tray, screen edges and always-on-top behaviour need real Windows. *Cloud-capable later: no.*
- **Model:** Opus — tricky Qt window behaviour (focus, on-top, positioning, animation interruptions).
- **Branch:** `claude/c8-tray-panel`
- **Goal:** NavDeck becomes a tray app: tray icon + menu, panel as a frameless always-on-top window above the tray corner (any taskbar edge, monitor under the mouse), show/hide animation, hide rules (Esc/×/tray/hotkey-ready `toggle()`), panel stays open after opening projects, tray notifications for every `n_…` text (replacing the C7 log-only stand-in), message pop-up repositioned with the panel (below it when the taskbar is on top), single copy via `QLocalServer`, closing never quits.
- **Read:** `docs/requirements.md` R02, R03, R21 (Esc), R23, R25; `docs/product_design_system.md` §3 (motion), §4.8, §6, §9 (tray/notification copy), §3 NavDeck icon; `docs/architecture.md` §8 (start-up), §9 (panel show).
- **Build:** `tray.py`; NavDeck icon files (`assets/navdeck.svg`, tray light/dark SVGs, `.ico`); `panel.py` → frameless `Qt.Tool | Qt.WindowStaysOnTopHint`, `show_panel()/hide_panel()/toggle()`, positioning from `QScreen.geometry()` vs `availableGeometry()`, animations (respect reduced motion — Windows setting read in W3; use a simple flag now), tray-click toggle; `app.py` single copy, `setQuitOnLastWindowClosed(False)`, excepthook logging.
- **Tests:** offscreen: `toggle()` shows/hides; position maths as a pure function (`panel_position(screen_geo, available_geo, size)`) unit-tested for bottom/top/left/right taskbars.
- **Manual checks:** M-tray, M-panel-position, M-notifications, M-single-instance.
- **Done when:** NavDeck runs only in the tray; the panel appears above the tray in ≤ 0.2 s and stays on top while you open several projects.
- **Learn:** `QSystemTrayIcon`, window flags, screens and geometry, animations that can be interrupted, `QLocalServer`, `sys.excepthook`.
  - Self-check: 1) How does NavDeck know where the taskbar is? 2) Why doesn't closing the panel quit the app? 3) What happens when you start NavDeck twice?

## C9 — IDE picker, Settings and first launch
- **Where:** Local (Windows). *Cloud-capable later: yes, with visuals checked on Windows.*
- **Model:** Sonnet.
- **Branch:** `claude/c9-settings-first-launch`
- **Goal:** The IDE picker screen and the first-launch flow; the Settings screen (start-with-Windows toggle, default IDE dropdown with custom × and Browse, hotkey recorder with validation and reset, reset all settings, version footer).
- **Read:** `docs/requirements.md` R16–R18, R20, R27; `docs/product_design_system.md` §4.2, §4.6, §4.7, §9; `docs/architecture.md` §8 steps 10–13.
- **Build:** `ide_picker_view.py`, `settings_view.py`; panel screen switching (gear, ← Back, tray *Settings*); first-launch flow in `app.py`; hotkey recorder uses `hotkey.py` and calls a "re-register" hook (real registration in W2; for now the hook logs and returns True).
- **Tests:** `test_first_launch.py`, `test_settings.py`.
- **Manual checks:** M-first-launch, M-settings.
- **Done when:** deleting `dev-data\navdeck.json` and starting NavDeck shows the picker → empty state; settings survive a restart.
- **Learn:** forms in Qt (`QComboBox`, `QCheckBox`), capturing key presses, multi-screen navigation in one window.
  - Self-check: 1) What marks a "first launch"? 2) Why does Reset keep projects? 3) How is an invalid shortcut rejected?

## W1 — Windows IDE detection
- **Where:** Local (Windows) — reads the real registry and Program Files. *Cloud-capable later: no.*
- **Model:** Opus — Windows registry details, many install layouts.
- **Branch:** `claude/w1-ide-detection`
- **Goal:** `platform.detect_ides()` finds VS Code, Cursor, IntelliJ IDEA, PyCharm, Android Studio (all versions/editions) on Windows; re-detect after a "not found" launch.
- **Read:** `docs/requirements.md` R12; `docs/architecture.md` §5 (`detect_ides`); `docs/tech_stack.md` §6.
- **Build:** in `windows.py`: read Uninstall keys (HKCU, HKLM 64/32-bit) with `winreg`; match names; derive exe paths; check known folders and JetBrains Toolbox; build `IdeInfo` with name/edition/version; dedupe by exe path. Wire re-detection in `app.py`.
- **Tests:** pure helper functions (name/version parsing, de-duplication) unit-tested with sample registry data; the registry reading itself is checked manually.
- **Manual checks:** M-ide-detect.
- **Done when:** your installed IDEs (VS Code, Cursor, IntelliJ IDEA 2026.2.1, PyCharm 2026.3, Android Studio as applicable) appear with correct names and open projects.
- **Learn:** the Windows registry, `winreg` keys/values, 32- vs 64-bit views, `glob`, separating parsing (testable) from reading (Windows-only).
  - Self-check: 1) Why check both HKCU and HKLM? 2) Why must the `.exe` exist? 3) Which part of W1 can be tested without the real registry?

## W2 — Global hotkey, start with Windows, Explorer
- **Where:** Local (Windows) — Windows APIs and the registry Run key. *Cloud-capable later: no.*
- **Model:** Opus — `ctypes`, native event filters.
- **Branch:** `claude/w2-hotkey-startup`
- **Goal:** Ctrl+Alt+P (or the chosen hotkey) toggles the panel from anywhere; clash at start → notification; Settings recorder registers for real and refuses taken shortcuts; start with Windows writes/removes the Run entry (installed app only); *Open folder in File Explorer* works.
- **Read:** `docs/requirements.md` R01, R04, R16, R18, R22; `docs/architecture.md` §5 (`start_hotkey`, `stop_hotkey`, `set_start_with_windows`, `open_in_file_manager`), §6; `docs/tech_stack.md` §6–7.
- **Build:** in `windows.py`: `RegisterHotKey`/`UnregisterHotKey` via `ctypes`, a `QAbstractNativeEventFilter` for `WM_HOTKEY`; Run key read/write; `os.startfile`. Wire into `app.py` and `settings_view.py`.
- **Tests:** contract still green; hotkey text → modifier/virtual-key mapping as a pure, tested function.
- **Manual checks:** M-hotkey, M-startup (from source: confirm it's skipped and logged; full check in F1), M-explorer.
- **Done when:** the hotkey works from any app and survives changing it in Settings.
- **Learn:** `ctypes` basics (loading `user32`, argument types), Windows messages, Qt native event filters, why no thread is needed.
  - Self-check: 1) What does `RegisterHotKey` return when the shortcut is taken? 2) How does the Windows message reach Python? 3) Why does start-with-Windows do nothing when running from source?

## W3 — Native Windows look
- **Where:** Local (Windows) — accent colours, acrylic and High Contrast must be seen. *Cloud-capable later: no.*
- **Model:** Opus — undocumented/version-specific Windows calls with safe fallbacks.
- **Branch:** `claude/w3-native-look`
- **Goal:** The panel matches Windows' flyout surface (accent/dark/light), updates live when Windows changes, uses acrylic with automatic solid fallback, square corners on Windows 11, respects Transparency, Show animations and High Contrast.
- **Read:** `docs/requirements.md` R19, R28; `docs/product_design_system.md` §2–3, §6, §8; `docs/architecture.md` §5 (`get_appearance`, `apply_window_material`), §9 (accent changes); `docs/tech_stack.md` §6.
- **Build:** `get_appearance()` (registry + `SystemParametersInfoW`; also read "Show animations" via `SPI_GETCLIENTAREAANIMATION` and pass it to the panel); accent from Qt palette; `apply_window_material()` (Windows 11 22H2+ backdrop / Windows 10 composition attribute / corners; return False on any failure); live updates via Qt palette/colour-scheme signals and on each panel show; High Contrast mode.
- **Tests:** theme tests extended for the high-contrast and fallback modes; contract green.
- **Manual checks:** M-look, M-high-contrast.
- **Done when:** changing your wallpaper (accent) recolours the open panel; turning Transparency off makes it solid.
- **Learn:** reading system settings, `ctypes` structures, safe fallbacks, reacting to system change signals.
  - Self-check: 1) Which three Windows values decide the surface? 2) What happens if acrylic fails? 3) How does the panel know the accent changed?

## C10 — Update check
- **Where:** Local (Windows). *Cloud-capable later: yes — HTTP and version logic.*
- **Model:** Sonnet.
- **Branch:** `claude/c10-update-check`
- **Goal:** Daily check of the latest GitHub release of `<owner>/navdeck` (owner = the GitHub username confirmed in S0, kept as one constant in `update_check.py`); newer → one notification (not repeated for the same version) + Settings line with *Download*; offline/private/error → silent.
- **Read:** `docs/requirements.md` R26; `docs/data_model.md` §2 (`notified_update`); `docs/architecture.md` §6; `docs/product_design_system.md` §4.7, §9.
- **Build:** `update_check.py` — `is_newer(latest, current) -> bool` (semver), `fetch_latest_version(timeout=10) -> str | None` (`urllib.request`, GitHub `releases/latest` API, User-Agent header), `UpdateChecker(QObject)` (timer 60 s then 24 h, background job, `update_available(str)` signal). Wire into `app.py`, tray, settings.
- **Tests:** `test_update_check.py` (version comparisons incl. `v` prefix; fetch failure → None using a fake opener).
- **Manual checks:** M-update (temporarily set the current version to 0.0.1 and point at a public test repo, or simulate the fetch).
- **Done when:** a simulated newer release shows the notification once and the Settings line.
- **Learn:** HTTP with `urllib`, JSON from an API, timeouts, comparing versions, timers.
  - Self-check: 1) Why does the check fail silently while the repo is private? 2) How do we avoid repeating the notification? 3) What does `1.10.0 > 1.9.0` need to compare correctly?

## F1 — Packaging, verification and release
- **Where:** Local (Windows) — builds the Windows installer and verifies on real Windows. *Cloud-capable later: no.*
- **Model:** Opus — packaging details and full final verification.
- **Branch:** `claude/f1-release`
- **Goal:** `NavDeck-Setup-1.0.0.exe` that installs per-user without admin, starts with Windows, upgrades over older versions, keeps data; all requirements verified; `docs/user_manual.md` and the full `README.md` written; version 1.0.0.
- **Read:** `docs/tech_stack.md` §11; `docs/requirements.md` (all, §6 targets); `docs/data_model.md` §1; `docs/product_design_system.md` §3 (icon).
- **Build:**
  1. `packaging/navdeck.spec` (one-folder, windowed, icon, version info), `packaging/version_info.txt`; build with `pyinstaller packaging/navdeck.spec`.
  2. `packaging/navdeck.iss` (per-user install to `%LOCALAPPDATA%\Programs\NavDeck`, Start menu shortcut, uninstaller that removes the Run entry, upgrade over older version, data folder untouched); build with Inno Setup.
  3. Set `__version__ = "1.0.0"`.
  4. Run every manual check (M-…) on the **installed** app, plus the non-functional targets (N01–N10): panel ≤ 0.2 s, start ≤ 3 s, idle ≤ 100 MB with ~50 projects.
  5. Write `docs/user_manual.md`: install, every feature, the data folder, what the "data couldn't be read" message means and how to use the kept broken file, hotkey clashes, missing folders, custom IDEs, updates (install over the top), SmartScreen warning, uninstalling.
  6. Write the full `README.md`: what/why, screenshots, features, install, run from source, project structure, "designed for Windows 11, tested on Windows 10", "Adding a new platform" (the contract functions in `platform_support/base.py`).
  7. Guide you to record a short demo video (what to show, in which order).
  8. **Guide Sabique to install Inno Setup 6** (https://jrsoftware.org/isdl.php) before step 2 if it isn't installed, and check it opens.
  9. **Open-source step (Sabique's decision at this point; ask before every outward-facing action):** walk him through Part C4 — decide which personal working files to keep or remove; if he wants them fully gone, create a fresh public repository with clean history and keep the private one as his archive; add a `LICENSE` (MIT in F1; **GPL-3.0 since 2026-12-23**) and a short `CONTRIBUTING.md`; double-check nothing secret is in the repo (`git log` / search for `.env`, tokens); make the repository public (`gh repo edit --visibility public --accept-visibility-change-consequences` or the GitHub settings page); create the GitHub release `v1.0.0` with `NavDeck-Setup-1.0.0.exe` attached (`gh release create v1.0.0 <installer> --title "NavDeck 1.0.0" --notes-file <notes>`); confirm the update check can now see the release.
- **Tests:** full `pytest` + Ruff; installer smoke test (install, run, uninstall, reinstall over).
- **Manual checks:** all M-… on the installed build.
- **Done when:** you use the installed NavDeck daily and every requirement in `docs/requirements.md` has passed its test or manual check.
- **Learn:** how PyInstaller bundles Python, spec files, Inno Setup basics, versioning, writing user docs, releasing.
  - Self-check: 1) Why one-folder instead of one-file? 2) Where does the installed app keep your projects, and why does an upgrade not lose them? 3) What must be true before making the repo public?

---

## Manual checks (Windows)

Referenced by every stage and by `docs/requirements.md` §8. Claude runs the relevant checks itself (B9) and reports them in the PR body's "How Claude tested it" section (decided 2026-12-10). Checks that need a person's hands or eyes on real hardware (the hotkey from other apps, start with Windows, the installer) are listed under "Not verified" until Claude can run them.

| ID | Check | Expected |
|---|---|---|
| M-grid | Run NavDeck with 7+ projects in `dev-data` | Seamless 3-column square grid, no borders on empty cells, names truncated with …, tooltip shows name + path |
| M-keyboard | Use ↓, arrows, Enter, Menu key, Esc | Highlight moves in 2-D; Esc flips back → clears search → hides |
| M-add | + button, drag 2 folders + 1 file, add a duplicate | Tiles appear; file rejected and duplicate highlighted, each with a message pop-up above the panel for 4 s |
| M-remove | Remove a project, click Undo; remove another and wait 5 s | Undo restores everything; second removal final; folder on disk untouched |
| M-pin | Pin via hover icon and via menu | Pinned tiles first with pin icon; order A→Z within groups |
| M-labels | Set each label, then No label | Correct pill colours; pill removed |
| M-missing | Rename a project folder in Explorer, open panel; click the tile; Locate; rename back | Tile dimmed + "Folder not found" within 2 s; flip shows two buttons; Locate keeps name; tile normal after rename back |
| M-open | Click a project | Notification "Opening … in …"; IDE opens the folder; panel stays open |
| M-new-window | Open two projects in VS Code | Two VS Code windows; first unchanged |
| M-open-with | Open with ▸ another IDE, then left-click | Other IDE opens once; left-click uses the usual IDE |
| M-saved-ide | Always open with ▸ PyCharm, restart NavDeck, click | PyCharm icon on tile; opens in PyCharm after restart |
| M-ide-detect | Start NavDeck; open Settings → Default IDE | All installed IDEs listed with edition/version |
| M-tray | Left-click tray icon twice; right-click | Panel toggles; menu shows 4 items; Quit exits |
| M-panel-position | Open panel with taskbar bottom (and, if possible, left/top); with two monitors | Corner 8 px from taskbar and edge; opens on the monitor with the mouse; ≤ 0.2 s |
| M-notifications | Trigger: open, saved IDE missing, no IDE, hotkey clash | Correct texts, one per event |
| M-single-instance | Start NavDeck again while running | Existing panel opens; still one tray icon |
| M-first-launch | Delete `dev-data\navdeck.json`, start | IDE picker → empty state → tray notification |
| M-settings | Toggle start with Windows, change default IDE, record a new hotkey, record "P", Reset all settings | Saved after restart; invalid hotkey message; reset keeps projects |
| M-hotkey | Press the hotkey in VS Code, browser, Explorer; press twice; change it | Panel toggles from anywhere; new hotkey works, old doesn't |
| M-startup | Installed app: sign out/in with toggle on, then off | Starts in tray when on; not when off |
| M-explorer | Right-click → Open folder in File Explorer | Explorer opens the folder |
| M-look | Accent on taskbar on (change wallpaper/accent), then off with dark and light mode; Transparency off | Surface matches Windows flyouts; updates live; solid when Transparency off; text readable |
| M-high-contrast | Turn on a High Contrast theme | Solid system colours, borders visible, everything readable |
| M-update | Simulate a newer release | One notification; Settings shows "… is available · Download"; Download opens the page |
| M-break | Corrupt `dev-data\navdeck.json` (type `{ broken`), start | No crash; file renamed `navdeck.broken-…json`; message; fresh start |

---

# Part H — Starting the first session (for Sabique)

1. Make sure **Git for Windows** and **Claude Code** are installed. These are the only two things Claude Code can't help with before it's running. If not: Git from https://git-scm.com/downloads/win; Claude Code from https://code.claude.com/docs/en/setup.
2. Put the planning documents (the unzipped `navdeck` folder) wherever **you** want the project to live.
3. Open the **Claude Code desktop app** → start a **new session** → choose **Local** (not cloud) → choose that folder.
4. Pick the model **Opus**.
   (Terminal alternative: open PowerShell in that folder — File Explorer: open the folder → click the address bar → type `powershell` → Enter — then run `claude` and choose `/model` → **Opus**.)
5. Type: **Read MASTER_PROMPT.md and start with Part 0.** (Don't paste the whole file — Claude reads it anyway, and pasting would use twice the space.)

Claude Code takes it from there: it checks your folder, walks you through every prerequisite, and waits for you at each step. Every session after this ends by giving you the exact prompt for the next stage.
