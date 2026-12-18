"""tools/places/draft/io.py: the catalogue index keeps offsets, never the lines (2026-12-18: 33 MB of every tool's
memory), and reads the same rows in the same order as a read of the whole file."""
import json

from tools.places.draft import io


def test_rows_by_offset_match_a_whole_read(tmp_path):
    p = tmp_path / "cat.jsonl"
    rows = [{"key": "a:1", "v": 1}, {"key": "b:2", "v": 2}, {"other": 1}, {"v": 3, "key": "a:1"}, {"key": "c:3", "v": "é"}]
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    io._CAT.clear()
    ix = io._catalogue_index(p)
    assert all(isinstance(v[1], int) for v in ix.values())
    got = io._catalogue_rows(p, ix, {"c:3", "a:1", "nope"})
    assert list(got) == ["a:1", "c:3"] and got["a:1"] == {"v": 3, "key": "a:1"} and got["c:3"]["v"] == "é"
