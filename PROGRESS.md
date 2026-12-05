# NavDeck — Progress

**Purpose:** The living tracker: stage status, what's next, and every decision, departure and open question recorded during the build.
**Owns:** Current status; decisions made after planning; departures from the plan; open questions.
**Depends on:** `MASTER_PROMPT.md` (stage list). Updated at the end of every session.

---

## Next stage
**S0 — Setup and "Hello NavDeck"** · Local (Windows) · Opus · branch `claude/s0-setup`

## Stages

All stages run **locally (Windows)**.

| ID | Name | Model | Status |
|---|---|---|---|
| S0 | Setup and "Hello NavDeck" | Opus | In progress — stopped at step 6: Git init + first docs-only commit (steps 1–5 done: prerequisites OK, Python 3.14.10; `.gitignore` created as approved; `brainstorms/` will be committed) — folder `E:\Study materials\projects\navdeck` confirmed; doc check done |
| C1 | Data shapes and hotkey text | Sonnet | Not started |
| C2 | Project store (saving, rules, sorting, search) | Sonnet | Not started |
| C3 | IDE choosing, launching and folder checks | Sonnet | Not started |
| C4 | Platform layer skeleton and theme | Opus | Not started |
| C5 | The panel and the tile grid | Opus | Not started |
| C6 | Managing projects in the panel | Sonnet | Not started |
| C7 | Opening projects, IDE menus and missing folders | Sonnet | Not started |
| C8 | Tray, positioning, motion, single copy, notifications | Opus | Not started |
| C9 | IDE picker, Settings and first launch | Sonnet | Not started |
| W1 | Windows IDE detection | Opus | Not started |
| W2 | Global hotkey, start with Windows, Explorer | Opus | Not started |
| W3 | Native Windows look | Opus | Not started |
| C10 | Update check | Sonnet | Not started |
| F1 | Packaging, verification and release | Opus | Not started |

Status values: **Not started** · **In progress — stopped at step N: <what's next>** (so a new session can resume) · **Done** (with PR link and date).

## Decisions
Decisions made during the build (newest at the bottom). Format: `YYYY-MM-DD · Stage · Decision · Reason · Doc updated`.

- 2026-12-04 · Planning · All planning decisions approved (Phase 2 decision log, 50 decisions) · — · all docs
- 2026-12-04 · Planning · All stages run locally on Windows; cloud sessions optional, later · Learn one new thing at a time; every stage needs Windows testing anyway · MASTER_PROMPT Part D/E, CLAUDE.md §9, development_approach §3
- 2026-12-04 · S0 · Build backend for `pyproject.toml` is **setuptools** · Docs were silent; it's Python's standard, install-time only (not shipped), handles the src layout simply · tech_stack §3
- 2026-12-04 · S0 · Install Python 3.14 **without** "Add python.exe to PATH" · Python 3.15 is already the PC's default `python`; NavDeck only needs `py -3.14` + its venv, so other projects stay unchanged · MASTER_PROMPT Part A4
- 2026-12-04 · S0 · Git identity kept as already set (GitHub username as name; real email chosen over noreply) · Sabique's choice; revisit before going public in F1 · —
- 2026-12-04 · S0 · `.gitignore` approved exactly as MASTER_PROMPT Part C3; `brainstorms/` is committed while the repo is private · Keeps the planning reasoning next to the code; decide again in F1 · —

## Departures
Changes from the plan, and ideas deliberately deferred. Format: `YYYY-MM-DD · Stage · What changed / idea · Why`.

- (none yet)

## Open questions
Questions waiting for Sabique. Format: `YYYY-MM-DD · Stage · Question · Options`.

- (none)
