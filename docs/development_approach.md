# NavDeck — Development approach

**Purpose:** Explains *how* NavDeck is built: the simplicity principle, the stage workflow, where sessions run, naming of branches/commits/PRs, the definition of done, the teaching and questioning rules, the testing standard, the "how Claude tests it" standard, the session ending format, conflicts, and which model to use.
**Owns:** Workflow and process rules for every coding session.
**Depends on:** All other docs. Summarised in `CLAUDE.md`; applied by `MASTER_PROMPT.md`.
**Authority:** For anything about process, this document wins.

---

## 1. The simplicity principle (top rule)

> Work as if you were 100 times more capable than usual — a world-class engineer — and show it through **simplicity**: the simplest code that fully meets the requirement, easy for a beginner to read, with no unwanted complexity, no speculative abstractions and no unnecessary libraries. Clean, small modules make the code scalable. Before writing code, ask "is there a simpler way that still works well?" — and use it.

In practice:
- Plain functions and small classes. No metaclasses, no deep inheritance, no clever one-liners, no design patterns "for later".
- Standard library first; one runtime dependency (PySide6).
- Do what regular small desktop apps do; add only what prevents real errors.
- Deferred ideas are written down (in `PROGRESS.md` → Departures/ideas), never built "just in case".

## 2. Stage workflow

One stage per session. Every stage, in this order:
1. **Read** `CLAUDE.md` → `PROGRESS.md` → `MASTER_PROMPT.md` Parts B–F and the stage in Part G → only the document sections it names.
2. **Check** for conflicts or gaps between those sections; ask about each (clickable questions); record answers in the owning doc and `PROGRESS.md` → Decisions.
3. **Say the plan in one or two lines** before coding (no lecture; teaching happens at the end of the app, §6).
4. **Create the branch** (§4).
5. **Build** in small steps (no teaching during the build, §6). If the session may end before the stage is done, record "In progress — stopped at step N: <next>" in `PROGRESS.md` so the next session resumes there.
6. **Test**: `ruff format .`, then `ruff check .` clean, `pytest` green (Claude runs these through `.venv/Scripts/python.exe -m …`), plus Claude's own visual and Windows checks (§9).
7. **Update** `PROGRESS.md` and any doc the stage changed.
8. **One commit** → push → **open the PR** (§4).
9. **End** with the session ending format (§10).
10. You review and merge (you no longer test stages yourself — decided 2026-12-10). Then `git checkout main` and `git pull`.

## 3. Where sessions run

