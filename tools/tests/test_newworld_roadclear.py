"""The road paint patch (a road keeps its grassless paint to the water's edge) and the road-clear checks."""
import json

import numpy as np

from tools.newworld import worldfile as R
from tools.newworld.world import roadclear, roadpatch
from tools.places.draft import roadway

Q = 17
MAXL = 4


def quad(mats, alphas):
    row = np.zeros(1 + MAXL + (MAXL - 1) * Q * Q, np.uint8)
    row[0] = len(mats)
    row[1:1 + len(mats)] = mats
    a = row[1 + MAXL:].reshape(MAXL - 1, Q * Q)
    for k, v in enumerate(alphas):
        a[k] = v
    return row


def weights(row):
    n = int(row[0])
    al = row[1 + MAXL:].reshape(MAXL - 1, Q * Q).astype(float) / 255
    W = np.zeros((MAXL, Q * Q))
    W[1:n] = al[:n - 1]
    W[0] = np.clip(1 - W[1:n].sum(0), 0, 1)
    return W


ROAD = np.array([False, True, False])   # materials: 0 grass, 1 track, 2 more grass
GRASSY = np.array([True, False, True])


def test_target_vertices_painted_wholly_road_others_kept():
    row = quad([0, 1, 2], [60, 120])          # grass base, track at 60/255, grass over it
    T = np.zeros((Q, Q), bool)
    T[3, 4] = True
    new = roadpatch.patch_quad(row, MAXL, 6, ROAD, 1, T)
    W = weights(new)
    v = 3 * Q + 4
    assert W[1, v] > 0.99 and W[0, v] < 0.01 and W[2, v] == 0
    assert np.array_equal(np.delete(new[1 + MAXL:].reshape(MAXL - 1, Q * Q), v, 1),
                          np.delete(row[1 + MAXL:].reshape(MAXL - 1, Q * Q), v, 1))


def test_quadrant_without_a_road_gains_the_common_track():
    row = quad([0, 2], [100])
    T = np.ones((Q, Q), bool)
    new = roadpatch.patch_quad(row, MAXL, 6, ROAD, 1, T)
    assert new[0] == 3 and new[1 + 2] == 1
    assert (weights(new)[2] > 0.99).all()
    full = quad([0, 2, 0, 2], [1, 1, 1])
    assert roadpatch.patch_quad(full, MAXL, 4, np.array([False, True, False]), 1, T) is None


def test_grassy_surface_vertex_away_from_water_repainted():
    row = quad([1, 0], [40])                  # track base, a grass trace over it
    T = np.zeros((Q, Q), bool)
    S = np.ones((Q, Q), bool)
    new = roadpatch.patch_quad(row, MAXL, 6, ROAD, 1, T, S, GRASSY)
    assert (weights(new)[1] < 0.01).all()


def test_plant_on_a_world_road_is_a_fault(tmp_path):
    (tmp_path / "road.jsonl").write_text(json.dumps({"id": "r1", "road_class_id": "minor"}) + "\n")
    (tmp_path / "road_vertex.jsonl").write_text("\n".join(json.dumps(
        {"road_id": "r1", "seq": i, "world_x": x, "world_y": 0.0, "on_water": w}) for i, (x, w) in
        enumerate([(0.0, False), (1000.0, True), (2000.0, True)])) + "\n")
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    refs = [{"id": "a", "x": 500.0, "y": 50.0, "cls": "fern", "base": "b"},      # on the surface (half 140 units)
            {"id": "b", "x": 900.0, "y": 100.0, "cls": "herb", "base": "b"},     # a half-water segment is still a road
            {"id": "c", "x": 500.0, "y": 400.0, "cls": "fern", "base": "b"},     # off it
            {"id": "d", "x": 500.0, "y": 0.0, "cls": "boulder", "base": "b"},    # not a plant
            {"id": "e", "x": 1500.0, "y": 0.0, "cls": "reed", "base": "b"}]      # a bridge: both ends on water
    bad = roadclear.ref_faults(refs, db=tmp_path)
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    assert [b.split()[1] for b in bad] == ["a", "b"]


