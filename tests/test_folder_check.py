"""Tests for folder_check: existing, missing and too-slow folders, and the Qt helper."""

import time

from navdeck import folder_check
from navdeck.folder_check import FolderChecker, find_missing
from navdeck.models import Project


def test_existing_folder_is_not_missing(tmp_path):
    assert find_missing({"a": str(tmp_path)}) == set()


def test_deleted_folder_is_missing(tmp_path):
    assert find_missing({"a": str(tmp_path / "gone")}) == {"a"}


def test_a_file_is_not_a_folder(tmp_path):
    file = tmp_path / "notes.txt"
    file.write_text("hi")
    assert find_missing({"a": str(file)}) == {"a"}


def test_only_the_missing_ids_are_returned(tmp_path):
    paths = {"ok": str(tmp_path), "gone": str(tmp_path / "gone")}
    assert find_missing(paths) == {"gone"}


def test_no_projects_means_nothing_missing():
    assert find_missing({}) == set()


def test_folder_with_spaces_and_unicode_is_found(tmp_path):
    folder = tmp_path / "mój projekt 日本"
    folder.mkdir()
    assert find_missing({"a": str(folder)}) == set()


def test_slow_folder_counts_as_missing_after_the_timeout(monkeypatch, tmp_path):
    def slow_check(path: str) -> bool:
        if path == "slow":
            time.sleep(1)  # pretends to be a network folder that does not answer
        return True

    monkeypatch.setattr(folder_check, "_is_dir", slow_check)
    started = time.monotonic()
    assert find_missing({"fast": "fast", "slow": "slow"}, timeout=0.2) == {"slow"}
    assert time.monotonic() - started < 0.8  # we did not wait for the slow folder


def test_checker_emits_the_missing_ids(qtbot, tmp_path):
    projects = [
        Project("ok", str(tmp_path), id="ok"),
        Project("gone", str(tmp_path / "x"), id="gone"),
    ]
    checker = FolderChecker()
    with qtbot.waitSignal(checker.finished, timeout=3000) as signal:
        checker.check(projects)
    assert signal.args == [{"gone"}]


def test_checker_latest_check_wins(qtbot, tmp_path):
    first = [Project("gone", str(tmp_path / "x"), id="gone")]
    second = [Project("ok", str(tmp_path), id="ok")]
    checker = FolderChecker()
    results = []
    checker.finished.connect(results.append)
    checker.check(first)
    checker.check(second)  # started before the first result is delivered
    qtbot.waitUntil(lambda: len(results) >= 1, timeout=3000)
    qtbot.wait(200)  # time for a stray second result to arrive, if there were one
    assert results == [set()]
