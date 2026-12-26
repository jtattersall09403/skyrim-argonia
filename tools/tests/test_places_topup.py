"""A short list is brought to its count by rows on free wall, and what the run refused goes out of it first."""
import json
import math

import pytest

pytest.importorskip("shapely")
import numpy as np

from tools.places.placing import topup

SQUARE = [[-0.4, -0.2], [0.4, -0.2], [0.4, 0.2], [-0.4, 0.2]]


def piece(kind="store", high=1.0):
    return dict(kind=kind, size=[0.8, 0.4, high], front="-y", layers=[dict(z=[0, high], outlines=[SQUARE])], tops=[])


class Thing:
    def __init__(self, row, piece, pose):
        self.id, self.row, self.piece, self.pose = row["id"], row, piece, pose

    def turn(self, xy):
        c, s = math.cos(self.pose[3]), math.sin(self.pose[3])
        return np.array(xy, float) @ np.array([[c, s], [-s, c]])

    def layers(self):
        return [(q["z"][0] + self.pose[2], q["z"][1] + self.pose[2], [self.turn(o) + self.pose[:2] for o in q["outlines"]]) for q in self.piece["layers"]]

    def way(self, _own):
        return self.turn([0, -1])


class Room:
    """A room four metres by four: only its north and south walls are asked, the others have no wall."""

    def __init__(self, pieces):
        self.pieces, self.things, self.parts = pieces, {}, {"zone:A": {}}

    def put(self, row):
        w = row["put"]
        side = w.get("against") or w.get("hung")
        if side not in "ns":
            raise ValueError("there is no wall that way")
        pose = [w["along"] * 4 - 2, 1.8 if side == "n" else -1.8, w.get("height", 0), 0.0 if side == "n" else math.pi]
        self.things[row["id"]] = t = Thing(row, self.pieces[row["piece"]], pose)
        return t


def test_rows_go_on_free_wall_clear_of_what_stands_and_stop_at_the_need():
    room = Room({"crate": piece(), "shelf": piece(), "rail": piece("hung", 0.2)})
    stood = [topup.flat(Thing(dict(id="bed"), piece(), [0, 1.8, 0, 0.0]))]
    got = topup.rows(room, stood, dict(stand=["crate", "shelf"], hang=["rail"]), (0.9, 3.0), lambda w: 2, {}, "Home1")
    stands = [q for q in got if "against" in q["put"]]
    assert len(stands) == 3 and any("hung" in q["put"] for q in got)
    assert not any(q["put"].get("against") == "n" and q["put"]["along"] == 0.5 for q in got), "it was put into the bed"
    assert all(q["why"] and q["put"]["in"] == "zone:A" for q in got)


def test_no_more_of_a_word_than_a_room_may_have():
    room = Room({"crate": piece()})
    assert len(topup.rows(room, [], dict(stand=["crate"], hang=[]), (99, 99), lambda w: 2, {"crate": 1}, "Home1")) == 1


def test_what_the_run_refused_goes_with_what_lay_on_it_and_what_must_stand_stays():
    his = dict(things=[dict(id="shelf", put={"against": "n"}), dict(id="shelf-holds", put={"on": "shelf"}), dict(id="bed", must=True, put={}), dict(id="jar", put={})])
    assert topup.refused(his, dict(back={"shelf": "left out", "bed": "left out", "more-crate-1": "left out"})) == {"shelf", "shelf-holds"}


def test_a_full_room_wants_nothing_and_a_short_one_what_it_lacks(monkeypatch):
    monkeypatch.setattr(topup.enough, "counts", lambda *a: dict(covered=20.0, walls=30.0))
    full = dict(floor_m2=100, wall_m=50, floor_bare=0.7, wall_used=0.7)
    assert topup.shortfall("home", 100, 50, {}, {}, dict(much=full)) == (0, 0)
    f, w = topup.shortfall("home", 100, 50, {}, {}, dict(much={**full, "floor_bare": 0.9, "wall_used": 0.2}))
    assert f > 0 and w > 0
    assert topup.shortfall("home", 100, 50, {"without": {"floor": "kept clear for the ring"}}, {}, dict(much={**full, "floor_bare": 0.9}))[0] == 0


