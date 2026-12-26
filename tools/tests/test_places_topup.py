"""A short list is brought to its count by rows on free wall, and what the run refused goes out of it first."""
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
