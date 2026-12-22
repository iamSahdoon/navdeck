"""Tiles and the grid: one square-cornered tile per project in a seamless 3-column grid.

The grid scrolls after 5 rows and can be moved through with the arrow keys. A tile whose folder
is missing is dimmed and can flip over to show "Locate folder…" and "Remove". The grid does not
decide anything itself: it only announces what the user asked for (open, pin, label, remove, …)
with a project id, and the panel does the work.
Look and sizes come from docs/product_design_system.md §3-6 and §4.9 (through theme.py).
"""

import sys
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QFileInfo,
    QObject,
    QPoint,
    QRectF,
    QSize,
    Qt,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import (
    QAction,
    QColor,
    QContextMenuEvent,
    QGuiApplication,
    QIcon,
    QPainter,
    QPixmap,
    QPixmapCache,
    QRegion,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QAbstractButton,
    QApplication,
    QFileIconProvider,
    QFrame,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QToolTip,
    QVBoxLayout,
    QWidget,
)

from navdeck.models import LABEL_NAMES, IdeInfo, Project
from navdeck.theme import LABEL_COLORS, MOTION, SIZES, TYPOGRAPHY

OUT = QEasingCurve.Type.OutCubic  # "ease-out": quick at first, then settles
IN = QEasingCurve.Type.InCubic  # "ease-in": the reverse, for things leaving

# The assets folder sits next to src/ when running from source. In the installed NavDeck.exe,
# PyInstaller unpacks data files into its own folder and names it in sys._MEIPASS.
ASSETS_FOLDER = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2])) / "assets"
ICONS_FOLDER = ASSETS_FOLDER / "icons"  # Fluent icons (MIT)
ICON_TEXT_GAP = 8  # between an icon and its text on buttons and menu rows (design §4.7, §4.9)
QT_ICON_TEXT_GAP = 4  # what Qt itself leaves there; it can't be changed

# The texts on a missing tile, under their keys from the design system (§9; the two "_name"
# texts are what a screen reader says for the buttons, §8).
TILE_COPY = {
    "missing_text": "Folder not found",
    "flip_locate": "Locate folder…",
    "flip_remove": "Remove",
    "flip_locate_name": "Locate folder for {name}",
    "flip_remove_name": "Remove {name} from NavDeck",
}

# The right-click menu's texts, under their keys from the design system (§9, "Menus").
# The label names themselves come from models.LABEL_NAMES.
MENU_COPY = {
    "menu_open": "Open",
    "menu_open_with": "Open with",
    "menu_always_open_with": "Always open with",
    "menu_use_default": "Use default IDE",
    "menu_browse_ide": "Browse for IDE…",
    "menu_pin": "Pin",
    "menu_unpin": "Unpin",
    "menu_label": "Label",
    "label_none": "No label",
    "menu_explorer": "Open folder in File Explorer",
    "menu_locate": "Locate folder…",
    "menu_remove": "Remove from NavDeck",
}


class Glide(QVariantAnimation):
    """A number that glides to a new value, calling `apply` with every step.

    Starting again while it moves continues from where it is, so an interrupted animation
    turns round smoothly instead of jumping. `position` is the number right now.
    """

    def __init__(self, parent: QObject, apply: Callable[[float], None]):
        """Create a glide resting at 0."""
        super().__init__(parent)
        self.position = 0.0
        self.apply = apply
        self.valueChanged.connect(self._step)

    def go(self, target: float, duration: int, curve: QEasingCurve.Type, animated: bool) -> None:
        """Glide to `target` in `duration` ms; with animated=False, jump there at once."""
        self.stop()
        if not animated:
            # Not a 0 ms animation: Qt stays silent when the end equals its own last value,
            # even after `position` was set by hand.
            self._step(float(target))
            self.finished.emit()
            return
        self.setStartValue(float(self.position))
        self.setEndValue(float(target))
        self.setDuration(duration)
        self.setEasingCurve(curve)
        self.start()

    def _step(self, value: float) -> None:
        """Remember and hand on one animation frame."""
        self.position = value
        self.apply(value)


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
    # Every tile needs the same few icons: drawing each once keeps opening the panel fast (N01).
    key = f"icon {name} {color} {size} {ratio}"
    pixmap = QPixmap()
    if QPixmapCache.find(key, pixmap):
        return pixmap
    pixmap = QPixmap(round(size * ratio), round(size * ratio))
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    QSvgRenderer(str(ICONS_FOLDER / f"{name}.svg")).render(painter)
    # "Source in" paints the new colour only where the icon already is: same shape, new colour.
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), to_qcolor(color))
    painter.end()
    pixmap.setDevicePixelRatio(ratio)
    QPixmapCache.insert(key, pixmap)
    return pixmap


