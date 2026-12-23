# Contributing to NavDeck

Thanks for your interest. NavDeck is a small app and wants to stay small: simple, readable code that does what regular small desktop apps do.

## Bugs and ideas

Open an issue. For a bug, say what you did, what you expected and what happened, plus your Windows version and the last lines of `%LOCALAPPDATA%\NavDeck\navdeck.log`. Remove any folder paths you'd rather not share.

Before proposing a feature, check *Out of scope (v1)* in `docs/requirements.md`.

## Changing the code

1. Set up from source (see `README.md` → *Building from source*).
2. Make a branch, keep the change focused, and follow the existing style: a docstring on every file and public function, short comments that explain *why*, type hints on inputs and outputs, no clever one-liners.
3. Respect the two architecture rules: Windows APIs (`winreg`, `ctypes`) only in `src/navdeck/platform_support/windows.py`, and no Qt in `models`, `project_store`, `ide_launcher`, `hotkey` or `theme`.
4. Add or update tests, then run:

   ```powershell
   ruff format .
   ruff check .
   pytest
   ```

5. Open a pull request saying what changed, why, and how you tested it. Your contribution is shared under NavDeck's licence, GPL-3.0.

Behaviour, look and texts are specified in `docs/` (requirements, design system). If your change alters them, update the document in the same pull request.

No new dependencies without discussing them in an issue first: the only runtime dependency is PySide6.
