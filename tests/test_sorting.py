"""Tests for ProjectStore.sorted_projects: the display order from requirement R07."""

from navdeck.project_store import ProjectStore


def store_with(tmp_path, *names: str) -> ProjectStore:
    """Make a store holding one project per name (folder D:\\Code\\<name>)."""
    store = ProjectStore(tmp_path)
    for name in names:
        store.add_project(rf"D:\Code\{name}")
    return store


def names(projects) -> list[str]:
    """The project names, in order."""
    return [project.name for project in projects]


def find(store: ProjectStore, name: str):
    """The project with this name."""
    return next(p for p in store.projects if p.name == name)


def test_sorted_a_to_z_ignoring_case(tmp_path):
    """Normal projects are A to Z, upper and lower case mixed."""
    store = store_with(tmp_path, "zeta", "Alpha", "beta")
    assert names(store.sorted_projects(set())) == ["Alpha", "beta", "zeta"]


def test_pinned_comes_first(tmp_path):
    """Pinning "zeta" moves it before "alpha"."""
    store = store_with(tmp_path, "zeta", "alpha")
    store.set_pinned(find(store, "zeta").id, True)
    assert names(store.sorted_projects(set())) == ["zeta", "alpha"]


def test_pinned_missing_stays_in_the_pinned_group(tmp_path):
    """A pinned project with a deleted folder keeps its place among the pinned."""
    store = store_with(tmp_path, "zeta", "alpha", "mid")
    zeta = find(store, "zeta")
    store.set_pinned(zeta.id, True)
    assert names(store.sorted_projects({zeta.id})) == ["zeta", "alpha", "mid"]


def test_unpinned_missing_goes_to_the_end(tmp_path):
    """An unpinned project with a deleted folder moves after all the others."""
    store = store_with(tmp_path, "alpha", "beta", "gamma")
    alpha = find(store, "alpha")
    assert names(store.sorted_projects({alpha.id})) == ["beta", "gamma", "alpha"]


def test_all_three_groups_together(tmp_path):
    """Pinned A-Z, then normal A-Z, then missing A-Z."""
    store = store_with(tmp_path, "a-missing", "b-normal", "c-pinned", "d-missing", "e-normal")
    store.set_pinned(find(store, "c-pinned").id, True)
    missing = {find(store, "a-missing").id, find(store, "d-missing").id}
    assert names(store.sorted_projects(missing)) == [
        "c-pinned",
        "b-normal",
        "e-normal",
        "a-missing",
        "d-missing",
    ]


def test_same_name_keeps_a_fixed_order_after_remove_and_undo(tmp_path):
    """Two folders named "app" stay in the same order after Undo puts one back."""
    store = ProjectStore(tmp_path)
    store.add_project(r"D:\one\app")
    second, _ = store.add_project(r"D:\two\app")
    before = [p.path for p in store.sorted_projects(set())]
    store.restore_project(store.remove_project(second.id))
    assert [p.path for p in store.sorted_projects(set())] == before
