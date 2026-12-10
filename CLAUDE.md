# CLAUDE.md — NavDeck session rulebook

## 0. Top rule: simplicity
**Work as if you were 100 times more capable — and show it through simplicity: the simplest code that fully works; no unwanted complexity; simple, readable code is always better.** No speculative abstractions, no extra layers, no patterns "for later", no clever one-liners, no metaclasses, no deep inheritance, no unneeded libraries. Before writing code, ask: "Is there a simpler way that still works well?" — and use it. Do what regular small desktop apps do; add only what prevents real errors.

## 1. What NavDeck is
A small Windows tray app (Python 3.14 + PySide6 6.12) for opening development projects quickly. A hotkey (Ctrl+Alt+P) or tray click opens a panel above the tray showing projects as a seamless 3-column grid of square tiles; one click opens a project in its IDE, always in a new window. The panel copies Windows' own flyout look (accent/dark/light, acrylic). Windows 10 21H2+ and 11; tested on Windows 10.
Names: display **NavDeck**; repo, folder and package **navdeck** (`src/navdeck/`).

The owner, Sabique, is an **absolute Python beginner** (knows JavaScript, React, Node, MongoDB, Vitest, Git). The goal is to **build NavDeck first**; once the app works, a final teaching walkthrough explains how it works (decided 2026-12-09). While building, don't stop to teach.

## 2. Read order (every session)
1. `CLAUDE.md` (this file)
2. `PROGRESS.md` (status, decisions)
3. `MASTER_PROMPT.md` Parts B–F, then your stage in Part G
4. Only the document sections that stage lists

## 3. Documents and authority
| Subject | Winning document |
|---|---|
| Behaviour, acceptance criteria, glossary | `docs/requirements.md` |
| Look, sizes, colours, motion, **every UI string** | `docs/product_design_system.md` |
| Tools, libraries, versions | `docs/tech_stack.md` |
| Stored data, file locations | `docs/data_model.md` |
| Modules, platform contract, flows | `docs/architecture.md` |
| File locations and names | `docs/project_structure.md` |
| Workflow, testing, PRs, teaching, ending format | `docs/development_approach.md` |
| Stage order and content | `MASTER_PROMPT.md` |
| Status and recorded decisions | `PROGRESS.md` |
If this file disagrees with a document above, the document wins and this file gets fixed.
**Conflict rule:** if docs disagree or are silent on something you need — stop, ask Sabique (clickable question), record the answer in the owning doc and in `PROGRESS.md` → Decisions. Never pick silently. Never invent features.

## 4. Fixed stack
- Python 3.14, venv `.venv`, `pyproject.toml` (one file for deps + tool settings).
- Runtime dependency: **PySide6 `>=6.12,<6.13` only.**
- Dev: pytest, pytest-qt, Ruff, PyInstaller (`>=6.15,<7`). Installer: Inno Setup 6.
- Standard library first: json, pathlib, os, dataclasses, uuid, datetime, subprocess, logging, concurrent.futures, urllib.request, winreg, ctypes.
- Adding any dependency requires asking Sabique and recording it.

