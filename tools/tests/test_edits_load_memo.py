"""A place's files read again in one run (a scene a door: 113 reads in a Helstrom draft check, 44 s) come from the
first read while no file changed, as a copy a caller may change freely."""
import json

from tools.places import edits


def test_a_second_read_is_a_copy_of_the_first_until_a_file_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(edits, "PEOPLE_LAZY", True)
    edits._LAZY_BASE.clear()
    (tmp_path / "spaces/exterior").mkdir(parents=True)
    (tmp_path / "place.json").write_text(json.dumps({"id": "p"}))
    (tmp_path / "spaces/exterior/refs.jsonl").write_text('{"id": "a", "base": "b", "pos": [1, 2, 3]}\n')
    a = edits.load_place(tmp_path)
    a["spaces"]["exterior"]["refs"][0]["pos"] = [0, 0, 0]
    b = edits.load_place(tmp_path)
    assert b["spaces"]["exterior"]["refs"][0]["pos"] == [1, 2, 3]          # the first read is never shared
    (tmp_path / "spaces/exterior/refs.jsonl").write_text('{"id": "a", "base": "b", "pos": [9, 9, 9]}\n')
    assert edits.load_place(tmp_path)["spaces"]["exterior"]["refs"][0]["pos"] == [9, 9, 9]   # a change is read
