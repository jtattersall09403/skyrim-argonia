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
    # the mesh joins the bunk to the door; where a strip on the way is narrower than a body the answer says so
    assert code == 0 and text.startswith("yes"), text
    sa, pa = R.point(ctx, "1BEC76", "exterior")
    sb, pb = R.point(ctx, "1C018000", "exterior")
    idx = C.nav_index(ctx)
    r = R.solve(ctx["navs"], C.door_pairs(ctx), idx.at(sa, pa), idx.at(sb, pb), pa, pb)
    # the walk from the bunk up the shell's stair to the deck door: a few thousand units, never a short cut nor a detour
    assert r["yes"] and 2500 < r["length"] < 6500, r.get("length")
    cen = R.centroids(ctx["navs"])
    # up the stair built into the ship's shell (Black Marsh.esm 1BEC45, x 3076 to 3083, y 3250 to 3497) from the hold
    # floor to the upper deck the door stands on
    assert any(2950 < cen[t][0] < 3150 and 3250 <= cen[t][1] <= 3500 and 7080 < cen[t][2] < 7260 for t in r["path"])
    assert max(cen[t][2] for t in r["path"]) - min(cen[t][2] for t in r["path"]) > 200


def strip(width):
    """A room, a doorway strip `width` wide and 64 long, and a room beyond, in one nav (as the camp's cage doorway's
    mesh was, 16 wide, F020)."""
    h = width / 2
    v = [[-200, -200, 0], [0, -h, 0], [0, h, 0], [-200, 200, 0],
         [64, -h, 0], [64, h, 0], [264, -200, 0], [264, 200, 0]]
    t = [[0, 1, 2], [0, 2, 3], [1, 4, 5], [1, 5, 2], [4, 6, 7], [4, 7, 5]]
    e = [[-1, 3, 1], [0, -1, -1], [-1, 3, 5], [2, -1, 0], [-1, 5, -1], [4, -1, 2]]
    return {"m": nav("m", v, t, e)}


def test_a_way_measures_only_the_edges_it_meets_and_a_near_look_agrees_with_the_whole(monkeypatch):
    narrow, w = strip(16), None
    seen = []
    was = R.Widths._measure
    monkeypatch.setattr(R.Widths, "_measure", lambda self, p, q, up: seen.append((p, q)) or was(self, p, q, up))
    w = R.Widths(narrow)
    assert w.get(("m", 0), ("m", 3)) and len(seen) == 1 and w.get(("m", 3), ("m", 0)) and len(seen) == 1
    fit = R.ACTOR_RADIUS
    for i, e in enumerate(narrow["m"].edge):       # the ends farther off than the asked width change no verdict
        for j in e:
            if j >= 0:
                assert (w.get(("m", i), ("m", int(j)))[0] < 2 * fit) == (w.get(("m", i), ("m", int(j)), up_to=fit)[0] < 2 * fit)


def test_a_strip_narrower_than_a_body_is_no_way():
    narrow = strip(16)
    assert R.solve(narrow, {}, ("m", 0), ("m", 4))["yes"]
    assert not R.solve(narrow, {}, ("m", 0), ("m", 4), fit=R.ACTOR_RADIUS)["yes"]
    w = R.Widths(narrow)
    assert w.get(("m", 0), ("m", 3))[0] == w.get(("m", 3), ("m", 0))[0] == 16
    assert R.solve(strip(64), {}, ("m", 0), ("m", 4), fit=R.ACTOR_RADIUS)["yes"]