def test_approach_painted_by_a_path_or_not(tmp_path):
    db = tmp_path / "db"; db.mkdir()
    (db / "road.jsonl").write_text(json.dumps({"id": "r1", "road_class_id": "major"}) + "\n")
    (db / "road_vertex.jsonl").write_text("\n".join(json.dumps(
        {"road_id": "r1", "seq": i, "world_x": x, "world_y": 0.0, "on_water": False}) for i, x in enumerate([0.0, 2000.0])) + "\n")
    pdir = tmp_path / "places" / "p"; pdir.mkdir(parents=True)
    (pdir / "approaches.json").write_text(json.dumps({"ways": [{"id": "w", "kind": "road", "road": "r1", "threshold": [1000, 1000]}]}))
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    bare = roadway.approach("p", tmp_path / "places", tmp_path / "plugin", db)["ways"][0]
    (pdir / "paths.jsonl").write_text(json.dumps({"id": "p.path.road", "kind": "street", "style": "street", "width": 320,
                                                  "points": [[1000, 0], [1000, 1000]]}) + "\n")
    painted = roadway.approach("p", tmp_path / "places", tmp_path / "plugin", db)["ways"][0]
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    assert bare["painted"] < 0.3 and painted["painted"] == 1.0


def test_road_paint_stage_patches_over_the_base():
    st = {s.name: s for s in R.STAGES}["road-paint"]
    assert not st.base and R.PATCH_TEX in st.writes
    assert any("roadclear" in " ".join(c) for c in {s.name: s for s in R.STAGES}["edits"].checks)


def test_approach_follows_route_skips_other_kinds_and_names_water(tmp_path, monkeypatch):
    db = tmp_path / "db"; db.mkdir()
    (db / "road.jsonl").write_text(json.dumps({"id": "r1", "road_class_id": "major"}) + "\n")
    (db / "road_vertex.jsonl").write_text("\n".join(json.dumps(
        {"road_id": "r1", "seq": i, "world_x": x, "world_y": 0.0, "on_water": False}) for i, x in enumerate([0.0, 2000.0])) + "\n")
    pdir = tmp_path / "places" / "p"; pdir.mkdir(parents=True)
    ways = [{"id": "w", "kind": "road", "road": "r1", "threshold": [1000, 1000], "route": [[0, 0], [1000, 0], [1000, 500]]},
            {"id": "tp", "kind": "travel-power", "threshold": [5000, 5000]}]
    (pdir / "approaches.json").write_text(json.dumps({"ways": ways}))
    (pdir / "paths.jsonl").write_text(json.dumps({"id": "p.path.road", "kind": "street", "style": "street", "width": 320,
                                                  "points": [[1000, 0], [1000, 1000]]}) + "\n")
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    monkeypatch.setattr(roadway, "water_at", lambda S, lc=None: np.zeros(len(S), bool))
    A = roadway.approach("p", tmp_path / "places", tmp_path / "plugin", db)["ways"]
    assert [w["way"] for w in A] == ["w"] and A[0]["painted"] == 1.0 and A[0]["from"] == [1000, 0]
    monkeypatch.setattr(roadway, "water_at", lambda S, lc=None: S[:, 1] > 600)
    W = roadway.approach("p", tmp_path / "places", tmp_path / "plugin", db)["ways"][0]
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    assert W["no_road_approach"] and "painted" not in W
    ways[0]["bridge"] = ["b1"]                          # a held bridge of the way's own carries it over that water
    (pdir / "approaches.json").write_text(json.dumps({"ways": ways}))
    (pdir / "spaces/exterior").mkdir(parents=True)
    (pdir / "spaces/exterior/refs.jsonl").write_text(json.dumps({"id": "b1", "pos": [1000, 900, 50]}) + "\n")
    B = roadway.approach("p", tmp_path / "places", tmp_path / "plugin", db)["ways"][0]
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    assert "no_road_approach" not in B and B["painted"] == 1.0


