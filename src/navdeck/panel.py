"""The panel: NavDeck's one window, with the header, the search box and the project grid.

It is a frameless window that stays on top, above the tray corner of the screen with the mouse.
It slides in and out, and hides only on Esc, ×, the tray icon or the hotkey (R03).

It shows the store's projects as tiles, filters them while you type, and shows an empty state
or a "no results" message when there is nothing to show. Projects are added (+ button, empty
state button, drag-and-drop), pinned, labelled and removed (with Undo) here: the panel asks the
store, which saves at once, and then redraws the grid from the store.
A click opens a project in an IDE (ide_launcher decides which one and starts it). Folders are
checked every time the panel shows and again on click; a missing one is never opened.
It also switches between three screens: the project screen, Settings (gear, ← Back, the tray's
*Settings*) and the first-launch IDE picker. Copy and look: design system §4, §9.
It wears Windows' look of the moment (R19): it says when Windows' colours may have changed
(`look_changed`), and app.py answers with apply_theme(). Behind its surface is Windows' blur.
"""

import os
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QEasingCurve, QEvent, QPoint, QRect, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QCursor, QGuiApplication, QIcon, QPainter, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from navdeck import ide_launcher
from navdeck import platform_support as platform
from navdeck.folder_check import FolderChecker, find_missing
from navdeck.ide_picker_view import IdePickerView
from navdeck.models import IdeInfo, Project
from navdeck.project_store import ProjectStore
from navdeck.settings_view import SettingsView
from navdeck.theme import MOTION, SIZES, SLIDE_DISTANCE, style_sheet
from navdeck.tile_grid import IN, OUT, Glide, TileGrid, colored_icon, to_qcolor

UNDO_MS = 5000  # how long the Undo bar stays (design system §3, `undo_bar`)
MESSAGE_MS = 4000  # how long the message pop-up stays (design system §3, `message_popup`)
UNDO_NAME_WIDTH = 280  # the longest the name in "<name> removed" may get before "…"

# Every text the panel shows, under its key from the design system (§9).
COPY = {
    "title": "NavDeck",
    "settings_title": "Settings",
    "settings_back_tooltip": "Back",
    "picker_title": "Choose your default IDE",
    "btn_add_tooltip": "Add project",
    "btn_settings_tooltip": "Settings",
    "btn_hide_tooltip": "Hide NavDeck",
    "search_placeholder": "Search projects",
    "empty_title": "Add your first project",
    "empty_body": "Choose a folder or drag one here. It opens in your IDE with one click.",
    "empty_button": "Add project",
    "empty_tip": "Tip: press {hotkey} to open NavDeck.",
    "no_results": 'No projects match "{query}"',
    "clear_search": "Clear search",
    "undo_text": "{name} removed",
    "undo_button": "Undo",
    "msg_duplicate": "{name} is already in NavDeck",
    "msg_drop_file": "Drop a folder, not a file",
    "msg_locate_duplicate": "That folder is already in NavDeck",
    "browse_filter": "Programs (*.exe)",
    # Notifications: sent with the `notify` signal; the tray icon shows them.
    "n_opening": "Opening {name} in {ide}…",
    "n_saved_ide_missing": "{saved} was not found. Opening in {default} (default) instead.",
    "n_default_ide_missing": (
        "{default} was not found. Opened in {other} instead. Change your default IDE in Settings."
    ),
    "n_no_ide": "No IDE found. Choose one in Settings.",
    "n_launch_failed": "Couldn't open {name} in {ide}. Try Open with, or check the IDE.",
}


# The screens the panel can show, and the title each one has in the header.
SCREEN_TITLES = {
    "project": COPY["title"],
    "settings": COPY["settings_title"],
    "picker": COPY["picker_title"],
}


def _accept_any_hotkey(hotkey: str) -> bool:
    """The default for Panel's change_hotkey: every hotkey works (tests and stand-alone use)."""
    return True


# One step "towards the taskbar" for each edge it can be on: (x, y).
TOWARDS = {"bottom": (0, 1), "top": (0, -1), "left": (-1, 0), "right": (1, 0)}


def taskbar_edge(screen: QRect, available: QRect) -> str:
    """Which side of the screen the taskbar is on: the side the available area is cut on.

    With no taskbar there (another monitor, or auto-hide) it counts as "bottom".
    """
    if available.top() > screen.top():
        return "top"
    if available.left() > screen.left():
        return "left"
    if available.right() < screen.right():
        return "right"
    return "bottom"


def panel_position(screen: QRect, available: QRect, size: QSize) -> QPoint:
    """Where the panel's top-left corner goes: the corner nearest the tray, 8 px from the
    taskbar and the screen edge (R03). `available` is the screen without the taskbar."""
    gap = SIZES["panel_gap_to_taskbar"]
    edge = taskbar_edge(screen, available)
    # The tray is at the right end of a top or bottom taskbar, at the bottom of a side one.
    if edge == "left":
        x = available.x() + gap
    else:
        x = available.x() + available.width() - gap - size.width()
    if edge == "top":
        y = available.y() + gap
    else:
        y = available.y() + available.height() - gap - size.height()
    return QPoint(x, y)


