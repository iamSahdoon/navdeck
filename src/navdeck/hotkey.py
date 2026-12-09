"""Hotkey text rules (R18): read, check and write strings like "Ctrl+Alt+P".

Pure Python, no Qt. The Windows part that actually registers the hotkey comes later (W2);
it uses these functions to understand the text first.
"""

# The modifier keys NavDeck allows, in the order they are always written.
MODIFIER_ORDER = ["Ctrl", "Alt", "Shift"]

# The "normal" keys allowed: letters A-Z, digits 0-9 and F1-F12 (decided in stage C1).
VALID_KEYS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") | {f"F{n}" for n in range(1, 13)}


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
