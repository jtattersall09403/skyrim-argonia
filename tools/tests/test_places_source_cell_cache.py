"""A source cell's reading is cached; a reader that fails for any reason but "no such cell" is never cached as absent."""
import json

import pytest

from tools.places import build as B


@pytest.fixture
def plugin(tmp_path, monkeypatch):
    p = tmp_path / "Some.esp"
    p.write_bytes(b"x")
    monkeypatch.setattr(B, "_plugin_path", lambda name: p)
    monkeypatch.setattr(B, "OUT", tmp_path / "out")
    return p


def test_a_reader_that_fails_is_not_kept_as_a_cell_the_plugin_lacks(plugin, tmp_path, monkeypatch):
    calls = []

    def failing(*args):
        calls.append(args)
        raise SystemExit("ArgoniaPlacesBuild source failed\nKilled")
    monkeypatch.setattr(B, "tool", failing)
    with pytest.raises(SystemExit):
        B.source_cell("Some.esp", "Some.esp:000123", tmp_path / "o.json")

    def reading(kind, plugin_, cell, out):
        (tmp_path / "o.json").write_text(json.dumps({"refs": [], "navmesh": []}))
    monkeypatch.setattr(B, "tool", reading)
    assert B.source_cell("Some.esp", "Some.esp:000123", tmp_path / "o.json") == {"refs": [], "navmesh": []}


def test_a_cell_the_plugin_does_not_hold_is_cached_as_absent(plugin, tmp_path, monkeypatch):
    n = []

    def absent(*args):
        n.append(args)
        raise SystemExit("ArgoniaPlacesBuild source failed\nno interior cell Some.esp:000123 in Some.esp")
    monkeypatch.setattr(B, "tool", absent)
    assert B.source_cell("Some.esp", "Some.esp:000123", tmp_path / "o.json") is None
    assert B.source_cell("Some.esp", "Some.esp:000123", tmp_path / "o.json") is None
    assert len(n) == 1
