"""Tiles and the grid: one square-cornered tile per project in a seamless 3-column grid.

The grid scrolls after 5 rows and can be moved through with the arrow keys. It does not decide
anything itself: a click or Enter only announces `open_requested(project id)`.
Look and sizes come from docs/product_design_system.md §3-5 (through theme.py).
"""

from pathlib import Path

from PySide6.QtCore import QFileInfo, QPoint, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QFileIconProvider,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QToolTip,
    QVBoxLayout,
    QWidget,
)

from navdeck.models import LABEL_NAMES, Project
from navdeck.theme import LABEL_COLORS, SIZES, TYPOGRAPHY

ICONS_FOLDER = Path(__file__).resolve().parents[2] / "assets" / "icons"  # Fluent icons (MIT)


def to_qcolor(value: str) -> QColor:
    """Turn a colour token ("#RRGGBB", "rgba(r,g,b,a)" or "transparent") into a QColor."""
    if value.startswith("rgba("):
        red, green, blue, alpha = value[5:-1].split(",")
        return QColor(int(red), int(green), int(blue), round(float(alpha) * 255))
    return QColor(value)  # Qt reads "#RRGGBB" and names like "transparent" itself


def colored_icon(name: str, color: str, size: int) -> QPixmap:
    """Draw the icon assets/icons/<name>.svg in one colour token, `size` logical pixels wide."""
    # Draw at the screen's scale (e.g. 1.5 at 150%) so the icon stays sharp.
    ratio = QGuiApplication.instance().devicePixelRatio()
    pixmap = QPixmap(round(size * ratio), round(size * ratio))
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    QSvgRenderer(str(ICONS_FOLDER / f"{name}.svg")).render(painter)
    # "Source in" paints the new colour only where the icon already is: same shape, new colour.
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), to_qcolor(color))
    painter.end()
    pixmap.setDevicePixelRatio(ratio)
    return pixmap


def accessible_name(project: Project) -> str:
    """The text a screen reader says for a tile, e.g. "pearl-pdf, Live, pinned" (design §8)."""
    parts = [project.name, LABEL_NAMES.get(project.label, "no label")]
    if project.pinned:
        parts.append("pinned")
    return ", ".join(parts)


