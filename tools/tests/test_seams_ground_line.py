"""The seam where a kit slab's mesh meets sloping land (seams.ground_line), and a dressing piece's clearance against
it counted above the land only (settle.cut with the ground), on made-up meshes."""
import math

import numpy as np

from tools.places import seams, settle, shape, xform


def _box(lo, hi):
    return shape.box_tris(lo, hi).reshape(-1, 3, 3)


def land(x, y):   # rising 0.05 a unit to the east
    return 0.05 * x


def _slab():
    """A slab 400 x 400 whose sides cross the sloping land, and under it a skirt 35 wider than its top on every
    side, wholly under the land."""
    top = _box([0, 0, -30], [400, 400, 30])
    skirt = _box([-35, -35, -140], [435, 435, -25])
    return np.concatenate([top, skirt])


def test_the_seam_is_where_the_mesh_leaves_the_land_not_the_skirt_outline():
    rows = seams.ground_line(_slab(), land, step=70)
    assert rows
    xs = [p[0] for p, _, _ in rows]
    ys = [p[1] for p, _, _ in rows]
    assert min(xs) >= -1 and max(xs) <= 401 and min(ys) >= -1 and max(ys) <= 401   # never the buried skirt's edge
    for p, _, n in rows:   # out is away from the slab
        assert (p[0] + n[0] * 50 - 200) ** 2 + (p[1] + n[1] * 50 - 200) ** 2 > (p[0] - 200) ** 2 + (p[1] - 200) ** 2
    assert sum(L for _, L, _ in rows) > 0.5 * 1600


def _piece(pid, T, kind):
    T = np.asarray(T, float).reshape(-1, 3, 3)
    model = f"t/sg_{pid}.nif"
    shape.register(model, T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))
    V = T.reshape(-1, 3)
    return {"id": pid, "base": "B" + pid, "kind": kind, "edid": pid, "model": model, "resolved": True,
            "m": xform.matrix([0, 0, 0], [0, 0, 0], 1.0), "lo": list(V.min(0)), "hi": list(V.max(0))}


def test_a_root_in_the_buried_skirt_is_clear_and_a_cut_above_the_land_still_refuses():
    slab = _piece("slab", _slab(), "static")
    g = land(-20, 200)
    roots = _piece("fern", _box([-30, 190, g - 40], [-10, 210, g + 30]), "static")   # roots in the skirt, leaves above
    assert settle.cut(roots, [slab])[0] > settle.CLEAR                  # the whole meshes clash
    assert settle.cut(roots, [slab], ground=land)[0] <= settle.CLEAR    # above the land nothing touches
    into = _piece("rock", _box([10, 190, 0], [60, 210, 60]), "static")   # through the slab's top, above the land
    assert settle.cut(into, [slab], ground=land)[0] > settle.CLEAR
    assert math.isfinite(g)


def test_a_stretch_butting_on_another_built_piece_is_left_out():
    slab = _slab()
    alone = seams.ground_line(slab, land, step=70)
    east = _box([405, 0, -30], [700, 400, 40])   # a second piece 5 out from the slab's east side, standing over the land
    got = seams.ground_line(slab, land, step=70, others=east)
    assert any(p[0] > 395 for p, _, _ in alone)
    assert not any(p[0] > 395 for p, _, _ in got)                  # the east side butts on it: no land to dress
    assert sum(1 for p, _, _ in got if p[0] < 5) == sum(1 for p, _, _ in alone if p[0] < 5)   # the west side kept


def test_a_walked_edge_standing_proud_of_the_land_is_a_fault_and_a_flush_one_is_not():
    """Giovesse's paved court stood 24 over the land on every side and the seams measure, which counts only dressing,
    passed it: the edge's height over the land is measured too, a stair's own risers left out."""
    flat = lambda x, y: 0.0   # noqa: E731
    M = {"refs": [{"id": i, "base": b, "pos": [0, 0, 0]} for i, b in
                  (("court", "b:court"), ("flush", "b:flush"), ("stair", "b:st"), ("wall", "b:wall"))],
         "base_models": {"b:court": "kit/court.nif", "b:flush": "kit/flush.nif", "b:st": "kit/stairwide.nif",
                         "b:wall": "kit/wall.nif"}}
    heights = {}
    for i, top in (("court", 24.0), ("flush", 6.0), ("stair", 24.0), ("wall", 600.0)):
        T = _box([0, 0, -20], [400, 400, top])
        heights[i] = seams.edge_heights(T, seams.ground_line(T, flat, step=70), flat)   # under SHOWS: no seam
    got = {x["ref"]: x for x in seams.proud(heights, M)}
    assert round(got["court"]["median"]) == 24 and "flush" not in got and "stair" not in got and "wall" not in got
    bad = seams.faults(M, {}, heights)
    assert len(bad) == 1 and bad[0].startswith("seams: court") and "stands 24 over the land" in bad[0]


def test_a_flight_of_steps_is_known_by_its_treads_not_its_name():
    """Gideon's kit names its stair flights by a hash (ARGGidFixed2fdce...): a stair is told by its treads' levels."""
    flight = np.concatenate([_box([0, i * 30, 0], [200, i * 30 + 30, 12 * (i + 1)]) for i in range(6)])
    assert seams.stepped(flight) and not seams.stepped(_box([0, 0, -20], [400, 400, 24]))


def test_a_seam_in_deep_water_is_no_ground_seam():
    shallow = seams.ground_line(_slab(), land, step=70, water=lambda x, y: 30.0)
    assert len(shallow) == len(seams.ground_line(_slab(), land, step=70))   # at most 30 over the bed: reeds still dress it
    deep = seams.ground_line(_slab(), land, step=70, water=lambda x, y: 50.0)   # over 40 only where the bed is under 10
    assert deep and all(p[0] >= 199 for p, _, _ in deep) and len(deep) < len(shallow)


def test_a_block_somebody_works_on_is_no_walked_edge():
    flat = lambda x, y: 0.0   # noqa: E731
    for size, walked in ((150, False), (400, True)):
        T = _box([0, 0, -20], [size, size, 80])
        assert bool(seams.edge_heights(T, seams.ground_line(T, flat, step=50), flat)) is walked


def test_a_kits_loose_stone_is_dressing():
    assert seams.natural("argonia/tsonac/argysaspoil.nif") and seams.natural("landscape/rocks/rock.nif")
    assert not seams.natural("argonia/tsonac/argysapilegreat.nif")


def test_a_wide_scatter_dresses_what_its_stones_lie_beside():
    big = [{"id": "s", "base": "B", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]}]
    M = {"refs": big, "base_models": {"B": "t/wall.nif"}, "models": {"t/wall.nif": {"area": 1e6}}}
    line = [((float(x), 0.0), 100.0, (0.0, 1.0)) for x in range(0, 1000, 100)]
    assert seams.measure(M, {"s": line})[0]["share"] == 1.0
    M["strewn"] = np.array([[x, 30.0] for x in range(0, 500, 50)])
    assert seams.measure(M, {"s": line})[0]["share"] == 0.4   # the stones end at 450; the point at 500 is within reach
