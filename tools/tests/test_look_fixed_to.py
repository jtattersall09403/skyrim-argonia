"""A building moved or sunk whole takes with it every row hung on it and every door in it (look verbs.fixed_to)."""
import numpy as np

from tools.places.draft import doors as D
from tools.places.look import verbs


class _Ground:
    def height(self, x, y):
        return 0.0


class _Scene:
    def __init__(self, refs):
        self.files = {"spaces": {"exterior": {"refs": refs}}}
        self.bases = {}
        self.ground = _Ground()
        self.space = "exterior"


def _cloud(r):
    """A box of points round each row: the hut is a wall 0..300 high at x 0..20; others a small cube at their pos."""
    if r["id"] == "hut":
        g = np.mgrid[0:21:10, -100:101:20, 0:301:20].reshape(3, -1).T
        return g.astype(float)
    x, y, z = r["pos"]
    return np.array([[x + dx, y + dy, z + dz] for dx in (-5, 5) for dy in (-5, 5) for dz in (0, 10)], float)


def test_a_hut_sunk_whole_takes_its_lamp_and_sign_and_door_but_not_a_plant_on_the_ground(monkeypatch):
    hut = {"id": "hut", "base": "H", "kind": "building", "pos": [0.0, 0.0, 0.0]}
    lamp = {"id": "lamp", "base": "L", "kind": "light", "pos": [25.0, 0.0, 200.0]}        # on the wall, high up
    sign = {"id": "sign", "base": "S", "kind": "static", "pos": [37.0, 0.0, 200.0]}       # on the lamp, not the wall
    plant = {"id": "plant", "base": "P", "kind": "plant", "pos": [25.0, 50.0, 0.0]}       # against the wall, on the land
    door = {"id": "door", "base": "D", "kind": "door", "pos": [20.0, 0.0, 0.0], "door": {"to_space": "room"}}
    far = {"id": "far", "base": "F", "kind": "clutter", "pos": [400.0, 0.0, 100.0]}
    refs = [hut, lamp, sign, plant, door, far]
    monkeypatch.setattr(D, "with_catalogue", lambda refs, bases: bases)
    monkeypatch.setattr(D, "_pose_pts", lambda r, b: (_cloud(r), None))
    monkeypatch.setattr(D, "door_building", lambda d, refs, bases: hut)
    got = {r["id"] for r in verbs.fixed_to(_Scene(refs), [hut])}
    assert got == {"lamp", "sign", "door"}


class _Room(_Scene):
    """A room whose floor is measured nowhere under the stall (its walking mesh stops at the stall's foot)."""
    def __init__(self, refs):
        super().__init__(refs)
        self.ground = type("NoFloor", (), {"height": lambda self, x, y: None})()
        self.space, self.refs, self.pieces = "room", {r["id"]: r for r in refs}, []


def test_a_blade_moved_on_a_counter_in_a_room_leaves_the_counter_and_takes_what_lies_on_it(monkeypatch):
    stall = {"id": "hut", "base": "H", "kind": "building", "pos": [0.0, 0.0, 0.0]}      # the counter, from the floor up
    blade = {"id": "blade", "base": "B", "kind": "clutter", "pos": [25.0, 0.0, 200.0]}  # lies against it, high up
    ring = {"id": "ring", "base": "R", "kind": "clutter", "pos": [25.0, 0.0, 210.0]}    # lies on the blade
    refs = [stall, blade, ring]
    monkeypatch.setattr(D, "with_catalogue", lambda refs, bases: bases)
    monkeypatch.setattr(D, "_pose_pts", lambda r, b: (_cloud(r), None))
    assert {r["id"] for r in verbs.fixed_to(_Room(refs), [blade])} == {"ring"}


def _flat(x0, x1, y0, y1, z, step=4):
    """A thin flat plate of points (a table top, a plate, a rock pile's crown) at height z, units."""
    g = np.mgrid[x0:x1 + 0.1:step, y0:y1 + 0.1:step].reshape(2, -1).T
    return np.c_[g, np.full(len(g), float(z))]


def test_a_plate_named_by_its_id_takes_its_cup_and_leaves_the_table_and_the_other_plates(monkeypatch):
    """Karsh-Naal 2026-12-15: moving one plate on the longhouse table moved 11 things."""
    clouds = {
        "table": np.r_[_flat(0, 200, 0, 100, 80), _flat(0, 8, 0, 8, 0)],      # top at 80 units, a leg on the floor
        "plate": _flat(20, 44, 20, 44, 80.5),                                  # on the table
        "cup": _flat(28, 36, 28, 36, 81.0),                                    # on the plate
        **{f"p{i}": _flat(46 + 26 * i, 70 + 26 * i, 20, 44, 80.5) for i in range(9)},   # its neighbours, rim to rim
    }
    refs = [{"id": k, "base": k, "kind": "clutter", "pos": [float(v[:, 0].mean()), float(v[:, 1].mean()), float(v[:, 2].min())]}
            for k, v in clouds.items()]
    monkeypatch.setattr(D, "with_catalogue", lambda refs, bases: bases)
    monkeypatch.setattr(D, "_pose_pts", lambda r, b: (clouds[r["id"]], None))
    sc = _Scene(refs)
    plate = next(r for r in refs if r["id"] == "plate")
    wide = {r["id"] for r in verbs.fixed_to(sc, [plate])}
    assert len(wide) >= 2                         # the old reach: the neighbours touching it came along
    extra, rep = verbs.carried_or_all(sc, {"kind": "piece"}, [plate], wide=False)
    assert {r["id"] for r in extra} == {"cup"}
    assert rep["carried"]["n"] == 1 and rep["left"]["n"] == len(wide - {"cup"})
    extra, _ = verbs.carried_or_all(sc, {"kind": "piece"}, [plate], wide=True)
    assert {r["id"] for r in extra} == wide