class MessagePopup(QWidget):
    """The message pop-up (design §4.10): a one-line strip that slides out of the panel for 4 s,
    above it (below it when the taskbar is at the top of the screen).

    It is a small window of its own, owned by the panel so it stays in front of it. It never
    takes the keyboard focus. A new message replaces the current one and starts the 4 s again.
    """

    def __init__(self, panel: Panel, theme: dict):
        """Create the hidden strip for this panel."""
        flags = (
            Qt.WindowType.Tool  # a helper window of the panel: no taskbar button, stays in front
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        super().__init__(panel, flags)
        self.panel = panel
        self.theme = theme
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFixedSize(SIZES["panel_width"], SIZES["message_height"])
        self.label = QLabel()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(SIZES["panel_padding"], 0, SIZES["panel_padding"], 0)
        layout.addWidget(self.label)
        self.glide = Glide(self, lambda _value: self.place())  # 0 = tucked in, 1 = out
        self.glide.finished.connect(self._glided)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(MESSAGE_MS)
        self.timer.timeout.connect(self._slide_back)

    def show_message(self, text: str) -> None:
        """Slide `text` out of the panel (replacing any message) and take it back after 4 s."""
        if not self.panel.is_open():
            return  # the panel was hidden meanwhile: a strip on its own would make no sense
        self.label.setText(text)
        self.setAccessibleName(text)  # screen readers announce it
        self.place()
        self.show()
        self.raise_()
        self._glide_to(1, OUT)
        self.timer.start()  # start() on a running timer starts the 4 s again

    def place(self) -> None:
        """Put the strip beside the panel; while sliding it is nearer the panel and fainter."""
        panel = self.panel
        gap = SIZES["message_gap"]
        spot = panel.rest_position()
        tucked = round((1 - self.glide.position) * SLIDE_DISTANCE)
        if panel.edge() == "top":
            y = spot.y() + panel.height() + gap - tucked
        else:
            y = spot.y() - gap - self.height() + tucked
        self.move(spot.x(), y)
        self.setWindowOpacity(self.glide.position)

    def dismiss(self) -> None:
        """Hide at once (the panel is hiding)."""
        self.timer.stop()
        self.glide.stop()
        self.glide.position = 0.0
        self.hide()

    def _slide_back(self) -> None:
        """The 4 s are over: slide back into the panel."""
        self._glide_to(0, IN)

    def _glide_to(self, target: float, curve: QEasingCurve.Type) -> None:
        """Slide out (1) or back (0), or jump there when Windows' animations are off."""
        self.glide.go(target, MOTION["message_popup"], curve, self.theme["animations"])

    def _glided(self) -> None:
        """A slide finished: once tucked in, hide the window."""
        if self.glide.position == 0:
            self.hide()

    def paintEvent(self, event) -> None:
        """Paint the panel's surface colour and a 1 px hairline border, like the panel."""
        painter = QPainter(self)
        painter.fillRect(self.rect(), to_qcolor(self.theme["surface"]))
        painter.setPen(to_qcolor(self.theme["hairline"]))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))


class SearchBox(QLineEdit):
    """The search box. It announces ↓ so the panel can move the highlight into the grid, and
    Enter held down counts once."""

    down_pressed = Signal()

    def keyPressEvent(self, event) -> None:
        """Report ↓ and ignore a repeating Enter; every other key types as usual."""
        if event.key() == Qt.Key.Key_Down:
            self.down_pressed.emit()
        elif event.isAutoRepeat() and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            return  # otherwise holding Enter would open the project many times
        else:
            super().keyPressEvent(event)


