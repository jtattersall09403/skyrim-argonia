"""One region's rewrite goes into the shared files whole, and touches no place but its own."""
import json

from tools.newworld import region_rewrite as rr


def _world(root, records, words=(), ties=None):
    for d in (rr.PLACES, rr.PAGES, f"{rr.FOLDER}/fen", "newworld/places", "newworld/sources/ties", "story"):
        (root / d).mkdir(parents=True, exist_ok=True)
    (root / rr.PLACES / "west.json").write_text(json.dumps({"records": [{"id": "a", "name": "Old"}, {"id": "b", "name": "B"}]}, indent=1) + "\n")
    (root / rr.PAGES / "fen.md").write_text("### Old (`a`)\n\ntext\n")
    (root / "newworld/places/rulings.jsonl").write_text(json.dumps({"rule": {"reauthor": "no", "kept": {"b": "B"}}}) + "\n")
    (root / rr.TIES).write_text(json.dumps({"id": "a.b", "home": "a", "other": "b", "tie": "old"}) + "\n")
    (root / "story/line.md").write_text("The old mill turns.\n")
    d = root / rr.FOLDER / "fen"
    (d / "records.json").write_text(json.dumps({"records": records}))
    (d / "words.json").write_text(json.dumps(list(words)))
    (d / "ties.json").write_text(json.dumps(ties or {}))


def test_a_region_goes_in_whole_and_leaves_the_rest(tmp_path):
    _world(tmp_path, [{"id": "a", "name": "New"}], [{"file": "story/line.md", "old": "old mill", "new": "bone hall", "why": ""}],
           {"rows": [{"id": "a.b", "home": "a", "other": "b", "tie": "new"}]})
    assert rr.faults(tmp_path, "fen") == []
    assert rr.apply(tmp_path, "fen") == 1
    assert json.loads((tmp_path / rr.PLACES / "west.json").read_text())["records"] == [{"id": "a", "name": "New"}, {"id": "b", "name": "B"}]
    assert "bone hall" in (tmp_path / "story/line.md").read_text()
    assert json.loads((tmp_path / rr.TIES).read_text())["tie"] == "new"


def test_a_signed_place_and_a_lost_passage_are_faults(tmp_path):
    _world(tmp_path, [{"id": "b", "name": "New"}], [{"file": "story/line.md", "old": "windmill", "new": "x", "why": ""}])
    bad = "\n".join(rr.faults(tmp_path, "fen"))
    assert "b: signed off" in bad and "a: not written yet" in bad and "stands 0 times" in bad
