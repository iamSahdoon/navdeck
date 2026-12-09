"""Folder-exists checks that never freeze the panel (R09).

find_missing() is plain Python. FolderChecker is the small Qt helper that runs it in the background
and announces the result with a signal (docs/architecture.md §6).
"""

import logging
from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal

from navdeck.models import Project

log = logging.getLogger(__name__)

CHECK_TIMEOUT = 2.0  # seconds a folder gets to answer before it counts as missing


def _is_dir(path: str) -> bool:
    """Return True if the path is an existing folder. Any access error counts as missing."""
    try:
        return Path(path).is_dir()
    except OSError:
        return False


def find_missing(paths_by_id: dict[str, str], timeout: float = CHECK_TIMEOUT) -> set[str]:
    """Return the ids whose folder is missing, unreadable or slower than `timeout` seconds."""
    if not paths_by_id:
        return set()

    # One thread per folder, so every folder starts at once and gets the full timeout.
    executor = ThreadPoolExecutor(max_workers=len(paths_by_id))
    futures = {
        executor.submit(_is_dir, path): project_id for project_id, path in paths_by_id.items()
    }
    done, not_done = wait(futures, timeout=timeout)
    # wait=False: a network folder that never answers must not hold us up. Its thread just ends
    # whenever Windows finally replies.
    executor.shutdown(wait=False)

    missing = {futures[future] for future in not_done}
    missing |= {futures[future] for future in done if not future.result()}
    if missing:
        log.info("%d project folder(s) not found", len(missing))
    return missing


class _CheckJob(QRunnable):
    """One background run of find_missing(), started by FolderChecker."""

    def __init__(self, checker: FolderChecker, number: int, paths_by_id: dict[str, str]):
        """Remember which checker to report to and which check this is."""
        super().__init__()
        self.checker = checker
        self.number = number
        self.paths_by_id = paths_by_id

    def run(self) -> None:
        """Run the check on a pool thread and hand the result to the checker (no widgets here)."""
        self.checker._done.emit(self.number, find_missing(self.paths_by_id))


class FolderChecker(QObject):
    """Checks project folders in the background and emits `finished(set of missing ids)`."""

    finished = Signal(set)
    _done = Signal(int, set)  # from the pool thread; Qt delivers it on the main thread

    def __init__(self):
        """Create a checker with no check running yet."""
        super().__init__()
        self._latest = 0  # number of the newest check; older results are ignored
        self._done.connect(self._on_done)

    def check(self, projects: list[Project]) -> None:
        """Start checking these projects. If an older check is still running, its result is dropped."""
        self._latest += 1
        paths_by_id = {project.id: project.path for project in projects}
        QThreadPool.globalInstance().start(_CheckJob(self, self._latest, paths_by_id))

    def _on_done(self, number: int, missing: set) -> None:
        """Pass on the result only if no newer check was started meanwhile (latest wins)."""
        if number == self._latest:
            self.finished.emit(missing)
