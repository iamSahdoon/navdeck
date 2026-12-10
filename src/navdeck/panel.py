"""The panel: NavDeck's one window, with the header, the search box and the project grid.

It shows the store's projects as tiles, filters them while you type, and shows an empty state
or a "no results" message when there is nothing to show. Projects are added (+ button, empty
state button, drag-and-drop), pinned, labelled and removed (with Undo) here: the panel asks the
store, which saves at once, and then redraws the grid from the store.
A click opens a project in an IDE (ide_launcher decides which one and starts it). Folders are
checked every time the panel shows and again on click; a missing one is never opened.
For now (stages C5-C7) it is a normal window; C8 makes it the frameless panel above the tray.
Copy and look: design system §4, §9.
"""

import os
from pathlib import Path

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

from navdeck import ide_launcher
from navdeck import platform_support as platform
from navdeck.folder_check import FolderChecker, find_missing
from navdeck.models import IdeInfo, Project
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
    "msg_locate_duplicate": "That folder is already in NavDeck",
    "browse_filter": "Programs (*.exe)",
    # Notifications: only logged until C8 adds the tray icon.
    "n_opening": "Opening {name} in {ide}…",
    "n_saved_ide_missing": "{saved} was not found. Opening in {default} (default) instead.",
    "n_default_ide_missing": (
        "{default} was not found. Opened in {other} instead. Change your default IDE in Settings."
    ),
    "n_no_ide": "No IDE found. Choose one in Settings.",
    "n_launch_failed": "Couldn't open {name} in {ide}. Try Open with, or check the IDE.",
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

    notify = Signal(str)  # a notification text; app.py decides where it appears

    def __init__(
        self, store: ProjectStore, theme: dict, detected_ides: list[IdeInfo] | None = None
    ):
        """Build the panel for the store's projects, coloured by the theme.

        `detected_ides` is what platform.detect_ides() found; custom IDEs come from the store.
        """
        super().__init__()
        self.store = store
        self.theme = theme
        self.detected_ides = list(detected_ides or [])
        self.missing_ids: set[str] = set()  # projects whose folder wasn't there at last check
        self.checker = FolderChecker()
        self.checker.finished.connect(self._on_folders_checked)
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

        self.grid = TileGrid(theme, self._ide_choices)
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
        projects = self.store.search(query, self.missing_ids)  # missing ones go last (R07)
        has_projects = bool(self.store.projects)
        self.grid.show_projects(projects, self.missing_ids)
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
        self.check_folders()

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

    def browse_for_ide(self, project_id: str) -> None:
        """ "Browse for IDE…": remember the chosen program, then open the project in it once."""
        start_folder = os.environ.get("ProgramFiles", "")
        exe_path, _ = QFileDialog.getOpenFileName(self, "", start_folder, COPY["browse_filter"])
        if not exe_path:
            return
        custom = self.store.add_custom_ide(exe_path)
        for ide in self._ides():
            if ide.id == custom.exe_path:  # a custom IDE's path is also its id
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
        """Esc flips a tile back, then clears the search, then closes the panel (R21)."""
        if event.key() == Qt.Key.Key_Escape:
            if self.grid.flipped_tile is not None:
                self.grid.flip_back()
            elif self.search.text():
                self._clear_search()
            else:
                self.close()  # C8 changes this to hiding the panel
        else:
            super().keyPressEvent(event)

    def showEvent(self, event) -> None:
        """Every time the panel opens: sort again, then check the folders (R07, R09)."""
        super().showEvent(event)
        if not event.spontaneous():  # "spontaneous" = only restored from being minimised
            self.refresh()
            self.check_folders()

    def hideEvent(self, event) -> None:
        """The message pop-up goes away with the panel (design §4.10); tiles flip back."""
        self.grid.flip_back(animate=False)
        self.message.hide()
        super().hideEvent(event)

    def paintEvent(self, event) -> None:
        """Paint the surface colour and the 1 px hairline border around the panel."""
        painter = QPainter(self)
        # Solid for now; C8/W3 draw it at theme["surface_opacity"] over Windows' acrylic.
        painter.fillRect(self.rect(), to_qcolor(self.theme["surface"]))
        painter.setPen(to_qcolor(self.theme["hairline"]))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))  # stays inside the window
