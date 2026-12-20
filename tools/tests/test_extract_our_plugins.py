"""Our own plugins as the plugin build writes them (out/Argonia.esp) are found by the places' plugin search: a stock
item of Argonia.esp (Gideon's, 2026-12-20) stopped every place's refresh at stock planning."""
from tools.places import extract


def test_our_built_plugins_are_searched():
    assert str(extract.REPO / "out") in extract.search_dirs() or not (extract.REPO / "out").is_dir()
