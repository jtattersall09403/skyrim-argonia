"""The lane rule `rooms` (tools/places/rooms_rest.py): a thing of ours sunk in a room the branch changed is found, a
room the branch did not change is not judged, a seated thing passes, and the kit's own pieces are never ours."""
import json

import numpy as np
import pytest

from tools.places import rooms_rest, shape
from tools.tests.test_places_room_new import _quads, _solid

S, H = 256.0, 320.0


@pytest.fixture(scope="module", autouse=True)
def meshes():
    shape.register("test/rr_room.nif", *_quads([[(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)]]))
    shape.register("test/rr_table.nif", *_solid(60, 40, 75))
    shape.register("test/rr_bowl.nif", *_solid(10, 10, 8))


def _piece(i, model, kind, z, kit=False):
    m = np.eye(4)
    m[2, 3] = z
    return {"id": i, "model": f"test/rr_{model}.nif", "kind": kind, "edid": i, "base": model, "m": m.tolist(),
            "lo": [-60, -40, 0], "hi": [60, 40, 75]}


class _Scene:
    """A room as the look's scene gives it, made of the suite's own meshes."""
    rooms: dict = {}

    def __init__(self, place, ops=None, places=None, space="exterior"):
        self.space, self.pieces = space, self.rooms[space]
        self.refs = {p["id"]: {"id": p["id"], "base": p["base"], "kind": p["kind"], "pos": [0, 0, p["m"][2][3]],
                               **({"kit": {"room": space}} if p["id"].startswith("kit") else {"why": "ours"})}
                     for p in self.pieces}
        self.files = {"spaces": {space: {"refs": list(self.refs.values())}}}
        self.bases, self.info, self.ground = {}, {}, None

    def faults(self):
        return []


@pytest.fixture
def place(tmp_path, monkeypatch):
    from tools.places.look import scene
    monkeypatch.setattr(scene, "Scene", _Scene)
    for room in ("Hut", "Store"):
        (tmp_path / "p" / "spaces" / room).mkdir(parents=True)
        (tmp_path / "p" / "spaces" / room / "refs.jsonl").write_text(json.dumps({"id": "x"}) + "\n")
    return tmp_path


def test_a_sunk_bowl_in_a_changed_room_is_found_and_a_seated_one_passes(place):
    _Scene.rooms = {"Hut": [_piece("room", "room", "static", 0), _piece("kittable", "table", "static", 0),
                            _piece("bowl", "bowl", "clutter", 60)],          # sunk 15 into the kit's table
                    "Store": [_piece("room", "room", "static", 0), _piece("kittable", "table", "static", 0),
                              _piece("bowl", "bowl", "clutter", 75)]}        # on it
    found = rooms_rest.place_faults("p", place, {"Hut", "Store"})
    assert [f.split()[0] for f in found] == ["bowl"] and "in room Hut" in found[0]
    assert rooms_rest.place_faults("p", place, {"Store"}) == []    # the changed room alone is judged
    assert rooms_rest.place_faults("p", place, set()) == []


def test_a_swapped_piece_cuts_no_deeper_than_its_makers_own_is_the_makers(tmp_path, monkeypatch):
    from tools.places import interiors
    (tmp_path / "spaces/R").mkdir(parents=True)
    (tmp_path / "spaces/R/refs.jsonl").write_text(
        "".join(json.dumps({"id": i, "base": i, "pos": [0, 0, 0]}) + "\n" for i in ("crate", "floor", "sack")))
    monkeypatch.setattr(interiors, "bleeders", lambda pieces: [{"depth": 10.0}] if {p["id"] for p in pieces} == {"crate", "floor"} else [])

    class Sc:
        maker_src, info, refs = tmp_path, {"copy_of": "s/R"}, {"new": {"id": "new", "src": "crate"}, "ours": {"id": "ours"}}
        piece = staticmethod(lambda r: r)
    cut = lambda a, b, d: {"id": a, "into": b, "depth": d}        # noqa: E731
    got = rooms_rest._not_its_makers(Sc, [cut("new", "floor", 10.5), cut("new", "floor", 14.0), cut("new", "sack", 9.0),
                                          cut("ours", "floor", 5.0)])
    assert [(c["into"], c["depth"]) for c in got] == [("floor", 14.0), ("sack", 9.0), ("floor", 5.0)]


def test_a_room_judged_lets_go_of_its_shell_before_the_next(monkeypatch, tmp_path):
    """Sixty rooms' shells stood in memory to the end of Gideon's check (3.9 GB, 2026-12-25): each goes with its room, and
    the small models the next room asks for too stay."""
    import numpy as np

    from tools.places import rooms_rest, shape, use_space
    from tools.places.look import outline
    seen = []

    def judged(place, space, places=None):
        seen.append(sum(t.nbytes for t in outline._TRIS.values()))
        outline._TRIS[f"kit/{space}.nif"] = np.zeros((30_000, 3, 3))
        use_space._FLOOR[space] = shape._POSED[space] = shape._SORTED[space] = 1
        return [space]
    monkeypatch.setattr(outline, "_TRIS", {"chair.nif": np.zeros((9, 3, 3))})
    for m, k in ((use_space, "_FLOOR"), (shape, "_POSED"), (shape, "_SORTED")):
        monkeypatch.setattr(m, k, {})
    monkeypatch.setattr(rooms_rest, "room_faults", judged)
    for r in "abc":
        (tmp_path / "p" / "spaces" / r).mkdir(parents=True)
        (tmp_path / "p" / "spaces" / r / "refs.jsonl").write_text("")
    assert rooms_rest.place_faults("p", tmp_path) == ["a", "b", "c"]
    assert set(seen) == {9 * 9 * 8} and list(outline._TRIS) == ["chair.nif"]
    assert not use_space._FLOOR and not shape._POSED and not shape._SORTED


def test_a_pot_on_the_frame_it_hangs_from_is_no_cut():
    from tools.places.rooms_rest import on_its_frame
    pot, stand = {"base": "King of the Murkmire.esp:1AD601"}, {"base": "King of the Murkmire.esp:1AD604"}
    assert on_its_frame(pot, stand) and on_its_frame(stand, pot)
    assert not on_its_frame(pot, {"base": "Skyrim.esm:000001"}) and not on_its_frame(None, stand)


def test_a_rooms_pieces_after_strokes_stand_in_the_strokes_order():
    from types import SimpleNamespace
    ids = [f"t{k}" for k in range(40)]
    sc = SimpleNamespace(refs={}, pieces=[], piece=lambda r: dict(id=r["id"]))
    v = rooms_rest.after(sc, [{"op": "ref.add", "ref": {"id": i, "pos": [0, 0, 0]}} for i in ids])
    assert [p["id"] for p in v.pieces] == ids
