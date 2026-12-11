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
