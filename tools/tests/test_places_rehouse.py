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


def test_rehousing_an_added_room_leaves_every_other_room_byte_identical(tmp_path, monkeypatch):
    """The add stage runs over every added row; a re-house keeps only what it made in the room named."""
    from types import SimpleNamespace

    from tools.places.draft import io, stages
    pdir = tmp_path / "pl"
    files = {"spaces/R/space.json": json.dumps({"space_id": "R", "copy_of": "a/old", "added": True}) + "\n",
             "spaces/R/refs.jsonl": "",
             "spaces/S/space.json": json.dumps({"space_id": "S", "copy_of": "a/s"}) + "\n",
             "spaces/S/refs.jsonl": json.dumps({"id": "pl.LOOK007MOVE", "pos": [1, 2, 3]}) + "\n",
             "spaces/exterior/refs.jsonl": json.dumps({"id": "pl.add.door", "pos": [5, 5, 0]}) + "\n",
             "people.jsonl": "",
             "place.json": json.dumps({"draft": {"add": [{"key": 1, "room": {"space": "R", "copy_of": "a/old"}}]}})}
    for rel, text in files.items():
        (pdir / rel).parent.mkdir(parents=True, exist_ok=True)
        (pdir / rel).write_text(text)
    before = {rel: (pdir / rel).read_text() for rel in files if not rel.startswith(("spaces/R/", "place.json"))}

    def stage(name, place_id, places, bundles, log):   # a stage that re-places everything it touches
        (pdir / "spaces/R/refs.jsonl").write_text(json.dumps({"id": "pl.R.1", "pos": [0, 0, 0]}) + "\n")
        (pdir / "spaces/S/refs.jsonl").write_text(json.dumps({"id": "pl.LOOK007MOVE", "pos": [9, 9, 9]}) + "\n")
        (pdir / "spaces/exterior/refs.jsonl").write_text(json.dumps({"id": "pl.add.door", "pos": [0, 0, 0]}) + "\n")
        (pdir / "spaces/T").mkdir()
        (pdir / "spaces/T/refs.jsonl").write_text("{}\n")
    monkeypatch.setattr(stages, "run", stage)
    monkeypatch.setattr(io, "load", lambda *a, **k: SimpleNamespace(spaces={"new": SimpleNamespace(refs=[])}))
    monkeypatch.setattr(io, "catalogue_bases", lambda keys: {})
    rehouse.rehouse_added("pl", "R", "a/new", "a sentence of why this plan fits", None, tmp_path, tmp_path)
    for rel, text in before.items():
        assert (pdir / rel).read_text() == text, rel
    assert not (pdir / "spaces/T").joinpath("refs.jsonl").exists()
    assert "pl.R.1" in (pdir / "spaces/R/refs.jsonl").read_text()
