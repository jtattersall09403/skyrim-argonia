"""An agent's save written into the place files leaves every file it did not change byte for byte as it was: a room another
lane keeps in its own row order is not reordered when an agent commits a stroke outdoors."""
import json

from tools.places import edits


def _rows(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def test_a_space_the_save_did_not_change_keeps_its_bytes(tmp_path):
    root = tmp_path / "place"
    (root / "spaces" / "exterior").mkdir(parents=True)
    (root / "spaces" / "Room").mkdir(parents=True)
    (root / "place.json").write_text(json.dumps({"id": "p"}))
    room_text = "".join(json.dumps(r) + "\n" for r in ({"id": "p.b", "base": "X:1", "pos": [0, 0, 0]},
                                                        {"id": "p.a", "base": "X:2", "pos": [1, 0, 0]}))
    (root / "spaces" / "Room" / "refs.jsonl").write_text(room_text)
    (root / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps({"id": "p.c", "base": "X:3", "pos": [5, 5, 5]}) + "\n")
    files = edits.load_place(root)
    files["spaces"]["exterior"]["refs"][0]["pos"] = [6, 5, 5]
    edits.write_place(root, files, keep_same=True)
    assert (root / "spaces" / "Room" / "refs.jsonl").read_text() == room_text
    assert _rows(root / "spaces" / "exterior" / "refs.jsonl")[0]["pos"] == [6, 5, 5]
