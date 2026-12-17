"""The daily update check (R26): is there a newer NavDeck release on GitHub?

is_newer() and fetch_latest_version() are plain Python. UpdateChecker is the small Qt helper that
runs the fetch in the background once a day and announces a newer version with a signal
(docs/architecture.md §6). Every problem (no internet, a private repository, an odd answer) is
silent: it is only logged.
"""

import contextlib
import json
import logging
import re
import urllib.request
from collections.abc import Callable

from PySide6.QtCore import QObject, QRunnable, QThreadPool, QTimer, Signal

from navdeck import __version__

log = logging.getLogger(__name__)

# The one place that says where releases live (the GitHub user that owns the repository).
GITHUB_OWNER = "iamSahdoon"
RELEASES_PAGE = f"https://github.com/{GITHUB_OWNER}/navdeck/releases/latest"  # "Download" opens it
LATEST_RELEASE_API = f"https://api.github.com/repos/{GITHUB_OWNER}/navdeck/releases/latest"

FETCH_TIMEOUT = 10  # seconds GitHub gets to answer
FIRST_CHECK_MS = 60 * 1000  # the first check comes a minute after start
DAILY_MS = 24 * 60 * 60 * 1000  # then once a day

_VERSION = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")  # "1.10.0" or "v1.10.0"


def _parse_version(text: str) -> tuple[int, int, int] | None:
    """Turn "v1.10.0" into (1, 10, 0), or None if it isn't a plain x.y.z version.

    Numbers are compared as numbers, not text: as text "1.10.0" would come before "1.9.0".
    A pre-release such as "1.2.0-beta" is not a plain version, so it is ignored.
    """
    found = _VERSION.fullmatch(text.strip())
    if found is None:
        return None
    major, minor, patch = found.groups()
    return int(major), int(minor), int(patch)


def is_newer(latest: str, current: str) -> bool:
    """Whether `latest` is a higher version than `current`. Text that isn't a version never is."""
    latest_numbers, current_numbers = _parse_version(latest), _parse_version(current)
    if latest_numbers is None or current_numbers is None:
        return False
    return latest_numbers > current_numbers


def fetch_latest_version(
    timeout: float = FETCH_TIMEOUT, opener: Callable = urllib.request.urlopen
) -> str | None:
    """Ask GitHub for the latest release and return its version ("1.1.0", no "v"), or None.

    None means "don't know": offline, a private repository (GitHub answers 404), a slow answer or
    an answer that isn't what we expect. `opener` is urlopen; tests give a fake one.
    """
    # GitHub requires a User-Agent. It is a plain name: nothing about the user goes out.
    request = urllib.request.Request(
        LATEST_RELEASE_API,
        headers={"User-Agent": "NavDeck-update-check", "Accept": "application/vnd.github+json"},
    )
    try:
        with opener(request, timeout=timeout) as answer:
            tag = json.load(answer)["tag_name"]
        version = tag.lstrip("v")
        if _parse_version(version) is None:
            raise ValueError(f"not a plain version: {tag!r}")
    except Exception as problem:  # noqa: BLE001  (any failure means the same: stay silent)
        log.info("update check: no answer (%s)", problem)
        return None
    return version


class _FetchJob(QRunnable):
    """One background run of the fetch, started by UpdateChecker."""

    def __init__(self, checker: UpdateChecker):
        """Remember which checker to report to."""
        super().__init__()
        self.checker = checker

    def run(self) -> None:
        """Fetch on a pool thread and hand the answer to the checker (no widgets here)."""
        latest = self.checker.fetch()
        # RuntimeError: NavDeck quit while we were fetching, so there is nobody to tell.
        with contextlib.suppress(RuntimeError):
            self.checker._done.emit(latest or "")


class UpdateChecker(QObject):
    """Checks for a newer release in the background and emits `update_available(version)`."""

    update_available = Signal(str)  # e.g. "1.1.0": only emitted when it is newer than ours
    _done = Signal(str)  # from the pool thread ("" = no answer); Qt delivers it on the main thread

    def __init__(
        self,
        fetch: Callable[[], str | None] = fetch_latest_version,
        current: str = __version__,
    ):
        """Create a checker. `fetch` and `current` can be replaced by tests."""
        super().__init__()
        self.fetch = fetch
        self.current = current
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._timer_fired)
        self._done.connect(self._on_done)

    def start(self) -> None:
        """Check a minute from now, then once a day."""
        self.timer.start(FIRST_CHECK_MS)

    def check(self) -> None:
        """Start one check in the background."""
        QThreadPool.globalInstance().start(_FetchJob(self))

    def _timer_fired(self) -> None:
        """The minute is over: check now, and from here on once a day."""
        self.timer.setInterval(DAILY_MS)
        self.check()

    def _on_done(self, latest: str) -> None:
        """The answer arrived on the main thread: announce it if it is newer than this version."""
        if latest and is_newer(latest, self.current):
            log.info("update check: NavDeck %s is available", latest)
            self.update_available.emit(latest)
