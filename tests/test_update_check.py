"""Tests for C10: comparing versions, fetching the latest release (with a fake opener, never the
real network), the background checker, the once-per-version notification and the Settings line.

The panel helper make_panel() comes from test_panel.py.
"""

import io
import json
import urllib.error

import pytest
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QDesktopServices
from test_panel import make_panel

from navdeck import app as navdeck_app
from navdeck.project_store import ProjectStore
from navdeck.tray import COPY as TRAY_COPY
from navdeck.update_check import (
    DAILY_MS,
    FIRST_CHECK_MS,
    LATEST_RELEASE_API,
    RELEASES_PAGE,
    UpdateChecker,
    fetch_latest_version,
    is_newer,
)

pytestmark = pytest.mark.usefixtures("launcher")  # the panel tests start no real IDE


# --- Comparing versions ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("latest", "current", "newer"),
    [
        ("1.1.0", "1.0.0", True),
        ("1.0.1", "1.0.0", True),
        ("2.0.0", "1.9.9", True),
        ("1.10.0", "1.9.0", True),  # numbers, not text: as text "1.10.0" < "1.9.0"
        ("1.9.0", "1.10.0", False),
        ("1.0.0", "1.0.0", False),
        ("0.9.0", "1.0.0", False),
        ("v1.1.0", "1.0.0", True),  # a leading "v" is fine on either side
        ("1.1.0", "v1.0.0", True),
        ("v1.0.0", "1.0.0", False),
        (" 1.1.0\n", "1.0.0", True),
    ],
)
def test_is_newer_compares_versions_as_numbers(latest, current, newer):
    assert is_newer(latest, current) is newer


@pytest.mark.parametrize("odd", ["", "latest", "1.2", "1.2.3.4", "1.2.0-beta", "one.two.three"])
def test_text_that_is_not_a_version_is_never_newer(odd):
    assert is_newer(odd, "1.0.0") is False
    assert is_newer("1.0.1", odd) is False


# --- Fetching the latest release ------------------------------------------------------------


class FakeAnswer(io.BytesIO):
    """What urlopen returns: readable, and usable in a `with` block (BytesIO already is)."""


class FakeOpener:
    """Stands in for urlopen: gives a prepared answer or raises a prepared error."""

    def __init__(self, body: bytes = b"", error: Exception | None = None):
        self.body = body
        self.error = error
        self.requests = []  # (url, User-Agent, timeout) of every call

    def __call__(self, request, timeout):
        self.requests.append((request.full_url, request.get_header("User-agent"), timeout))
        if self.error is not None:
            raise self.error
        return FakeAnswer(self.body)


def release(tag) -> bytes:
    """GitHub's answer for a release with this tag (only the field NavDeck reads)."""
    return json.dumps({"tag_name": tag, "name": "ignored"}).encode()


def test_fetch_gives_the_version_without_the_v():
    opener = FakeOpener(release("v1.1.0"))
    assert fetch_latest_version(opener=opener) == "1.1.0"
    assert fetch_latest_version(opener=FakeOpener(release("1.10.0"))) == "1.10.0"


def test_fetch_asks_github_politely_with_a_timeout_and_no_personal_data():
    opener = FakeOpener(release("1.1.0"))
    fetch_latest_version(timeout=7, opener=opener)
    url, user_agent, timeout = opener.requests[0]
    assert url == LATEST_RELEASE_API
    assert user_agent == "NavDeck-update-check"  # GitHub insists on one; it is just a name
    assert timeout == 7


@pytest.mark.parametrize(
    "error",
    [
        urllib.error.URLError("no internet"),
        urllib.error.HTTPError(LATEST_RELEASE_API, 404, "Not Found", {}, None),  # private repo
        urllib.error.HTTPError(LATEST_RELEASE_API, 403, "rate limited", {}, None),
        TimeoutError("too slow"),
        ConnectionResetError("dropped"),
    ],
)
def test_fetch_failure_gives_none(error):
    assert fetch_latest_version(opener=FakeOpener(error=error)) is None


@pytest.mark.parametrize(
    "body",
    [
        b"{ broken json",
        b"",
        b"[]",
        b'{"no_tag": 1}',
        release(None),
        release("nightly"),
        release("1.2.0-beta"),
        release(12),
    ],
)
def test_fetch_with_an_odd_answer_gives_none(body):
    assert fetch_latest_version(opener=FakeOpener(body)) is None


