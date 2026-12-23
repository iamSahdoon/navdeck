# Contributing to NavDeck

Thanks for your interest. NavDeck is a small app and wants to stay small: simple, readable code that does what regular small desktop apps do.

## Bugs and ideas

Open an issue. For a bug, say what you did, what you expected and what happened, plus your Windows version and the last lines of `%LOCALAPPDATA%\NavDeck\navdeck.log`. Remove any folder paths you'd rather not share.

Before proposing a feature, check *Out of scope (v1)* in `docs/requirements.md`. macOS and Linux support is the exception: help is welcome, see below.

## macOS and Linux

NavDeck runs only on Windows today, and its maintainer works on Windows. If you'd like to bring it to your system:

1. Leave a comment in the [macOS](https://github.com/iamSahdoon/navdeck/issues/25) or [Linux](https://github.com/iamSahdoon/navdeck/issues/26) issue, so two people don't build the same thing. One part is enough; it doesn't have to be everything.
2. Read `README.md` → *Adding a new platform*.
3. Test on your own computer, and name the system version (on Linux also the desktop) in your pull request.

A new version is marked as experimental at first. NavDeck on Windows must keep working as it does now.

## Changing the code

1. Set up from source (see `README.md` → *Building from source*).
2. Make a branch, keep the change focused, and follow the existing style: a docstring on every file and public function, short comments that explain *why*, type hints on inputs and outputs, no clever one-liners.
3. Respect the two architecture rules: system-specific code (on Windows `winreg` and `ctypes`) only in that system's file in `src/navdeck/platform_support/`, and no Qt in `models`, `project_store`, `ide_launcher`, `hotkey` or `theme`.
4. Add or update tests, then run:

   ```powershell
   ruff format .
   ruff check .
   pytest
   ```

5. Open a pull request saying what changed, why, and how you tested it. Your contribution is shared under NavDeck's licence, GPL-3.0.

Behaviour, look and texts are specified in `docs/` (requirements, design system). If your change alters them, update the document in the same pull request.

No new dependencies without discussing them in an issue first: the only runtime dependency is PySide6.