class Tile(QWidget):
    """One project tile: folder icon (+ saved-IDE and pin icons), name, and label pill."""

    clicked = Signal(str)  # the project's id

    def __init__(self, project: Project, theme: dict):
        """Build the tile's content for this project, coloured by the theme."""
        super().__init__()
        self.project = project
        self.theme = theme
        self.hovered = False
        self.pressed = False  # the mouse button is down on this tile
        self.highlighted = False  # the keyboard highlight is on this tile
        # The grid sets these: draw the right/bottom line only where no tile sits next to it.
        self.draw_right = True
        self.draw_bottom = True

        self.setFixedHeight(SIZES["tile_height"])
        # "Ignored" width: the grid gives every column the same width, whatever the content.
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.setToolTip(f"{project.name}\n{project.path}")  # tooltip_tile: name, new line, path
        self.setAccessibleName(accessible_name(project))

        icon_row = QHBoxLayout()
        icon_row.setSpacing(4)
        folder_icon = QLabel()
        folder_icon.setPixmap(colored_icon("folder", theme["text"], SIZES["icon_tile"]))
        icon_row.addWidget(folder_icon)
        icon_row.addStretch()
        if project.saved_ide:
            # The IDE's own icon, read from its .exe (a generic icon if the file is gone).
            ide_icon = QLabel()
            icon = QFileIconProvider().icon(QFileInfo(project.saved_ide))
            ide_icon.setPixmap(icon.pixmap(SIZES["icon_small"]))
            icon_row.addWidget(ide_icon)
        if project.pinned:
            pin_icon = QLabel()
            pin_icon.setPixmap(colored_icon("pin", theme["text_secondary"], SIZES["icon_small"]))
            icon_row.addWidget(pin_icon)

        self.name_label = QLabel(project.name)
        self.name_label.setObjectName("tileName")
        # "Ignored" width: a long name must not make the tile wider; it is cut with "…" instead.
        self.name_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

        layout = QVBoxLayout(self)
        padding = SIZES["tile_padding"]
        layout.setContentsMargins(padding, padding, padding, padding)
        layout.setSpacing(4)
        layout.addLayout(icon_row)
        layout.addWidget(self.name_label)
        if project.label in LABEL_COLORS:
            layout.addLayout(self._label_pill(project.label))
        layout.addStretch()

    def _label_pill(self, label: str) -> QHBoxLayout:
        """Return a row holding the small coloured label pill, kept as wide as its text."""
        background, text = LABEL_COLORS[label]
        vertical, horizontal = SIZES["pill_padding"]
        size, weight = TYPOGRAPHY["small"]
        pill = QLabel(LABEL_NAMES[label])
        pill.setStyleSheet(
            f"background: {background}; color: {text}; font-size: {size}px;"
            f" font-weight: {weight}; padding: {vertical}px {horizontal}px;"
        )
        row = QHBoxLayout()
        row.addWidget(pill)
        row.addStretch()  # pushes the pill to the left so it hugs its text
        return row

    def set_highlighted(self, highlighted: bool) -> None:
        """Show or hide the keyboard highlight (2 px inner border)."""
        self.highlighted = highlighted
        self.update()

    def resizeEvent(self, event) -> None:
        """Cut the name with "…" to fit, now that the tile's width is known."""
        width = self.width() - 2 * SIZES["tile_padding"]
        metrics = self.name_label.fontMetrics()
        elided = metrics.elidedText(self.project.name, Qt.TextElideMode.ElideRight, width)
        self.name_label.setText(elided)
        super().resizeEvent(event)

    def enterEvent(self, event) -> None:
        """The mouse moved onto the tile: show the hover state."""
        self.hovered = True
        self.update()

    def leaveEvent(self, event) -> None:
        """The mouse left the tile: back to rest (a press is cancelled too)."""
        self.hovered = False
        self.pressed = False
        self.update()

    def mousePressEvent(self, event) -> None:
        """Show the pressed state as soon as the button goes down (feels instant)."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.pressed = True
            self.update()

    def mouseReleaseEvent(self, event) -> None:
        """A press released on the tile counts as a click."""
        if event.button() == Qt.MouseButton.LeftButton and self.pressed:
            self.pressed = False
            self.update()
            if self.rect().contains(event.position().toPoint()):
                self.clicked.emit(self.project.id)

    def paintEvent(self, event) -> None:
        """Draw the state overlay, the hairlines and the inner state border (design §5)."""
        painter = QPainter(self)
        width, height = self.width(), self.height()
        if self.pressed:
            painter.fillRect(self.rect(), to_qcolor(self.theme["pressed_overlay"]))
        elif self.hovered:
            painter.fillRect(self.rect(), to_qcolor(self.theme["hover_overlay"]))

        # Every tile draws its top and left line; right and bottom only where no neighbour does,
        # so lines are never doubled and empty cells in the last row get no border.
        line = to_qcolor(self.theme["hairline"])
        hairline = SIZES["hairline_width"]
        painter.fillRect(0, 0, width, hairline, line)
        painter.fillRect(0, 0, hairline, height, line)
        if self.draw_right:
            painter.fillRect(width - hairline, 0, hairline, height, line)
        if self.draw_bottom:
            painter.fillRect(0, height - hairline, width, hairline, line)

        # Only one inner border shows at a time: pressed beats keyboard highlight beats hover.
        if self.pressed:
            border, color = SIZES["pressed_width"], self.theme["pressed_border"]
        elif self.highlighted:
            border, color = SIZES["focus_width"], self.theme["focus_border"]
        elif self.hovered:
            border, color = SIZES["hover_width"], self.theme["hover_border"]
        else:
            return
        border_color = to_qcolor(color)
        painter.fillRect(0, 0, width, border, border_color)  # top
        painter.fillRect(0, height - border, width, border, border_color)  # bottom
        painter.fillRect(0, 0, border, height, border_color)  # left
        painter.fillRect(width - border, 0, border, height, border_color)  # right


class TileGrid(QScrollArea):
    """The seamless grid of tiles. Scrolls after 5 rows; arrow keys move a highlight in 2-D."""

    open_requested = Signal(str)  # a project id: clicked, or Enter on the highlighted tile
    leave_top = Signal()  # ↑ pressed on the top row: the search box takes over
    typed = Signal(str)  # a character typed while the grid has focus: it belongs in the search

    def __init__(self, theme: dict):
        """Create an empty grid; show_projects() fills it."""
        super().__init__()
        self.theme = theme
        self.tiles: list[Tile] = []
        self.highlighted: int | None = None  # index of the highlighted tile, None = none
        self.setWidgetResizable(True)  # the tiles follow the grid's width
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.viewport().setAutoFillBackground(False)  # let the panel's surface show through

    def show_projects(self, projects: list[Project]) -> None:
        """Replace the tiles with one tile per project, in the given order."""
        columns = SIZES["grid_columns"]
        content = QWidget()
        grid = QGridLayout(content)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(0)  # tiles touch; their hairlines are the only separation
        self.tiles = []
        for index, project in enumerate(projects):
            tile = Tile(project, self.theme)
            tile.draw_right = index % columns == columns - 1 or index == len(projects) - 1
            tile.draw_bottom = index + columns >= len(projects)
            tile.clicked.connect(self.open_requested)
            grid.addWidget(tile, index // columns, index % columns)
            self.tiles.append(tile)
        for column in range(columns):
            # Equal columns, also when the last row (or the whole grid) has fewer tiles.
            grid.setColumnStretch(column, 1)
        rows = -(-len(projects) // columns)  # rounds up: 7 tiles -> 3 rows
        self.setWidget(content)  # the old content and its tiles are deleted by Qt
        content.setAutoFillBackground(False)  # setWidget turned it on; the surface must show
        self.setFixedHeight(min(rows, SIZES["visible_rows"]) * SIZES["tile_height"])
        self.highlighted = None

    def set_highlight(self, index: int | None) -> None:
        """Move the keyboard highlight to tile `index` (None removes it) and scroll to it."""
        if self.highlighted is not None and self.highlighted < len(self.tiles):
            self.tiles[self.highlighted].set_highlighted(False)
        self.highlighted = index
        if index is not None:
            self.tiles[index].set_highlighted(True)
            self.ensureWidgetVisible(self.tiles[index], 0, 0)

    def open_highlighted(self) -> None:
        """Ask to open the highlighted tile's project, if a tile is highlighted."""
        if self.highlighted is not None:
            self.open_requested.emit(self.tiles[self.highlighted].project.id)

    def keyPressEvent(self, event) -> None:
        """Arrows move the highlight, Enter opens, typing goes back to the search box."""
        key = event.key()
        columns = SIZES["grid_columns"]
        steps = {
            Qt.Key.Key_Left: -1,
            Qt.Key.Key_Right: 1,
            Qt.Key.Key_Up: -columns,
            Qt.Key.Key_Down: columns,
        }
        if key in steps and self.tiles:
            self._move(steps[key])
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.open_highlighted()
        elif event.text() and event.text().isprintable():
            self.typed.emit(event.text())
        else:
            event.ignore()  # e.g. Esc: the panel handles it

    def _move(self, step: int) -> None:
        """Move the highlight by `step` tiles (±1 sideways, ±3 up/down) and show its tooltip."""
        if self.highlighted is None:
            self.set_highlight(0)
            return
        columns = SIZES["grid_columns"]
        last = len(self.tiles) - 1
        target = self.highlighted + step
        if target < 0 and step == -columns:
            self.leave_top.emit()  # ↑ on the top row
            return
        if target > last and step == columns:
            # No tile right below (unfinished last row): go to the last tile, if it is lower.
            target = last if self.highlighted // columns < last // columns else self.highlighted
        self.set_highlight(max(0, min(target, last)))
        tile = self.tiles[self.highlighted]
        QToolTip.showText(tile.mapToGlobal(QPoint(0, tile.height())), tile.toolTip(), tile)
