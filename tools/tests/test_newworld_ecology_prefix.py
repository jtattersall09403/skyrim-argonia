"""The ecology patch's prefix cache (tools/newworld/ecology/patch.py): the rows before the first foes row are read
from the cache when their key stands, and only the foes rows run."""
import json

from tools.newworld.ecology import patch as PA


def _base(tmp_path):
    base = tmp_path / "base"
    base.mkdir()
    (base / "cy+000.jsonl").write_text(json.dumps({"id": "a", "fid": "F00001", "cell": [0, 0], "actor": "x@D1",
                                                   "x": 1.0, "y": 1.0}) + "\n")
    (base / "actors.json").write_text(json.dumps({"actors": [{"name": "x@D1", "kind": "k", "hostile": False}]}))
    return base


def test_prefix_store_keeps_one_and_loads_back(tmp_path, monkeypatch):
    monkeypatch.setattr(PA, "PREFIX", tmp_path / "prefix")
    PA.prefix_store("k1", {"shards": {"a": ["1"]}, "actors": {}, "tally": [], "taken": ["F00001"]})
    PA.prefix_store("k2", {"shards": {"a": ["2"]}, "actors": {}, "tally": [], "taken": []})
    assert PA.prefix_load("k1") is None
    assert PA.prefix_load("k2")["shards"] == {"a": ["2"]}


def test_foes_rows_run_after_a_cached_prefix(tmp_path, monkeypatch):
    monkeypatch.setattr(PA, "PREFIX", tmp_path / "prefix")
    monkeypatch.setattr(PA, "behave", lambda actors: None)
    base = _base(tmp_path)
    ran = []
    from tools.newworld.ecology import waylay
    monkeypatch.setattr(waylay, "lay", lambda *a, **k: ran.append(a[5] if len(a) > 5 else "main") or {})
    rows = [{"op": "relabel", "kind": "k", "hostile": True, "why": "w", "by": "b"},
            {"op": "foes", "mode": "spacing", "why": "w", "by": "b"}]
    cold = PA.patch(base, rows, log=lambda *a: None, prefix_key="K")
    assert len(list((tmp_path / "prefix").glob("*.json.gz"))) == 1
    said = []
    rows[0]["kind"] = "k"                                    # same rows, same key: the prefix is read, not run
    monkeypatch.setattr(PA, "src_of", lambda a: (_ for _ in ()).throw(AssertionError("prefix row ran")))
    warm = PA.patch(base, rows, log=said.append, prefix_key="K")
    assert any("prefix cache" in s for s in said)
    assert warm["actors"] == cold["actors"] and warm["shards"] == cold["shards"]
    assert ran == ["spacing", "spacing"]
    said.clear()
    PA.patch(base, rows, log=said.append, prefix_key="K2")    # another key: the prefix runs again
    assert not any("prefix cache" in s for s in said)


def test_ids_freed_by_the_prefix_stay_free_when_cached(tmp_path, monkeypatch):
    monkeypatch.setattr(PA, "PREFIX", tmp_path / "prefix")
    monkeypatch.setattr(PA, "behave", lambda actors: None)
    base = _base(tmp_path)
    seen = []
    from tools.newworld.ecology import waylay
    monkeypatch.setattr(waylay, "lay", lambda shards, actors, taken, *a, **k: seen.append(sorted(taken)) or {})
    rows = [{"op": "remove", "base": "x", "why": "w", "by": "b"}, {"op": "foes", "mode": "spacing", "why": "w", "by": "b"}]
    PA.patch(base, rows, log=lambda *a: None, prefix_key="K")
    PA.patch(base, rows, log=lambda *a: None, prefix_key="K")
    assert seen[0] == seen[1]
