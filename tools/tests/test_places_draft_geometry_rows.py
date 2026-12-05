"""The draft check's geometry rows run unless the lane changed only people, stock, story or promise files."""
from tools.places.draft import check as C


def test_geometry_rows_follow_the_changed_files(monkeypatch):
    monkeypatch.delenv("ARGONIA_DRAFT_CHANGED", raising=False)
    assert C.geometry_changed()
    monkeypatch.setenv("ARGONIA_DRAFT_CHANGED", "people.jsonl,stock/a.json,talk/x.yaml")
    assert not C.geometry_changed()
    monkeypatch.setenv("ARGONIA_DRAFT_CHANGED", "people.jsonl,spaces/exterior/refs.jsonl")
    assert C.geometry_changed()
