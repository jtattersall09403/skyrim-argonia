"""Idle markers stood from the walking mesh and the pieces' real shapes, and the point sounds (tools/places/idles.py)."""
import json
import math

import numpy as np

from tools.places import idles


class _Floor(idles.Floor):
    """A level square floor, 400 a side round the origin."""
    def __init__(self, half=200.0):
        q = np.array([[-half, -half, 0], [half, -half, 0], [half, half, 0], [-half, half, 0]], float)
        from tools.places import reach
        self.R, self.cells = reach, None
        self.tri = np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
        self.seg = np.array([[*q[i], *q[(i + 1) % 4]] for i in range(4)])


class _Shapes(idles.Shapes):
    def __init__(self, clouds):
        self.rows = [{"id": k} for k in clouds]
        self._c, self.tree = dict(clouds), None


def _box(x, y, r=20.0, top=120.0):
    g = np.linspace(-r, r, 9)
    return np.array([[x + a, y + b, z] for a in g for b in g for z in np.arange(0, top, 10.0)])


def test_a_marker_stands_before_its_thing_and_faces_it():
    got = idles.at_thing(None, _Floor(), _Shapes({"shelf": _box(0, 180)}), {"id": "shelf"}, (28.0, 90.0), [])
    x, y, _ = got["pos"]
    gap = math.hypot(max(abs(x) - 20, 0), max(160 - y, 0))
    assert 28 <= gap <= 90 and y < 160
    assert abs(math.atan2(0 - x, 160 - y) - got["face"]) < 0.6      # it looks to the shelf


def test_none_where_something_stands_between_or_a_body_already_does():
    wall = np.array([[x, 130.0, z] for x in np.arange(-200, 201, 5.0) for z in np.arange(0, 120, 10.0)])
    shapes = _Shapes({"shelf": _box(0, 180), "wall": wall})
    assert idles.at_thing(None, _Floor(100.0), _Shapes({"shelf": _box(0, 180)}), {"id": "shelf"}, (40.0, 90.0), [])
    assert idles.at_thing(None, _Floor(100.0), shapes, {"id": "shelf"}, (40.0, 90.0), []) is None
    taken = [((x, y, 0.0), idles.APART) for x in range(-200, 201, 50) for y in range(-200, 201, 50)]
    assert idles.at_thing(None, _Floor(), _Shapes({"shelf": _box(0, 180)}), {"id": "shelf"}, (28.0, 90.0), taken) is None


def test_near_keeps_the_floor_round_a_stop_alone():
    f = _Floor(4000.0)
    assert len(f.near((0, 0), 100.0).seg) == 0 and len(f.near((0, 0), 100.0).tri) == 2
    assert len(f.near((3950, 0), 100.0).seg) == 1


def test_nobody_stands_idle_in_a_channel():
    """Marshgate Watch: a marker stood on the bed of the smugglers' channel, under 75 units of water."""
    f = _Floor()
    f.water = lambda x, y: 75.0 if x > 0 else (10.0 if y > 0 else None)
    p = f.points((-200, -200), (200, 200))
    assert len(p) and p[:, 0].max() <= 0 and p[:, 1].max() > 100


def test_the_bank_is_the_nearest_water_and_none_without():
    class G:
        def water(self, x, y):
            return -10.0

        def wet(self, x, y, margin=0.0):
            return y > 300
    x, y, z = idles.bank(G(), (0.0, 0.0, 0.0))
    assert z == -10.0 and 300 < y < 400
    G.wet = lambda self, x, y, margin=0.0: False
    assert idles.bank(G(), (0.0, 0.0, 0.0)) is None