class Panel(QWidget):
    """The panel window: header (title, +, gear, ×), search box, and the project grid."""

    notify = Signal(str)  # a notification text; app.py decides where it appears
    first_launch_done = Signal()  # the IDE picker was finished (Continue or Skip), R20
    look_changed = Signal()  # Windows' look may have changed: the app re-reads it (R19)

    def __init__(
        self,
        store: ProjectStore,
        theme: dict,
        detected_ides: list[IdeInfo] | None = None,
        change_hotkey: Callable[[str], bool] = _accept_any_hotkey,
    ):
        """Build the panel for the store's projects, coloured by the theme.

        `detected_ides` is what platform.detect_ides() found; custom IDEs come from the store.
        `change_hotkey(text)` is the app's hook for a new hotkey: it returns False when the
        hotkey can't be used (Settings then keeps the old one).
        """
        # Tool: no taskbar button. Frameless: no title bar. On top: stays over the IDEs.
        flags = (
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        super().__init__(None, flags)
        # See-through window, so Windows' blur can show behind the painted surface.
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.store = store
        self.theme = theme
        self.blur = False  # whether Windows' blur is on behind the panel right now
        self.screen_of_panel = None  # the screen it opened on; None until show_panel()
        self.home = QPoint()  # where it rests there
        self.hiding = False  # sliding away right now
        self.glide = Glide(self, lambda _value: self._place())  # 0 = away, 1 = shown
        self.glide.finished.connect(self._glided)
        QGuiApplication.instance().screenRemoved.connect(self._on_screen_removed)
        self.detected_ides = list(detected_ides or [])
        self.missing_ids: set[str] = set()  # projects whose folder wasn't there at last check
        self.checker = FolderChecker()
        self.checker.finished.connect(self._on_folders_checked)
        self.setWindowTitle(COPY["title"])
        self.setFixedWidth(SIZES["panel_width"])
        self.setAcceptDrops(True)  # folders dragged from File Explorer are added (R05)
        self.removed_project: Project | None = None  # the latest removal, while Undo is possible
        self.current_screen = "project"  # "project", "settings" or "picker" (not `screen`: that
        # name already belongs to QWidget)

        self.search = SearchBox()
        self.search.setPlaceholderText(COPY["search_placeholder"])
        self.search.setAccessibleName(COPY["search_placeholder"])
        self.search.setFixedHeight(SIZES["search_height"])
        self.search_icon = self.search.addAction(QIcon(), QLineEdit.ActionPosition.LeadingPosition)
        self.search.setAcceptDrops(False)  # a dropped folder must reach the panel, not the text

        self.grid = TileGrid(theme, self._ide_choices)
        self.empty_state = self._build_empty_state()
        self.no_results = self._build_no_results()
        self.undo_bar = self._build_undo_bar()
        self.message = MessagePopup(self, theme)
        self.settings_view = SettingsView(
            store, theme, self._ides, self.pick_ide_exe, change_hotkey
        )
        self.picker = IdePickerView()
        self.undo_timer = QTimer(self)
        self.undo_timer.setSingleShot(True)
        self.undo_timer.setInterval(UNDO_MS)
        self.undo_timer.timeout.connect(self._end_undo)
        self.undo_glide = Glide(self, self._undo_bar_step)  # 0 = hidden, 1 = fully up
        self.undo_glide.finished.connect(self._undo_glided)

        # The padded content sits inside a 1 px margin, so the Undo bar below it can span the
        # whole panel without covering the panel's border. 1 + 9 keeps the 10 px padding.
        # A layout inside the layout (not a widget), so measuring the panel measures it too.
        content_layout = QVBoxLayout()
        padding = SIZES["panel_padding"] - SIZES["hairline_width"]
        content_layout.setContentsMargins(padding, padding, padding, padding)
        content_layout.setSpacing(SIZES["gap_section"])
        content_layout.addWidget(self._build_header())
        content_layout.addWidget(self.search)
        # Only one of these three is visible at a time (see refresh()). Hidden widgets take no
        # space, so the panel's height follows whichever one is shown.
        content_layout.addWidget(self.grid)
        content_layout.addWidget(self.empty_state)
        content_layout.addWidget(self.no_results)
        content_layout.addWidget(self.settings_view)
        content_layout.addWidget(self.picker)

        layout = QVBoxLayout(self)
        border = SIZES["hairline_width"]
        layout.setContentsMargins(border, border, border, border)
        layout.setSpacing(0)
        layout.addLayout(content_layout)
        layout.addWidget(self.undo_bar)  # hidden until a project is removed

        self.search.textChanged.connect(self.refresh)
        self.search.down_pressed.connect(self._enter_grid)
        self.search.returnPressed.connect(self.grid.open_highlighted)
        self.grid.leave_top.connect(self._back_to_search)
        self.grid.typed.connect(self._type_into_search)
        self.grid.open_requested.connect(self.open_project)
        self.grid.open_with_requested.connect(self.open_project)
        self.grid.browse_ide_requested.connect(self.browse_for_ide)
        self.grid.saved_ide_chosen.connect(self._set_saved_ide)
        self.grid.explorer_requested.connect(self._show_in_explorer)
        self.grid.locate_requested.connect(self.locate_folder)
        self.grid.pin_toggled.connect(self._toggle_pin)
        self.grid.label_chosen.connect(self._set_label)
        self.grid.remove_requested.connect(self.remove_project)
        self.add_button.clicked.connect(self.ask_for_folder)
        self.empty_button.clicked.connect(self.ask_for_folder)
        self.settings_button.clicked.connect(self.show_settings)
        self.back_button.clicked.connect(lambda: self._show_screen("project"))
        self.picker.browse_requested.connect(self._browse_from_picker)
        self.picker.finished.connect(self._picker_finished)

        self.apply_theme(theme)  # the colours, icons and style sheet
        self._show_screen("project")  # hides the two other screens
        self.search.setFocus()  # R03: the search box has focus when the panel shows

    # --- Building the parts -----------------------------------------------------------------

    def _build_header(self) -> QWidget:
        """Return the header row: ← (Settings only) and the title on the left; +, gear and × on
        the right. The title and the buttons shown change with the screen."""
        self.title_label = QLabel(COPY["title"])
        self.title_label.setObjectName("title")
        self.back_button = self._header_button("arrow-left", COPY["settings_back_tooltip"])
        self.add_button = self._header_button("add", COPY["btn_add_tooltip"])
        self.settings_button = self._header_button("settings", COPY["btn_settings_tooltip"])
        self.hide_button = self._header_button("dismiss", COPY["btn_hide_tooltip"])
        self.hide_button.clicked.connect(self.hide_panel)

        header = QWidget()
        header.setFixedHeight(SIZES["header_height"])
        row = QHBoxLayout(header)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2)
        row.addWidget(self.back_button)
        row.addWidget(self.title_label)
        row.addStretch()
        row.addWidget(self.add_button)
        row.addWidget(self.settings_button)
        row.addWidget(self.hide_button)
        return header

    def _header_button(self, icon_name: str, tooltip: str) -> QToolButton:
        """Return a 28×28 icon button (apply_theme() gives it its icon)."""
        size = SIZES["icon_header"]
        button = QToolButton()
        button.setObjectName("headerButton")
        button.setProperty("icon_name", icon_name)  # which icon apply_theme() draws on it
        button.setIconSize(QSize(size, size))
        button.setFixedSize(28, 28)
        button.setAutoRaise(True)
        button.setToolTip(tooltip)
        button.setAccessibleName(tooltip)
        return button

    def _build_empty_state(self) -> QWidget:
        """Return the "Add your first project" message shown when there are no projects."""
        title = QLabel(COPY["empty_title"])
        title.setObjectName("title")
        body = QLabel(COPY["empty_body"])
        body.setObjectName("secondary")
        body.setWordWrap(True)
        self.empty_button = QPushButton(COPY["empty_button"])
        self.empty_button.setObjectName("textButton")
        self.empty_tip = QLabel()
        self.empty_tip.setObjectName("small")

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 24, 16, 24)  # breathing room, as in the wireframe
        layout.setSpacing(SIZES["gap_section"])
        for label in (title, body, self.empty_tip):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addWidget(body)
        layout.addWidget(self.empty_button, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.empty_tip)
        return page

    def _build_no_results(self) -> QWidget:
        """Return the 'No projects match "…"' message with its Clear search link."""
        self.no_results_label = QLabel()
        self.no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.no_results_label.setTextFormat(Qt.TextFormat.PlainText)  # show "<b>" as typed
        self.no_results_label.setWordWrap(True)  # a very long search must not widen the panel
        clear_button = QPushButton(COPY["clear_search"])
        clear_button.setObjectName("linkButton")
        clear_button.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_button.clicked.connect(self._clear_search)

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(4)
        layout.addWidget(self.no_results_label)
        layout.addWidget(clear_button, alignment=Qt.AlignmentFlag.AlignCenter)
        return page

    def _build_undo_bar(self) -> QFrame:
        """Return the hidden Undo bar: "<name> removed" on the left, "Undo" on the right."""
        self.undo_label = QLabel()
        undo_button = QPushButton(COPY["undo_button"])
        undo_button.setObjectName("linkButton")
        undo_button.setCursor(Qt.CursorShape.PointingHandCursor)
        undo_button.clicked.connect(self.undo_remove)

        bar = QFrame()  # a QFrame, because a plain QWidget ignores a style-sheet background
        bar.setObjectName("undoBar")
        bar.setFixedHeight(SIZES["undo_bar_height"])
        row = QHBoxLayout(bar)
        row.setContentsMargins(SIZES["panel_padding"], 0, SIZES["panel_padding"] - 4, 0)
        row.addWidget(self.undo_label)
        row.addStretch()
        row.addWidget(undo_button)
        bar.hide()
        return bar

    # --- Windows' look (R19) -----------------------------------------------------------------

    def apply_theme(self, theme: dict) -> None:
        """Wear a new theme: style sheet, icons, tiles and blur follow Windows' look."""
        self.theme = theme
        self.setStyleSheet(style_sheet(theme))
        size = SIZES["icon_header"]
        for button in (self.back_button, self.add_button, self.settings_button, self.hide_button):
            name = button.property("icon_name")
            icon = QIcon()  # secondary colour at rest, text colour on hover
            icon.addPixmap(colored_icon(name, theme["text_secondary"], size))
            # Qt draws the "Active" picture while the mouse is over the button.
            icon.addPixmap(colored_icon(name, theme["text"], size), QIcon.Mode.Active)
            button.setIcon(icon)
        self.search_icon.setIcon(
            QIcon(colored_icon("search", theme["search_text"], SIZES["icon_tile"]))
        )
        palette = self.search.palette()
        palette.setColor(QPalette.ColorRole.PlaceholderText, to_qcolor(theme["search_text"]))
        self.search.setPalette(palette)
        self.grid.theme = theme  # the tiles are drawn again with it by refresh()
        self.message.theme = theme
        self.message.update()
        self.settings_view.apply_theme(theme)
        self.refresh()
        if self.isVisible():
            self._apply_material()
        self.update()

    def _apply_material(self) -> None:
        """Ask Windows for its blur (unless the theme is solid); without it the panel draws its
        surface solid (R19: solid fallback)."""
        translucent = self.theme["surface_opacity"] < 1
        self.blur = platform.apply_window_material(int(self.winId()), translucent)
        self.update()

    def changeEvent(self, event) -> None:
        """Qt says Windows' colours changed (accent, dark/light, High Contrast…): tell the app."""
        super().changeEvent(event)
        if event.type() == QEvent.Type.ThemeChange:
            self.look_changed.emit()

    # --- Showing projects -------------------------------------------------------------------

    def refresh(self) -> None:
        """Show the projects matching the search: the grid, the empty state or "no results".
        (On the Settings and picker screens none of the three is shown.)"""
        query = self.search.text().strip()
        projects = self.store.search(query, self.missing_ids)  # missing ones go last (R07)
        has_projects = bool(self.store.projects)
        on_projects = self.current_screen == "project"
        self.grid.show_projects(projects, self.missing_ids)
        self.grid.setVisible(on_projects and bool(projects))
        self.empty_state.setVisible(on_projects and not has_projects)
        self.no_results.setVisible(on_projects and has_projects and not projects)
        self.no_results_label.setText(COPY["no_results"].format(query=query))
        self.empty_tip.setText(COPY["empty_tip"].format(hotkey=self.store.settings.hotkey))
        # R15: while there is search text, the first match is highlighted so Enter opens it.
        self.grid.set_highlight(0 if projects and query else None)
        self._fit_height()

    def _content_height(self) -> int:
        """How tall the window must be for what it shows now."""
        layout = self.layout()
        layout.activate()  # apply the latest show/hide changes before measuring
        # Word-wrapped text needs more height when narrower, so ask for the height at our width.
        if layout.hasHeightForWidth():
            return layout.totalHeightForWidth(self.width())
        return layout.totalSizeHint().height()

    def _fit_height(self) -> None:
        """Make the window exactly as tall as its content (the width is fixed at 420).

        On a very small screen the grid gets shorter (it scrolls) so the panel still fits.
        """
        self.grid.setFixedHeight(self.grid.full_height)
        height = self._content_height()
        if self.screen_of_panel is not None:
            available = self.screen_of_panel.availableGeometry()
            too_much = height - (available.height() - 2 * SIZES["panel_gap_to_taskbar"])
            if too_much > 0 and not self.grid.isHidden():
                shorter = max(SIZES["tile_height"], self.grid.full_height - too_much)
                self.grid.setFixedHeight(shorter)
                height = self._content_height()
        self._place(height)

    # --- Screens: projects, Settings, IDE picker (R20, R21) ------------------------------------

    def _show_screen(self, name: str) -> None:
        """Switch to the "project", "settings" or "picker" screen: its title, header buttons and
        content. The window changes height to fit."""
        self.current_screen = name
        self.title_label.setText(SCREEN_TITLES[name])
        self.back_button.setVisible(name == "settings")
        self.add_button.setVisible(name == "project")
        self.settings_button.setVisible(name == "project")
        self.search.setVisible(name == "project")
        self.settings_view.setVisible(name == "settings")
        self.picker.setVisible(name == "picker")
        self.refresh()  # shows the grid, empty state or "no results" on the project screen
        if self.isVisible():
            self._focus_current()

    def _focus_current(self) -> None:
        """Put the keyboard where this screen starts: the search box, the first setting or the
        chosen IDE."""
        if self.current_screen == "settings":
            self.settings_view.focus_first()
        elif self.current_screen == "picker":
            self.picker.focus_first()
        else:
            self.search.setFocus()

    def show_settings(self) -> None:
        """Open the Settings screen (the gear, or the tray's Settings). While the first-launch
        picker is waiting for a choice, only the panel opens."""
        self.show_panel()
        if self.current_screen != "picker":
            self.settings_view.refresh()
            self._show_screen("settings")

    def show_ide_picker(self) -> None:
        """First launch (R20): show the picker with the IDEs found and the first one chosen."""
        self._fill_picker(None)
        self._show_screen("picker")

    def _fill_picker(self, selected_id: str | None) -> None:
        """Fill the picker's list from the IDEs usable now."""
        self.picker.set_ides(self._ides(), selected_id)

    def _browse_from_picker(self) -> None:
        """The picker's "Browse for IDE…": add the program and choose it."""
        ide = self.pick_ide_exe()
        if ide is not None:
            self._fill_picker(ide.id)
            self._fit_height()

    def _picker_finished(self, ide_id: str | None) -> None:
        """Continue or Skip: save the default IDE (this creates the data file, so it is no longer
        a first launch), show the empty state, and let the app finish the first launch."""
        self.store.set_default_ide(ide_id)
        self._show_screen("project")
        self.first_launch_done.emit()

    # --- Showing and hiding the window (R02, R03) -------------------------------------------

    def is_open(self) -> bool:
        """True while the panel is on screen and not on its way out."""
        return self.isVisible() and not self.hiding

    def show_panel(self) -> None:
        """Open the panel by the tray corner of the screen with the mouse, or bring it forward."""
        if not self.is_open():
            # Re-read the look at each opening: Windows doesn't announce every setting it has.
            self.look_changed.emit()
            self.hiding = False
            self.search.clear()  # R03: every opening starts with an empty search
            self.screen_of_panel = (
                QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
            )
            if self.current_screen == "settings":  # like the search, Settings isn't kept
                self._show_screen("project")  # (the picker stays until it is finished)
            if self.isVisible():  # it was still sliding away: turn round
                self._fit_height()
            else:
                self.glide.position = 0.0
                self._fit_height()
                self.show()  # showEvent sorts the grid again and checks the folders
            self._focus_current()
            self._glide_to(1, MOTION["panel_show"], OUT)
        self.raise_()
        self.activateWindow()

    def hide_panel(self) -> None:
        """Slide the panel away. NavDeck keeps running in the tray."""
        if not self.is_open():
            return
        # The hotkey also works while a menu is open: take the menu (and its submenu) away too.
        while menu := QApplication.activePopupWidget():
            menu.close()
        self.hiding = True
        self.grid.flip_back(animate=False)
        self.message.dismiss()
        self._glide_to(0, MOTION["panel_hide"], IN)

    def show_or_hide(self) -> None:
        """A click on the tray icon: hide an open panel, otherwise open it (R02)."""
        if self.is_open():
            self.hide_panel()
        else:
            self.show_panel()

    def toggle(self) -> None:
        """The hotkey (W2): like a tray click, but a panel behind another window comes forward
        instead of hiding (R04)."""
        recorder = self.settings_view.recorder
        if recorder.recording and self.isActiveWindow():
            # Windows hands our own hotkey to us, never to the recorder: the user pressed the
            # current hotkey as the "new" one, so recording simply ends and nothing changes.
            recorder.set_hotkey(recorder.hotkey)
            return
        if self.is_open() and self.isActiveWindow():
            self.hide_panel()
        else:
            self.show_panel()

    def edge(self) -> str:
        """The side of the panel's screen the taskbar is on."""
        screen = self.screen_of_panel
        if screen is None:
            return "bottom"
        return taskbar_edge(screen.geometry(), screen.availableGeometry())

    def rest_position(self) -> QPoint:
        """Where the panel sits when it isn't sliding."""
        return self.pos() if self.screen_of_panel is None else self.home

    def _glide_to(self, target: float, duration: int, curve: QEasingCurve.Type) -> None:
        """Slide and fade in (1) or out (0), or jump there when Windows' animations are off."""
        self.glide.go(target, duration, curve, self.theme["animations"])

    def _place(self, height: int | None = None) -> None:
        """Set the window's size and spot: its corner by the tray, moved towards the taskbar
        and fainter while it is sliding. Called with a new height when the content changes."""
        size = QSize(self.width(), self.height() if height is None else height)
        screen = self.screen_of_panel
        if screen is None:  # not opened with show_panel(): only the size matters
            self.resize(size)
            return
        self.home = panel_position(screen.geometry(), screen.availableGeometry(), size)
        away = (1 - self.glide.position) * SLIDE_DISTANCE
        x, y = TOWARDS[self.edge()]
        spot = self.home + QPoint(round(x * away), round(y * away))
        self.setGeometry(QRect(spot, size))  # one call, so a growing panel doesn't flicker
        self.setWindowOpacity(self.glide.position)
        if self.message.isVisible():
            self.message.place()

    def _glided(self) -> None:
        """A slide finished: after sliding away, really hide the window."""
        if self.hiding and self.glide.position == 0:
            self.hide()

    def _on_screen_removed(self, screen) -> None:
        """The panel's monitor was unplugged: carry on with the main one."""
        if screen is self.screen_of_panel:
            self.screen_of_panel = QGuiApplication.primaryScreen()
            self._fit_height()

    def closeEvent(self, event) -> None:
        """Alt+F4 only hides the panel; NavDeck keeps running (quitting is in the tray menu)."""
        if event.spontaneous():  # asked by the user or Windows, not by our own code
            event.ignore()
            self.hide_panel()
        else:
            super().closeEvent(event)

    # --- Adding projects (R05) ---------------------------------------------------------------

    def ask_for_folder(self) -> None:
        """Open Windows' folder picker and add the chosen folder (nothing if cancelled)."""
        if self.current_screen == "picker" or QApplication.activeModalWidget() is not None:
            return  # a picker is already open (the tray menu still works while one is up)
        folder = QFileDialog.getExistingDirectory(self)
        if folder:
            self.add_folders([folder])

    def add_folders(self, folders: list[str]) -> None:
        """Add folders as projects. A folder that is already in NavDeck isn't added again:
        its tile is highlighted and the message pop-up says so."""
        if self.current_screen == "picker":
            return  # the first launch comes first: choose an IDE, then add projects
        if self.current_screen == "settings":
            self._show_screen("project")  # so the new tile can be seen
        added = None
        duplicate = None
        for folder in folders:
            project, was_added = self.store.add_project(folder)  # saved by the store at once
            if was_added:
                added = project
            else:
                duplicate = project
        # Clear the search, so the new (or already existing) tile is surely in the grid.
        self.search.clear()
        self.refresh()
        if duplicate is not None:
            self.grid.set_highlight(self.grid.index_of(duplicate.id))  # also scrolls to it
            # Cut a very long name with "…", so the end of the sentence still fits on the line.
            metrics = self.message.label.fontMetrics()
            room = SIZES["panel_width"] - 2 * SIZES["panel_padding"]
            room -= metrics.horizontalAdvance(COPY["msg_duplicate"].format(name=""))
            name = metrics.elidedText(duplicate.name, Qt.TextElideMode.ElideRight, room)
            self.message.show_message(COPY["msg_duplicate"].format(name=name))
            # `self` as the timer's owner: if the panel is gone by then, nothing runs.
            QTimer.singleShot(MESSAGE_MS, self, lambda: self._end_duplicate_highlight(duplicate.id))
        elif added is not None:
            index = self.grid.index_of(added.id)
            self.grid.ensureWidgetVisible(self.grid.tiles[index], 0, 0)

    def _end_duplicate_highlight(self, project_id: str) -> None:
        """Remove the brief duplicate highlight, unless the user is now using the keyboard."""
        highlighted = self.grid.highlighted
        if highlighted is None or self.grid.hasFocus() or self.search.text():
            return
        if self.grid.tiles[highlighted].project.id == project_id:
            self.grid.set_highlight(None)

    def dragEnterEvent(self, event) -> None:
        """Something is dragged over the panel: accept it if it is files or folders."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:
        """Add the dropped folders; dropped files are ignored with a message (R05)."""
        paths = [url.toLocalFile() for url in event.mimeData().urls()]
        folders = [path for path in paths if path and os.path.isdir(path)]
        if folders:
            self.add_folders(folders)
        if len(folders) < len(paths):  # at least one thing was not a folder
            self.message.show_message(COPY["msg_drop_file"])
        event.acceptProposedAction()

    # --- Pin, label, remove and Undo (R06-R08) ------------------------------------------------

    def _toggle_pin(self, project_id: str) -> None:
        """Pin an unpinned project, or unpin a pinned one."""
        project = self._project(project_id)
        if project is not None:
            self.store.set_pinned(project_id, not project.pinned)
            self.refresh()

    def _set_label(self, project_id: str, label: str | None) -> None:
        """Give a project a label, or no label (None)."""
        self.store.set_label(project_id, label)
        self.refresh()

    def remove_project(self, project_id: str) -> None:
        """Remove a project at once (its folder is never touched) and offer Undo for 5 s.

        A new removal replaces the Undo bar: only the latest removal can be undone.
        """
        removed = self.store.remove_project(project_id)
        if removed is None:
            return
        self.removed_project = removed
        name = self.undo_label.fontMetrics().elidedText(
            removed.name, Qt.TextElideMode.ElideRight, UNDO_NAME_WIDTH
        )
        self.undo_label.setText(COPY["undo_text"].format(name=name))
        self.undo_bar.show()
        self._glide_undo_bar(1, OUT)
        self.undo_timer.start()  # start() on a running timer starts the 5 s again
        self.refresh()

    def undo_remove(self) -> None:
        """Put the latest removed project back exactly as it was."""
        if self.removed_project is not None:
            self.store.restore_project(self.removed_project)
        self._end_undo()
        self.refresh()
        self.check_folders()

    def _end_undo(self) -> None:
        """Hide the Undo bar; the removal is final now."""
        self.undo_timer.stop()
        self.removed_project = None
        self._glide_undo_bar(0, IN)

    def _glide_undo_bar(self, target: float, curve: QEasingCurve.Type) -> None:
        """Slide the Undo bar up (1) or down (0)."""
        self.undo_glide.go(target, MOTION["undo_bar"], curve, self.theme["animations"])

    def _undo_bar_step(self, shown: float) -> None:
        """One frame of the slide: the bar grows from the bottom and the panel with it."""
        self.undo_bar.setFixedHeight(round(SIZES["undo_bar_height"] * shown))
        self._fit_height()

    def _undo_glided(self) -> None:
        """The slide finished: once fully down, take the bar out."""
        if self.undo_glide.position == 0:
            self.undo_bar.hide()
            self._fit_height()

    def _project(self, project_id: str) -> Project | None:
        """Return the store's project with this id, or None."""
        for project in self.store.projects:
            if project.id == project_id:
                return project
        return None

    # --- Opening projects (R10-R14) -----------------------------------------------------------

    def open_project(self, project_id: str, ide: IdeInfo | None = None) -> None:
        """Open a project in a new IDE window. A missing folder flips its tile instead.

        `ide` is the one picked with "Open with" (nothing is saved); None means the project's
        saved IDE or the default one, with the fallbacks of R10.
        """
        project = self._project(project_id)
        if project is None or not self._folder_is_there(project):
            return
        notice = None
        if ide is None:
            ide, notice = self._choose_ide(project)
            if notice is not None:  # an IDE wasn't found: look again (R12), then choose again
                self.detected_ides = platform.detect_ides()
                ide, notice = self._choose_ide(project)
        if ide is None:
            self.notify.emit(COPY["n_no_ide"])
        elif not ide_launcher.launch(ide, project.path):
            self.notify.emit(COPY["n_launch_failed"].format(name=project.name, ide=ide.name))
        else:
            self.notify.emit(self._opened_text(project, ide, notice))

    def _opened_text(self, project: Project, ide: IdeInfo, notice: str | None) -> str:
        """The notification for a project that was just opened in `ide`."""
        if notice == ide_launcher.NOTICE_SAVED_IDE_MISSING:
            saved = ide_launcher.ide_name_from_id(project.saved_ide)
            return COPY[notice].format(saved=saved, default=ide.name)
        if notice == ide_launcher.NOTICE_DEFAULT_IDE_MISSING:
            default = ide_launcher.ide_name_from_id(self.store.settings.default_ide)
            return COPY[notice].format(default=default, other=ide.name)
        return COPY["n_opening"].format(name=project.name, ide=ide.name)

    def pick_ide_exe(self) -> IdeInfo | None:
        """Ask for an IDE program with Windows' file picker, remember it as a custom IDE and
        return it. None if the user cancelled."""
        start_folder = os.environ.get("ProgramFiles", "")
        exe_path, _ = QFileDialog.getOpenFileName(self, "", start_folder, COPY["browse_filter"])
        if not exe_path:
            return None
        custom = self.store.add_custom_ide(exe_path)
        for ide in self._ides():
            if ide.id == custom.exe_path:  # a custom IDE's path is also its id
                return ide
        return None

    def browse_for_ide(self, project_id: str) -> None:
        """ "Browse for IDE…": remember the chosen program, then open the project in it once."""
        ide = self.pick_ide_exe()
        if ide is not None:
            self.open_project(project_id, ide)

    def _ides(self) -> list[IdeInfo]:
        """Every IDE that can be started now, in the fixed order."""
        return ide_launcher.usable_ides(self.detected_ides, self.store.custom_ides)

    def _choose_ide(self, project: Project) -> tuple[IdeInfo | None, str | None]:
        """The IDE a click uses for this project, and the notice key if one wasn't found."""
        return ide_launcher.choose_ide(project, self.store.settings, self._ides())

    def _ide_choices(self, project: Project) -> tuple[list[IdeInfo], str | None]:
        """For the right-click menu: the IDEs to list, and the id of the one a click uses."""
        current, _ = self._choose_ide(project)
        return self._ides(), current.id if current else None

    def _set_saved_ide(self, project_id: str, ide_id: str | None) -> None:
        """ "Always open with": save the IDE on the project, or None for the default."""
        self.store.set_saved_ide(project_id, ide_id)
        self.refresh()

    def _show_in_explorer(self, project_id: str) -> None:
        """Open the project's folder in File Explorer (R22)."""
        project = self._project(project_id)
        if project is not None and self._folder_is_there(project):
            platform.open_in_file_manager(Path(project.path))

    # --- Missing folders (R09) ----------------------------------------------------------------

    def check_folders(self) -> None:
        """Check every project folder in the background, so the panel never waits."""
        self.checker.check(self.store.projects)

    def _on_folders_checked(self, missing: set) -> None:
        """The background check finished: redraw if something went missing or came back."""
        if missing == self.missing_ids:
            return
        menu = QApplication.activePopupWidget()
        if menu is not None:  # redrawing now would close it under the user's mouse
            menu.aboutToHide.connect(self.check_folders)
            return
        self.missing_ids = missing
        # Redrawing makes new tiles, so remember where the user is.
        highlighted = self.grid.highlighted_id()
        flipped = self.grid.flipped_tile.project.id if self.grid.flipped_tile else None
        using_grid = self.grid.hasFocus() or flipped is not None
        self.refresh()
        if highlighted is not None and using_grid:
            self.grid.set_highlight(self.grid.index_of(highlighted))
        if flipped in missing:
            self.grid.flip(flipped, animate=False)

    def _folder_is_there(self, project: Project) -> bool:
        """Check one folder right now (2 s at most). If it is gone, mark and flip its tile."""
        missing = bool(find_missing({project.id: project.path}))
        if missing:
            self.missing_ids.add(project.id)
        else:
            self.missing_ids.discard(project.id)
        self.grid.set_missing(project.id, missing)
        if missing:
            self.grid.flip(project.id)
        return not missing

    def locate_folder(self, project_id: str) -> None:
        """ "Locate folder…": point a missing project at its new place, keeping everything else."""
        folder = QFileDialog.getExistingDirectory(self)
        if not folder:
            return
        if not self.store.relocate_project(project_id, folder):
            self.message.show_message(COPY["msg_locate_duplicate"])
            return
        self.missing_ids.discard(project_id)
        self.refresh()
        self.check_folders()  # also drops an older check that is still looking at the old path

    # --- Keyboard and search ----------------------------------------------------------------

    def _enter_grid(self) -> None:
        """↓ in the search box: move to the grid and highlight the first tile."""
        if self.grid.tiles:
            self.grid.setFocus()
            self.grid.set_highlight(0)

    def _back_to_search(self) -> None:
        """↑ on the grid's top row: back to the search box."""
        self.search.setFocus()
        self.grid.set_highlight(0 if self.search.text().strip() else None)

    def _type_into_search(self, text: str) -> None:
        """Typing while on the grid: the characters go into the search box (R21)."""
        self.search.setFocus()
        self.search.insert(text)

    def _clear_search(self) -> None:
        """Empty the search box and put the cursor back in it."""
        self.search.clear()
        self.search.setFocus()

    def keyPressEvent(self, event) -> None:
        """Esc: on Settings it goes back; on the project screen it flips a tile back, then clears
        the search, then hides the panel (R21)."""
        if event.key() == Qt.Key.Key_Escape:
            if self.current_screen == "settings":
                self._show_screen("project")
            elif self.grid.flipped_tile is not None:
                self.grid.flip_back()
            elif self.search.text():
                self._clear_search()
            else:
                self.hide_panel()
        else:
            super().keyPressEvent(event)

    def showEvent(self, event) -> None:
        """Every time the panel opens: sort again, then check the folders (R07, R09)."""
        super().showEvent(event)
        if not event.spontaneous():  # "spontaneous" = only restored from being minimised
            self._apply_material()
            self.refresh()
            self.check_folders()

    def hideEvent(self, event) -> None:
        """The message pop-up goes away with the panel (design §4.10); tiles flip back."""
        self.grid.flip_back(animate=False)
        self.message.dismiss()
        super().hideEvent(event)

    def paintEvent(self, event) -> None:
        """Paint the surface colour and the 1 px hairline border around the panel."""
        painter = QPainter(self)
        surface = to_qcolor(self.theme["surface"])
        if self.blur:  # a little see-through, so what is behind shows (design §2, Material)
            surface.setAlphaF(self.theme["surface_opacity"])
        painter.fillRect(self.rect(), surface)
        painter.setPen(to_qcolor(self.theme["hairline"]))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))  # stays inside the window
