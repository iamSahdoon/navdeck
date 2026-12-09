"""Tests for ProjectStore.search: requirement R15 (case-insensitive "contains" on names)."""

import time

from navdeck.project_store import ProjectStore


def store_with(tmp_path, *names: str) -> ProjectStore:
    """Make a store holding one project per name (folder D:\\Code\\<name>)."""
    store = ProjectStore(tmp_path)
    for name in names:
        store.add_project(rf"D:\Code\{name}")
    return store


def test_search_is_case_insensitive_contains(tmp_path):
    """Typing "PDF" finds only "pearl-pdf"."""
    store = store_with(tmp_path, "pearl-pdf", "weekly-report")
    assert [p.name for p in store.search("PDF", set())] == ["pearl-pdf"]


def test_empty_search_returns_everything_in_display_order(tmp_path):
    """No text means no filtering, and the sort order (R07) is kept."""
    store = store_with(tmp_path, "zeta", "alpha")
    assert [p.name for p in store.search("", set())] == ["alpha", "zeta"]


def test_search_with_no_match_returns_nothing(tmp_path):
    """ "zzz" matches no project."""
    store = store_with(tmp_path, "pearl-pdf", "weekly-report")
    assert store.search("zzz", set()) == []


def test_search_keeps_sort_order_with_pinned_and_missing(tmp_path):
    """Results follow the same order as the grid."""
    store = store_with(tmp_path, "app-c", "app-a", "app-b", "other")
    by_name = {p.name: p for p in store.projects}
    store.set_pinned(by_name["app-c"].id, True)
    result = store.search("app", {by_name["app-a"].id})
    assert [p.name for p in result] == ["app-c", "app-b", "app-a"]


def test_search_does_not_look_at_paths_or_labels(tmp_path):
    """Only names are searched (R15)."""
    store = store_with(tmp_path, "alpha")
    store.set_label(store.projects[0].id, "live")
    assert store.search("code", set()) == []  # "Code" is in the path, not the name
    assert store.search("live", set()) == []


def test_search_over_50_projects_is_fast(tmp_path):
    """Filtering 50 projects takes far less than a keystroke's worth of time."""
    store = store_with(tmp_path, *[f"project-{n:02d}" for n in range(50)])
    started = time.perf_counter()
    result = store.search("project-4", set())
    assert time.perf_counter() - started < 0.05
    assert len(result) == 10
