"""Start-up for NavDeck.

For now (stage S0) it only opens a small "Hello NavDeck" window, to prove that Python,
PySide6 and the project setup work. Later stages replace this with the tray app.
"""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel


def create_hello_window() -> QLabel:
    """Build the test window: the text "Hello NavDeck" in a window titled "NavDeck"."""
    # A widget with no parent is shown as its own window, so a label alone is enough here.
    window = QLabel("Hello NavDeck")
    window.setWindowTitle("NavDeck")
    window.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.resize(320, 120)
    return window


def main() -> int:
    """Start NavDeck, wait until its window is closed, and return the exit code."""
    app = QApplication(sys.argv)  # every Qt app needs exactly one of these, created first
    window = create_hello_window()
    window.show()
    return app.exec()  # runs the event loop; returns only when the window is closed
