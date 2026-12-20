"""Our own plugins as the plugin build writes them (out/Argonia.esp) are found by the places' plugin search: a stock
item of Argonia.esp (Gideon's, 2026-12-20) stopped every place's refresh at stock planning."""
from tools.places import extract


def test_our_built_plugins_are_searched():
    assert str(extract.REPO / "out") in extract.search_dirs() or not (extract.REPO / "out").is_dir()


def test_a_worktree_searches_the_main_trees_built_plugins():
    from tools.places.outlink import main_tree
    main = main_tree(extract.REPO)
    if main is None or not (main / "out").is_dir():
        return
    assert str(main / "out") in extract.search_dirs()
    if (main / "out" / "Argonia.esp").exists():
        assert extract.find_plugin("Argonia.esp", extract.search_dirs()).exists()