def test_the_places_own_ground_paint_over_a_path_is_read_and_named(tmp_path):
    db = tmp_path / "db"; db.mkdir()
    (db / "road.jsonl").write_text(json.dumps({"id": "r1", "road_class_id": "major"}) + "\n")
    (db / "road_vertex.jsonl").write_text("\n".join(json.dumps(
        {"road_id": "r1", "seq": i, "world_x": x, "world_y": 0.0, "on_water": False}) for i, x in enumerate([0.0, 2000.0])) + "\n")
    pdir = tmp_path / "places" / "p"; pdir.mkdir(parents=True)
    (pdir / "approaches.json").write_text(json.dumps({"ways": [{"id": "w", "kind": "road", "road": "r1", "threshold": [1000, 1000]}]}))
    (pdir / "paths.jsonl").write_text(json.dumps({"id": "p.path.road", "kind": "street", "style": "street", "width": 320,
                                                  "points": [[1000, 0], [1000, 1000]]}) + "\n")
    out = tmp_path / "out"; t = out / "bundles" / "ground.p" / "spaces" / "exterior"; t.mkdir(parents=True)
    t.joinpath("terrain.json").write_text(json.dumps({"ltex": {
        "W.esm:000001": {"edid": "ANW_Ground_meadow", "grasses": [{"key": "S.esm:1"}]},
        "W.esm:000002": {"edid": "ANW_Ground_sand_track", "grasses": []}}}))
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    A = lambda: roadway.approach("p", tmp_path / "places", tmp_path / "plugin", db, out_dir=out)["ways"][0]
    assert A()["grassless"] == 1.0
    sq = [[900, 400], [1100, 400], [1100, 700], [900, 700]]
    (pdir / "paint.jsonl").write_text(json.dumps({"id": "paint.0001", "brush": "hard", "size": 64, "softness": 0,
                                                  "strength": 1, "texture": "W.esm:000002", "polygon": sq}) + "\n")
    assert A()["grassless"] == 1.0      # a grassless texture painted over the path
    (pdir / "paint.jsonl").write_text(json.dumps({"id": "paint.0001", "brush": "hard", "size": 64, "softness": 0,
                                                  "strength": 1, "texture": "W.esm:000001", "polygon": sq}) + "\n")
    w = A()
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    assert w["grassless"] < 1 and "ANW_Ground_meadow" in w["grassy_from"][0]


def test_a_second_way_is_read_after_the_places_paint_on_the_first(tmp_path):
    """Two ways in and a place paint row: the first way's paint cover must not replace the world roads' points the
    second way reads (Jal-Veesa's draft check fell over on its second way)."""
    db = tmp_path / "db"; db.mkdir()
    (db / "road.jsonl").write_text(json.dumps({"id": "r1", "road_class_id": "major"}) + "\n")
    (db / "road_vertex.jsonl").write_text("\n".join(json.dumps(
        {"road_id": "r1", "seq": i, "world_x": x, "world_y": 0.0, "on_water": False}) for i, x in enumerate([0.0, 2000.0])) + "\n")
    pdir = tmp_path / "places" / "p"; pdir.mkdir(parents=True)
    (pdir / "approaches.json").write_text(json.dumps({"ways": [
        {"id": "a", "kind": "road", "road": "r1", "threshold": [500, 800]},
        {"id": "b", "kind": "road", "road": "r1", "threshold": [1500, 800]}]}))
    (pdir / "paint.jsonl").write_text(json.dumps({"id": "paint.0001", "brush": "hard", "size": 64, "softness": 0,
                                                  "strength": 1, "texture": "W.esm:000002",
                                                  "polygon": [[400, 300], [600, 300], [600, 500], [400, 500]]}) + "\n")
    out = tmp_path / "out"; t = out / "bundles" / "ground.p" / "spaces" / "exterior"; t.mkdir(parents=True)
    t.joinpath("terrain.json").write_text(json.dumps({"ltex": {"W.esm:000002": {"edid": "ANW_Ground_sand_track", "grasses": []}}}))
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    ways = roadway.approach("p", tmp_path / "places", tmp_path / "plugin", db, out_dir=out)["ways"]
    roadclear.world_roads.cache_clear(); roadclear._tree.cache_clear()
    assert [w["way"] for w in ways] == ["a", "b"] and abs(ways[1]["from"][0] - 1500) <= 16


def test_the_walked_corridor_is_the_surface_plus_a_grass_blades_reach():
    rd = np.array([1.0, 3.0, 3.4, 4.4, 5.0])          # metres from a major road's spine
    rc = np.ones(5, int)
    land, sh = np.ones(5, bool), np.zeros(5)
    assert roadpatch.surface(rd, rc, sh, land).tolist() == [True, False, False, False, False] or \
        roadpatch.surface(rd, rc, sh, land)[0]
    assert roadpatch.corridor(rd, rc, sh, land).tolist() == [True, True, True, True, False]