def test_a_room_with_its_markers_stays_and_one_asked_for_is_stood_anew_beside_the_hands(tmp_path):
    d = tmp_path / "spaces" / "Hall"
    d.mkdir(parents=True)
    hand = {"id": "p.HANDMARK", "base": "Skyrim.esm:05EF7A", "kind": "marker", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    (d / "refs.jsonl").write_text("\n".join(json.dumps(r) for r in (hand, {**hand, "id": "p.IDLEOLD"})) + "\n")
    made = idles.rows_of("p", [{"kind": "sweep", "base": "Skyrim.esm:064106", "space": "Hall", "pos": (1, 2, 3), "face": 0.5, "thing": "room"}], "IDLE")
    was = (d / "refs.jsonl").read_bytes()
    idles.write(tmp_path, made)
    assert (d / "refs.jsonl").read_bytes() == was
    idles.write(tmp_path, made, {"Hall"})
    ids = [json.loads(x)["id"] for x in (d / "refs.jsonl").read_text().splitlines()]
    assert ids[0] == "p.HANDMARK" and len(ids) == 2 and ids[1].startswith("p.IDLE") and ids[1] != "p.IDLEOLD"
    idles.write(tmp_path, made, {"Hall"})
    assert [json.loads(x)["id"] for x in (d / "refs.jsonl").read_text().splitlines()] == ids


def test_small_life_is_the_builders_choice_never_laid_or_taken_by_the_run(tmp_path):
    """Owner, 2026-12-26: "we shouldn't have insects literally everywhere. It should be a design choice made during the build"."""
    import json
    assert not hasattr(idles, "swarms")
    d = tmp_path / "spaces" / "exterior"
    d.mkdir(parents=True)
    chosen = {"id": "p.SWARM01", "base": "Skyrim.esm:0DBB2B", "kind": "activator", "pos": [0, 0, 0]}
    (d / "refs.jsonl").write_text(json.dumps(chosen) + "\n" + json.dumps({"id": "p.IDLE01", "base": "x", "pos": [0, 0, 0]}) + "\n")
    idles.write(tmp_path, [], {"exterior"})
    assert [json.loads(x) for x in (d / "refs.jsonl").read_text().splitlines()] == [chosen]


def test_nobody_stands_in_a_cell_the_place_does_not_carry():
    f = _Floor()
    f.cells = {(0, 0)}
    p = f.points(np.array([-200.0, -200.0]), np.array([200.0, 200.0]))
    assert len(p) and (p[:, :2] >= 0).all()


def test_two_floors_of_one_spot_get_two_ids_and_a_shared_id_is_a_fault(tmp_path):
    import json

    from tools.places.draft import check
    made = [{"space": "Hut", "base": "Skyrim.esm:0A2BBF", "pos": (4.0, 8.0, z), "face": 0.0, "why": "x"} for z in (0.0, 210.0)]
    rows = [r["row"] for r in idles.rows_of("p", made, "IDLE")]
    assert rows[0]["id"] != rows[1]["id"]
    d = tmp_path / "p" / "spaces" / "Hut"
    d.mkdir(parents=True)
    (d / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert check.same_ids("p", tmp_path) == []
    (d / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in [rows[0], rows[0]]))
    assert len(check.same_ids("p", tmp_path)) == 1


def test_labour_stands_within_the_ring_of_the_stop_and_says_whom_it_is_for(monkeypatch):
    """Ashgate: the reed-cutters' stops held nothing to work at, so they walked about at "cutting reed"."""
    from tools.places import check, life, people_mesh
    p = {"id": "t.a", "name": "Ada", "routine": [{"start": 7, "hours": 5, "kind": "work", "at": {"space": "House", "pos": [0.0, 0.0, 0.0], "radius": 100}}]}
    arms = {"id": "t.IDLE1", "space": "House", "base": idles.OPEN["arms"], "kind": "marker", "pos": [40.0, 0.0, 0.0]}
    monkeypatch.setattr(life, "load", lambda pid: {"folk": [p], "refs": [arms], "bases": {}})
    monkeypatch.setattr(life, "_live", lambda rows: rows)
    monkeypatch.setattr(life, "btype", lambda P, r: "IDLM")
    monkeypatch.setattr(check, "components", lambda *a: {})
    monkeypatch.setattr(check, "door_pairs", lambda ctx: {})
    monkeypatch.setattr(check, "built_ground", lambda ctx: None)
    monkeypatch.setattr(people_mesh, "arrival_island", lambda *a: 0)
    monkeypatch.setattr(idles, "taken_spots", lambda *a: {})
    monkeypatch.setattr(idles, "Floor", lambda *a: _Floor())
    rows, said = idles.labour("t", {"navs": {}}, [["t.a", "7", "kneel", "cut reed"]])
    r = rows[0]["row"]
    assert len(rows) == 1 and r["for"] == "t.a" and r["base"] == idles.LABOUR["kneel"][0] and "cut reed" in r["why"]
    assert math.dist(r["pos"][:2], (0, 0)) <= 96 and math.dist(r["pos"][:2], (40, 0)) >= idles.APART
    assert "folded arms in the same ring: IDLE1" in said[0]


def test_a_pickaxe_stands_only_where_the_room_lets_a_person_use_it_and_looks_at_the_wall(monkeypatch):
    """Coldbrine: a miner's pickaxe stood with its back to the rock, and nobody could step up to it."""
    from tools.places import check, life, people_mesh
    p = {"id": "t.a", "name": "Ada", "routine": [{"start": 7, "hours": 5, "kind": "work", "at": {"space": "Mine", "pos": [0.0, 0.0, 0.0], "radius": 100}}]}
    monkeypatch.setattr(life, "load", lambda pid: {"folk": [p], "refs": [], "bases": {}})
    monkeypatch.setattr(life, "_live", lambda rows: rows)
    monkeypatch.setattr(check, "components", lambda *a: {})
    monkeypatch.setattr(check, "door_pairs", lambda ctx: {})
    monkeypatch.setattr(check, "built_ground", lambda ctx: None)
    monkeypatch.setattr(people_mesh, "arrival_island", lambda *a: 0)
    monkeypatch.setattr(idles, "taken_spots", lambda *a: {})
    f = _Floor()
    f.edge = lambda q: np.array([q[0], 500.0])           # the rock is north of everything
    monkeypatch.setattr(idles, "Floor", lambda *a: f)
    monkeypatch.setattr(idles, "usable", lambda *a: lambda s: s["pos"][0] >= 48)
    rows, _ = idles.labour("t", {"navs": {}}, [["t.a", "7", "mine", "salt in the rock"]])
    r = rows[0]["row"]
    assert r["kind"] == "furniture" and r["pos"][0] >= 48 and r["rot"][2] == 0.0
    monkeypatch.setattr(idles, "usable", lambda *a: lambda s: False)
    assert idles.labour("t", {"navs": {}}, [["t.a", "7", "mine", "salt in the rock"]])[0] == []