def test_a_piece_is_offered_the_walls_first_and_then_the_open_floor():
    room = Room({"table": piece("table")})
    room.parts["zone:B"] = {}
    got = list(topup.wheres(room, piece("table")))
    assert "against" in got[0] and got[-1].get("middle") and any(isinstance(q.get("middle"), list) for q in got)
    assert all("hung" in q and q["height"] >= 1.5 for q in topup.wheres(room, piece("hung", 0.4)))
    assert {next(iter(q)) for q in topup.wheres(room, piece("over"))} == {"over"}        # a hanging basket was offered walls


def test_what_the_kit_refuses_is_tried_elsewhere_and_what_stands_is_never_lost():
    o = topup.Open.__new__(topup.Open)
    o.his, o.record, o.solids, o.pieces, o.drawn, o.folder, o.unread, o.before, o.stood = {"things": [{"id": "bed"}]}, {}, [], {}, None, None, [], [("bed", "it is narrow")], [(None, None, 0, 1, "bed-less")]
    o.room = Room({})
    o.check = lambda _d, _r, his, *a: ([("bed", "it is narrow"), *((t["id"], "it stands in the way in from a door") for t in his["things"] if t.get("x") == 1)], his)
    asked = iter([[dict(id="spot-0", x=1), dict(id="spot-1", x=2)], [dict(id="spot-2", x=3)]])
    got = o.grow(lambda _got: next(asked, []))
    assert [q["id"] for q in got] == ["spot-1", "spot-2"]


def test_a_word_of_ours_the_kits_table_lacks_is_measured_and_one_with_no_model_here_stays_in_the_list(tmp_path, monkeypatch, capsys):
    """The fighting hall's hay bales had no front in the kit's table, so the whole fill broke."""
    from tools.places.placing import table, topup
    room = tmp_path / "Hall"
    room.mkdir()
    things = [dict(id="bale", piece="hay bale", put={"against": "s"}), dict(id="urn", piece="ash urn", put={"against": "n"})]
    (room / "furnish.json").write_text(json.dumps(dict(things=things)))
    (room / "room.json").write_text("{}")
    monkeypatch.setattr(table, "words", lambda: {"hay bale": {}, "ash urn": {}})

    def kept(w, said):
        if w == "ash urn":
            raise SystemExit("no archive here")
        return dict(layers=[1], front="-y")
    monkeypatch.setattr(table, "kept", kept)
    o = topup.Open("town", tmp_path, "Hall", {"hay bale": {"base": "x"}, "ash urn": {"base": "y"}}, tmp_path)
    assert o.pieces["hay bale"]["front"] == "-y"
    assert [t["id"] for t in o.read(dict(id="new"))["things"]] == ["bale", "new"] and [t["id"] for t in o.his["things"]] == ["bale", "urn"]
    assert "ash urn" in capsys.readouterr().out


def test_a_plain_probe_is_a_piece_the_room_can_be_asked_with():
    assert all(topup.probe(*q)["layers"] and topup.probe(*q)["front"] == "-y" for q in topup.PROBES.values())
    assert {q[0] for q in topup.PROBES.values()} == {"store", "hung"}


def test_what_need_not_stand_makes_way_for_what_must():
    """Four of six rooms came out clear without the chest or the counter the room gives the player, kept out by a sack, a stand, a shelf."""
    rows = [dict(id="strong-chest", must=True), dict(id="folio-shelf"), dict(id="loaf-shelves", must=True), dict(id="flour-stand"), dict(id="flour-stand-holds", role="goods"), *(dict(id=f"t{k}") for k in range(6)), dict(id="table", must=True)]
    back = {"strong-chest": "nobody has the 0.91 m to stand at it (-y: folio-shelf)", "table": "it cuts a way: " + ", ".join(f"reach/t{k} user 1" for k in range(6))}
    assert topup.make_way(dict(things=rows), dict(owed=["strong-chest", "table"], back=back)) == {"folio-shelf": "strong-chest"}
    back = {"strong-chest": "it cuts a way the room's people walk: reach/loaf-shelves user 1, reach/flour-stand user 1"}
    assert topup.make_way(dict(things=rows), dict(owed=["strong-chest"], back=back)) == {"flour-stand": "strong-chest"}


def test_drawers_have_no_lid():
    from tools.places import use_space
    assert use_space.lidded("NobleChest01") and not use_space.lidded("NobleChestDrawers01 furniture/noblechestdrawers01.nif")
