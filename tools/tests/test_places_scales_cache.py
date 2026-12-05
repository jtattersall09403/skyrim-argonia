"""The source-scale index is read from its disk cache while no source refs file changed, and remade when one does."""
import json

from tools.places.draft import scales as S


def test_the_index_cache_follows_the_refs_files(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_CACHE", str(tmp_path / "cache"))
    f = tmp_path / "b/src.x/spaces/exterior/refs.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"id": "r1", "base": "B", "scale": 2}) + "\n")
    for want in (2.0, 2.0, 3.0):
        if want == 3.0:
            f.write_text(json.dumps({"id": "r1", "base": "B", "scale": 3}) + "\n")
        S._BY_ID.clear()
        S._BY_BASE.clear()
        assert S.source_scale("B", tmp_path / "b") == want
    assert len(list((tmp_path / "cache").glob("scales-*.json"))) == 1
