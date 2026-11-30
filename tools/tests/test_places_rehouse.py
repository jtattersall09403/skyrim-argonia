"""Re-housing a carried room: its beds counted from the new plan (two to a double), its household put in them in
order, and a room with things placed by hand refused."""
import json

import pytest

from tools.places import rehouse


BASES = {"k:bed": {"edid": "RusticBed01", "model": "x/bed01.nif"},
         "k:dbl": {"edid": "BedDouble01", "model": "x/beddouble.nif"},
         "k:mat": {"edid": "SleepingMat", "model": "x/sleepingmat.nif"},
         "k:chair": {"edid": "Chair01", "model": "x/chair.nif"}}


def test_beds_and_who_sleeps_where():
    refs = [{"id": "s:1", "base": "k:bed", "kind": "furniture"}, {"id": "s:2", "base": "k:dbl", "kind": "furniture"},
            {"id": "s:3", "base": "k:chair", "kind": "furniture"}, {"id": "s:4", "base": "k:mat", "kind": "furniture"}]
    beds = rehouse.beds_of(refs, BASES)
    assert beds == [("s:1", 1), ("s:2", 2), ("s:4", 1)]
    got = rehouse.assign(["a", "b", "c", "d", "e"], beds)
    assert got == {"a": "s:1", "b": "s:2", "c": "s:2", "d": "s:4"}


def test_sleep_follows_the_bed(tmp_path):
    p = tmp_path / "people.jsonl"
    row = {"id": "a", "bed": {"space": "R", "ref": "old"}, "routine": [{"kind": "sleep", "at": {"space": "R", "ref": "old"}}]}
    p.write_text(json.dumps(row) + "\n")
    out = rehouse.sleep(tmp_path, "R", [("new", 1)])
    got = json.loads(p.read_text())
    assert got["bed"]["ref"] == "new" and got["routine"][0]["at"]["ref"] == "new"
    assert out["without_a_bed"] == []


def test_a_furnished_room_is_refused(tmp_path):
    sdir = tmp_path / "pl" / "spaces" / "R"
    sdir.mkdir(parents=True)
    (sdir / "space.json").write_text(json.dumps({"space_id": "R", "copy_of": "a/b"}))
    (sdir / "refs.jsonl").write_text(json.dumps({"id": "pl.LOOK001PLACE", "kind": "furniture", "base": "k:bed"}) + "\n")
    with pytest.raises(ValueError, match="placed by hand"):
        rehouse.rehouse("pl", "R", "c/d", "a reason of more than six words here", places=tmp_path)


def test_refit_takes_only_an_agents_own_furnishing(tmp_path):
    sdir = tmp_path / "pl" / "spaces" / "R"
    sdir.mkdir(parents=True)
    (sdir / "space.json").write_text(json.dumps({"space_id": "R", "copy_of": "a/b"}))
    (sdir / "refs.jsonl").write_text(json.dumps({"id": "pl.OWNERS1", "kind": "furniture", "base": "k:bed"}) + "\n")
    with pytest.raises(ValueError, match="placed by hand"):
        rehouse.rehouse("pl", "R", "c/d", "a reason of more than six words here", places=tmp_path, refit=True)
    assert rehouse.agents_hand({"id": "pl.LOOK12PLACE"}) and not rehouse.agents_hand({"id": "pl.OWNERS1"})
