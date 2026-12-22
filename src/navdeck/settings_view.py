"""The Settings screen: Start with Windows, Default IDE, Global hotkey, Reset (R16-R18, R27).

Every change applies at once and is saved by the store. The view never touches Windows itself:
it announces "Start with Windows" changes with a signal, and asks the app (through
`change_hotkey`) whether a new hotkey could be registered. Copy and look: design §4.7, §9.
"""

from collections.abc import Callable

from PySide6.QtCore import QSize, Qt, QUrl, Signal
from PySide6.QtGui import QAction, QDesktopServices, QIcon, QKeySequence, QTransform
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QStyle,
    QStyleOptionButton,
    QStylePainter,
    QToolButton,
    QVBoxLayout,
    QWidget,
    QWidgetAction,
)

from navdeck import __version__
from navdeck.hotkey import VALID_KEYS, format_hotkey, parse_hotkey
from navdeck.models import DEFAULT_HOTKEY, IdeInfo
from navdeck.project_store import ProjectStore
from navdeck.theme import SIZES
from navdeck.tile_grid import colored_icon, ide_icon, set_spaced_icon
from navdeck.update_check import RELEASES_PAGE

COPY = {
    "set_startup": "Start with Windows",
    "set_default_ide": "Default IDE",
    "set_hotkey": "Global hotkey",
    "set_hotkey_recording": "Press your shortcut…",
    "set_hotkey_reset": "Reset to Ctrl+Alt+P",
    "set_hotkey_invalid": "Use Ctrl or Alt with one letter, number or F-key.",
    "set_hotkey_taken": "That shortcut is in use by another app. Try another.",
    "set_reset": "Reset all settings",
    "set_reset_button": "Reset",
    "set_reset_done": "Settings reset",
    "set_remove_custom_tooltip": "Remove {ide}",
    "footer_version": "NavDeck v{version}",
    "footer_update": "NavDeck {version} is available · Download",
    "menu_browse_ide": "Browse for IDE…",
    "toggle_on": "On",
    "toggle_off": "Off",
}

ROW_HEIGHT = 44  # a settings row (design §4.7)
DROPDOWN_WIDTH = 260
# Spacing inside the dropdown and its list (design §4.7): the icon starts 12 px from the left
# edge with 8 px to the text; the ▾ and the list's ✓ end 13 px from the right edge.
ARROW_SIZE = 16  # the drawn chevron is about 10 × 5 inside this square
ARROW_INSET = 10  # from the square's right side to the button's edge: the chevron ends at 13
# What is left for the name: 260 minus 36 before it (12 + icon 16 + gap 8) and 32 after it
# (the ▾ and 9 px of space before it).
DROPDOWN_TEXT_ROOM = DROPDOWN_WIDTH - 36 - 32
COLUMN_WIDTH = 24  # the ✓ and × columns of the list; their 16 px icons sit in the middle
# Keys that only change what "Ctrl+…" means; the shortcut is complete when another key comes.
MODIFIER_KEYS = {
    Qt.Key.Key_Control,
    Qt.Key.Key_Alt,
    Qt.Key.Key_AltGr,
    Qt.Key.Key_Shift,
    Qt.Key.Key_Meta,
}


def shortcut_text(modifiers: Qt.KeyboardModifier, key: int) -> str:
    """Write a pressed shortcut as text, e.g. "Ctrl+Shift+K". It may not be allowed: whether
    it is, is for hotkey.parse_hotkey() to say."""
    parts = []
    for modifier, name in [
        (Qt.KeyboardModifier.ControlModifier, "Ctrl"),
        (Qt.KeyboardModifier.AltModifier, "Alt"),
        (Qt.KeyboardModifier.ShiftModifier, "Shift"),
        (Qt.KeyboardModifier.MetaModifier, "Win"),  # never allowed, but must not be dropped
    ]:
        if modifiers & modifier:
            parts.append(name)
    parts.append(QKeySequence(key).toString())
    return "+".join(parts)


