"""tooling/place_progress.py: each place's figure from what was stated, nothing guessed, and the flat reading."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import place_progress as P  # noqa: E402

NOW = 1798150000.0


def _row(k, pct, place="a", **items):
    return {"at": P.iso(NOW + k * 1200), "place": place, "pct": pct, "items": {**dict.fromkeys(P.WEIGHT), **items}}


def test_the_weights_are_a_hundred_and_an_unknown_item_adds_nothing_while_none_is_left_out():
    assert sum(P.WEIGHT.values()) == 100
    full = {k: {"pct": 90} for k in P.WEIGHT}
    assert P.overall(full) == 90
    assert P.overall({**full, "talk": {"none": True}}) == 90
    assert P.overall({**full, "furnishing": {"pct": None}}) == 76.5      # said nowhere: 15 of the 100 add nothing
    assert P.overall({k: {"pct": None} for k in P.WEIGHT}) is None


def test_a_work_log_gives_only_the_numbers_under_its_per_cent_column():
    log = ("| Item | Per cent | Missing |\n|---|---:|---|\n| 1. The mine | 80 | 12 |\n| 2. The pans | 90 | |\n| 3. Hall | | 5 |\n"
           "\n| Room | Before | After |\n|---|---|---|\n| Home | 15 % | 22 % |\n\n| Kind | Item | % |\n|-|-|-|\n| space | yard | 70 |\n"
           "| room | den | not marked |\n")
    assert P.log_per_cents(log) == [80, 90, 70]
    assert P.log_per_cents(log, rows="mine") == [80] and P.log_per_cents(log, but="mine|yard") == [90]


def test_flat_is_three_rows_the_same_under_the_target_with_its_items_and_owner():
    known = [{"id": "a", "name": "Aa", "owner": "agent x"}, {"id": "b", "name": "Bb", "owner": "y"}]
    rows = [_row(0, 60, outside=80), _row(1, 70, outside=85, law=95), _row(2, 70, outside=85, law=95)]
    assert P.flat(rows, known, now=NOW) == []
    rows.append(_row(3, 70, outside=85, law=95))
    rows += [_row(k, 92, "b") for k in range(4)]                         # at the target: left alone
    line, = P.flat(rows, known, now=NOW)
    assert line.startswith("place Aa flat at 70 for 3 rows") and "Outside 85" in line and "Law" not in line.split("not known")[0]
    assert "Talk" in line.split("not known:")[1] and "owner agent x" in line
    assert "not known for 3 rows" in P.flat([_row(k, None) for k in range(3)], known, now=NOW)[0]


def test_rows_are_only_added_and_two_readings_close_together_are_one(tmp_path, monkeypatch):
    f = tmp_path / "h.jsonl"
    f.write_text(json.dumps({"at": P.iso(NOW - 60), "place": "a", "pct": 95, "stated": "a note"}) + "\n")
    monkeypatch.setattr(P, "read_all", lambda: [{"id": "a", "pct": 50.0, "items": {"outside": {"pct": 50}, "talk": {"none": True}}}])
    before = f.read_text()
    assert P.collect(NOW, f, fetch=False)[1] == 1 and P.collect(NOW + 60, f, fetch=False)[1] == 0
    assert P.collect(NOW + 1200, f, fetch=False)[1] == 1
    assert f.read_text().startswith(before) and P.load(f)[-1]["items"] == {"outside": 50, "talk": "none"}


def test_set_keeps_the_other_items_and_refuses_an_item_without_a_reason(tmp_path):
    d = tmp_path / "docs" / "place-progress"
    d.mkdir(parents=True)
    (d / "places.json").write_text('[{"id": "a"}]')
    P.set_items("a", ["outside=80", "roofs left"], "me", "", NOW, tmp_path)
    got = P.set_items("a", ["talk=none", "nobody there"], "me", "x.md:3", NOW + 5, tmp_path)
    assert got["items"]["outside"]["pct"] == 80 and got["items"]["talk"]["none"] and got["at"] == P.iso(NOW + 5)
    assert P.stated("a", [tmp_path])["by"] == "me"
    for bad in (["outside=80"], ["outside=101", "x"], ["roof=5", "x"], ["game=100", "x"]):
        with pytest.raises(SystemExit):
            P.set_items("a", bad, "me", "", NOW, tmp_path)


def test_every_place_file_names_a_known_place_and_gives_each_item_its_reason():
    root = Path(P.__file__).resolve().parents[1]
    ids = [p["id"] for p in P.places(root)]
    assert len(ids) == len(set(ids))
    for f in (root / "docs" / "place-progress").glob("*.json"):
        d = json.loads(f.read_text())
        if f.name == "places.json":
            continue
        assert f.stem == d["place"] in ids
        for k, v in d["items"].items():
            assert k in P.WEIGHT and k != "game" and v["why"].strip() and (v.get("none") or 0 <= v["pct"] <= 100), (f.name, k)


def test_a_run_of_one_reading_is_drawn_from_its_ends():
    pts = [{"t": i, "pct": p} for i, p in enumerate([1, 1, 1, 2, 2])]
    assert [q["t"] for q in P.thin(pts)] == [0, 2, 3, 4]
