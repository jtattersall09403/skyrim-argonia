"""The design's item names read the places plugin the quests are built over (ARGONIA_PLACES_DIR), never another
tree's: 2026-12-14 the shared test's design read the main tree's one-place plugin and lost "Barge Hold Key"."""
from pathlib import Path

from tools.questform import baseindex
from tools.questform.provingground import loadorder


def test_new_world_reads_the_places_dir_it_is_given(monkeypatch, tmp_path):
    seen = []
    monkeypatch.setattr(loadorder, "order", lambda world, places: seen.append(Path(places)) or [])
    monkeypatch.setattr(baseindex, "load", lambda paths: {})
    monkeypatch.setenv("ARGONIA_PLACES_DIR", str(tmp_path))
    baseindex.new_world()
    monkeypatch.delenv("ARGONIA_PLACES_DIR")
    baseindex.new_world()
    assert seen == [tmp_path, loadorder.MAIN / "out/places/plugin"]