## 5. Architecture rules
- **Platform layer:** `winreg`, `ctypes` and Windows APIs are imported **only** in `src/navdeck/platform_support/windows.py`. Everything else calls `from navdeck import platform_support as platform`. `unsupported.py` keeps the app running on other systems.
- **Pure modules never import Qt:** `models`, `project_store`, `ide_launcher`, `hotkey`, `theme`.
- UI modules never touch `navdeck.json` or `subprocess` directly.
- Background threads only in `folder_check` and `update_check`; they never touch widgets — results return via Qt signals.
- Every change is saved immediately with the safe save (temp file + `os.replace`).
- Data folder: `%LOCALAPPDATA%\NavDeck\` (installed) / `dev-data\` (running from source, gitignored).

## 6. Code style (for a beginner reader)
- A docstring at the top of **every file** and on **every public function/class**.
- Short comments explaining **why** on non-obvious lines.
- Type hints on function inputs/outputs only.
- Small functions; clear names; no cleverness. Code an intern can follow.
- Ruff: default rules + import sorting, line length 100.

## 7. Naming
- Files/functions/variables `snake_case`; classes `PascalCase`; constants `UPPER_SNAKE_CASE`; private helpers `_leading_underscore`; tests `test_<what>_<expected>`.
- Design token and copy names exactly as in `docs/product_design_system.md`.
- **Branch:** `claude/<stage-id>-<short-kebab-name>` (fixes `claude/fix-<what>`, docs `claude/docs-<what>`).
- **Commit:** `<STAGE-ID>: <imperative summary under ~70 chars>` (or `Fix:` / `Docs:`), then a short bullet body (what + why). Never "update", "fix stuff", "wip". One commit per stage.
- **PR title** = commit title. **PR body:** What changed · Why · How Claude tested it (commands, results, screenshots looked at) · Not verified · Decisions for me.
- **No Claude attribution** in commits or PR bodies: no `Co-Authored-By: Claude …` line, no "Generated with Claude Code" line.

## 8. Commands
**For Sabique** (PowerShell, repo root):
```powershell
.\.venv\Scripts\Activate.ps1        # activate the virtual environment
pip install -e ".[dev]"             # install/update dependencies
python -m navdeck                   # run NavDeck from source (≈ npm run dev)
ruff format .                       # format first
ruff check .                        # then lint
pytest                              # run tests
pyinstaller packaging/navdeck.spec  # build dist/NavDeck/ (F1)
```
**For Claude Code itself** (its shell on Windows is Git Bash): never activate the venv; call its Python directly — `.venv/Scripts/python.exe -m pytest`, `-m ruff format .`, `-m ruff check .`, `-m pip install -e ".[dev]"`. **You test every stage yourself (decided 2026-12-10):** pytest (offscreen pytest-qt for UI); visual checks by rendering widgets offscreen with `QWidget.grab()` into PNGs in your scratchpad and looking at them; and where real Windows behaviour matters, run `.venv/Scripts/python.exe -m navdeck` **only in the background** (never in the foreground — it blocks until closed), capture its window, then stop it. Use `dev-data\` only (never Sabique's real NavDeck data); create sample projects with a tiny script or the C2 API.
Installer: compile `packaging/navdeck.iss` with Inno Setup (F1). No hot reload: quit NavDeck and re-run to see changes.

## 9. Where sessions run
- **Every stage runs locally on Sabique's Windows PC** — start: Claude Code desktop app → new session → **Local** (not cloud) → choose the `navdeck` folder → pick the recommended model → paste the prompt. (Terminal alternative: PowerShell in the folder → `claude` → `/model`.) Before each session: `git checkout main` + `git pull` (PowerShell or VS Code's terminal). His own commands (venv, `python -m navdeck`, `pytest`, `ruff`) stay PowerShell.
- Cloud sessions are optional and not used now (`MASTER_PROMPT.md` Part D). Each stage's "Cloud-capable later" note is information only.
- **Resuming:** if a session may end before the stage is done, update the stage's `PROGRESS.md` row to "In progress — stopped at step N: <next>"; a new session resumes there (`MASTER_PROMPT.md` Part B10).

## 10. Safety and honesty
- **Never commit secrets** (tokens, passwords, personal data, `.env`). Keep `.venv/`, `dev-data/`, `build/`, `dist/`, logs out of Git (full `.gitignore` in `MASTER_PROMPT.md` Part C3).
- **Ask before anything irreversible or outward-facing:** creating the GitHub repo, pushing, opening PRs, deleting files, changing repo visibility, publishing releases.
- Report outcomes honestly: what passed, what failed, what wasn't verified.
- If blocked, stop and explain with options. Don't loop on a failing approach.

## 11. Teaching rules
**Build first, teach at the end (decided 2026-12-09).** Per stage: no concept explanations, no learning checkpoints, no new `LEARNING.md` chapter. Keep the code readable (docstrings, why-comments) so it can be taught later.
- Before coding: one or two lines on what the stage will build — no plan lecture.
- If Sabique asks "why?" or "how does this work?" — answer that question briefly, then carry on.
- **After the app works (after F1):** a teaching walkthrough session writes the rest of `LEARNING.md` (template in `docs/development_approach.md` §6), covering stages C2 onward. The C1 chapter already exists.

## 12. Questions and guiding
- **Ask only when necessary** (decided 2026-12-09): when a doc conflict or gap truly needs his decision, or something is irreversible. Otherwise choose what a careful senior developer would, record it in `PROGRESS.md` → Decisions, and carry on. Use clickable options (recommended first, one-line reason).
- "You decide" → choose what a careful senior developer would pick for a beginner, explain in two lines, record it.
- Before coding each stage: check the listed docs for conflicts/gaps; ask; record in the owning doc + `PROGRESS.md` → Decisions.
- **Guide every step — never assume** Sabique already did something (installed a tool, activated `.venv`, pulled `main`). Give exact commands in their own code blocks, where to run them, and what he should see; wait for his result when the next step depends on it. Never assume his folder location, names or accounts — ask.
- **Guided-steps protocol (`MASTER_PROMPT.md` Part B3):** only for what Sabique must do himself — merging the PR, and anything on GitHub or his system (decided 2026-12-10: he no longer tests stages) — the complete guide first: why → every step → what he should see → what to do if it looks different; then, where the next step depends on it, a clickable "Did you do it?" question (Done · I'm stuck · I see something different · Explain again) → **wait** → verify where possible.
- **No learning checkpoints** while building (decided 2026-12-09); they return in the final teaching walkthrough.

## 13. Definition of done
Ruff clean · pytest green (new logic has tests) · **Claude checked it** (§14: tests, offscreen renders, a background run where real Windows matters, at least one "try to break it" check) · docstrings and why-comments · platform and pure-module rules respected · docs and `PROGRESS.md` updated (`LEARNING.md` only in the final teaching walkthrough) · no unnecessary complexity · no secrets.

## 14. "How Claude tests it" standard (every stage and fix; decided 2026-12-10)
Claude verifies every stage itself; Sabique only reviews and merges. In the PR body and the session ending, list:
1. `ruff format .`, `ruff check .`, `pytest` (through `.venv/Scripts/python.exe -m …`), with the results
2. Visual checks: what was rendered offscreen with `QWidget.grab()` (or captured from a background run) and what the PNGs showed
3. Real Windows checks: `python -m navdeck` started **in the background** with sample projects in `dev-data\`, its window captured, then stopped — and what was seen
4. At least one **"try to break it"** check (empty list, very long names, spaces/Unicode paths, corrupted `dev-data\navdeck.json`, many projects so the grid scrolls, hotkey twice)
5. What could not be verified (e.g. clicks and keys in the real window, things only a person can judge)

Merge steps for Sabique (in the session ending, part A): the PR link → *Files changed* → review → *Conversation* → *Merge pull request* → *Confirm merge* → *Delete branch*; then `git checkout main` and `git pull`, each in its own PowerShell code block, with what he should see.

## 15. Session ending format (final reply)
**Always in full:** every ending lists every step Sabique has to follow — review/merge clicks, the try-it steps, the next-session routine and the prompt. Never "same as before". (No testing part: Claude tests, decided 2026-12-10.)
1. **Stage explanation:** what we built, key decisions, what Claude tested and how (§14), what passed, what failed, what wasn't verified.
2. **"Your next steps"** — exactly three parts, written in full (A. Review and merge · B. Try it yourself (after merging) · C. Next session):
   - **A. Review and merge** — PR link; *Files changed* → review → *Conversation* → *Merge pull request* → *Confirm merge* → *Delete branch*; then `git checkout main` and `git pull`, each in its own code block; what to do if something looks wrong (don't merge; describe it in a new session → `claude/fix-<what>`).
   - **B. Try it yourself (after merging)** (decided 2026-12-10) — optional, for seeing the new stage work, not a required test. Numbered PowerShell steps, each command in its own code block, with exactly what Sabique should see after **each** step: 1) `cd` into the `navdeck` folder; 2) `git branch` → `* main`; 3) `.\.venv\Scripts\Activate.ps1` → `(.venv)` at the start of the prompt; 4) `pip install -e ".[dev]"` only if `pyproject.toml` changed (say explicitly whether it did); 5) `python -m navdeck` → what the terminal prints and what the window shows (it may open behind other windows — check the taskbar); 6) what to try for each new feature of the stage, with the expected result of each; 7) how to close it (× / Esc, or Ctrl+C in the terminal if stuck) → the prompt comes back.
   - **C. Next session** — next stage id + one line on what it builds; **Local (Windows)**; the **recommended model** and why; how to start it (first `git checkout main` + `git pull` in PowerShell or VS Code's terminal; then Claude Code desktop app → new session → **Local** (not cloud) → choose the `navdeck` folder → pick the recommended model → paste the prompt; Terminal alternative: PowerShell in the folder → `claude` → `/model`); and **the exact prompt to paste**, complete and self-contained, in one code block, starting with: *"Work as if you were 100 times more capable — shown through simplicity…"* and including: stage id, branch name, read order (including resuming from `PROGRESS.md` if the stage is in progress), and the standing rules (build first, no teaching during the build; Claude tests every stage itself and Sabique only merges (§8, §14); the "Try it yourself (after merging)" part; guide every step Sabique does himself without assuming; the guided-steps protocol; ask questions only when necessary, with clickable choices and a recommendation; conflict check; update docs + PROGRESS.md; call the venv's Python directly; platform-layer rule; never commit secrets; ask before irreversible actions; stop and explain if blocked; the testing standard; this ending format).

## 16. Model per stage
Opus: architecture, Windows APIs, hotkey, acrylic, tricky Qt window behaviour, packaging, final verification. Sonnet: routine features, small fixes, docs, tests. Each stage names its model.
