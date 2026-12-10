"""The panel: NavDeck's one window, with the header, the search box and the project grid.

It shows the store's projects as tiles, filters them while you type, and shows an empty state
or a "no results" message when there is nothing to show. For now (stage C5) it is a normal
window; C8 makes it the frameless panel above the tray. Copy and look: design system §4, §9.
"""

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QIcon, QPainter, QPalette
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from navdeck.project_store import ProjectStore
from navdeck.theme import SIZES, style_sheet
from navdeck.tile_grid import TileGrid, colored_icon, to_qcolor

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
}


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

        self.search = SearchBox()
        self.search.setPlaceholderText(COPY["search_placeholder"])
        self.search.setAccessibleName(COPY["search_placeholder"])
        self.search.setFixedHeight(SIZES["search_height"])
        search_icon = colored_icon("search", theme["search_text"], SIZES["icon_tile"])
        self.search.addAction(QIcon(search_icon), QLineEdit.ActionPosition.LeadingPosition)
        palette = self.search.palette()
        palette.setColor(QPalette.ColorRole.PlaceholderText, to_qcolor(theme["search_text"]))
        self.search.setPalette(palette)

        self.grid = TileGrid(theme)
        self.empty_state = self._build_empty_state()
        self.no_results = self._build_no_results()

        layout = QVBoxLayout(self)
        padding = SIZES["panel_padding"]
        layout.setContentsMargins(padding, padding, padding, padding)
        layout.setSpacing(SIZES["gap_section"])
        layout.addWidget(self._build_header())
        layout.addWidget(self.search)
        # Only one of these three is visible at a time (see refresh()). Hidden widgets take no
        # space, so the panel's height follows whichever one is shown.
        layout.addWidget(self.grid)
        layout.addWidget(self.empty_state)
        layout.addWidget(self.no_results)

        self.search.textChanged.connect(self.refresh)
        self.search.down_pressed.connect(self._enter_grid)
        self.search.returnPressed.connect(self.grid.open_highlighted)
        self.grid.leave_top.connect(self._back_to_search)
        self.grid.typed.connect(self._type_into_search)
        self.grid.open_requested.connect(self.open_requested)  # pass the signal on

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
        self.empty_button = QPushButton(COPY["empty_button"])  # connected in C6 (adding)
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

    def paintEvent(self, event) -> None:
        """Paint the surface colour and the 1 px hairline border around the panel."""
        painter = QPainter(self)
        # Solid for now; C8/W3 draw it at theme["surface_opacity"] over Windows' acrylic.
        painter.fillRect(self.rect(), to_qcolor(self.theme["surface"]))
        painter.setPen(to_qcolor(self.theme["hairline"]))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))  # stays inside the window
