"""A street is planted with the fewest triangles that dress it, and never under Skyrim's share."""
import json

import numpy as np
import pytest

pytest.importorskip("embreex")

from tools.places.placing import thrift as T  # noqa: E402
from tools.places.placing.geom import box  # noqa: E402

AT = np.array([[x + .5, y, 0.0] for x in range(20) for y in (-2.0, 0.0, 2.0)])


def street(plants):
    """Twenty metres of street between two walls, and what grows on them."""
    tri = [box(0, -4.5, 0, 20, -4, 6), box(0, 4, 0, 20, 4.5, 6), box(0, -4.5, -.2, 20, 4.5, 0), *plants]
    return np.concatenate(tri), np.repeat([0, 0, 0] + [1] * len(plants), 12), np.repeat([-1, -1, -1, *range(len(plants))], 12)


IVY = [box(x, y, 0, x + 1.8, y + .1, 3) for x in range(0, 20, 2) for y in (-4.0, 3.9)]
HID = [box(x + .2, 3.95, .2, x + 1.5, 3.98, 2.5) for x in range(0, 20, 2)]           # inside the ivy of one wall: nobody sees it


def test_what_shows_nothing_goes_and_the_street_stays_over_its_mark():
    tri, mark, own = street(IVY + HID)
    gone = T.spend(np.zeros(len(AT), int), AT, tri, mark, own, np.full(30, 12.), [(.12, .3)])
    assert gone[20:].all() and 0 < gone[:20].sum() < 20
    left = ~((own >= 0) & gone[np.maximum(own, 0)])
    share = T.shares(AT, T.Rays(tri[left]), mark[left])[0]
    assert np.median(share) >= .12 and (share < .01).mean() <= .3


def test_a_street_under_its_mark_loses_only_what_nobody_sees():
    tri, mark, own = street(IVY[:6] + HID[:3])
    gone = T.spend(np.zeros(len(AT), int), AT, tri, mark, own, np.full(9, 12.), [(.5, .1)])
    assert not gone[:6].any() and gone[6:].all()


def test_only_what_grew_by_our_own_code_is_ever_left_out():
    assert T.plant(dict(kind="plant", kit={"plant": "a", "in": "built in"})) and not T.plant(dict(kind="plant", kit={"plant": "a", "in": "ARGGidStreetTub"}))
    assert not T.plant(dict(kind="tree", kit={"plant": "a", "in": "earth"})) and not T.plant(dict(kind="plant", layout="x", why="with foot1", locked=True))
    assert all(T.GROWN.match(w) for w in ("with climb1", "with foot2", "grows beside the road", "grows at the edge of the trodden ground"))
    assert not any(T.GROWN.match(w) for w in ("a tree of the street", "with plantedpots", "kitchen plants grown in tubs", "with footstools"))


def test_a_run_that_comes_again_brings_none_of_it_back(tmp_path, monkeypatch):
    ref = lambda i, x=0: dict(id=i, base="B", pos=[x, 0, 0], rot=[0, 0, 0], scale=1)
    put = lambda r: dict(op="ref.add", ref=r)
    seen = []
    monkeypatch.setattr(T, "read", lambda place, ops, say: seen.append(ops) or [r for r in (ref("a"), ref("old")) if len(seen) == 1])
    kept = tmp_path / "thrift.json"
    first = T.sown("p", [[put(ref("a")), put(ref("b"))]], {"old": ref("old")}, kept)
    assert [o["ref"]["id"] for o in first[0]] == ["b"] and [(o["op"], o["id"]) for o in first[1]] == [("ref.remove", "old")]
    again = T.sown("p", [[put(ref("a")), put(ref("b"))], [put(ref("a", 5))]], {}, kept)
    assert [[o["ref"]["pos"][0] for o in s] for s in again] == [[0], [5]] and len(seen[1]) == 2       # one that stands elsewhere now is a new plant
    assert {r["id"] for r in json.loads(kept.read_text())} == {"a", "old"}


def test_a_dear_thing_gives_way_to_its_kin_where_it_stands_and_never_one_for_sale(monkeypatch):
    from tools.places.placing import kin as K
    monkeypatch.setattr(K, "table", lambda: {"Dear": {"to": ["Light"]}, "Pot": {"to": ["Light"]}})
    monkeypatch.setattr(K, "listed", lambda place: {"Dear"})                 # laid out as goods: a pot no trader sells only dresses the counter
    box = {"Dear": (np.array([-10., -10, -2]), np.array([10., 10, 38])), "Light": (np.array([0., 0, 0]), np.array([10., 10, 20])), "Egg": (np.zeros(3), np.ones(3))}
    row = lambda i, x, base="Dear", why="with washingplace", **k: dict(id=i, base=base, pos=[x, 0., 5.], rot=[0, 0, 1.0], scale=1.0, kind="clutter", layout="yard", tier="AGENT_INVENTED", why=why) | k
    rows = {r["id"]: r for r in (row("a", 0), row("sold", 100, why="with rugs-1-goods"), row("said", 150, "Pot", why="for sale at the stall"), row("pot", 170, "Pot", why="with jars-goods"), row("full", 200), row("egg", 202, "Egg", pos=[202., 0, 20]), row("lean", 300, rot=[.4, 0, 0]))}
    box["Pot"] = box["Dear"]
    got = K.lighter("p", rows, box.__getitem__)
    assert set(got) == {"a", "pot"} and got["a"]["base"] == "Light" and got["a"]["kind"] == "static"
    assert got["a"]["scale"] == 2.0 and got["a"]["pos"][2] == 3.0             # as tall as it was, its foot where the old one's foot was


