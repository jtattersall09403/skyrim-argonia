"""A bundle's files are parsed once and kept beside a stamp of every file read (tools/places/draft/io.py)."""
import json

from tools.places.draft import io


def _bundle(d, refs):
    (d / "spaces" / "exterior").mkdir(parents=True)
    (d / "bundle.json").write_text(json.dumps({"bundle_id": "src.x"}))
    (d / "bases.jsonl").write_text(json.dumps({"key": "a", "model": "m.nif"}) + "\n")
    (d / "npcs.jsonl").write_text("")
    (d / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))


def test_a_kept_parse_is_the_fresh_one_and_a_moved_file_is_read_again(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_BUNDLE_PARSED", str(tmp_path / "kept"))
    _bundle(tmp_path / "src.x", [{"id": "r1", "base": "a"}])
    a = io.load("src.x", tmp_path)
    b = io.load("src.x", tmp_path)   # read back from the kept parse
    assert a.bases == b.bases and a.spaces["exterior"].refs == b.spaces["exterior"].refs == [{"id": "r1", "base": "a"}]
    assert list((tmp_path / "kept").glob("*.pkl"))
    b.spaces["exterior"].refs.append({"id": "mutated"})   # each load is its own copy
    assert io.load("src.x", tmp_path).spaces["exterior"].refs == [{"id": "r1", "base": "a"}]
    (tmp_path / "src.x" / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps({"id": "r2", "base": "a"}) + "\n")
    assert io.load("src.x", tmp_path).spaces["exterior"].refs == [{"id": "r2", "base": "a"}]