def picture_of(widget: QWidget) -> QPixmap:
    """A picture of a widget and its children, see-through where they draw nothing."""
    # Qt has two ways to picture a widget, and each is wrong for one kind: for a dimmed widget
    # render() draws nothing, and for a normal one grab() paints a window background behind it.
    if widget.graphicsEffect() is not None:
        return widget.grab()
    ratio = widget.devicePixelRatioF()
    pixmap = QPixmap(widget.size() * ratio)
    pixmap.setDevicePixelRatio(ratio)
    pixmap.fill(Qt.GlobalColor.transparent)
    widget.render(pixmap, QPoint(), QRegion(), QWidget.RenderFlag.DrawChildren)
    return pixmap


def ide_icon(exe_path: str) -> QIcon:
    """The IDE's own icon, read from its .exe (a generic icon if the file is gone)."""
    return QFileIconProvider().icon(QFileInfo(exe_path))


def set_spaced_icon(button: QAbstractButton, icon: QIcon, size: int) -> None:
    """Show a size × size icon on the button with the design's 8 px gap before its text.

    Qt always leaves 4 px between a button's icon and its text, and no style-sheet rule changes
    that; so the icon's picture gets 4 empty pixels on its right (design §4.7)."""
    extra = ICON_TEXT_GAP - QT_ICON_TEXT_GAP
    picture = icon.pixmap(size)  # already sharp for the screen's scaling
    ratio = picture.devicePixelRatio()
    wide = QPixmap(round((size + extra) * ratio), round(size * ratio))
    wide.setDevicePixelRatio(ratio)
    wide.fill(Qt.GlobalColor.transparent)
    painter = QPainter(wide)
    painter.drawPixmap(0, 0, picture)
    painter.end()
    button.setIcon(QIcon(wide))
    button.setIconSize(QSize(size + extra, size))


def ide_pixmap(exe_path: str, size: int) -> QPixmap:
    """The IDE's icon as a picture, read from the .exe once (Windows takes a while to give it)."""
    key = f"ide {exe_path} {size}"
    pixmap = QPixmap()
    if not QPixmapCache.find(key, pixmap):
        pixmap = ide_icon(exe_path).pixmap(size)
        QPixmapCache.insert(key, pixmap)
    return pixmap


def accessible_name(project: Project, missing: bool = False) -> str:
    """The text a screen reader says for a tile, e.g. "pearl-pdf, Live, pinned" (design §8)."""
    parts = [project.name, LABEL_NAMES.get(project.label, "no label")]
    if project.pinned:
        parts.append("pinned")
    if missing:
        parts.append("folder not found")
    return ", ".join(parts)


class FlipSide(QWidget):
    """The back of a missing tile: two stacked buttons, "Locate folder…" and "Remove"."""

    def __init__(self, project_name: str, parent: QWidget):
        """Build the two buttons for this project."""
        super().__init__(parent)
        self.locate_button = QPushButton(TILE_COPY["flip_locate"])
        self.locate_button.setObjectName("flipLocate")
        self.locate_button.setAccessibleName(
            TILE_COPY["flip_locate_name"].format(name=project_name)
        )
        self.remove_button = QPushButton(TILE_COPY["flip_remove"])
        self.remove_button.setObjectName("flipRemove")
        self.remove_button.setAccessibleName(
            TILE_COPY["flip_remove_name"].format(name=project_name)
        )
        layout = QVBoxLayout(self)
        # 10 + 30 + 4 + 30 + 10 = 84, the tile's height.
        layout.setContentsMargins(SIZES["tile_padding"], 10, SIZES["tile_padding"], 10)
        layout.setSpacing(4)
        for button in (self.locate_button, self.remove_button):
            button.setFixedHeight(30)
            layout.addWidget(button)

    def focusNextPrevChild(self, forward: bool) -> bool:
        """Tab and Shift+Tab switch between these two buttons only."""
        locate_has_focus = self.locate_button.hasFocus()
        other = self.remove_button if locate_has_focus else self.locate_button
        other.setFocus(Qt.FocusReason.TabFocusReason)
        return True