**Every stage runs locally on your Windows PC**: Claude Code desktop app → new session → **Local** (not cloud) → choose the `navdeck` folder → pick the recommended model → paste the prompt. (Terminal alternative: PowerShell in the folder → `claude` → `/model`.) Before each session, run `git checkout main` and `git pull` (PowerShell or VS Code's terminal). Local sessions can see and test everything, including the tray, hotkey, acrylic, accent colours, IDE detection, start with Windows and the installer.

Rules:
- Claude Code's own commands run in Git Bash on Windows, so it never activates the venv; it calls `.venv/Scripts/python.exe -m …` directly. It runs NavDeck itself only **in the background** (never in the foreground — it blocks until closed), captures its window to look at it, then stops it; data stays in `dev-data\`. Commands written for you stay PowerShell.
- Qt tests run "offscreen" (no windows pop up), set once in `tests/conftest.py`.
- Claude tests every stage itself (§9); you review and merge (decided 2026-12-10).

*Cloud sessions* (claude.ai/code, Linux) are optional and not used now. `MASTER_PROMPT.md` Part D notes what a later switch would need, and each stage's "Cloud-capable later" note says which stages could move.

## 4. Branch, commit and PR naming

- **Branch:** `claude/<stage-id>-<short-kebab-name>` — e.g. `claude/s0-setup`, `claude/c2-project-store`. Fixes: `claude/fix-<what>`. Docs: `claude/docs-<what>`.
- **Commit:** starts with the stage id (or `Fix:` / `Docs:`), an imperative summary under ~70 characters, then a short body of bullets (what changed and why). Never "update", "fix stuff", "wip".
  ```
  C2: Add project store with safe saving

  - ProjectStore loads/saves navdeck.json (temp file + os.replace)
  - Tolerant reading with defaults; broken files kept and renamed
  - Tests for add, duplicate, remove/undo, broken file
  ```
- **PR title** = commit title. **PR body** sections: **What changed** · **Why** · **How Claude tested it** (commands, results, screenshots looked at) · **Not verified** (honest) · **Decisions for me**.
- **No Claude attribution:** commits and PR bodies never include a `Co-Authored-By: Claude …` line or a "Generated with Claude Code" line (Sabique's choice, 2026-12-05).

## 5. Definition of done (every stage)

- [ ] `ruff format --check .` and `ruff check .` pass (format first, then lint).
- [ ] `pytest` is green (new tests added for new logic).
- [ ] Claude checked it (§9): tests, offscreen renders, a background run where real Windows matters, at least one "try to break it" check.
- [ ] Docstrings on every new file and public function/class; "why" comments on non-obvious lines.
- [ ] No OS-specific import outside `platform_support/windows.py`; no Qt import in pure modules.
- [ ] Docs updated if anything was decided or changed; `PROGRESS.md` updated (`LEARNING.md` only in the final teaching walkthrough).
- [ ] No unnecessary complexity added (re-read the diff asking "is there a simpler way?").
- [ ] Never commit secrets (tokens, passwords, personal data). `dev-data/` and `.venv/` are ignored.

## 6. Teaching standard

**Decided 2026-12-09: build the app first, teach at the end.** While building there are no concept explanations, no checkpoints and no per-stage `LEARNING.md` chapter. If you ask "why?" or "how does this work?", the session answers briefly and carries on. After the app works (after F1), a teaching walkthrough session explains how it works, stage by stage, and writes the remaining `LEARNING.md` chapters (C1's already exists). If you can't explain a part of your own app afterwards, the job isn't done.
- **Code style for beginners:** a docstring at the top of every file and on every public function/class; short comments explaining *why*; simple code an intern can follow.
- **In the final teaching walkthrough, add a section to `LEARNING.md` per stage:**
  1. **What we built**
  2. **File by file** — what each file does and how they connect
  3. **Key code walkthrough** — 2–4 snippets explained line by line
  4. **Concepts and libraries** — the new ideas, simply
  5. **Why these decisions** — and what would break otherwise
  6. **Try it yourself** — commands, plus one small exercise to practise the concept
  7. **Check yourself** — 3–5 questions, answers at the end
- Add the concepts to the index at the top of `LEARNING.md`.

## 7. Questions and guiding

- **Ask only when necessary** (decided 2026-12-09): a doc conflict or gap that needs your decision, or something irreversible. Otherwise pick what a careful senior developer would and record it. Use clickable questions (recommended option first, one-line reason).
- If Sabique says "you decide" / "I don't know": pick what a careful senior developer would choose for a beginner, explain why in two lines, and record it.
- Record answers in the owning doc and `PROGRESS.md` → Decisions.
- **Guide every step — never assume.** Don't assume Sabique has installed a tool, activated `.venv`, pulled `main` or signed in to `gh`; check or ask him to run a command and report. Give exact commands in their own code blocks, where to run them, and what he should see. Wait for his result when the next step depends on it. Explain briefly why each step exists. Never assume his folder location, names or accounts — ask.
- **Guided-steps protocol** (`MASTER_PROMPT.md` Part B3): for every task Sabique must do himself — why → exact steps → what he should see → a clickable "Did you do it?" question (Done · I'm stuck · I see something different · Explain again) → wait for his answer → verify where possible. Strict for every task in S0–C5; afterwards for anything new (W1, F1, going public) or anything that changes his system or GitHub. From 2026-12-10 that means merging the PR and anything on GitHub or his system — he no longer tests stages.
- **Learning checkpoints:** none while building (decided 2026-12-09); they return in the final teaching walkthrough.

## 8. Testing approach

Three layers:
1. **Unit tests (pytest)** for all pure logic: `project_store` (add, duplicate, remove/undo, pin, label, locate, saved IDE, settings, reset, safe save, broken file), sorting, search, `folder_check` (temp folders; a slow path simulated with a fake checker), `ide_launcher` (ordering, fallbacks, commands — with fake IDE lists), `hotkey`, `theme` (contrast), `update_check` (version compare; offline). They don't need Windows-specific behaviour.
2. **Offscreen UI tests (pytest-qt)**: a few tests that create the panel with a fake platform and a temp data folder, with Qt in "offscreen" mode (no windows appear; set in `tests/conftest.py` since S0) — adding shows a tile, search filters, arrow keys move the highlight, Esc order, Undo restores, first-launch picker → empty state, settings saved.
3. **Windows checks (run by Claude)**: listed per stage in `MASTER_PROMPT.md` (IDs `M-…`), for things only real Windows shows: tray, hotkey, acrylic, accent/dark/light, positioning, IDE detection and launching, start with Windows, installer.

**Fake platform:** `tests/conftest.py` provides a small object with the same functions as the platform contract, returning fixed values (e.g. two fake IDEs, a mustard accent, `start_hotkey` returning True or False). The app receives it in place of the real platform module. *Why: logic and UI can be tested on any OS without touching Windows.*

## 9. "How Claude tests it" standard (every stage and fix; decided 2026-12-10)

Claude verifies every stage itself in the session; you only review and merge. The PR body and the session ending list:
1. **Checks:** `ruff format .`, `ruff check .`, `pytest` (through `.venv/Scripts/python.exe -m …`) and their results.
2. **Visual checks:** widgets rendered offscreen with `QWidget.grab()` to PNGs in Claude's scratchpad, and what they showed.
3. **Real Windows checks:** `python -m navdeck` started **in the background** (never in the foreground — it blocks) with sample projects in `dev-data\` (never your real NavDeck data), its window captured and looked at, then stopped.
4. **At least one "try to break it" check** — e.g. an empty list, very long names, a path with spaces or Unicode, a corrupted `dev-data\navdeck.json`, many projects so the grid scrolls, the hotkey pressed twice.
5. **Not verified:** what Claude could not check, said honestly.

## 10. Session ending format (every session's final reply)

**Always in full (Sabique's rule, 2026-12-09):** the ending lists every step Sabique has to follow — review and merge (each click, then `git checkout main` and `git pull`), the try-it steps, the next-session routine and the complete prompt. Never shorten to "same as last time" or "as before".

1. **The stage explanation:** what we built, key decisions, what Claude tested and how (§9), what passed, what failed, what wasn't verified.
2. **"Your next steps"**, with exactly three parts, written out in full (no testing part since 2026-12-10; part B added 2026-12-10):
   - **A. Review and merge** — the PR link; on GitHub: *Files changed* → review → *Conversation* → *Merge pull request* → *Confirm merge* → *Delete branch*. Then, each in its own code block:
     ```powershell
     git checkout main
     ```
     ```powershell
     git pull
     ```
     What to do if something looks wrong: don't merge; describe the problem in a new session (fix branch `claude/fix-<what>`), or comment on the PR.
   - **B. Try it yourself (after merging)** (decided 2026-12-10) — optional, for seeing the new stage work, not a required test. Numbered PowerShell steps, each command in its own code block, with exactly what Sabique should see after **each** step: 1) `cd` into the `navdeck` folder; 2) `git branch` → `* main`; 3) `.\.venv\Scripts\Activate.ps1` → `(.venv)` at the start of the prompt; 4) `pip install -e ".[dev]"` only if `pyproject.toml` changed (say explicitly whether it did); 5) `python -m navdeck` → what the terminal prints and what the window shows (it may open behind other windows — check the taskbar); 6) what to try for each new feature of the stage, with the expected result of each; 7) how to close it (× / Esc, or Ctrl+C in the terminal if stuck) → the prompt comes back.
   - **C. Next session** — the next stage id and one line on what it builds; **Local (Windows)**; the **recommended model** and why; how to start it (first `git checkout main` + `git pull` in PowerShell or VS Code's terminal; then Claude Code desktop app → new session → **Local** (not cloud) → choose the `navdeck` folder → pick the recommended model → paste the prompt; Terminal alternative: PowerShell in the folder → `claude` → `/model`); and **the exact prompt to paste**, complete and self-contained, in one code block. The prompt starts with the simplicity principle ("Work as if you were 100 times more capable — shown through simplicity…") and includes: stage id, branch name, read order (including resuming from `PROGRESS.md`), and the standing rules (build first, no teaching during the build; Claude tests every stage itself and you only merge; the "Try it yourself (after merging)" part; guide every step you do yourself without assuming; the guided-steps protocol; ask questions only when necessary, with clickable choices and a recommendation; conflict check; update docs + `PROGRESS.md`; call the venv's Python directly; platform-layer rule; never commit secrets; ask before irreversible or outward-facing actions; stop and explain if blocked; the testing standard; the ending format).

## 11. Conflict rule

If documents disagree, or are silent on something the stage needs: **stop, ask, record** — clickable question to you → answer written into the owning document (see `project_structure.md` §4) and `PROGRESS.md` → Decisions. Never pick silently.

## 12. Model per stage

| Use | Model | Why |
|---|---|---|
| Architecture-heavy stages, Windows APIs (`ctypes`/registry), hotkey, acrylic, tricky Qt behaviour (positioning, animations, focus), packaging, final verification | **Opus** | Highest reasoning quality where mistakes are subtle and costly. |
| Routine features, small fixes, docs, tests, copy changes | **Sonnet** | Fast and cheaper; plenty for well-specified work. |

Trade-off: Opus costs more usage per session; using Sonnet for well-specified routine stages keeps quality high where it matters and saves usage elsewhere. Each stage in `MASTER_PROMPT.md` names its recommended model.

## 13. Safety and honesty rules

- Ask before anything irreversible or outward-facing (creating the GitHub repo, pushing, opening PRs, deleting files, changing repo visibility).
- Report outcomes honestly: what passed, what failed, what wasn't verified.
- If blocked (a tool fails, Windows behaves unexpectedly): stop and explain, with options.
