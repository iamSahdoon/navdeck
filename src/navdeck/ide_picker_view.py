"""The IDE picker screen: "Choose your default IDE", shown on the first launch (R20, design §4.6).

It lists the IDEs as radio buttons (one is always chosen), with a Browse link and a Continue
button. When there is no IDE it says so and offers Browse and Skip instead. It decides nothing:
it announces the choice with `finished`, and the panel saves it.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from navdeck.models import IdeInfo
from navdeck.theme import SIZES
from navdeck.tile_grid import ide_icon, set_spaced_icon

COPY = {
    "picker_body": "NavDeck opens projects in this IDE. You can change it later in Settings.",
    "picker_none": "No IDEs found. Browse for your IDE, or skip for now.",
    "picker_browse": "Browse for IDE…",
    "picker_continue": "Continue",
    "picker_skip": "Skip for now",
}

ROW_HEIGHT = 36  # one radio row (design §4.6)
# Room for a name: the panel's inside width minus the list's frame (2), the 63 px before the
# text (frame, focus-border room, 9 padding, ring 16, 8, icon 20, 8) and 15 after it.
TEXT_ROOM = SIZES["panel_width"] - 2 * SIZES["panel_padding"] - 80


class IdePickerView(QWidget):
    """The list of IDEs to choose from, and the buttons below it."""

    finished = Signal(object)  # the chosen IDE's id, or None when "Skip for now" was pressed
    browse_requested = Signal()

    def __init__(self):
        """Build the screen empty; set_ides() fills it."""
        super().__init__()
        self.radios: list[tuple[QRadioButton, str]] = []  # each radio button with its IDE id

        body = QLabel(COPY["picker_body"])
        body.setObjectName("secondary")
        body.setWordWrap(True)
        self.none_label = QLabel(COPY["picker_none"])
        self.none_label.setWordWrap(True)
        self.list_frame = QFrame()  # a QFrame, because a plain QWidget ignores its border rule
        self.list_frame.setObjectName("pickerList")
        self.list_layout = QVBoxLayout(self.list_frame)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(0)
        self.browse_button = QPushButton(COPY["picker_browse"])
        self.browse_button.setObjectName("linkButton")
        self.browse_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.continue_button = QPushButton(COPY["picker_continue"])
        self.continue_button.setObjectName("textButton")
        self.skip_button = QPushButton(COPY["picker_skip"])
        self.skip_button.setObjectName("textButton")

        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(self.skip_button)
        buttons.addWidget(self.continue_button)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(SIZES["gap_section"])
        layout.addWidget(body)
        layout.addWidget(self.list_frame)
        layout.addWidget(self.none_label)
        layout.addWidget(self.browse_button, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(buttons)

        self.browse_button.clicked.connect(self.browse_requested)
        self.continue_button.clicked.connect(lambda: self.finished.emit(self.selected_id()))
        self.skip_button.clicked.connect(lambda: self.finished.emit(None))

    def set_ides(self, ides: list[IdeInfo], selected_id: str | None) -> None:
        """Show these IDEs with `selected_id` chosen (the first one if it isn't in the list)."""
        for radio, _ide_id in self.radios:
            radio.setParent(None)  # out of the list at once; deleteLater() frees it later
            radio.deleteLater()
        self.radios = []
        for ide in ides:
            radio = QRadioButton()
            set_spaced_icon(radio, ide_icon(ide.exe_path), 20)
            radio.setFixedHeight(ROW_HEIGHT)
            radio.setChecked(ide.id == selected_id)
            self.list_layout.addWidget(radio)
            radio.ensurePolished()  # measure with the style sheet's font, not the default
            metrics = radio.fontMetrics()
            shown = metrics.elidedText(ide.name, Qt.TextElideMode.ElideRight, TEXT_ROOM)
            radio.setText(shown.replace("&", "&&"))  # "&&" shows one "&"
            if shown != ide.name:
                radio.setToolTip(ide.name)  # the full name, when it was cut
            self.radios.append((radio, ide.id))
        if self.radios and not any(radio.isChecked() for radio, _ide_id in self.radios):
            self.radios[0][0].setChecked(True)
        # With no IDE there is nothing to continue with: only Browse and Skip are left.
        self.list_frame.setVisible(bool(ides))
        self.continue_button.setVisible(bool(ides))
        self.none_label.setVisible(not ides)
        self.skip_button.setVisible(not ides)

    def selected_id(self) -> str | None:
        """The id of the chosen IDE, or None when the list is empty."""
        for radio, ide_id in self.radios:
            if radio.isChecked():
                return ide_id
        return None

    def focus_first(self) -> None:
        """Put the keyboard on the chosen IDE (arrow keys change it), or on Browse if none."""
        for radio, _ide_id in self.radios:
            if radio.isChecked():
                radio.setFocus()
                return
        self.browse_button.setFocus()
