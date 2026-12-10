"""The panel: NavDeck's one window, with the header, the search box and the project grid.

It shows the store's projects as tiles, filters them while you type, and shows an empty state
or a "no results" message when there is nothing to show. Projects are added (+ button, empty
state button, drag-and-drop), pinned, labelled and removed (with Undo) here: the panel asks the
store, which saves at once, and then redraws the grid from the store.
For now (stages C5-C7) it is a normal window; C8 makes it the frameless panel above the tray.
Copy and look: design system §4, §9.
"""

import os

from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QIcon, QPainter, QPalette
from PySide6.QtWidgets import (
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

from navdeck.models import Project
from navdeck.project_store import ProjectStore
from navdeck.theme import SIZES, style_sheet
from navdeck.tile_grid import TileGrid, colored_icon, to_qcolor

UNDO_MS = 5000  # how long the Undo bar stays (design system §3, `undo_bar`)
MESSAGE_MS = 4000  # how long the message pop-up stays (design system §3, `message_popup`)
UNDO_NAME_WIDTH = 280  # the longest the name in "<name> removed" may get before "…"

# Every text the panel shows, under its key from the design system (§9).
COPY = {
    "title": "NavDeck",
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
}


class MessagePopup(QWidget):
    """The message pop-up (design §4.10): a one-line strip just above the panel for 4 s.

    It is a small window of its own, owned by the panel so it stays in front of it. It never
    takes the keyboard focus. A new message replaces the current one and starts the 4 s again.
    """

    def __init__(self, panel: QWidget, theme: dict):
        """Create the hidden strip for this panel."""
        flags = (
            Qt.WindowType.Tool  # a helper window of the panel: no taskbar button, stays in front
            | Qt.WindowType.FramelessWindowHint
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
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(MESSAGE_MS)
        self.timer.timeout.connect(self.hide)

    def show_message(self, text: str) -> None:
        """Show `text` above the panel (replacing any message) and hide it after 4 s."""
        self.label.setText(text)
        self.setAccessibleName(text)  # screen readers announce it
        # Above the panel's top edge (its title bar, while it is still a normal window),
        # lined up with its left edge. The motion and the "below" case come with C8.
        top = self.panel.frameGeometry().top()
        self.move(self.panel.geometry().left(), top - SIZES["message_gap"] - self.height())
        self.show()
        self.raise_()
        self.timer.start()  # start() on a running timer starts the 4 s again

    def paintEvent(self, event) -> None:
        """Paint the panel's surface colour and a 1 px hairline border, like the panel."""
        painter = QPainter(self)
        painter.fillRect(self.rect(), to_qcolor(self.theme["surface"]))
        painter.setPen(to_qcolor(self.theme["hairline"]))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))


class SearchBox(QLineEdit):
    """The search box. It announces ↓ so the panel can move the highlight into the grid."""

    down_pressed = Signal()

    def keyPressEvent(self, event) -> None:
        """Report ↓; every other key types as usual."""
        if event.key() == Qt.Key.Key_Down:
            self.down_pressed.emit()
        else:
            super().keyPressEvent(event)