# --- The background checker -----------------------------------------------------------------


def run_check(qtbot, latest, current="1.0.0") -> list[str]:
    """Run one background check with a fake fetch; return the versions it announced."""
    announced = []
    checker = UpdateChecker(fetch=lambda: latest, current=current)
    checker.update_available.connect(announced.append)
    done = []
    checker._done.connect(done.append)  # lets the test wait until the answer has arrived
    with qtbot.waitSignal(checker._done, timeout=5000):
        checker.check()
    assert done
    return announced


def test_a_newer_release_is_announced(qtbot):
    assert run_check(qtbot, "1.1.0") == ["1.1.0"]
    assert run_check(qtbot, "1.10.0", current="1.9.0") == ["1.10.0"]


@pytest.mark.parametrize("latest", ["1.0.0", "0.9.0", None, "nightly"])
def test_nothing_is_announced_for_the_same_older_or_unknown_version(qtbot, latest):
    assert run_check(qtbot, latest) == []


def test_the_first_check_comes_after_a_minute_then_every_day(qtbot, monkeypatch):
    checker = UpdateChecker(fetch=lambda: None)
    checks = []
    monkeypatch.setattr(checker, "check", lambda: checks.append(1))
    checker.start()
    assert checker.timer.interval() == FIRST_CHECK_MS == 60_000
    checker._timer_fired()  # the minute is over
    assert checks == [1]
    assert checker.timer.interval() == DAILY_MS == 24 * 60 * 60 * 1000


# --- Telling the user -----------------------------------------------------------------------


class FakeTray(QObject):
    """Stands in for the tray: records the notifications."""

    messages = Signal(str)

    def __init__(self):
        super().__init__()
        self.notified: list[str] = []

    def notify(self, text: str) -> None:
        self.notified.append(text)


def test_a_new_version_notifies_once_and_shows_the_settings_line(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    tray = FakeTray()
    assert panel.settings_view.update_line.isHidden()

    navdeck_app.announce_update("1.1.0", panel.store, panel, tray)
    navdeck_app.announce_update("1.1.0", panel.store, panel, tray)  # e.g. the next day's check

    assert tray.notified == [TRAY_COPY["n_update"].format(version="1.1.0")]
    assert tray.notified == ["NavDeck 1.1.0 is available"]
    assert not panel.settings_view.update_line.isHidden()
    assert panel.settings_view.update_text.text() == "NavDeck 1.1.0 is available ·"
    assert panel.settings_view.download_button.text() == "Download"


def test_the_same_version_is_not_announced_again_after_a_restart(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    navdeck_app.announce_update("1.1.0", panel.store, panel, FakeTray())

    reloaded = ProjectStore(data_folder)
    reloaded.load()
    assert reloaded.settings.notified_update == "1.1.0"  # saved at once (R24)

    panel2 = make_panel(qtbot, fake_platform, data_folder, [])
    panel2.store = reloaded
    tray = FakeTray()
    navdeck_app.announce_update("1.1.0", reloaded, panel2, tray)
    assert tray.notified == []  # no second banner...
    assert not panel2.settings_view.update_line.isHidden()  # ...but the Settings line is there


def test_an_even_newer_version_is_announced_again(qtbot, fake_platform, data_folder):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    tray = FakeTray()
    navdeck_app.announce_update("1.1.0", panel.store, panel, tray)
    navdeck_app.announce_update("1.2.0", panel.store, panel, tray)
    assert tray.notified == ["NavDeck 1.1.0 is available", "NavDeck 1.2.0 is available"]
    assert panel.settings_view.update_text.text() == "NavDeck 1.2.0 is available ·"


def test_download_opens_the_release_page(qtbot, fake_platform, data_folder, monkeypatch):
    opened = []
    monkeypatch.setattr(QDesktopServices, "openUrl", lambda url: opened.append(url.toString()))
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    panel.settings_view.show_update("1.1.0")
    panel.settings_view.download_button.click()
    assert opened == [RELEASES_PAGE]


def test_settings_shows_only_the_version_while_no_newer_release_is_known(
    qtbot, fake_platform, data_folder
):
    panel = make_panel(qtbot, fake_platform, data_folder, [])
    panel.show_settings()
    assert panel.settings_view.update_line.isHidden()