def test_a_grassy_layer_on_the_zero_set_moves_whole_to_its_grassless_twin():
    # materials 0 grass, 1 track, 2 more grass; twins 3 (of 0) and 4 (of 2), grassless
    grassy = np.array([True, False, True, False, False])
    road = np.array([False, True, False, False, False])
    row = quad([1, 2], [5])                   # track base, a trace of grass (5/255: 0.02, dense reeds in game)
    Z = np.zeros((Q, Q), bool)
    Z[2:5, :] = True
    new = roadpatch.patch_quad(row, MAXL, 6, road, 1, np.zeros((Q, Q), bool), Z, grassy, {0: 3, 2: 4})
    assert list(new[1:1 + int(new[0])]) == [1, 2, 4]
    gb = roadclear.grass_bytes(new, MAXL, grassy).reshape(Q, Q)
    assert (gb[Z] == 0).all() and (gb[~Z] == 5).all()
    assert (weights(new)[2].reshape(Q, Q)[Z] > 0.019).all()   # the twin holds what the grass held: same look


def test_a_grassy_base_on_the_zero_set_gives_way_to_its_twin():
    grassy = np.array([True, False, True, False, False])
    road = np.array([False, True, False, False, False])
    row = quad([0, 1], [100])
    Z = np.zeros((Q, Q), bool)
    Z[8, 8] = True
    new = roadpatch.patch_quad(row, MAXL, 6, road, 1, np.zeros((Q, Q), bool), Z, grassy, {0: 3, 2: 4})
    assert int(new[1]) == 3 and not grassy[new[1]]
    gb = roadclear.grass_bytes(new, MAXL, grassy).reshape(Q, Q)
    assert gb[8, 8] == 0 and gb[0, 0] == 155


def test_a_triangle_touched_by_the_corridor_loses_all_its_grass():
    m = np.zeros((5, 5), bool)
    m[2, 2] = True
    r = roadpatch.tri_ring(m)
    # the four sides and the SE (x + 1, y - 1) and NW (x - 1, y + 1) diagonals: the SE-NW split
    assert {(int(y), int(x)) for y, x in np.argwhere(r)} == {(2, 2), (2, 3), (2, 1), (3, 2), (1, 2), (1, 3), (3, 1)}


def test_edits_drop_the_plants_the_road_pieces_clear(tmp_path):
    """A plant road-pieces lists in refs/roads/clear.json (it stands on a laid piece) is dropped where the edits write
    the placed refs, and nothing else moves (2026-12-20: 137 plants stood on the 15 main routes' pieces)."""
    import json
    from tools.newworld.place import edits as E
    placed = tmp_path / "patch/flora"
    placed.mkdir(parents=True)
    rows = [{"base": "B:a", "x": 10.0, "y": 10.0, "z": 0.0, "cell": [0, 0], "cls": "fern", "db": "a", "id": "flora/0,0/aaaaaaaaaa",
             "pos": [10.0, 10.0, 0.0], "rot": [0, 0, 0], "scale": 1.0, "fid": "000001"},
            {"base": "B:a", "x": 20.0, "y": 20.0, "z": 0.0, "cell": [0, 0], "cls": "fern", "db": "a", "id": "flora/0,0/bbbbbbbbbb",
             "pos": [20.0, 20.0, 0.0], "rot": [0, 0, 0], "scale": 1.0, "fid": "000002"}]
    (placed / "cy+000.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (placed / "manifest.json").write_text(json.dumps({"key": "k", "refs": 2}))
    (placed / "bases.json").write_text(json.dumps({"key": "b", "bases": [{"key": "B:a"}]}))
    refs = tmp_path / "refs/flora"
    (tmp_path / "refs/roads").mkdir(parents=True)
    (tmp_path / "refs/roads/clear.json").write_text(json.dumps({"roads": {"78": ["flora/0,0/aaaaaaaaaa"]},
                                                                "rows": {"flora/0,0/aaaaaaaaaa": 0}}))
    edits = tmp_path / "edits.jsonl"
    edits.write_text("")
    E.apply(edits=edits, placed_dir=placed, refs_dir=refs, log=lambda *a: None)
    left = [json.loads(ln)["id"] for ln in (refs / "cy+000.jsonl").read_text().splitlines()]
    assert left == ["flora/0,0/bbbbbbbbbb"]


def test_a_neighbours_paint_beside_the_way_is_read(tmp_path):
    for p, x in (("us", 0), ("fort", 100), ("far", 90000)):
        (tmp_path / p).mkdir()
        (tmp_path / p / "paint.jsonl").write_text(json.dumps({"id": p, "points": [[x, 0], [x + 50, 0]], "size": 64}) + "\n")
    got = roadway.paint_beside("us", tmp_path, np.array([[0.0, 0.0], [300.0, 0.0]]))
    assert [r["id"] for r in got] == ["fort"]
