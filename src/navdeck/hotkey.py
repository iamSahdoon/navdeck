"""Hotkey text rules (R18): read, check and write strings like "Ctrl+Alt+P".

Pure Python, no Qt. The Windows platform module (W2) uses windows_codes() to turn the text into
the numbers Windows' RegisterHotKey expects.
"""

# The modifier keys NavDeck allows, in the order they are always written.
MODIFIER_ORDER = ["Ctrl", "Alt", "Shift"]

# The "normal" keys allowed: letters A-Z, digits 0-9 and F1-F12 (decided in stage C1).
VALID_KEYS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") | {f"F{n}" for n in range(1, 13)}

# Windows' numbers for the modifier keys (MOD_ALT, MOD_CONTROL, MOD_SHIFT in RegisterHotKey).
WINDOWS_MODIFIERS = {"Alt": 0x0001, "Ctrl": 0x0002, "Shift": 0x0004}
VK_F1 = 0x70  # Windows' key code for F1; F2-F12 follow it one by one


def parse_hotkey(text: str) -> tuple[set[str], str] | None:
    """Split hotkey text into (modifiers, key), or return None if the hotkey is not allowed.

    Allowed: Ctrl and/or Alt, optional Shift, and exactly one letter, digit or F1-F12.
    Capitals and spaces don't matter, so "ctrl + alt + p" gives ({"Ctrl", "Alt"}, "P").
    """
    parts = [part.strip() for part in text.split("+")]
    key = parts[-1].upper()  # the last part is the key, the rest are modifiers
    modifiers = [part.capitalize() for part in parts[:-1]]

    if key not in VALID_KEYS:  # catches "Ctrl+Alt" (key "ALT"), "Ctrl+Space" and ""
        return None
    if len(set(modifiers)) != len(modifiers):  # a repeated modifier, like "Ctrl+Ctrl+P"
        return None
    # "<=" on sets means "is a subset of": every modifier must be Ctrl, Alt or Shift.
    # This rejects "Win+P" and "Ctrl+P+Q" (where "P" is in the modifier part).
    if not set(modifiers) <= set(MODIFIER_ORDER):
        return None
    if "Ctrl" not in modifiers and "Alt" not in modifiers:  # Shift alone or no modifier at all
        return None
    return set(modifiers), key


def is_valid_hotkey(text: str) -> bool:
    """Return True if the text is an allowed hotkey."""
    return parse_hotkey(text) is not None


def format_hotkey(modifiers: set[str], key: str) -> str:
    """Write a hotkey as text with the modifiers always in the order Ctrl, Alt, Shift."""
    # Going through MODIFIER_ORDER (not the set) fixes the order: a set has no order of its own.
    ordered = [name for name in MODIFIER_ORDER if name in modifiers]
    return "+".join(ordered + [key])


def windows_codes(text: str) -> tuple[int, int] | None:
    """Turn hotkey text into (modifier flags, key code) for Windows, or None if it isn't allowed.

    For example "Ctrl+Alt+P" gives (0x0003, 0x50): Ctrl (2) plus Alt (1), and the key code of P.
    """
    parsed = parse_hotkey(text)
    if parsed is None:
        return None
    modifiers, key = parsed
    flags = sum(WINDOWS_MODIFIERS[name] for name in modifiers)
    if len(key) > 1:  # F1-F12 (single letters, including "F" itself, have length 1)
        return flags, VK_F1 + int(key[1:]) - 1
    return flags, ord(key)  # Windows uses a letter's or digit's own ASCII code ("P" is 0x50)
