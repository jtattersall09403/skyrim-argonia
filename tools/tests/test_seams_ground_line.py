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
