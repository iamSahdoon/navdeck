# How this project is organised (for Sabique)

**Purpose:** A plain-language one-pager: what each document is for, how a stage works, how to start each session, how to review and test a PR, how to learn from `LEARNING.md`, and how questions work.
**Owns:** Nothing new — it explains the other documents in simple words.
**Depends on:** all documents, especially `development_approach.md`.

---

## The documents in one line each

| Document | Think of it as… |
|---|---|
| `CLAUDE.md` | The rulebook Claude Code reads at the start of every session. |
| `MASTER_PROMPT.md` | The build plan: a list of small stages (S0, C1, C2, …, F1), each with exactly what to build and test. |
| `PROGRESS.md` | The scoreboard: which stages are done, what's next, and every decision made along the way. |
| `LEARNING.md` | Your Python textbook, written about *your own app*, one chapter per stage. |
| `docs/requirements.md` | **What** NavDeck does (every feature, R01–R28). |
| `docs/product_design_system.md` | **How it looks** (colours, sizes, screens) and every word on screen. |
| `docs/tech_stack.md` | **Which tools** we use and why (with JavaScript comparisons). |
| `docs/data_model.md` | **What is saved** in `navdeck.json`. |
| `docs/architecture.md` | **How the code is split** into files and how they talk. |
| `docs/project_structure.md` | **Where every file goes**, naming rules, and which doc wins in a disagreement. |
| `docs/development_approach.md` | **How we work**: stages, testing, PRs, teaching. |

You don't need to read everything before starting. Read this page, skim `requirements.md`, then let each stage point you to what matters.

## How a stage works

1. You start a **Local** session in the Claude Code desktop app on your PC (see "Starting each session" below) and paste the stage prompt (each session ends by giving you the next one).
2. Claude Code reads the rules and the stage, checks the docs for gaps, and **asks you** anything that's your call. It guides you through every step with exact commands and what you should see, and in the early stages it **waits** for you after each task with a clickable "Did you do it?" question before continuing. It also checks your understanding of new concepts with "Does this make sense?".
3. It explains the plan, builds it on a new branch, explains new Python ideas as they appear, and runs the tests.
4. It updates `PROGRESS.md` and writes a chapter in `LEARNING.md`.
5. It opens a **pull request (PR)** and ends with three parts for you: **A. Review and merge**, **B. Try it yourself (after merging)** — optional steps to run the new stage and see it work, with what you should see at each step — and **C. Next session** (with the exact prompt).

## Where sessions run

Every stage runs **on your Windows PC**, in your `navdeck` folder. That way you can see and test everything (tray, hotkey, glass effect, accent colours, finding IDEs, start with Windows, the installer) in one place, and you learn one new thing at a time.

*Cloud sessions* (Claude Code at claude.ai/code on a Linux computer) exist, but we're not using them now. If you ever want to switch, `MASTER_PROMPT.md` Part D lists what that would need.

## Running NavDeck while it's being built (your `npm run dev`)

```powershell
cd <your navdeck folder>
.\.venv\Scripts\Activate.ps1     # turn on the project's Python environment
python -m navdeck                # start NavDeck from the source code
```
- Look in the **tray** (click ^ near the clock if hidden). Early stages may show a simple window instead — the stage tells you what to expect.
- **To see new code:** quit NavDeck (tray → *Quit NavDeck*, or press Ctrl+C in the terminal) and run `python -m navdeck` again. There's no hot reload like Vite.
- While running from source, NavDeck saves its data in the `dev-data\` folder inside the repo (never uploaded to GitHub), so testing never touches your real NavDeck.
- Run the checks: `ruff format .` (tidies the code, like Prettier), then `ruff check .` (finds mistakes, like ESLint), then `pytest` (tests, like Vitest). Qt tests run "offscreen", so no windows pop up while they run.

## Reviewing a PR

Since 2026-12-10 Claude tests every stage itself (tests, pictures of the panel, a run of the app in the background) and says in the PR what it checked and what it couldn't. You review and merge.

1. Read the PR's **How Claude tested it** and **Not verified** sections.
2. On GitHub: open the PR → **Files changed** (skim — you don't need to understand every line; read the comments and docstrings) → **Conversation** → **Merge pull request** → **Confirm merge** → **Delete branch**.
3. On your PC:
   ```powershell
   git checkout main
   ```
   ```powershell
   git pull
   ```
4. If something looks wrong: don't merge. Start a session describing what you saw; it will make a fix branch.

## Learning from `LEARNING.md`

After each stage, read its chapter: what was built, file by file, a line-by-line walkthrough of key code, new concepts, why decisions were made, a small exercise, and 3–5 self-check questions. Try the exercise yourself before moving on. If you can't answer a check question, ask in the next session — explaining is part of the job.

## When you have to do something yourself

For anything you must do yourself — merging the PR, and anything on GitHub or your PC — Claude Code writes the complete guide: why the step exists, every step, what you should see and what to do if it looks different; where the next step depends on it, a clickable question such as "Did you install Python 3.14?" (Done · I'm stuck · I see something different · Explain again). It **waits** for your answer and checks the result before moving on. It never assumes you've already done something, and it never chooses for you things that are yours to decide (like where the project folder lives).

## Questions go both ways

Claude Code asks you whenever something is your call or unclear — sometimes with clickable answers. You can ask it anything at any time: "why?", "explain that again", "is there a better way?". Saying "you decide" is fine; the choice and the reason get recorded in `PROGRESS.md`.

## Starting each session — checklist

1. Open PowerShell (or VS Code's terminal) **in your `navdeck` folder** (File Explorer → open the folder → click the address bar → type `powershell` → Enter).
2. Make sure you have the latest code:
   ```powershell
   git checkout main
   ```
   ```powershell
   git pull
   ```
3. Open the **Claude Code desktop app** → start a **new session** → choose **Local** (not cloud) → choose your `navdeck` folder.
4. Pick the model the stage recommends (Opus or Sonnet).
5. Paste the **stage prompt** from part C of the previous session's final message.
   *(Terminal alternative for steps 3–4: in PowerShell in the folder, run `claude`, then `/model`.)*
6. When it finishes: **review and merge** the PR (part A of the session's last message).

If a session stops early (for example a usage limit), just start a new one with the same prompt. `PROGRESS.md` records where it stopped, and the new session continues from there.
