"""The other places' land rows a place draws (tools/places/neighbour_land.py): made-up places, never a live one."""
import json
import os

from tools.places import neighbour_land
from tools.places.seat import Ground


def _place(root, pid, rows):
    d = root / pid
    d.mkdir(parents=True)
    (d / "land.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_rows_reach_only_drawn_cells_and_their_ring(tmp_path):
    _place(tmp_path, "me", [{"cell": [0, 0], "verts": [[1, 1, 5]]}])
    _place(tmp_path, "next", [{"cell": [1, 0], "verts": [[0, 0, 7]]}, {"cell": [9, 9], "verts": [[0, 0, 1]]}])
    rows = neighbour_land.rows_for("me", [(0, 0)], tmp_path)
    assert rows == [{"cell": [1, 0], "verts": [[0, 0, 7]], "place": "next"}]


def test_key_moves_only_for_a_row_that_reaches(tmp_path):
    _place(tmp_path, "me", [])
    _place(tmp_path, "next", [{"cell": [1, 0], "verts": [[0, 0, 7]]}, {"cell": [9, 9], "verts": [[0, 0, 1]]}])
    k0 = neighbour_land.key(neighbour_land.rows_for("me", [(0, 0)], tmp_path))
    p = tmp_path / "next" / "land.jsonl"
    p.write_text(json.dumps({"cell": [1, 0], "verts": [[0, 0, 7]]}) + "\n" + json.dumps({"cell": [9, 9], "verts": [[0, 0, 50]]}) + "\n")
    os.utime(p, ns=(1, 1))
    assert neighbour_land.key(neighbour_land.rows_for("me", [(0, 0)], tmp_path)) == k0   # far cell: not stale
    p.write_text(json.dumps({"cell": [1, 0], "verts": [[0, 0, 8]]}) + "\n")
    os.utime(p, ns=(2, 2))
    assert neighbour_land.key(neighbour_land.rows_for("me", [(0, 0)], tmp_path)) != k0


def test_ground_takes_own_and_neighbour_rows_the_builds_way():
    g = Ground({(0, 0): [0.0] * 1089, (1, 0): [0.0] * 1089}, {}, None, None)
    g.apply_patches([{"cell": [0, 0], "verts": [[5, 32, 40]]},
                     {"cell": [1, 0], "verts": [[5, 0, 40]], "place": "next"},     # the same vertex, agreeing
                     {"cell": [1, 0], "verts": [[6, 0, 9]], "place": "next"},
                     {"cell": [0, 0], "verts": [[6, 32, 3]]}])                     # disagreeing: a clash, listed
    assert g.cells[(0, 0)][5 * 33 + 32] == 40 and g.cells[(1, 0)][5 * 33] == 40
    assert len(g.clashes) == 1


def test_cells_of_reads_a_ground_bundle_meta():
    assert neighbour_land.cells_of({"cells": [[-1, 2], {"cell": [3, 4]}]}) == [(-1, 2), (3, 4)]


def test_another_look_at_the_world_is_no_neighbour(tmp_path):
    """The folders `look --world` leaves beside each other hold one road's bed each: they never add up."""
    for pid in ("world.100_200", "world.100_300", "village"):
        d = tmp_path / pid
        d.mkdir()
        (d / "land.jsonl").write_text('{"cell": [0, 0], "verts": [[1, 1, 113]]}\n')
    assert [r["place"] for r in neighbour_land.rows_for("world.100_200", [(0, 0)], tmp_path)] == ["village"]


# ---- the ground of places that meet ---------------------------------------------------------------------------------

def _ground(tmp_path, monkeypatch):
    """Three made-up places in a row, each meeting the next: `me` at cell 0, `mid` from 1 to 9, `far` at 10."""
    def dab(i, cx, tex="W:01"):
        return {"id": f"paint.{i:04d}", "texture": tex, "brush": "hard", "size": 200, "points": [[cx * 4096 + 2048, 2048]]}
    monkeypatch.setenv("PLACES_OUT", str(tmp_path / "cached"))
    rows = {"me": [dab(1, 0)], "mid": [dab(i, i) for i in range(1, 10)], "far": [dab(1, 10)]}
    for p, r in rows.items():
        (tmp_path / p).mkdir()
        (tmp_path / p / "place.json").write_text("{}")
        _paint(tmp_path, p, r)
    return rows


_NS = iter(range(1, 1000))


def _paint(root, p, rows, name="paint.jsonl"):
    f = root / p / name
    f.write_text("".join(json.dumps(r) + "\n" for r in rows))
    n = next(_NS)
    os.utime(f, ns=(n, n))


def test_the_ground_key_moves_for_a_near_row_and_a_new_texture_and_for_nothing_far(tmp_path, monkeypatch):
    rows = _ground(tmp_path, monkeypatch)
    key = lambda: neighbour_land.ground_key("me", tmp_path)
    whole = lambda: neighbour_land.ground_key_whole("me", tmp_path)
    assert neighbour_land.ground_group("me", tmp_path) == ["far", "mid"]
    k, w = key(), whole()
    assert [g["place"] for g in neighbour_land.ground_near("me", tmp_path)] == ["mid"]
    rows["mid"][8]["strength"] = 0.5                         # nine cells off
    _paint(tmp_path, "mid", rows["mid"])
    assert key() == k and whole() != w
    rows["mid"][8]["texture"] = "W:02"                       # nine cells off, a texture the group had not
    _paint(tmp_path, "mid", rows["mid"])
    assert key() != k
    wiped = {**rows["mid"][8], "id": "paint.0010", "erase": True, "strength": 1.0}
    wiped.pop("texture")
    _paint(tmp_path, "mid", [*rows["mid"], wiped])            # laid, and wiped out again: no quadrant ranks it
    assert key() == k
    rows["mid"][8]["texture"] = "W:01"
    _paint(tmp_path, "mid", rows["mid"])
    assert key() == k
    rows["mid"][1]["strength"] = 0.5                         # two cells off
    _paint(tmp_path, "mid", rows["mid"])
    assert key() != k
    rows["mid"][1].pop("strength")
    _paint(tmp_path, "mid", rows["mid"])
    path = {"id": "path.1", "style": "mud", "width": 200, "points": [[4096 * 2, 100], [4096 * 2 + 900, 100]]}
    _paint(tmp_path, "mid", [path], "paths.jsonl")
    near = key()
    assert near != k                                          # a path near by
    path["width"] = 300
    _paint(tmp_path, "mid", [path], "paths.jsonl")
    assert key() != near
    _paint(tmp_path, "mid", [], "paths.jsonl")
    assert key() == k
    thing = {"ref": "thing.a", "space": "exterior", "pos": [4096 * 2, 0, 0]}
    _paint(tmp_path, "mid", [thing], "quests.jsonl")
    assert key() != k                                         # a walk near by
    _paint(tmp_path, "mid", [{**thing, "pos": [4096 * 9, 0, 0]}], "quests.jsonl")
    assert key() == k                                         # a walk far off


def test_a_plan_keyed_by_the_whole_group_stands_and_a_torn_cell_plans_the_older_again(tmp_path, monkeypatch):
    from tools.places import build as B
    rows = _ground(tmp_path, monkeypatch)
    for n in ("people_part", "travel_part", "kit_part"):
        monkeypatch.setattr(B, n, lambda *_a: "")
    from tools.places.stock import plan as stockplan
    monkeypatch.setattr(stockplan, "key", lambda pid: stockplan.KEY_SCHEME + "none")
    pdir = tmp_path / "me"
    shard = tmp_path / "out" / "shards" / "me"
    shard.mkdir(parents=True)
    whole = neighbour_land.ground_key_whole("me", tmp_path)
    old = B.place_key(pdir, "w", ground=whole)
    now = B.place_key(pdir, "w")
    assert old != now and B.key_stands(old, pdir, "w", "", shard) == now
    (shard / "keyparts.json").write_text(json.dumps({"ground beside it": whole, B.WHOLE_GROUND: whole}))
    assert not B.ground_moved(shard, pdir)
    torn = ["cell 1,0: me and mid write different ground"]
    assert B.ground_again(torn, tmp_path / "out", tmp_path) == {"mid"}        # `me` was laid on the rows as they are
    rows["mid"][8]["strength"] = 0.5
    _paint(tmp_path, "mid", rows["mid"])
    assert B.key_stands(old, pdir, "w", "", shard) is None and B.key_stands(now, pdir, "w", "", shard) == now
    assert B.ground_again(torn, tmp_path / "out", tmp_path) == {"me", "mid"}
