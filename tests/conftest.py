"""Shared test setup, loaded by pytest before any test runs.

It makes Qt run "offscreen" (no real windows open during tests) and offers two fixtures:
- fake_platform: stands in for navdeck.platform_support, with fixed answers;
- data_folder: an empty, temporary data folder for one test.
"""

import os
from collections.abc import Callable
from pathlib import Path

import pytest

from navdeck import ide_launcher
from navdeck import platform_support as platform
from navdeck.models import Appearance, IdeInfo, make_ide_id

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # Qt tests run without opening real windows


class FakePlatform:
    """Has the same functions as the platform contract (base.py), but with fixed answers.

    Tests change its attributes to set up a situation (for example hotkey_free = False) and read
    them afterwards to see what the app asked for (for example opened_folders).
    """

    def __init__(self):
        """Start with two IDEs, a mustard accent on a dark taskbar, and a free hotkey."""
        self.ides = [
            IdeInfo("c:\\fake\\code.exe", "VS Code", "vscode", "C:\\fake\\Code.exe", "1.100"),
            IdeInfo(
                "c:\\fake\\pycharm64.exe",
                "PyCharm 2026.2",
                "pycharm",
                "C:\\fake\\pycharm64.exe",
                "2026.2",
            ),
        ]
        self.appearance = Appearance(
            accent="#C9A227",
            accent_on_taskbar=True,
            dark_mode=True,
            transparency=True,
            high_contrast=False,
            animations=True,
        )
        self.material_works = True  # False = act as if the blur failed
        self.hotkey_free = True  # False = act as if another program has the hotkey
        self.hotkey: str | None = None  # the hotkey registered now, if any
        self.on_hotkey: Callable[[], None] | None = None  # call this to "press" the hotkey
        self.start_with_windows: bool | None = None  # last value set, None = never set
        self.opened_folders: list[Path] = []

    def detect_ides(self) -> list[IdeInfo]:
        """Return a copy of the fake IDE list."""
        return list(self.ides)

    def get_appearance(self) -> Appearance:
        """Return the fake Windows look."""
        return self.appearance

    def apply_window_material(self, hwnd: int, translucent: bool) -> bool:
        """Return True when the blur was asked for and material_works is True."""
        return translucent and self.material_works

    def start_hotkey(self, hotkey: str, on_pressed: Callable[[], None]) -> bool:
        """Remember the hotkey and its callback if the hotkey is free; return whether it is."""
        if not self.hotkey_free:
            return False
        self.hotkey = hotkey
        self.on_hotkey = on_pressed
        return True

    def stop_hotkey(self) -> None:
        """Forget the registered hotkey."""
        self.hotkey = None
        self.on_hotkey = None

    def set_start_with_windows(self, enabled: bool, exe_path: Path | None) -> None:
        """Remember the last on/off value."""
        self.start_with_windows = enabled

    def open_in_file_manager(self, folder: Path) -> None:
        """Remember the folder instead of opening a window."""
        self.opened_folders.append(folder)


@pytest.fixture
def fake_platform() -> FakePlatform:
    """A fresh FakePlatform for one test."""
    return FakePlatform()


@pytest.fixture
def data_folder(tmp_path: Path) -> Path:
    """An empty data folder inside pytest's temporary folder, deleted by pytest later."""
    folder = tmp_path / "NavDeck"
    folder.mkdir()
    return folder


@pytest.fixture
def still(fake_platform):
    """Windows' "Show animations" off: nothing slides or fades, tiles flip at once."""
    fake_platform.appearance.animations = False


class FakeLauncher:
    """Stands in for ide_launcher.launch: records what would have been started."""

    def __init__(self):
        self.calls: list[tuple[str, str]] = []  # (IDE name, folder)
        self.works = True  # False = act as if the IDE can't be started

    def __call__(self, ide: IdeInfo, folder: str) -> bool:
        self.calls.append((ide.name, folder))
        return self.works


@pytest.fixture
def launcher(monkeypatch, fake_platform) -> FakeLauncher:
    """Replace launching and the platform calls the panel makes. Test modules that open the panel
    ask for it with `pytestmark = pytest.mark.usefixtures("launcher")`."""
    fake = FakeLauncher()
    monkeypatch.setattr(ide_launcher, "launch", fake)
    monkeypatch.setattr(platform, "detect_ides", fake_platform.detect_ides)
    monkeypatch.setattr(platform, "open_in_file_manager", fake_platform.open_in_file_manager)
    monkeypatch.setattr(platform, "apply_window_material", fake_platform.apply_window_material)
    return fake


@pytest.fixture
def ides(fake_platform, data_folder) -> list[IdeInfo]:
    """VS Code and PyCharm as files that exist, so NavDeck counts them as installed."""
    found = []
    for file_name, name, kind in [
        ("Code.exe", "VS Code", "vscode"),
        ("pycharm64.exe", "PyCharm 2026.2", "pycharm"),
    ]:
        exe = data_folder / "ides" / file_name
        exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(b"")
        found.append(IdeInfo(make_ide_id(str(exe)), name, kind, str(exe)))
    fake_platform.ides = found
    return found
