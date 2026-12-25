"""A load door's arrival: one using a door lands where that door's own way out (`to_pos`, `to_rot`) says, turned as it
says: the one value every check judges. The outside door's `arrival` (where its walk starts) is written from that way
out by `arrivals sync`, and the build reads it only for a door with no way out of its own."""
import math

from tools.places import build
from tools.places.draft import arrivals


def _pair(arrival, way=([-30.0, 70.0, 870.6], [0.0, 0.0, 5.9])):
    out = {"id": "p.out", "fk": "P:000001", "space": "exterior", "pos": [0.0, 0.0, 655.0], "rot": [0.0, 0.0, 0.0],
           "door": {"to_space": "Hut", "to_ref": "p.in", "to_pos": [10.0, 0.0, 0.0], "to_rot": [0.0, 0.0, 0.0],
                    **({"arrival": arrival} if arrival else {})}}
    door = {"to_space": "exterior", "to_ref": "p.out"}
    if way:
        door.update(to_pos=way[0], to_rot=way[1])
    inn = {"id": "p.in", "fk": "P:000002", "space": "Hut", "pos": [10.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "door": door}
    build.pair_doors({"refs": [out, inn], "by_id": {"p.out": out, "p.in": inn}})
    return out, inn


def test_the_game_lands_one_at_the_rooms_way_out_turned_as_it_says():
    _, inn = _pair([100.0, 0.0, 655.0])        # a stale arrival on the outside door changes nothing
    assert inn["teleport"]["pos"] == [-30.0, 70.0, 870.6]
    assert inn["teleport"]["rot"] == [0.0, 0.0, 5.9]


def test_with_no_way_out_of_its_own_the_outside_doors_arrival_stands_facing_away():
    _, inn = _pair([100.0, 0.0, 655.0], way=None)
    assert inn["teleport"]["pos"] == [100.0, 0.0, 655.0]
    assert inn["teleport"]["rot"] == [0.0, 0.0, round(math.pi / 2, 5)]


def test_an_outside_doors_arrival_that_is_not_its_room_doors_way_out_fails_until_synced():
    rows = {"p.out": {"id": "p.out", "space": "exterior", "pos": [0, 0, 0],
                      "door": {"to_ref": "p.in", "arrival": [100.0, 0.0, 0.0]}},
            "p.in": {"id": "p.in", "space": "Hut", "pos": [0, 0, 0],
                     "door": {"to_ref": "p.out", "to_pos": [-30.0, 70.0, 0.0]}}}
    assert arrivals.derived_faults(rows)
    rows["p.out"]["door"]["arrival"] = [-30.0, 70.0, 0.0]
    assert not arrivals.derived_faults(rows)


# ---------- what one sees on arriving: the room ahead, the land ahead (helstrom F122) ----------

def _quad(a, b, c, d):
    return [[a, b, c], [a, c, d]]


def _bay_room():
    """A room 1100 wide east to west and 350 deep, its door in the north wall over (0, 100): straight in (south) the
    back wall stands 250 off, while the room runs 1000 to the east."""
    import numpy as np
    x0, x1, y0, y1, h = -100.0, 1000.0, -250.0, 100.0, 300.0
    walls = (_quad([x0, y0, 0], [x1, y0, 0], [x1, y0, h], [x0, y0, h]) + _quad([x0, y1, 0], [x1, y1, 0], [x1, y1, h], [x0, y1, h])
             + _quad([x0, y0, 0], [x0, y1, 0], [x0, y1, h], [x0, y0, h]) + _quad([x1, y0, 0], [x1, y1, 0], [x1, y1, h], [x1, y0, h]))
    return np.array(walls, float)


def test_an_arrival_facing_the_near_wall_of_a_room_that_opens_to_its_side_is_named(monkeypatch):
    from tools.places.draft import doors
    monkeypatch.setattr(arrivals, "leaf_at", lambda d: list(d["pos"]))
    to = {"id": "p.in", "pos": [0.0, 100.0, 0.0]}
    got = doors.room_view([0.0, 0.0, 0.0], math.pi, _bay_room(), to)
    assert got is not None and got[0] < doors.VIEW_DEEP and got[1] >= doors.VIEW_GAIN * got[0]
    assert 100 <= got[2] <= 130                      # the turn it names looks along the room, within 60 of the way in
    assert doors.room_view([0.0, 0.0, 0.0], math.radians(120), _bay_room(), to) is None


def test_a_small_room_with_no_deeper_view_and_a_deep_room_ahead_are_not_named(monkeypatch):
    import numpy as np
    from tools.places.draft import doors
    monkeypatch.setattr(arrivals, "leaf_at", lambda d: list(d["pos"]))
    to = {"id": "p.in", "pos": [0.0, 100.0, 0.0]}
    small = np.array(_quad([-150, -250, 0], [150, -250, 0], [150, -250, 300], [-150, -250, 300])
                     + _quad([-150, -250, 0], [-150, 100, 0], [-150, 100, 300], [-150, -250, 300])
                     + _quad([150, -250, 0], [150, 100, 0], [150, 100, 300], [150, -250, 300]), float)
    assert doors.room_view([0.0, 0.0, 0.0], math.pi, small, to) is None
    deep = _bay_room()
    deep[:, :, 1] = np.where(deep[:, :, 1] == -250.0, -900.0, deep[:, :, 1])
    assert doors.room_view([0.0, 0.0, 0.0], math.pi, deep, to) is None


def test_a_mist_is_no_wall_and_a_makers_own_arrival_is_still_read(tmp_path, monkeypatch):
    import json
    import numpy as np
    from tools.places import surfaces
    from tools.places.draft import doors
    (tmp_path / "p" / "spaces" / "exterior").mkdir(parents=True)
    row = {"id": "p.D", "kind": "door", "door": {"to_space": "Room", "to_ref": "p.in", "to_pos": [0.0, 0.0, 0.0],
                                                 "to_rot": [0.0, 0.0, math.pi]}}
    (tmp_path / "p" / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(row) + "\n")
    (tmp_path / "p" / "spaces" / "Room").mkdir(parents=True)
    (tmp_path / "p" / "spaces" / "Room" / "refs.jsonl").write_text(
        json.dumps({"id": "p.in", "kind": "door", "pos": [0.0, 100.0, 0.0], "door": {"to_space": "exterior"}}) + "\n")
    floor = np.array(_quad([-200, -300, 0], [1100, -300, 0], [1100, 150, 0], [-200, 150, 0]), float)
    mist = np.array(_quad([-50, -40, 0], [50, -40, 0], [50, -40, 300], [-50, -40, 300]), float)
    shell = np.concatenate([floor, _bay_room()])

    class Sc:
        bases = {}
        pieces = [{"id": "shell", "kind": "static", "model": "m"},
                  {"id": "mist", "kind": "static", "model": "effects/fxmistlow.nif"}]
    monkeypatch.setattr(surfaces, "_shapes", lambda p, cat: iter([("w.dds", mist if "mist" in p["model"] else shell)]))
    monkeypatch.setattr(arrivals, "leaf_at", lambda d: list(d["pos"]))
    monkeypatch.setattr(doors, "place_inputs", lambda *a, **k: ([], {}, None))
    monkeypatch.setattr(doors, "makers_arrival", lambda *a, **k: True)
    got = doors.arrivals_in_rooms("p", tmp_path, scene=lambda sp: Sc())
    assert any("faces a wall 289 away while the room opens" in g for g in got), got   # the back wall, not the mist


def test_stepping_out_to_face_a_bank_is_named_and_along_the_way_it_is_not():
    from tools.places.draft import doors

    class Bank:                 # level, then the land rises 300 from 210 south of the arrival
        @staticmethod
        def height(x, y):
            return 300.0 if y < -210 else 0.0
    assert doors.land_bank(Bank, [0.0, 0.0, 0.0], math.pi) == 220.0
    assert doors.land_bank(Bank, [0.0, 0.0, 0.0], 0.0) is None


# ---------- a kit's door that opens on bare earth (Hist-Deek Fen's way down, 2026-12-25) ----------

def test_a_way_out_onto_bare_earth_stands_straight_before_its_door_not_on_a_piece_beside_it():
    import numpy as np

    from tools.places import kit_intake as K
    from tools.places.draft import doors as D
    piece = np.array(_quad([-140, -200, 110], [-60, -200, 110], [-60, -20, 110], [-140, -20, 110]), float)   # a root to its side

    def way(land):
        def floor(x, y):
            return K.walked(D._floor_over(piece, np.array([x, y, 152.0]), 72.0), land(x, y), 112.0)
        return K.stand([0.0, 0.0, 112.0], math.pi, np.zeros((0, 3)), floor, lambda eye: True)
    assert way(lambda x, y: None)[0][0] == -60.0                    # what the pieces alone gave: aside, on the root
    assert way(lambda x, y: 112.0) == ([0.0, -100.0, 112.0], round(math.pi, 5))
    assert K.walked(110.0, 190.0, 112.0) is None and K.walked(130.0, 112.0, 112.0) == 130.0   # under a bank; a step over the land


def test_sync_never_copies_a_way_out_that_is_not_its_doors_own(tmp_path, capsys):
    """The kit moved its door by 200 and 150 and the way stayed; sync wrote that old spot, on a bank, on the door."""
    import json

    def place(way, **door):
        out = {"id": "p.out", "base": "none", "pos": [-81191.8, 141721.2, 112.2], "rot": [0, 0, 0.0], "kit": {"id": "slump"},
               "door": {"to_space": "Hands", "to_ref": "p.in", "arrival": [-81191.8, 141609.2, 113.2]}, **door}
        inn = {"id": "p.in", "pos": [0, 0, 0], "rot": [0, 0, 0], "door": {"to_space": "exterior", "to_ref": "p.out", "to_pos": way}}
        for sp, r in (("exterior", out), ("Hands", inn)):
            (tmp_path / "spaces" / sp).mkdir(parents=True, exist_ok=True)
            (tmp_path / "spaces" / sp / "refs.jsonl").write_text(json.dumps(r) + "\n")
        arrivals._LEAF.clear()
        return arrivals.sync(tmp_path), arrivals.derived_faults(arrivals.rows_of(tmp_path))
    n, bad = place([-81492.0, 141761.0, 110.71])
    assert n == 0 and "clear-ways" in bad[0] and "not copied" in capsys.readouterr().out
    assert place([-81191.8, 141830.0, 113.0])[0] == 0                       # behind the leaf
    assert place([-81150.0, 141620.0, 112.0]) == (1, [])                    # its own way: copied
    assert place([-81492.0, 141761.0, 110.71], kit=None) == (1, [])         # a carried door's is its maker's