class HotkeyRecorder(QPushButton):
    """A button that shows the hotkey; click it, then press the new shortcut (R18)."""

    recorded = Signal(str)  # the pressed shortcut as text (maybe not allowed)

    def __init__(self):
        """Create the recorder, not recording."""
        super().__init__()
        self.setObjectName("textButton")
        self.recording = False
        self.hotkey = ""  # what the button shows when it isn't recording
        self.clicked.connect(self._start)

    def set_hotkey(self, hotkey: str) -> None:
        """Show this hotkey (and stop recording)."""
        self.hotkey = hotkey
        self._stop()

    def _start(self) -> None:
        """Wait for the shortcut."""
        self.recording = True
        self.setText(COPY["set_hotkey_recording"])

    def _stop(self) -> None:
        """Stop waiting and show the hotkey again."""
        self.recording = False
        self.setText(self.hotkey)

    def keyPressEvent(self, event) -> None:
        """While recording: Esc cancels, a modifier alone is ignored, any other key completes."""
        if not self.recording:
            super().keyPressEvent(event)
        elif event.key() == Qt.Key.Key_Escape:
            self._stop()
        elif event.key() not in MODIFIER_KEYS and event.key() != Qt.Key.Key_unknown:
            self._stop()
            # Qt names the typed character: Shift+1 is "!", and other keyboard layouts give other
            # letters. Windows' own key code is the key itself, and for letters and digits it is
            # the same number as Qt's.
            code = event.nativeVirtualKey()
            key = code if chr(code) in VALID_KEYS else event.key()
            self.recorded.emit(shortcut_text(event.modifiers(), key))

    def focusOutEvent(self, event) -> None:
        """Clicking or tabbing away cancels recording."""
        self._stop()
        super().focusOutEvent(event)


class DropdownButton(QPushButton):
    """The Default IDE button: the current IDE's icon and name, and a ▾ that opens the list.

    Qt draws its own ▾ where no style-sheet rule can move it, and once a rule moves it Qt ignores
    the button's padding. So the button is drawn without Qt's ▾, and paints its own (design §4.7).
    """

    def __init__(self, theme: dict):
        """Create the button; setMenu() gives it its list."""
        super().__init__()
        self.setObjectName("dropdown")
        self.apply_theme(theme)

    def apply_theme(self, theme: dict) -> None:
        """Draw the ▾ in the theme's text colour (again when Windows' look changes)."""
        # Fluent's chevron points right; a quarter turn makes it point down.
        right = colored_icon("chevron-right", theme["text"], ARROW_SIZE)
        self.arrow = right.transformed(QTransform().rotate(90))
        self.arrow.setDevicePixelRatio(right.devicePixelRatio())  # stay sharp when scaled
        self.update()

    def paintEvent(self, event) -> None:
        """Draw the button as usual but without Qt's ▾, then the chevron at the right."""
        painter = QStylePainter(self)
        option = QStyleOptionButton()
        self.initStyleOption(option)
        option.features &= ~QStyleOptionButton.ButtonFeature.HasMenu  # no Qt ▾
        painter.drawControl(QStyle.ControlElement.CE_PushButton, option)
        x = self.width() - ARROW_INSET - ARROW_SIZE
        painter.drawPixmap(x, (self.height() - ARROW_SIZE) // 2, self.arrow)


class _IdeRow(QWidget):
    """One line of the Default IDE list: icon and name, a ✓ on the current one, and a × on a
    custom IDE (a detected one can't be removed). `remove_column` keeps the × column free on
    the other rows too, so every ✓ lines up."""

    chosen = Signal()
    removed = Signal()

    def __init__(self, ide: IdeInfo, ticked: bool, theme: dict, remove_column: bool):
        """Build the row for this IDE."""
        super().__init__()
        self.setObjectName("ideRow")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)  # so the hover colour shows
        name = QPushButton(ide.name.replace("&", "&&"))  # "&&" shows one "&"
        name.setObjectName("ideChoice")
        set_spaced_icon(name, ide_icon(ide.exe_path), 16)
        name.setFixedHeight(30)
        name.setCursor(Qt.CursorShape.PointingHandCursor)
        name.clicked.connect(self.chosen)
        tick = QLabel()
        tick.setFixedWidth(COLUMN_WIDTH)
        tick.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if ticked:
            tick.setPixmap(colored_icon("checkmark", theme["text"], 16))
        row = QHBoxLayout(self)
        # The menu's 1 px border + 7 px + 4 px around the centred 16 px icon + the ✓'s own 1 px
        # margin: the ✓ ends 13 px from the edge, like in the right-click menus.
        row.setContentsMargins(0, 0, 7, 0)
        row.setSpacing(4)
        row.addWidget(name, stretch=1)
        row.addWidget(tick)
        if ide.kind == "custom":
            remove = QToolButton()
            remove.setObjectName("headerButton")
            remove.setIcon(colored_icon("dismiss", theme["text_secondary"], 16))
            remove.setIconSize(QSize(16, 16))
            remove.setFixedSize(COLUMN_WIDTH, COLUMN_WIDTH)
            remove.setAutoRaise(True)
            remove.setToolTip(COPY["set_remove_custom_tooltip"].format(ide=ide.name))
            remove.setAccessibleName(remove.toolTip())
            remove.clicked.connect(self.removed)
            row.addWidget(remove)
        elif remove_column:
            row.addSpacing(COLUMN_WIDTH)  # an empty × column