def test_a_tree_of_a_street_with_nothing_to_spare_is_not_swapped(monkeypatch):
    from tools.places.placing import kin as K
    monkeypatch.setattr(K, "table", lambda: {"Dear": {"to": ["Light"]}})
    monkeypatch.setattr(K, "meshes", lambda bases: lambda b: (np.zeros(3), np.array([10., 10, 40])))
    rows = {i: dict(id=i, base="Dear", kind=k, pos=[n * 500., 0, 0], rot=[0, 0, 0], scale=1, layout="s", tier="AGENT_INVENTED", why="a tree of the street") for n, (i, k) in
            enumerate((("poor", "tree"), ("rich", "tree"), ("jug", "clutter")))}
    asked = []
    assert set(K.change("p", rows, lambda of: asked.append(set(of)) or {"poor"})) == {"rich"} | {"jug"} and asked == [{"poor", "rich"}]


def test_what_a_ground_with_little_to_spare_sees_is_needed(monkeypatch):
    tri, mark, own = street(IVY)
    ids = [f"i{n}" for n in range(20)]
    asked = lambda mark_: monkeypatch.setattr(T, "laid", lambda p, ops, of: ({}, ids, (np.zeros(len(AT), int), AT, tri, mark, own, np.ones(20), [(mark_, .5)])))
    asked(.9)
    assert T.needed("p", set(ids)) == set(ids)
    asked(.01)
    assert not T.needed("p", set(ids))


def test_every_piece_of_our_own_ware_dresses_a_street():
    from tools.places.placing import street_life as L
    for n in ("OakPail", "ClayJug", "RoundBasket", "RopeCoil"):
        name = f"ArgoniaKitTownware_{n}"
        assert not L.is_built({}, name) and L.dresses(name, "static", .5, L.is_built({}, name))
    assert L.is_built({}, "ArgoniaKitGideon_ARGGidWall") and L.is_built({"kit": {"pose": 1}}, "Barrel01")


def test_a_save_is_never_too_long_and_never_parts_a_swap():
    ops = [o for i in range(10) for o in (dict(op="ref.remove", id=str(i)), dict(op="ref.add", ref={"id": str(i)}))]
    got = T.parts(ops, 3)
    assert sum(got, []) == ops and all(len(p) <= 4 and p[0]["op"] == "ref.remove" for p in got) and T.parts([]) == []


def test_a_stall_sets_out_no_ware_dear_to_draw_while_lighter_ones_fill_it():
    from tools.places.placing.gives import light_to_draw
    tris = {"mask": 6037, "amulet": 12950, "a": 900, "b": 90, "c": 9, "d": 2500}.get
    assert light_to_draw(["mask", "a", "b", "amulet", "c", "d"], tris) == ["a", "b", "c", "d"]
    assert light_to_draw(["mask", "a", "b"], tris) == ["mask", "a", "b"]


def test_a_small_plant_with_room_is_grown_once_and_one_beside_a_cask_is_not(monkeypatch):
    from tools.places.placing import kin as K
    monkeypatch.setattr(K, "table", lambda: {"Old": {"wide": 1.2, "to": ["Flat"]}})
    row = lambda i, x, base="Palm", **k: {"id": i, "base": base, "kind": "plant", "pos": [x, 0., 10.], "rot": [0, 0, 0], "scale": .6, "kit": {"plant": i}, "layout": "s", **k}
    rows = {r["id"]: r for r in (row("free", 0.), row("beside", 1000.), row("flat", 3000., "Flat"), row("full", 5000., scale=1.0),
                                 dict(row("cask", 1030.), kind="static", kit=None))}
    boxes = lambda b: (np.array([-35., -35, 0]), np.array([35., 35, 100]))
    got = K.grown_full(rows, boxes, lambda r: True, lambda b: 7.0)
    assert set(got) == {"free"} and got["free"]["scale"] == .81 and abs(got["free"]["pos"][2] - (10 - 7 * .21)) < .02
    assert not K.grown_full(rows | got, boxes, lambda r: r["id"] == "free", lambda b: 7.0)


def test_a_ground_a_round_brings_under_its_mark_has_its_plants_again(monkeypatch):
    """A round's losses add up to more than each alone promised: the street is looked at again and given back what it lost."""
    n, turn = 40, []
    at, tri = np.zeros((2, 3)), np.zeros((n, 3, 3))
    monkeypatch.setattr(T, "Rays", lambda t: len(t))

    def shares(at, left, mark):
        turn.append(left)
        return np.full((2, 4), .5 if left == n else .05), np.tile(np.arange(n) % left, (2, 1)), np.full((2, n), .01)
    monkeypatch.setattr(T, "shares", shares)
    gone = T.spend(np.zeros(2, int), at, tri, np.ones(n), np.arange(n), np.ones(n), [(.1, .9)])
    assert len(turn) > 2 and turn[1] < n and turn[2] == n and not gone.any()


def test_a_light_piece_is_cited_from_its_maker_never_from_the_world_file():
    from tools.places.placing import kin as K
    bad = {k: t for k, v in K.table().items() for t in (*v["to"], *v.get("small", ())) if t and t.startswith("ArgoniaNewWorld.esm")}
    assert not bad          # the world file is built after the stock is read: a copy in it is no item yet (stockdb.items)
