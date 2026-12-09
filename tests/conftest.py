"""Shared test setup, loaded by pytest before any test runs.

For now it only makes Qt run "offscreen", so no real windows open during tests.
(Stage C4 adds shared fixtures here.)
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # Qt tests run without opening real windows
