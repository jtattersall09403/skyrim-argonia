"""tools/places/reach.py on a made-up mesh: two squares joined by a shared edge, one island apart."""
from types import SimpleNamespace as NS

import numpy as np

from tools.places import reach as R


def nav(fk, verts, tris, edges, doors=()):
    return NS(fk=fk, space="exterior", verts=np.array(verts, float), tri=np.array(tris), flags=np.zeros(len(tris), int),
              edge=np.array(edges), links=[], doors=list(doors))


def test_connected_and_cut_off():
    # tris 0,1 share an edge; tri 2 stands apart
    n = nav("m", [[0, 0, 0], [100, 0, 0], [0, 100, 0], [100, 100, 50], [1000, 0, 0], [1100, 0, 0], [1000, 100, 0]],
            [[0, 1, 2], [1, 3, 2], [4, 5, 6]], [[-1, 1, -1], [-1, -1, 0], [-1, -1, -1]])
    navs = {"m": n}
    r = R.solve(navs, {}, ("m", 0), ("m", 1))
    assert r["yes"] and r["tris"] == 2 and r["length"] > 0 and r["steep"][0] > 0
    r = R.solve(navs, {}, ("m", 0), ("m", 2))
    assert not r["yes"] and r["island"] == [("m", 0), ("m", 1)]


def test_outpost_m13_m65_hold_is_reachable():
    """The hold's bunk mat to its door, on the place's built files (skipped where they are not built): a route exists,
    about 4,600 to 5,700 units by triangle edges, the route going down a stair near x 2800, y 3250 to 3500 and up again."""
    from pathlib import Path

    import pytest

    out = next((p for p in (Path(__file__).resolve().parents[2] / "out" / "places", Path.home() / "skyrim-argonia" / "out" / "places")
                if (p / "shards" / "outpost-m13-m65" / "plan.json").exists() and (p / "plugin" / "ArgoniaNWPlaces.esp").exists()), None)
    if out is None:
        pytest.skip("outpost-m13-m65 is not built")
    from tools.places import check as C
    try:
        ctx = C.load("outpost-m13-m65", out)
    except FileNotFoundError as e:      # the world's own file is not in this tree (a gate's scratch tree)
        pytest.skip(f"outpost-m13-m65's built files are incomplete here: {e}")
    code, text = R.answer(ctx, "1BEC76", "1C018000")
    assert code == 0 and text.startswith("yes"), text
    # the walk from the bunk up the shell's stair to the deck door: a few thousand units, never a short cut nor a detour
    assert 2500 < float(text.split()[1]) < 6500, text
    sa, pa = R.point(ctx, "1BEC76", "exterior")
    sb, pb = R.point(ctx, "1C018000", "exterior")
    idx = C.nav_index(ctx)
    r = R.solve(ctx["navs"], C.door_pairs(ctx), idx.at(sa, pa), idx.at(sb, pb), pa, pb)
    cen = R.centroids(ctx["navs"])
    # up the stair built into the ship's shell (Black Marsh.esm 1BEC45, x 3076 to 3083, y 3250 to 3497) from the hold
    # floor to the upper deck the door stands on
    assert any(2950 < cen[t][0] < 3150 and 3250 <= cen[t][1] <= 3500 and 7080 < cen[t][2] < 7260 for t in r["path"])
    assert max(cen[t][2] for t in r["path"]) - min(cen[t][2] for t in r["path"]) > 200