class Panel(QWidget):
    """The panel window: header (title, +, gear, ×), search box, and the project grid."""

    open_requested = Signal(str)  # a project id; app.py decides what opening means

    def __init__(self, store: ProjectStore, theme: dict):
        """Build the panel for the store's projects, coloured by the theme."""
        super().__init__()
        self.store = store
        self.theme = theme
        self.setWindowTitle(COPY["title"])
        self.setFixedWidth(SIZES["panel_width"])
        self.setStyleSheet(style_sheet(theme))
        self.setAcceptDrops(True)  # folders dragged from File Explorer are added (R05)
        self.removed_project: Project | None = None  # the latest removal, while Undo is possible

        self.search = SearchBox()
        self.search.setPlaceholderText(COPY["search_placeholder"])
        self.search.setAccessibleName(COPY["search_placeholder"])
        self.search.setFixedHeight(SIZES["search_height"])
        search_icon = colored_icon("search", theme["search_text"], SIZES["icon_tile"])
        self.search.addAction(QIcon(search_icon), QLineEdit.ActionPosition.LeadingPosition)
        palette = self.search.palette()
        palette.setColor(QPalette.ColorRole.PlaceholderText, to_qcolor(theme["search_text"]))
        self.search.setPalette(palette)
        self.search.setAcceptDrops(False)  # a dropped folder must reach the panel, not the text

        self.grid = TileGrid(theme)
        self.empty_state = self._build_empty_state()
        self.no_results = self._build_no_results()
        self.undo_bar = self._build_undo_bar()
        self.message = MessagePopup(self, theme)
        self.undo_timer = QTimer(self)
        self.undo_timer.setSingleShot(True)
        self.undo_timer.setInterval(UNDO_MS)
        self.undo_timer.timeout.connect(self._end_undo)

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
        self.grid.open_requested.connect(self.open_requested)  # pass the signal on
        self.grid.pin_toggled.connect(self._toggle_pin)
        self.grid.label_chosen.connect(self._set_label)
        self.grid.remove_requested.connect(self.remove_project)
        self.add_button.clicked.connect(self.ask_for_folder)
        self.empty_button.clicked.connect(self.ask_for_folder)

        self.refresh()
        self.search.setFocus()  # R03: the search box has focus when the panel shows

    # --- Building the parts -----------------------------------------------------------------

    def _build_header(self) -> QWidget:
        """Return the header row: "NavDeck" on the left; +, gear and × on the right."""
        title = QLabel(COPY["title"])
        title.setObjectName("title")
        self.add_button = self._header_button("add", COPY["btn_add_tooltip"])
        self.settings_button = self._header_button("settings", COPY["btn_settings_tooltip"])
        self.hide_button = self._header_button("dismiss", COPY["btn_hide_tooltip"])
        self.hide_button.clicked.connect(self.close)  # just closes for now; C8 hides instead

        header = QWidget()
        header.setFixedHeight(SIZES["header_height"])
        row = QHBoxLayout(header)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2)
        row.addWidget(title)
        row.addStretch()
        row.addWidget(self.add_button)
        row.addWidget(self.settings_button)
        row.addWidget(self.hide_button)
        return header

    def _header_button(self, icon_name: str, tooltip: str) -> QToolButton:
        """Return a 28×28 icon button: secondary colour at rest, text colour on hover."""
        size = SIZES["icon_header"]
        icon = QIcon()
        icon.addPixmap(colored_icon(icon_name, self.theme["text_secondary"], size))
        # Qt draws the "Active" picture while the mouse is over the button.
        icon.addPixmap(colored_icon(icon_name, self.theme["text"], size), QIcon.Mode.Active)
        button = QToolButton()
        button.setObjectName("headerButton")
        button.setIcon(icon)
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

    # --- Showing projects -------------------------------------------------------------------

    def refresh(self) -> None:
        """Show the projects matching the search: the grid, the empty state or "no results"."""
        query = self.search.text().strip()
        projects = self.store.search(query, set())  # folders are checked for "missing" in C7
        has_projects = bool(self.store.projects)
        self.grid.show_projects(projects)
        self.grid.setVisible(bool(projects))
        self.empty_state.setVisible(not has_projects)
        self.no_results.setVisible(has_projects and not projects)
        self.no_results_label.setText(COPY["no_results"].format(query=query))
        self.empty_tip.setText(COPY["empty_tip"].format(hotkey=self.store.settings.hotkey))
        # R15: while there is search text, the first match is highlighted so Enter opens it.
        self.grid.set_highlight(0 if projects and query else None)
        self._fit_height()

    def _fit_height(self) -> None:
        """Make the window exactly as tall as its content (the width is fixed at 420)."""
        layout = self.layout()
        layout.activate()  # apply the latest show/hide changes before measuring
        # Word-wrapped text needs more height when narrower, so ask for the height at our width.
        if layout.hasHeightForWidth():
            height = layout.totalHeightForWidth(self.width())
        else:
            height = layout.totalSizeHint().height()
        self.setFixedHeight(height)

    # --- Adding projects (R05) ---------------------------------------------------------------

    def ask_for_folder(self) -> None:
        """Open Windows' folder picker and add the chosen folder (nothing if cancelled)."""
        folder = QFileDialog.getExistingDirectory(self)
        if folder:
            self.add_folders([folder])

    def add_folders(self, folders: list[str]) -> None:
        """Add folders as projects. A folder that is already in NavDeck isn't added again:
        its tile is highlighted and the message pop-up says so."""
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
            self.message.show_message(COPY["msg_duplicate"].format(name=duplicate.name))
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
        self.undo_timer.start()  # start() on a running timer starts the 5 s again
        self.refresh()

    def undo_remove(self) -> None:
        """Put the latest removed project back exactly as it was."""
        if self.removed_project is not None:
            self.store.restore_project(self.removed_project)
        self._end_undo()
        self.refresh()

    def _end_undo(self) -> None:
        """Hide the Undo bar; the removal is final now."""
        self.undo_timer.stop()
        self.removed_project = None
        self.undo_bar.hide()
        self._fit_height()

    def _project(self, project_id: str) -> Project | None:
        """Return the store's project with this id, or None."""
        for project in self.store.projects:
            if project.id == project_id:
                return project
        return None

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
        """Esc clears the search text first; with no text it closes the panel (R21)."""
        if event.key() == Qt.Key.Key_Escape:
            if self.search.text():
                self._clear_search()
            else:
                self.close()  # C8 changes this to hiding the panel
        else:
            super().keyPressEvent(event)

    def hideEvent(self, event) -> None:
        """The message pop-up goes away together with the panel (design §4.10)."""
        self.message.hide()
        super().hideEvent(event)

    def paintEvent(self, event) -> None:
        """Paint the surface colour and the 1 px hairline border around the panel."""
        painter = QPainter(self)
        # Solid for now; C8/W3 draw it at theme["surface_opacity"] over Windows' acrylic.
        painter.fillRect(self.rect(), to_qcolor(self.theme["surface"]))
        painter.setPen(to_qcolor(self.theme["hairline"]))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))  # stays inside the window