def test_reach_reads_built_game_files_or_says_why_it_cannot(tmp_path):
    """2026-12-10: reach run in a tree that had not built the place died with a stack trace, so the walker saw no
    verdict: it now reads main's checked game files, or says what is missing."""
    from tools.places import reach as Rch
    own, ready = tmp_path / "own", tmp_path / "ready"
    out, said = Rch.built_out("p", None, own, ready)
    assert out is None and "no built p" in said
    for d in (ready,):
        (d / "shards/p").mkdir(parents=True)
        (d / "shards/p/plan.json").write_text("{}")
        (d / "plugin").mkdir()
        (d / "plugin/ArgoniaNWPlaces.esp").write_text("x")
    out, said = Rch.built_out("p", None, own, ready)
    assert out == ready and "main's checked game files" in said
    assert Rch.built_out("p", tmp_path / "nowhere", own, ready)[0] is None


def test_a_reach_in_one_room_reads_that_rooms_mesh_alone(tmp_path):
    """2026-12-10: reach --space <room> loaded the whole built Helstrom (13,811 refs) for 28 minutes; it reads the
    room's cell and its walking mesh only."""
    import json
    from types import SimpleNamespace
    from tools.places import reach as Rch
    (tmp_path / "shards/p").mkdir(parents=True)
    (tmp_path / "shards/p/plan.json").write_text(json.dumps({"refs": [], "interiors": [
        {"fk": "P.esp:000001", "edid": "ANP_01Ship"}, {"fk": "P.esp:000002", "edid": "ANP_01Hut"}]}))
    navs = {"a": SimpleNamespace(space="P.esp:000001"), "b": SimpleNamespace(space="P.esp:000002"),
            "c": SimpleNamespace(space="exterior")}
    ctx = Rch.room_ctx("p", tmp_path, "01Ship", navs_of=lambda esp: navs)
    assert list(ctx["navs"]) == ["a"] and ctx["navs"]["a"].space == "ANP_01Ship" and ctx["pairs"] == {}
    assert Rch.room_ctx("p", tmp_path, "NoSuchRoom", navs_of=lambda esp: navs) is None


def test_a_storey_above_does_not_narrow_the_floor():
    """The edge of another storey of the same nav (a roof's top 260 up over the Scale-Groomer's Hut floor) is no wall of
    the floor below: a strip 64 wide stays a way with a loose 30-wide triangle hung over it."""
    m = strip(64)["m"]
    v = np.vstack([m.verts, [[20, -15, 260], [50, -15, 260], [35, 15, 260]]])
    loft = nav("m", v, np.vstack([m.tri, [[8, 9, 10]]]), np.vstack([m.edge, [[-1, -1, -1]]]))
    navs = {"m": loft}
    assert R.solve(navs, {}, ("m", 0), ("m", 4), fit=R.ACTOR_RADIUS)["yes"]
    low = nav("m", np.vstack([m.verts, [[20, -15, 40], [50, -15, 40], [35, 15, 40]]]), loft.tri, loft.edge)
    assert not R.solve({"m": low}, {}, ("m", 0), ("m", 4), fit=R.ACTOR_RADIUS)["yes"]
    assert 119 < R.BODY_HEIGHT < 120


def test_two_checks_of_one_place_never_share_a_scratch_folder(tmp_path):
    """One run's end deletes its own folder only: a second run of the same place still has its own."""
    from tools.places import check as C
    a, b = C.own_tmp(tmp_path, "x"), C.own_tmp(tmp_path, "x")
    a.rmdir()
    assert a != b and b.is_dir()


def test_a_plugin_older_than_its_plan_is_not_read(tmp_path):
    """A build whose write was refused leaves a new plan beside the plugin of the build before."""
    import os

    from tools.places import reach as Rch
    plan, esp = tmp_path / "shards" / "p" / "plan.json", tmp_path / "plugin" / "ArgoniaNWPlaces.esp"
    for f in (plan, esp):
        f.parent.mkdir(parents=True)
        f.write_text("{}")
    os.utime(esp, (1000, 1000))
    os.utime(plan, (900, 900))
    assert Rch.built_out("p", tmp_path, tmp_path)[0] == tmp_path
    os.utime(plan, (1100, 1100))
    out, said = Rch.built_out("p", tmp_path, tmp_path)
    assert out is None and "before p's plan" in said
