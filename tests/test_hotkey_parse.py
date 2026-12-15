"""Tests for hotkey.py: which hotkey texts are allowed, and how they are written back."""

import pytest

from navdeck.hotkey import format_hotkey, is_valid_hotkey, parse_hotkey, windows_codes

# parametrize runs the test once per row below (like it.each in Vitest).
VALID_HOTKEYS = ["Ctrl+Alt+P", "Ctrl+Shift+K", "Alt+F1", "Ctrl+9", "Alt+F12", "Ctrl+Alt+Shift+Z"]
INVALID_HOTKEYS = [
    "P",  # no modifier
    "Shift+P",  # Shift alone is not enough
    "Win+P",  # Win key not allowed
    "Ctrl+Alt",  # no normal key
    "Ctrl+P+Q",  # two normal keys
    "Ctrl+Space",  # Space is not a letter, number or F-key
    "Ctrl+F13",  # only F1-F12
    "Ctrl+Ctrl+P",  # repeated modifier
    "Ctrl+",  # key missing
    "",  # empty text
]


@pytest.mark.parametrize("text", VALID_HOTKEYS)
def test_valid_hotkey_is_accepted(text):
    """Allowed hotkeys are valid."""
    assert is_valid_hotkey(text)


@pytest.mark.parametrize("text", INVALID_HOTKEYS)
def test_invalid_hotkey_is_rejected(text):
    """Hotkeys that break a rule are invalid, and parse_hotkey gives back None."""
    assert not is_valid_hotkey(text)
    assert parse_hotkey(text) is None


def test_parse_hotkey_returns_modifiers_and_key():
    """parse_hotkey splits the text into a set of modifiers and the key."""
    assert parse_hotkey("Ctrl+Alt+P") == ({"Ctrl", "Alt"}, "P")


def test_parse_hotkey_ignores_case_and_spaces():
    """Hand-edited text like "ctrl + alt + p" is understood."""
    assert parse_hotkey("ctrl + alt + p") == ({"Ctrl", "Alt"}, "P")


def test_format_hotkey_always_uses_ctrl_alt_shift_order():
    """The order is fixed even though a set has no order."""
    assert format_hotkey({"Shift", "Alt", "Ctrl"}, "K") == "Ctrl+Alt+Shift+K"
    assert format_hotkey({"Alt"}, "F1") == "Alt+F1"


def test_parse_then_format_tidies_the_text():
    """Parsing messy text and formatting it gives the standard form saved in the data file."""
    modifiers, key = parse_hotkey("SHIFT+ctrl+k")
    assert format_hotkey(modifiers, key) == "Ctrl+Shift+K"


@pytest.mark.parametrize(
    ("text", "codes"),
    [
        ("Ctrl+Alt+P", (0x0003, 0x50)),  # MOD_CONTROL | MOD_ALT, the key code of P
        ("ctrl + alt + p", (0x0003, 0x50)),
        ("Ctrl+Shift+K", (0x0006, 0x4B)),
        ("Alt+9", (0x0001, 0x39)),
        ("Ctrl+F", (0x0002, 0x46)),  # the letter F, not an F-key
        ("Alt+F1", (0x0001, 0x70)),
        ("Ctrl+Alt+Shift+F12", (0x0007, 0x7B)),
    ],
)
def test_windows_codes_give_the_modifier_flags_and_key_code(text, codes):
    """The numbers RegisterHotKey expects (W2)."""
    assert windows_codes(text) == codes


@pytest.mark.parametrize("text", INVALID_HOTKEYS)
def test_windows_codes_refuse_a_hotkey_that_is_not_allowed(text):
    assert windows_codes(text) is None
