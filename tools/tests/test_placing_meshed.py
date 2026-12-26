"""Whether a room's walking mesh reaches its beds, asked before the room is written (tools/places/placing/meshed.py)."""
import json

from tools.places import kit, layout
from tools.places.placing import meshed

ROOM = "Loft"


def ref(i):
    return layout.ref_id(ROOM, i)


def room(tmp_path, monkeypatch, blocks):
    """A loft with a bed, reached while no thing of `blocks` stands; (what `opened` says, the ids still added)."""
    solved = [dict(id=i, on=on) for i, on in (("bed", None), ("desk", None), ("ink", "desk"), ("quill", "ink"), ("jar", None))]
    (tmp_path / "solved.json").write_text(json.dumps(dict(things=solved)))
    (tmp_path / "ops.json").write_text(json.dumps([dict(op="ref.remove", id="OLD"), *(dict(op="ref.add", ref=dict(id=ref(t["id"]))) for t in solved)]))
    monkeypatch.setattr(kit, "rows_of", lambda p, r: [dict(id="OLD"), dict(id="SHELL")])

    def ask(must):
        got = meshed.opened("town", ROOM, tmp_path, must, walk=lambda gone: [] if {ref(b) for b in blocks} <= gone else [ref("bed")])
        return got, {o["ref"]["id"] for o in json.loads((tmp_path / "ops.json").read_text()) if o["op"] == "ref.add"}
    return ask


def test_what_shuts_a_bed_off_is_left_out_with_all_that_lies_on_it(tmp_path, monkeypatch):
    """Four homes were written with a bed upstairs that the built mesh did not reach: a desk, a sack, a shelf at the stair's head."""
    got, stands = room(tmp_path, monkeypatch, ["desk"])({"bed"})
    assert list(got["left"]) == ["desk"] and "bed" in got["left"]["desk"] and stands == {ref("bed"), ref("jar")}


def test_what_must_stand_steps_aside_where_there_is_a_free_place_that_opens_the_way(tmp_path, monkeypatch):
    shut = [True]

    def aside(place, name, ops, musts, *_):
        shut[0] = False
        return [dict(o, ref=dict(o["ref"], went=1)) if o["op"] == "ref.add" and o["ref"]["id"] == ref("desk") else o for o in ops], {ref("desk"): 0.4}
    monkeypatch.setattr(meshed, "stepped_aside", aside)
    ask = room(tmp_path, monkeypatch, ["desk"])
    monkeypatch.setattr(kit, "shut_off", lambda p, r, rows, gone=frozenset(): [ref("bed")] if shut[0] and ref("desk") not in gone else [])
    solved = {ref("bed"), ref("desk"), ref("ink"), ref("quill"), ref("jar")}
    got = meshed.opened("town", ROOM, tmp_path, {"bed", "desk"})
    assert ask and "0.40 m aside" in got["moved"]["desk"] and not got["kept_out"]
    assert {o["ref"]["id"] for o in json.loads((tmp_path / "ops.json").read_text()) if o["op"] == "ref.add"} == solved


def test_what_must_stand_and_shuts_a_bed_off_stops_the_room(tmp_path, monkeypatch):
    monkeypatch.setattr(meshed, "stepped_aside", lambda *_: None)
    got, stands = room(tmp_path, monkeypatch, ["desk"])({"bed", "desk"})
    assert got["kept_out"] == [ref("bed")] and "desk" in got["by"] and len(stands) == 5


def test_a_room_that_shuts_its_own_bed_loses_nothing(tmp_path, monkeypatch):
    got, stands = room(tmp_path, monkeypatch, ["nothing of ours"])({"bed"})
    assert not got["left"] and not got["kept_out"] and len(stands) == 5