class SettingsView(QWidget):
    """The settings rows. `get_ides()` gives the IDEs to list, `browse_ide()` asks the user for
    an IDE program (None if cancelled) and `change_hotkey(text)` tries to start using a new
    hotkey and says whether it worked."""

    start_with_windows_changed = Signal(bool)  # the app writes it into Windows (R16)

    def __init__(
        self,
        store: ProjectStore,
        theme: dict,
        get_ides: Callable[[], list[IdeInfo]],
        browse_ide: Callable[[], IdeInfo | None],
        change_hotkey: Callable[[str], bool],
    ):
        """Build the screen; call refresh() each time it is shown."""
        super().__init__()
        self.store = store
        self.theme = theme
        self.get_ides = get_ides
        self.browse_ide = browse_ide
        self.change_hotkey = change_hotkey

        self.toggle = QPushButton()
        self.toggle.setObjectName("toggle")
        self.toggle.setCheckable(True)
        self.toggle.setFixedWidth(72)
        self.toggle.setAccessibleName(COPY["set_startup"])
        self.dropdown = DropdownButton(theme)
        self.dropdown.setFixedWidth(DROPDOWN_WIDTH)
        self.dropdown.setAccessibleName(COPY["set_default_ide"])
        self.menu = QMenu(self)  # the list that drops down from the button
        self.menu.setObjectName("ideMenu")
        self.dropdown.setMenu(self.menu)
        self.recorder = HotkeyRecorder()
        self.recorder.setAccessibleName(COPY["set_hotkey"])
        self.recorder.setFixedWidth(160)
        self.reset_hotkey = QPushButton(COPY["set_hotkey_reset"])
        self.reset_hotkey.setObjectName("linkButton")
        self.reset_hotkey.setCursor(Qt.CursorShape.PointingHandCursor)
        self.hotkey_message = QLabel()  # "invalid" or "taken", under the recorder
        self.hotkey_message.setObjectName("small")
        self.hotkey_message.setWordWrap(True)
        self.hotkey_message.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.reset_button = QPushButton(COPY["set_reset_button"])
        self.reset_button.setObjectName("textButton")
        self.reset_button.setAccessibleName(COPY["set_reset"])
        self.reset_message = QLabel()  # "Settings reset"
        self.reset_message.setObjectName("small")
        footer = QLabel(COPY["footer_version"].format(version=__version__))
        footer.setObjectName("small")
        self.update_line = self._build_update_line()  # hidden until a newer release is found

        hotkey_extra = QWidget()
        extra = QVBoxLayout(hotkey_extra)
        extra.setContentsMargins(0, 0, 0, 6)
        extra.setSpacing(2)
        extra.addWidget(self.reset_hotkey, alignment=Qt.AlignmentFlag.AlignRight)
        extra.addWidget(self.hotkey_message)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._row(COPY["set_startup"], self.toggle))
        layout.addWidget(self._row(COPY["set_default_ide"], self.dropdown))
        layout.addWidget(self._row(COPY["set_hotkey"], self.recorder, hotkey_extra))
        layout.addWidget(self._row(COPY["set_reset"], self.reset_button, self.reset_message))
        layout.addSpacing(SIZES["gap_section"])
        layout.addWidget(footer)
        layout.addWidget(self.update_line)

        self.toggle.toggled.connect(self._toggled)
        self.menu.aboutToShow.connect(self._fill_menu)
        self.menu.hovered.connect(self._mark_active_row)
        self.recorder.recorded.connect(self._hotkey_recorded)
        self.reset_hotkey.clicked.connect(lambda: self._hotkey_recorded(DEFAULT_HOTKEY))
        self.reset_button.clicked.connect(self._reset)
        self.refresh()

    def apply_theme(self, theme: dict) -> None:
        """Use a new theme (Windows' look changed). The style sheet comes from the panel."""
        self.theme = theme  # the Default IDE list is built with it each time it opens
        self.dropdown.apply_theme(theme)

    def _build_update_line(self) -> QWidget:
        """The footer's "NavDeck 1.1.0 is available · Download" line, not shown yet (R26)."""
        self.update_text = QLabel()
        self.update_text.setObjectName("small")
        download = QPushButton()
        download.setObjectName("linkButton")
        download.setProperty("small", True)  # the theme gives it the footer's small size
        download.setCursor(Qt.CursorShape.PointingHandCursor)
        download.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(RELEASES_PAGE)))
        self.download_button = download
        line = QWidget()
        row = QHBoxLayout(line)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        row.addWidget(self.update_text)
        row.addWidget(download)
        row.addStretch()
        line.setVisible(False)
        return line

    def show_update(self, version: str) -> None:
        """Show that a newer NavDeck is out; *Download* opens its release page in the browser."""
        text, _, link = COPY["footer_update"].format(version=version).partition(" · ")
        self.update_text.setText(text + " ·")
        self.download_button.setText(link)
        self.update_line.setVisible(True)

    def _row(self, text: str, control: QWidget, below: QWidget | None = None) -> QFrame:
        """A 44 px row: the label on the left and the control on the right, a hairline under it.
        `below` is an optional extra line (messages) inside the row."""
        row = QFrame()  # a QFrame, because a plain QWidget ignores a border rule
        row.setObjectName("settingsRow")
        line = QWidget()
        line.setFixedHeight(ROW_HEIGHT)
        line_layout = QHBoxLayout(line)
        line_layout.setContentsMargins(0, 0, 0, 0)
        line_layout.addWidget(QLabel(text))
        line_layout.addStretch()
        line_layout.addWidget(control)
        column = QVBoxLayout(row)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)
        column.addWidget(line)
        if below is not None:
            column.addWidget(below)
        return row

    def refresh(self) -> None:
        """Show what the store holds now (call it each time the screen is shown)."""
        self.toggle.blockSignals(True)  # setting the value here must not count as a change
        self.toggle.setChecked(self.store.settings.start_with_windows)
        self.toggle.blockSignals(False)
        self._show_toggle_text()
        self._show_current_ide()
        self.recorder.set_hotkey(self.store.settings.hotkey)
        self.hotkey_message.setText("")
        self.hotkey_message.setVisible(False)
        self.reset_message.setText("")
        self.reset_message.setVisible(False)

    def focus_first(self) -> None:
        """Put the keyboard on the first control; Tab moves down the rows."""
        self.toggle.setFocus()

    # --- Start with Windows (R16) -----------------------------------------------------------

    def _show_toggle_text(self) -> None:
        """The toggle says "On" or "Off"."""
        self.toggle.setText(COPY["toggle_on"] if self.toggle.isChecked() else COPY["toggle_off"])

    def _toggled(self, enabled: bool) -> None:
        """The user flipped the toggle: save it and tell the app."""
        self.store.set_start_with_windows(enabled)
        self._show_toggle_text()
        self.start_with_windows_changed.emit(enabled)

    # --- Default IDE (R17) ------------------------------------------------------------------

    def _current_ide(self) -> IdeInfo | None:
        """The default IDE; with none chosen (or a vanished one) the first, as opening does."""
        ides = self.get_ides()
        for ide in ides:
            if ide.id == self.store.settings.default_ide:
                return ide
        return ides[0] if ides else None

    def _show_current_ide(self) -> None:
        """Show the default IDE on the dropdown button; without any IDE it offers Browse."""
        ide = self._current_ide()
        if ide is None:
            self.dropdown.setIcon(QIcon())  # no icon
            self.dropdown.setText(COPY["menu_browse_ide"])
            self.dropdown.setToolTip("")
            return
        set_spaced_icon(self.dropdown, ide_icon(ide.exe_path), 16)
        self.dropdown.ensurePolished()  # measure with the style sheet's font, not the default
        metrics = self.dropdown.fontMetrics()
        shown = metrics.elidedText(ide.name, Qt.TextElideMode.ElideRight, DROPDOWN_TEXT_ROOM)
        self.dropdown.setText(shown.replace("&", "&&"))  # "&&" shows one "&"
        self.dropdown.setToolTip(ide.name)  # the full name, when it was cut

    def _fill_menu(self) -> None:
        """Fill the drop-down list just before it opens: the IDEs, a line, then Browse."""
        self.menu.setMinimumWidth(DROPDOWN_WIDTH)
        self.menu.clear()
        current = self._current_ide()
        ides = self.get_ides()
        any_custom = any(ide.kind == "custom" for ide in ides)
        for ide in ides:
            ticked = current is not None and ide.id == current.id
            row = _IdeRow(ide, ticked, self.theme, remove_column=any_custom)
            row.chosen.connect(lambda ide=ide: self._choose_ide(ide))
            row.removed.connect(lambda ide=ide: self._remove_ide(ide))
            action = QWidgetAction(self.menu)
            action.setDefaultWidget(row)
            # Enter on the row the arrow keys are on triggers its action, not the row's button.
            action.triggered.connect(lambda checked=False, ide=ide: self._choose_ide(ide))
            self.menu.addAction(action)
        if ides:
            self.menu.addSeparator()
        self.menu.addAction(COPY["menu_browse_ide"], self._browse)

    def _mark_active_row(self, active: QAction) -> None:
        """Highlight the row the arrow keys (or the mouse) are on: Qt draws nothing behind a
        widget row by itself."""
        for action in self.menu.actions():
            if isinstance(action, QWidgetAction):
                row = action.defaultWidget()
                row.setProperty("active", action == active)
                # Make the style sheet look at the property again, for the row and its name
                # (in High Contrast the name changes colour too).
                for widget in [row, *row.findChildren(QWidget)]:
                    widget.style().unpolish(widget)
                    widget.style().polish(widget)

    def _choose_ide(self, ide: IdeInfo) -> None:
        """An IDE was picked from the list: it is the default from now on."""
        self.store.set_default_ide(ide.id)
        self.menu.close()
        self._show_current_ide()

    def _remove_ide(self, ide: IdeInfo) -> None:
        """The × on a custom IDE: forget it (R12). If it was the default, R10's fallbacks apply."""
        self.store.remove_custom_ide(ide.id)
        self.menu.close()
        self._show_current_ide()

    def _browse(self) -> None:
        """ "Browse for IDE…": the chosen program becomes a custom IDE and the default."""
        ide = self.browse_ide()
        if ide is not None:
            self._choose_ide(ide)

    # --- Hotkey (R18) -----------------------------------------------------------------------

    def _say_hotkey(self, text: str) -> None:
        """Show (or clear) the line under the recorder."""
        self.hotkey_message.setText(text)
        self.hotkey_message.setVisible(bool(text))

    def _hotkey_recorded(self, text: str) -> None:
        """A shortcut was pressed or reset was clicked: use it if it is allowed and free."""
        parsed = parse_hotkey(text)
        if parsed is None:
            self._say_hotkey(COPY["set_hotkey_invalid"])
            return
        hotkey = format_hotkey(*parsed)
        if not self.change_hotkey(hotkey):  # the old hotkey stays
            self._say_hotkey(COPY["set_hotkey_taken"])
            return
        self.store.set_hotkey(hotkey)
        self.recorder.set_hotkey(hotkey)
        self._say_hotkey("")

    # --- Reset all settings (R27) -----------------------------------------------------------

    def _reset(self) -> None:
        """Restore the three settings at once, without asking. Projects and custom IDEs stay.
        If another app has Ctrl+Alt+P, the current hotkey stays, with the "in use" line."""
        old_hotkey = self.store.settings.hotkey
        self.store.reset_settings()
        self.store.set_hotkey(old_hotkey)  # becomes Ctrl+Alt+P below, if Windows lets us have it
        ides = self.get_ides()
        self.store.set_default_ide(ides[0].id if ides else None)  # "re-chosen by the fixed order"
        self.start_with_windows_changed.emit(True)
        self.refresh()
        self._hotkey_recorded(DEFAULT_HOTKEY)
        self.reset_message.setText(COPY["set_reset_done"])
        self.reset_message.setVisible(True)