def test_a_rock_pile_sunk_by_its_id_leaves_the_scaffold_tower_one_leg_of_which_stands_on_it(monkeypatch):
    """Karsh-Naal 2026-12-15: sinking a new rock pile sank a scaffold tower of about 46 pieces by 12.7 units."""
    clouds = {"rock": np.r_[_flat(0, 40, 0, 40, 30), _flat(0, 40, 0, 40, 0)]}
    legs = [(20, 20, 30.0), (200, 20, 20.0), (20, 200, 20.0), (200, 200, 20.0)]   # one foot on the rock, three on blocks 20 units up
    clouds["leg0"] = np.r_[_flat(16, 24, 16, 24, 30), _flat(16, 24, 16, 24, 300)]
    for i, (x, y, z) in enumerate(legs[1:], 1):
        clouds[f"leg{i}"] = np.r_[_flat(x - 4, x + 4, y - 4, y + 4, z), _flat(x - 4, x + 4, y - 4, y + 4, 300)]
    clouds["deck"] = _flat(16, 204, 16, 204, 300)
    refs = [{"id": k, "base": k, "kind": "static", "pos": [float(v[:, 0].mean()), float(v[:, 1].mean()), float(v[:, 2].min())]}
            for k, v in clouds.items()]
    # the tower as one piece in the fixture: leg0 carries the deck point cloud too
    monkeypatch.setattr(D, "with_catalogue", lambda refs, bases: bases)
    monkeypatch.setattr(D, "_pose_pts", lambda r, b: (clouds[r["id"]], None))
    sc = _Scene(refs)
    rock = refs[0]
    tower = {"id": "tower", "base": "t", "kind": "static", "pos": [110.0, 110.0, 0.0]}
    clouds["tower"] = np.r_[*(clouds[f"leg{i}"] for i in range(4)), clouds["deck"]]
    sc.files["spaces"]["exterior"]["refs"] = [rock, tower]
    assert {r["id"] for r in verbs.fixed_to(sc, [rock])} == {"tower"}       # the old reach took the tower
    extra, rep = verbs.carried_or_all(sc, {"kind": "piece"}, [rock], wide=False)
    assert extra == [] and rep["left"]["ids"] == ["tower"]


def test_a_jar_wider_than_the_pole_top_it_sits_on_rides_with_the_pole(monkeypatch):
    """2026-12-18 (Helstrom): a jar overhanging a pole's top rode with the pole only when most of its foot lay over it."""
    clouds = {"pole": np.r_[_flat(-3, 3, -3, 3, 0), _flat(-3, 3, -3, 3, 200)],       # a post 6 units wide, top at 200
              "jar": _flat(-20, 20, -20, 20, 200.5),                                  # a jar 40 wide on it
              "pot": _flat(60, 80, 60, 80, 0.5)}                                     # on the ground nearby
    refs = [{"id": k, "base": k, "kind": "clutter", "pos": [float(v[:, 0].mean()), float(v[:, 1].mean()), float(v[:, 2].min())]}
            for k, v in clouds.items()]
    monkeypatch.setattr(D, "with_catalogue", lambda refs, bases: bases)
    monkeypatch.setattr(D, "_pose_pts", lambda r, b: (clouds[r["id"]], None))
    sc = _Scene(refs)
    extra, _ = verbs.carried_or_all(sc, {"kind": "piece"}, [refs[0]], wide=False)
    assert {r["id"] for r in extra} == {"jar"}


def test_a_piece_moved_alone_takes_the_light_seated_on_it(monkeypatch):
    """2026-12-18 (Helstrom): `move --piece` of a lantern post left its light burning where the post had stood."""
    post = {"id": "post", "base": "P", "kind": "static", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1}
    lit = {"id": "postL", "base": "L", "kind": "light", "pos": [0.0, 0.0, 150.0], "rot": [0, 0, 0], "scale": 1,
           "seat": {"mode": "on", "on": "post", "dz": 150}}
    sc = _Scene([post, lit])
    sc.space = "exterior"
    monkeypatch.setattr(verbs.hands, "thing", lambda sc, name, piece=False: {"pieces": [{"id": "post"}], "kind": "piece"})
    ops = verbs._hand(sc, "move", ["post", "10", "0", "0", "--piece"], None)
    moved = {o.get("id") or (o.get("ref") or {}).get("id"): o for o in ops}
    assert set(moved) == {"post", "postL"}
