"""The tray icon: NavDeck's icon by the clock, its menu and its notifications (R02, R23).

It decides nothing: it announces what the user chose with signals, and app.py connects them.
Copy: design system §9.
"""

from PySide6.QtCore import Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from navdeck.theme import style_sheet
from navdeck.tile_grid import ICONS_FOLDER

ASSETS_FOLDER = ICONS_FOLDER.parent
TRAY_ICON = ASSETS_FOLDER / "tray-light.svg"  # the white glyph, for a dark taskbar
TRAY_ICON_DARK = ASSETS_FOLDER / "tray-dark.svg"  # the dark glyph, for a light taskbar
APP_ICON = ASSETS_FOLDER / "navdeck.ico"

COPY = {
    "tray_open": "Open NavDeck",
    "tray_add": "Add project…",
    "tray_settings": "Settings",
    "tray_quit": "Quit NavDeck",
    "tray_tooltip": "NavDeck — {hotkey}",
    "title": "NavDeck",  # the title of every notification
    "n_first_launch": "NavDeck is running in your tray. Press {hotkey} to open it.",
    "n_data_broken": (
        "Your NavDeck data couldn't be read, so NavDeck started fresh. "
        "The old file was kept in the NavDeck data folder."
    ),
    "n_update": "NavDeck {version} is available",
    "n_hotkey_taken": "{hotkey} is used by another app. Choose a different shortcut in Settings.",
}


class Tray(QSystemTrayIcon):
    """NavDeck's tray icon with its right-click menu."""

    clicked = Signal()  # left-click on the icon: show or hide the panel
    open_requested = Signal()
    add_requested = Signal()
    settings_requested = Signal()
    quit_requested = Signal()

    def __init__(self, theme: dict, hotkey: str):
        """Build the icon, tooltip and menu. Call show() to put it in the tray."""
        super().__init__()
        self.set_hotkey(hotkey)
        self.menu = QMenu()
        self.menu.setObjectName("trayMenu")
        self.apply_theme(theme)
        self.menu.addAction(COPY["tray_open"], self.open_requested.emit)
        self.menu.addAction(COPY["tray_add"], self.add_requested.emit)
        self.menu.addAction(COPY["tray_settings"], self.settings_requested.emit)
        self.menu.addSeparator()
        self.menu.addAction(COPY["tray_quit"], self.quit_requested.emit)
        self.setContextMenu(self.menu)  # Windows shows it on right-click
        self.activated.connect(self._on_activated)
        self.click_opens_settings = False  # whether a click on the last notification does
        self.messageClicked.connect(self._on_message_clicked)

    def apply_theme(self, theme: dict) -> None:
        """Follow Windows' look: the glyph that shows on the taskbar, and the menu's colours."""
        self.setIcon(QIcon(str(TRAY_ICON_DARK if theme["light_taskbar"] else TRAY_ICON)))
        self.menu.setStyleSheet(style_sheet(theme))

    def set_hotkey(self, hotkey: str) -> None:
        """Show the current hotkey in the tooltip (also when the user changes it in Settings)."""
        self.setToolTip(COPY["tray_tooltip"].format(hotkey=hotkey))

    def notify(self, text: str, click_opens_settings: bool = False) -> None:
        """Show a Windows notification titled "NavDeck". With click_opens_settings, clicking it
        opens the Settings screen (the hotkey clash, R04)."""
        self.click_opens_settings = click_opens_settings
        self.showMessage(COPY["title"], text, QIcon(str(APP_ICON)))

    def _on_message_clicked(self) -> None:
        """A click on the notification: open Settings if that notification asked for it."""
        if self.click_opens_settings:
            self.settings_requested.emit()

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """Pass on a left-click. (The right-click menu is handled by Qt itself.)"""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.clicked.emit()