class Tile(QWidget):
    """One project tile: folder icon (+ saved-IDE and pin icons), name, and label pill.

    It has two sides: `face` (the project) and `back` (the two buttons of a missing project).
    """

    clicked = Signal(str)  # the project's id
    pin_clicked = Signal(str)  # the pin icon was clicked: toggle pinned
    menu_requested = Signal(str, QPoint)  # right-click: project id, where to show the menu
    locate_clicked = Signal(str)  # "Locate folder…" on the back
    remove_clicked = Signal(str)  # "Remove" on the back

    def __init__(self, project: Project, theme: dict):
        """Build the tile's content for this project, coloured by the theme."""
        super().__init__()
        self.project = project
        self.theme = theme
        self.missing = False  # the folder is gone: see set_missing()
        self.flipped = False  # the back is showing: see set_flipped()
        self.hovered = False
        self.pressed = False  # the mouse button is down on this tile
        self.highlighted = False  # the keyboard highlight is on this tile
        # The grid sets these: draw the right/bottom line only where no tile sits next to it.
        self.draw_right = True
        self.draw_bottom = True
        # Used only while a flip is running: the picture being squashed, and how wide it is.
        self._picture: QPixmap | None = None
        self._squash = 1.0
        self._swapped = False  # the picture already shows the new side
        self._animation: QVariantAnimation | None = None
        # The hover/pressed wash fades in and out (design §3: tile_hover, tile_press).
        self._wash = "hover_overlay"  # the token being faded
        self.fade = Glide(self, lambda _value: self.update())

        self.setFixedHeight(SIZES["tile_height"])
        # "Ignored" width: the grid gives every column the same width, whatever the content.
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.setToolTip(f"{project.name}\n{project.path}")  # tooltip_tile: name, new line, path
        self.setAccessibleName(accessible_name(project))

        self.face = self._build_face()
        self.back = FlipSide(project.name, self)
        self.back.hide()
        self.back.locate_button.clicked.connect(lambda: self.locate_clicked.emit(project.id))
        self.back.remove_button.clicked.connect(lambda: self.remove_clicked.emit(project.id))

    def _build_face(self) -> QWidget:
        """Return the front side: the icon row, the name, and the label pill or missing text."""
        project, theme = self.project, self.theme
        face = QWidget(self)

        icon_row = QHBoxLayout()
        icon_row.setSpacing(4)
        self.folder_icon = QLabel()
        self.folder_icon.setPixmap(colored_icon("folder", theme["text"], SIZES["icon_tile"]))
        icon_row.addWidget(self.folder_icon)
        icon_row.addStretch()
        if project.saved_ide:
            saved_icon = QLabel()
            saved_icon.setPixmap(ide_pixmap(project.saved_ide, SIZES["icon_small"]))
            icon_row.addWidget(saved_icon)
        # The pin icon always shows on a pinned tile, and on any tile under the mouse, where
        # clicking it toggles pinned (R07). 16 px wide (the pin is 13) to be easier to hit.
        self.pin_icon = QLabel()
        self.pin_icon.setFixedSize(SIZES["icon_tile"], SIZES["icon_tile"])
        self.pin_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pin_icon.setPixmap(colored_icon("pin", theme["text_secondary"], SIZES["icon_small"]))
        self.pin_icon.setCursor(Qt.CursorShape.PointingHandCursor)
        # Keep its space while hidden, so the saved-IDE icon doesn't jump when the pin appears.
        size_policy = self.pin_icon.sizePolicy()
        size_policy.setRetainSizeWhenHidden(True)
        self.pin_icon.setSizePolicy(size_policy)
        self.pin_icon.setVisible(project.pinned)
        icon_row.addWidget(self.pin_icon)

        self.name_label = QLabel(project.name)
        self.name_label.setObjectName("tileName")
        # "Ignored" width: a long name must not make the tile wider; it is cut with "…" instead.
        self.name_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

        self.missing_label = QLabel(TILE_COPY["missing_text"])
        self.missing_label.setObjectName("missingText")
        self.missing_label.hide()

        layout = QVBoxLayout(face)
        padding = SIZES["tile_padding"]
        layout.setContentsMargins(padding, padding, padding, padding)
        layout.setSpacing(4)
        layout.addLayout(icon_row)
        layout.addWidget(self.name_label)
        layout.addWidget(self.missing_label)
        self.pill = None
        if project.label in LABEL_COLORS:
            self.pill = self._label_pill(project.label)
            # Aligned left, so the pill is only as wide as its text.
            layout.addWidget(self.pill, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch()
        return face

    def _label_pill(self, label: str) -> QLabel:
        """Return the small coloured label pill."""
        background, text = LABEL_COLORS[label]
        vertical, horizontal = SIZES["pill_padding"]
        size, weight = TYPOGRAPHY["small"]
        pill = QLabel(LABEL_NAMES[label])
        pill.setStyleSheet(
            f"background: {background}; color: {text}; font-size: {size}px;"
            f" font-weight: {weight}; padding: {vertical}px {horizontal}px;"
        )
        return pill

    def set_missing(self, missing: bool) -> None:
        """Switch between the normal look and the missing one: dimmed, warning icon and
        "Folder not found" instead of the label (R09)."""
        self.missing = missing
        icon, color = ("warning", "warning_icon") if missing else ("folder", "text")
        self.folder_icon.setPixmap(colored_icon(icon, self.theme[color], SIZES["icon_tile"]))
        self.missing_label.setVisible(missing)
        if self.pill is not None:
            self.pill.setVisible(not missing)
        # Only the face is dimmed: the two buttons on the back must stay easy to read.
        effect = None
        if missing:
            effect = QGraphicsOpacityEffect(self.face)
            effect.setOpacity(self.theme["missing_opacity"])
        self.face.setGraphicsEffect(effect)
        self.setAccessibleName(accessible_name(self.project, missing))

    def set_flipped(self, flipped: bool, animate: bool) -> None:
        """Show the back (True) or the face (False).

        Animated, the tile's content squashes to nothing and the other side expands again
        (200 ms). The tile itself never changes size.
        """
        if flipped == self.flipped:
            return
        self.flipped = flipped
        if self._animation is not None:
            self._animation.stop()  # a flip back while still flipping: start over
        if not animate:
            self._show_side()
            return
        # A widget can't be squashed, but a picture of it can.
        self._picture = picture_of(self.face if flipped else self.back)
        self._squash = 1.0
        self._swapped = False
        self.face.hide()
        self.back.hide()
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(MOTION["tile_flip"])
        self._animation.setStartValue(0.0)
        self._animation.setEndValue(1.0)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._animation.valueChanged.connect(self._flip_step)
        self._animation.finished.connect(self._show_side)
        self._animation.start()

    def _flip_step(self, progress: float) -> None:
        """One animation frame: width goes 1 → 0 → 1, and the side is swapped at 0."""
        self._squash = abs(1 - 2 * progress)
        if progress >= 0.5 and not self._swapped:
            self._swapped = True
            self._picture = picture_of(self.back if self.flipped else self.face)
        self.update()

    def _show_side(self) -> None:
        """Show the real widgets of the side that is up now."""
        self._picture = None
        self.face.setVisible(not self.flipped)
        self.back.setVisible(self.flipped)
        if self.flipped:
            self.back.locate_button.setFocus()  # so Enter, Tab and Esc work at once
        self.update()

    def set_highlighted(self, highlighted: bool) -> None:
        """Show or hide the keyboard highlight (2 px inner border)."""
        self.highlighted = highlighted
        self.update()

    def _fade_wash(self) -> None:
        """Fade towards the look for the mouse's state now (the borders change at once)."""
        animated = self.theme["animations"]
        if self.pressed:
            self._wash = "pressed_overlay"
            self.fade.position = 0.0
            self.fade.go(1, MOTION["tile_press"], OUT, animated)
        elif self.hovered:
            if self._wash != "hover_overlay":  # just released: don't blink, go straight to hover
                self._wash = "hover_overlay"
                self.fade.position = 1.0 if self.fade.position > 0 else 0.0
            self.fade.go(1, MOTION["tile_hover"], OUT, animated)
        else:
            self.fade.go(0, MOTION["tile_hover"], OUT, animated)
        self.update()

    def resizeEvent(self, event) -> None:
        """Make both sides fill the tile, and cut the name with "…" to fit."""
        self.face.setGeometry(self.rect())
        self.back.setGeometry(self.rect())
        width = self.width() - 2 * SIZES["tile_padding"]
        metrics = self.name_label.fontMetrics()
        elided = metrics.elidedText(self.project.name, Qt.TextElideMode.ElideRight, width)
        self.name_label.setText(elided)
        super().resizeEvent(event)

    def enterEvent(self, event) -> None:
        """The mouse moved onto the tile: show the hover state and the pin icon."""
        self.hovered = True
        self.pin_icon.setVisible(True)
        self._fade_wash()

    def leaveEvent(self, event) -> None:
        """The mouse left the tile: back to rest (a press is cancelled too)."""
        self.hovered = False
        self.pressed = False
        self.pin_icon.setVisible(self.project.pinned)
        self._fade_wash()

    def mousePressEvent(self, event) -> None:
        """Show the pressed state as soon as the button goes down (feels instant)."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.pressed = True
            self._fade_wash()

    def mouseDoubleClickEvent(self, event) -> None:
        """Do nothing: a double-click counts as one click, so it can't open a project twice."""

    def mouseReleaseEvent(self, event) -> None:
        """A press released on the tile counts as a click."""
        if event.button() == Qt.MouseButton.LeftButton and self.pressed:
            self.pressed = False
            self._fade_wash()
            position = event.position().toPoint()
            if self.pin_icon.isVisible() and self.pin_icon.geometry().contains(position):
                self.pin_clicked.emit(self.project.id)  # the pin toggles; it doesn't open
            elif self.rect().contains(position):
                self.clicked.emit(self.project.id)

    def contextMenuEvent(self, event) -> None:
        """Right-click: ask for this project's menu at the mouse position."""
        self.menu_requested.emit(self.project.id, event.globalPos())

    def paintEvent(self, event) -> None:
        """Draw the state overlay, the hairlines and the inner state border (design §5)."""
        painter = QPainter(self)
        width, height = self.width(), self.height()
        if self.fade.position > 0:
            painter.setOpacity(self.fade.position)
            painter.fillRect(self.rect(), to_qcolor(self.theme[self._wash]))
            painter.setOpacity(1)

        if self._picture is not None:  # a flip is running: draw the squashed side, centred
            squashed = width * self._squash
            target = QRectF((width - squashed) / 2, 0, squashed, height)
            painter.drawPixmap(target, self._picture, QRectF(self._picture.rect()))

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

    open_requested = Signal(str)  # a project id: clicked, Enter, or "Open" in the menu
    open_with_requested = Signal(str, object)  # a project id and the IdeInfo to open it in once
    browse_ide_requested = Signal(str)  # a project id: "Open with ▸ Browse for IDE…"
    saved_ide_chosen = Signal(str, object)  # a project id and an IDE id, or None for the default
    explorer_requested = Signal(str)  # a project id: show its folder in File Explorer
    locate_requested = Signal(str)  # a project id: choose where its missing folder is now
    leave_top = Signal()  # ↑ pressed on the top row: the search box takes over
    typed = Signal(str)  # a character typed while the grid has focus: it belongs in the search
    pin_toggled = Signal(str)  # a project id: pin it if unpinned, unpin it if pinned
    label_chosen = Signal(str, object)  # a project id and a label word, or None for "No label"
    remove_requested = Signal(str)  # a project id: remove it from NavDeck

    def __init__(self, theme: dict, ide_choices: Callable):
        """Create an empty grid; show_projects() fills it.

        `ide_choices(project)` returns (the IDEs to list, the id of the one a click would use).
        """
        super().__init__()
        self.theme = theme
        self.ide_choices = ide_choices
        self.tiles: list[Tile] = []
        self.highlighted: int | None = None  # index of the highlighted tile, None = none
        self.flipped_tile: Tile | None = None  # the one tile showing its back, if any
        self.full_height = 0  # the height for these tiles (the panel may make it less)
        self.setWidgetResizable(True)  # the tiles follow the grid's width
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.viewport().setAutoFillBackground(False)  # let the panel's surface show through

    def show_projects(self, projects: list[Project], missing_ids: set[str]) -> None:
        """Replace the tiles with one tile per project, in the given order."""
        self.flip_back(animate=False)  # the old tiles are about to go
        columns = SIZES["grid_columns"]
        content = QWidget()
        grid = QGridLayout(content)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(0)  # tiles touch; their hairlines are the only separation
        self.tiles = []
        for index, project in enumerate(projects):
            tile = Tile(project, self.theme)
            tile.set_missing(project.id in missing_ids)
            tile.draw_right = index % columns == columns - 1 or index == len(projects) - 1
            tile.draw_bottom = index + columns >= len(projects)
            tile.clicked.connect(self._tile_clicked)
            tile.pin_clicked.connect(self.pin_toggled)
            tile.menu_requested.connect(self.show_menu)
            tile.locate_clicked.connect(self.locate_requested)
            tile.remove_clicked.connect(self.remove_requested)
            grid.addWidget(tile, index // columns, index % columns)
            self.tiles.append(tile)
        for column in range(columns):
            # Equal columns, also when the last row (or the whole grid) has fewer tiles.
            grid.setColumnStretch(column, 1)
        rows = -(-len(projects) // columns)  # rounds up: 7 tiles -> 3 rows
        # Delete the old tiles "later" (once the current event is done), not at once: this may
        # run while one of them is still handling its own click or right-click menu.
        old_content = self.takeWidget()
        if old_content is not None:
            old_content.deleteLater()
        self.setWidget(content)
        content.setAutoFillBackground(False)  # setWidget turned it on; the surface must show
        self.full_height = min(rows, SIZES["visible_rows"]) * SIZES["tile_height"]
        self.setFixedHeight(self.full_height)
        self.highlighted = None

    def set_highlight(self, index: int | None) -> None:
        """Move the keyboard highlight to tile `index` (None removes it) and scroll to it."""
        if self.highlighted is not None and self.highlighted < len(self.tiles):
            self.tiles[self.highlighted].set_highlighted(False)
        self.highlighted = index
        if index is not None:
            self.tiles[index].set_highlighted(True)
            self.ensureWidgetVisible(self.tiles[index], 0, 0)

    def index_of(self, project_id: str) -> int | None:
        """Return the position of this project's tile in the grid, or None if it isn't shown."""
        for index, tile in enumerate(self.tiles):
            if tile.project.id == project_id:
                return index
        return None

    def highlighted_id(self) -> str | None:
        """Return the project id of the highlighted tile, if a tile is highlighted."""
        return None if self.highlighted is None else self.tiles[self.highlighted].project.id

    # --- Missing tiles (R09) ------------------------------------------------------------------

    def set_missing(self, project_id: str, missing: bool) -> None:
        """Give one tile the missing or the normal look, where it is."""
        index = self.index_of(project_id)
        if index is None:
            return
        if not missing and self.tiles[index] is self.flipped_tile:
            self.flip_back(animate=False)
        self.tiles[index].set_missing(missing)

    def flip(self, project_id: str, animate: bool = True) -> None:
        """Turn this project's tile over to its two buttons (only one tile at a time)."""
        index = self.index_of(project_id)
        if index is None or self.tiles[index] is self.flipped_tile:
            return
        self.flip_back()
        self.flipped_tile = self.tiles[index]
        # An "event filter" on the whole app sees every mouse press, so a click anywhere
        # else can flip the tile back.
        QApplication.instance().installEventFilter(self)
        self.ensureWidgetVisible(self.flipped_tile, 0, 0)
        self.flipped_tile.set_flipped(True, animate and self.theme["animations"])

    def flip_back(self, animate: bool = True) -> None:
        """Turn the flipped tile (if any) back to its front."""
        tile = self.flipped_tile
        if tile is None:
            return
        self.flipped_tile = None
        QApplication.instance().removeEventFilter(self)
        focus = QApplication.focusWidget()
        if focus is not None and tile.isAncestorOf(focus):
            self.setFocus()  # hiding a focused button would throw the focus somewhere else
        tile.set_flipped(False, animate and self.theme["animations"])

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        """While a tile is flipped: a mouse press anywhere outside it flips it back."""
        tile = self.flipped_tile
        if (
            tile is not None
            and event.type() == QEvent.Type.MouseButtonPress
            and isinstance(watched, QWidget)
            and watched is not tile
            and not tile.isAncestorOf(watched)
        ):
            self.flip_back()
        return super().eventFilter(watched, event)  # never swallow the click itself

    def _tile_clicked(self, project_id: str) -> None:
        """Open the project; a click beside the buttons of a flipped tile only flips it back."""
        if self.flipped_tile is not None and self.flipped_tile.project.id == project_id:
            self.flip_back()
        else:
            self.open_requested.emit(project_id)

    # --- The right-click menu (design §4.9) ---------------------------------------------------

    def build_menu(self, project: Project, missing: bool = False) -> QMenu:
        """Return the right-click menu for a project.

        Choosing an item only announces it with a signal; the panel does the work.
        """
        menu = QMenu(self)  # a child of the grid, so it gets the panel's style sheet
        if missing:
            locate = self._add_item(menu, MENU_COPY["menu_locate"], "folder")
            locate.triggered.connect(lambda: self.locate_requested.emit(project.id))
            self._add_remove(menu, project)
            menu.addSeparator()
            self._add_pin(menu, project)
            self._add_label_menu(menu, project)
            return menu

        open_action = self._add_item(menu, MENU_COPY["menu_open"], "open")
        open_action.triggered.connect(lambda: self.open_requested.emit(project.id))
        ides, current_id = self.ide_choices(project)
        self._add_open_with_menu(menu, project, ides, current_id)
        self._add_always_open_with_menu(menu, project, ides)
        menu.addSeparator()
        self._add_pin(menu, project)
        self._add_label_menu(menu, project)
        menu.addSeparator()
        explorer = self._add_item(menu, MENU_COPY["menu_explorer"], "folder-open")
        explorer.triggered.connect(lambda: self.explorer_requested.emit(project.id))
        menu.addSeparator()
        self._add_remove(menu, project)
        return menu

    def _add_item(self, menu: QMenu, text: str, icon: str, color: str = "text") -> QAction:
        """Add a menu item with one of our icons, in a colour token."""
        pixmap = colored_icon(icon, self.theme[color], SIZES["icon_tile"])
        return menu.addAction(QIcon(pixmap), text)

    def _add_ide_item(self, menu: QMenu, ide: IdeInfo, ticked: bool) -> QAction:
        """Add an IDE with its own icon; the current one gets a ✓ on the right."""
        text = ide.name.replace("&", "&&")  # Qt would read a single & as a shortcut mark
        return menu.addAction(ide_icon(ide.exe_path), f"{text}\t✓" if ticked else text)

    def _add_open_with_menu(
        self, menu: QMenu, project: Project, ides: list[IdeInfo], current_id: str | None
    ) -> None:
        """ "Open with ▸": every IDE (✓ on the one a click would use) and "Browse for IDE…"."""
        submenu = menu.addMenu(MENU_COPY["menu_open_with"])
        for ide in ides:
            action = self._add_ide_item(submenu, ide, ticked=ide.id == current_id)
            # `ide=ide` keeps this loop's IDE; the first argument is Qt's "checked", unused.
            action.triggered.connect(
                lambda _checked=False, ide=ide: self.open_with_requested.emit(project.id, ide)
            )
        if ides:
            submenu.addSeparator()
        browse = submenu.addAction(MENU_COPY["menu_browse_ide"])
        browse.triggered.connect(lambda: self.browse_ide_requested.emit(project.id))

    def _add_always_open_with_menu(
        self, menu: QMenu, project: Project, ides: list[IdeInfo]
    ) -> None:
        """ "Always open with ▸": every IDE and "Use default IDE" (✓ on the current choice)."""
        submenu = menu.addMenu(MENU_COPY["menu_always_open_with"])
        for ide in ides:
            action = self._add_ide_item(submenu, ide, ticked=ide.id == project.saved_ide)
            action.triggered.connect(
                lambda _checked=False, ide=ide: self.saved_ide_chosen.emit(project.id, ide.id)
            )
        if ides:
            submenu.addSeparator()
        text = MENU_COPY["menu_use_default"]
        default = submenu.addAction(f"{text}\t✓" if project.saved_ide is None else text)
        default.triggered.connect(lambda: self.saved_ide_chosen.emit(project.id, None))

    def _add_pin(self, menu: QMenu, project: Project) -> None:
        """ "Pin" or "Unpin"."""
        if project.pinned:
            action = self._add_item(menu, MENU_COPY["menu_unpin"], "pin-off")
        else:
            action = self._add_item(menu, MENU_COPY["menu_pin"], "pin")
        action.triggered.connect(lambda: self.pin_toggled.emit(project.id))

    def _add_label_menu(self, menu: QMenu, project: Project) -> None:
        """ "Label ▸": the labels and "No label"; the current choice is ticked (R08)."""
        tag = QIcon(colored_icon("tag", self.theme["text"], SIZES["icon_tile"]))
        submenu = menu.addMenu(tag, MENU_COPY["menu_label"])
        check = QIcon(colored_icon("checkmark", self.theme["text"], SIZES["icon_tile"]))
        for label, name in LABEL_NAMES.items():
            action = submenu.addAction(name)
            action.setData(label)  # the stored word, read back when the item is chosen
        submenu.addSeparator()
        no_label = submenu.addAction(MENU_COPY["label_none"])
        no_label.setData(None)
        for action in submenu.actions():
            # Separators have no text, so skip them.
            if action.text() and action.data() == project.label:
                action.setIcon(check)
        submenu.triggered.connect(lambda action: self.label_chosen.emit(project.id, action.data()))

    def _add_remove(self, menu: QMenu, project: Project) -> None:
        """ "Remove from NavDeck"."""
        # Qt style sheets can't colour one menu item's text, so its icon carries danger_text.
        action = self._add_item(menu, MENU_COPY["menu_remove"], "delete", "danger_text")
        action.triggered.connect(lambda: self.remove_requested.emit(project.id))

    def show_menu(self, project_id: str, position: QPoint) -> None:
        """Show the right-click menu for a project at `position` (screen coordinates)."""
        index = self.index_of(project_id)
        if index is not None:
            tile = self.tiles[index]
            menu = self.build_menu(tile.project, tile.missing)
            menu.exec(position)  # waits here until an item is chosen or the menu is closed
            menu.deleteLater()  # a new menu is built every time, so free this one

    # --- Keyboard (R21) -----------------------------------------------------------------------

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:
        """Menu key or Shift+F10: the menu for the highlighted tile, below its corner."""
        if event.reason() == QContextMenuEvent.Reason.Keyboard and self.highlighted is not None:
            tile = self.tiles[self.highlighted]
            self.show_menu(tile.project.id, tile.mapToGlobal(QPoint(0, tile.height())))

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
            self.flip_back()
            self._move(steps[key])
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if event.isAutoRepeat():
                return  # Enter held down counts once, or it would open the project many times
            focus = QApplication.focusWidget()
            if self.flipped_tile is not None and self.flipped_tile.isAncestorOf(focus):
                focus.click()  # Enter on a flipped tile presses the button that has focus
            else:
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
