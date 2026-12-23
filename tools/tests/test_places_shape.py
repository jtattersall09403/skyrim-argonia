"""shape.py against known answers: the tiny meshes of fixtures/truth_meshes.json (boxes and rings, no game asset),
each read in a known pose, with the numbers the mesh gives and the box would get wrong."""
import json
import math
from pathlib import Path

import numpy as np
import pytest

from tools.places import shape, xform

FIX = json.loads((Path(__file__).parent / "fixtures" / "truth_meshes.json").read_text())
C = FIX["cases"]
TOL = 2.0


class Flat:
    def __init__(self, h=0.0):
        self.h = h

    def height(self, x, y):
        return self.h

    def water(self, x, y):
        return None


@pytest.fixture(autouse=True, scope="module")
def meshes():
    for name, m in FIX["meshes"].items():
        shape.register(name, m["v"], m["t"])
    shape._POSED.clear()


def piece(pid, model, pos, rot=(0, 0, 0), scale=1.0):
    return {"id": pid, "model": model, "m": xform.matrix(list(pos), list(rot), scale)}


def posed(*a, **k):
    return shape.Posed(piece(*a, **k))


def test_an_l_deck_on_inset_posts_has_three_feet_and_an_l_shaped_plan():
    c = C["ldeck"]
    s = posed("d", c["model"], (1000, 1000, 300))
    feet = [f for f in s.feet() if f["z"] <= 300 + c["feet_z"] + TOL]
    assert len(feet) == c["feet"] and all(abs(f["z"] - (300 + c["feet_z"])) <= TOL for f in feet)
    box_cells = (400 / 16 + 1) ** 2
    assert s.occ.sum() < 0.6 * box_cells            # the L, not the square its box draws
    assert (~np.isnan(s.walk)).sum() >= c["walk_cells_min"]
    assert abs(s.low() - (300 + c["low"])) <= TOL


def test_the_deck_turned_keeps_its_feet():
    s = posed("d", C["ldeck"]["model"], (0, 0, 0), rot=(0, 0, 1.0))
    assert len([f for f in s.feet() if f["z"] <= -258]) == 3


def test_a_house_on_legs_gives_its_eaves_floor_and_four_feet():
    c = C["legshouse"]
    s = posed("h", c["model"], (0, 0, 500))
    b = s.body()
    assert abs(b["eaves"] - (500 + c["eaves"])) <= TOL
    assert abs(b["floor"] - (500 + c["floor"])) <= TOL
    feet = [f for f in s.feet() if f["z"] <= 500 + c["feet_z"] + TOL]
    assert len(feet) == c["feet"]


def test_a_leaning_tree_has_its_collar_above_its_root_tips_and_its_lean():
    c = C["leantree"]
    t = posed("t", c["model"], (0, 0, 100)).tree()
    assert abs(t["low"] - (100 + c["low"])) <= TOL
    assert abs(t["collar"] - (100 + c["collar"])) <= c["collar_tol"]
    assert abs(t["lean"] - c["lean"]) <= c["lean_tol"]


def test_an_egg_under_the_cliffs_overhang_or_beside_it_is_clear_one_inside_is_not():
    c = C["cliff_egg"]
    cliff = posed("c", c["cliff"], (0, 0, 0))
    for k, inside in (("egg_under_overhang", False), ("egg_beside", False), ("egg_inside", True)):
        egg = posed(k, "fx/egg.nif", c[k])
        assert (shape.overlap(cliff, egg) is not None) == inside, k


def test_a_root_under_a_deck_between_its_posts_does_not_overlap_it():
    deck = posed("d", C["ldeck"]["model"], (0, 0, 0))
    root = posed("r", "fx/root.nif", (200, 200, -60))
    assert not shape.boxes_apart(deck, root)             # the boxes cross: the box alone would flag it
    assert shape.overlap(deck, root) is None
    assert shape.overlap(deck, posed("r2", "fx/root.nif", (200, 50, -10))) is not None


def test_a_house_inside_a_house_overlaps():
    a = posed("a", C["legshouse"]["model"], (0, 0, 0))
    b = posed("b", C["legshouse"]["model"], (20, 0, 0))
    assert shape.overlap(a, b) is not None


def test_a_stair_resting_and_one_40_in_the_air():
    c = C["stairs"]
    g = Flat(0.0)
    ok = posed("s1", c["model"], (0, 0, 0))
    foot, head = ok.ends()
    assert abs(foot["at"][2] - c["foot_z"]) <= TOL and abs(head["at"][2] - c["head_z"]) <= TOL
    r = shape.end_meets(foot, [], g)
    assert r["verdict"] == "rests on ground" and abs(r["over_ground"]) <= TOL
    up = posed("s2", c["model"], (0, 0, c["midair"]))
    r = shape.end_meets(up.ends()[0], [], g)
    assert r["verdict"].startswith("mid-air") and abs(r["over_ground"] - c["midair"]) <= TOL


def test_a_bridge_meets_one_deck_and_falls_30_short_of_the_other():
    c = C["bridge"]
    g = Flat(-1000.0)
    plank = posed("p", c["plank"], (0, 0, 90))                 # deck top 100, from x 0 to 400
    a = posed("A", c["slab"], (-100, 0, 100))                  # its edge at x 0: meets
    b = posed("B", c["slab"], (400 + c["short"] + 100, 0, 100))  # its edge 30 past the plank's end
    rows = shape.joints([("p", plank)], [("p", plank), ("A", a), ("B", b)], g)
    ends = {r["meets"]: r for r in rows if r["end"] != "-"}
    assert ends["A"]["verdict"] == "meets A" and abs(ends["A"]["along"]) <= TOL
    assert ends["B"]["verdict"].startswith("short of B") and abs(ends["B"]["along"] - c["short"]) <= TOL


def test_a_house_standing_on_a_boardwalk_is_named():
    bw = posed("bw", "fx/boardwalk.nif", (0, 0, 0))
    hut = posed("hut", "fx/hut.nif", (300, 0, 0))
    rows = shape.joints([("bw", bw)], [("bw", bw), ("hut", hut)], Flat(-500), unit_of={"bw": "walk", "hut": "house"})
    assert any(r["verdict"].startswith("stands on: hut") for r in rows)
    assert shape.rests_on(hut, bw)


def test_a_tilted_plank_and_an_upside_down_one_read_their_real_lowest_point():
    t = posed("t", "fx/plank.nif", (0, 0, 100), rot=(0.0, math.radians(30), 0.0))
    P = shape.box_tris([0, -40, 0], [400, 40, 10]).reshape(-1, 3)
    M = np.asarray(t.M)
    W = P @ M[:3, :3].T + M[:3, 3]                              # the turned corners: not the untilted box's
    assert t.tilted and abs(t.low() - W[:, 2].min()) <= TOL and abs(t.top_z() - W[:, 2].max()) <= TOL
    assert abs(abs(W[:, 2] - 100).max() - (400 * 0.5 + 10 * math.cos(math.radians(30)))) <= TOL
    u = posed("u", "fx/hut.nif", (0, 0, 300), rot=(math.pi, 0, 0))
    assert abs(u.low() - 100) <= TOL and abs(u.top_z() - 300) <= TOL


def test_ground_clearance_under_the_mesh_footprint_not_the_box():
    s = posed("d", C["ldeck"]["model"], (0, 0, 300))

    class Slope(Flat):
        def height(self, x, y):
            return 0.1 * x
    c = s.clearance(Slope())
    # the post at x 350 (to 360) is the lowest foot over the highest ground: 40 - 36
    assert abs(c["over"] - (300 - 260 - 36)) <= TOL


def test_a_model_that_cannot_be_read_is_named_and_measured_by_its_box():
    p = {"id": "x", "model": "fx/nosuch.nif", "m": xform.matrix([0, 0, 0], [0, 0, 0], 1), "lo": [-10, -10, 0], "hi": [10, 10, 30]}
    s = shape.Posed(p)
    assert not s.mesh and abs(s.top_z() - 30) <= TOL and "fx/nosuch.nif" in shape.unread()


def _ends(rows):
    return [r for r in rows if r["end"] != "-"]


def test_a_sagging_rope_bridge_meets_both_platforms_at_its_last_planks():
    c = C["ropebridge"]
    br = posed("rb", c["model"], (0, 0, 0))
    a = posed("A", c["slab"], (-100, 0, 0))                    # its edge at x 0, the bridge's first plank at 1
    b = posed("B", c["slab"], (c["length"] + 100, 0, 0))       # its edge at 480, the last plank's end at 479
    for e in br.ends():                                        # the planks' height at the end, not the end frame's 60
        assert abs(e["at"][2]) <= 4 and e["width"] >= 90, e
    rows = _ends(shape.joints([("rb", br)], [("rb", br), ("A", a), ("B", b)], Flat(-1000)))
    assert sorted(r["verdict"] for r in rows) == ["meets A", "meets B"], rows
    assert all(abs(r["along"]) < c["gap"] and abs(r["dz"]) < c["gap"] for r in rows), rows


def test_a_deck_on_its_own_long_legs_stands_on_a_rock_and_one_with_short_legs_is_mid_air():
    c = C["legs"]
    deck = posed("d", c["model"], (0, 0, 0))
    for drop, want in ((0, "on its own legs"), (c["short"], "mid-air")):
        rock = posed("r", c["rock"], (0, 0, -c["legs"] - drop))  # its top at the legs' feet, or 100 under them
        rows = _ends(shape.joints([("d", deck)], [("d", deck), ("r", rock)], Flat(-1000)))
        assert len(rows) == 2 and all(r["verdict"].startswith(want) for r in rows), (drop, [r["verdict"] for r in rows])


def test_a_hut_on_a_deck_of_three_pieces_is_their_floor_not_a_wall_across_them():
    c = C["floor"]
    hut = posed("hut", c["hut"], (0, 0, 0))
    decks = [(f"d{k}", posed(f"d{k}", c["slab"], (x, 0, 0))) for k, x in enumerate((-200, 0, 200))]
    units = {"hut": "house", **{i: "deck" for i, _ in decks}}
    rows = shape.joints(decks, decks + [("hut", hut)], Flat(-500), units, walls={"hut"})
    side = [r["verdict"] for r in rows if r["end"] == "-"]
    assert len(side) == 3 and all(v.startswith("floor of hut") for v in side), side


def test_a_wall_across_a_boardwalk_crosses_it():
    c = C["walls"]
    bw = posed("bw", c["boardwalk"], (0, 0, 0))
    wall = posed("w", c["wall"], (300, 0, 0))
    rows = shape.joints([("bw", bw)], [("bw", bw), ("w", wall)], Flat(-500), {"bw": "walk", "w": "house"}, walls={"w"})
    assert [r["verdict"] for r in rows if r["end"] == "-"] == ["crossed by wall w"]


def test_a_stair_foot_on_a_wide_boardwalk_leaving_100_clear_is_carried_one_blocking_it_stands_on_it():
    c = C["walls"]
    units = {"bw": "walk", "st": "stair"}
    wide = posed("bw", c["wide"], (0, 0, 0))
    st = posed("st", c["stair"], (200, -50, 0))                # covers y -100..0 of the walk's -100..100
    rows = [r for r in shape.joints([("bw", wide)], [("bw", wide), ("st", st)], Flat(-500), units) if r["end"] == "-"]
    assert len(rows) == 1 and rows[0]["verdict"].startswith("carries st") and abs(rows[0]["clear"] - c["clear"]) <= 16, rows
    narrow = posed("bw", c["boardwalk"], (0, 0, 0))
    st = posed("st", c["stair"], (200, 0, 0))                  # 100 wide on a walk 120 wide
    rows = [r for r in shape.joints([("bw", narrow)], [("bw", narrow), ("st", st)], Flat(-500), units) if r["end"] == "-"]
    assert len(rows) == 1 and rows[0]["verdict"].startswith("stands on: st") and rows[0]["clear"] < 64, rows


def test_sink_until_feet_buried_reads_the_posts_feet_not_the_decks_underside(monkeypatch):
    """A lone platform 340 over the ground on its posts: its flat underside is a low of the mesh too (240 higher), but
    the posts' feet are what go into the ground; the move is theirs plus the depth, never the underside's."""
    from tools.places.look import geom
    monkeypatch.setattr(geom, "solid", lambda p: True)          # the fixture's fx/ path reads as an effect by name
    d = dict(piece("d", C["ldeck"]["model"], (0, 0, 600)), resolved=True, kind="static")
    assert len(geom.legs(shape.posed(d))) == C["ldeck"]["feet"]
    assert geom.bury_dz([d], Flat(0.0)) == pytest.approx(-(600 - 260 + 8), abs=TOL)
    assert geom.bury_dz([d], Flat(0.0), depth=30) == pytest.approx(-(340 + 30), abs=TOL)
    assert geom.bury_dz([d], Flat(400.0)) == 0.0                 # already in the ground: never lifted
    assert -geom.bury_dz([d], Flat(0.0)) > geom.SINK_LIMIT      # the hand refuses this without --force


def _geom_piece(pid, model, pos):
    name = "t/" + model.split("/")[-1]                         # an fx/ model is an effect to the probe: holds nothing
    shape.register(name, FIX["meshes"][model]["v"], FIX["meshes"][model]["t"])
    p = piece(pid, name, pos)
    S = shape.posed(p)
    lo, hi = (S.lo - np.asarray(pos)).tolist(), (S.hi - np.asarray(pos)).tolist()
    return {**p, "kind": "static", "resolved": True, "lo": lo, "hi": hi, "edid": pid}


def test_a_deck_on_posts_set_into_a_grounded_root_mound_is_held_and_floats_once_the_mound_is_gone():
    from tools.places.look import geom
    c = C["legs"]
    deck = _geom_piece("d", c["model"], (0, 0, 0))             # its posts' feet at -600
    mound = _geom_piece("m", c["rock"], (0, 0, -400))          # top at -400: the posts set 200 into it, past REACH
    ground = Flat(-700)                                        # the mound stands on the mud; the feet 100 over it
    assert not [f for f in geom.faults([deck, mound], ground) if f["id"] == "d"]
    assert geom.probe_piece(deck, ground, [deck, mound])["held_by"] == "m"
    assert "floats" in [f["fault"] for f in geom.faults([deck], ground) if f["id"] == "d"]


def test_legs_on_a_mound_hold_only_when_the_mound_itself_stands():
    c = C["legs"]
    deck = posed("d", c["model"], (0, 0, 0))
    rock = posed("r", c["rock"], (0, 0, -c["legs"]))
    for held, want in (({"r"}, "on its own legs"), (set(), "mid-air")):
        rows = _ends(shape.joints([("d", deck)], [("d", deck), ("r", rock)], Flat(-1000), held=held))
        assert rows and all(r["verdict"].startswith(want) for r in rows), (held, [r["verdict"] for r in rows])


def test_the_grounded_set_reaches_every_span_after_the_first():
    """units --joints passes the grounded ids as `held`; a piece beside the first span must not replace that set with
    a bool for the spans after it (TypeError: argument of type 'bool' is not iterable)."""
    c = C["legs"]
    spans, pieces = [], []
    for k, x in enumerate((0, 5000)):
        d = (f"d{k}", posed(f"d{k}", c["model"], (x, 0, 0)))
        spans.append(d)
        pieces += [d, (f"r{k}", posed(f"r{k}", c["rock"], (x, 0, -c["legs"])))]
    rows = _ends(shape.joints(spans, pieces, Flat(-1000), held={"r0", "r1"}))
    assert len(rows) == 4 and all(r["verdict"].startswith("on its own legs") for r in rows), rows


def test_a_span_after_one_crossed_by_a_wall_still_reads_its_legs_by_the_ids_that_stand():
    """The held ids reach every span's ends after a wall beside the first: a later deck's legs on a standing rock."""
    c, w = C["legs"], C["walls"]
    bw, wall = posed("bw", w["boardwalk"], (0, 0, 0)), posed("w", w["wall"], (300, 0, 0))
    deck, rock = posed("d", c["model"], (9000, 0, 0)), posed("r", c["rock"], (9000, 0, -c["legs"]))
    rows = _ends(shape.joints([("bw", bw), ("d", deck)], [("bw", bw), ("w", wall), ("d", deck), ("r", rock)],
                              Flat(-1000), {"bw": "walk", "w": "house"}, walls={"w"}, held={"r", "w"}))
    assert [r["verdict"] for r in rows if r["span"] == "d"] == ["on its own legs"] * 2, rows


def test_a_posed_pieces_world_cloud_is_made_when_asked_and_never_kept():
    """2026-12-08: every posed piece kept its world cloud for the run, 3 GB of a Helstrom draft check's 5.4."""
    import numpy as np
    model = next(iter(FIX["meshes"]))
    p = posed("a", model, (10, 20, 30), (0, 0, 45), 1.5)
    a, b = p.P, p.P
    assert np.array_equal(a, b) and a is not b and p._P is None


def test_a_models_triangles_are_let_go_once_its_cloud_is_kept(tmp_path, monkeypatch):
    """2026-12-23: a cold check of Gideon held 2 GB of triangles read only to make the kept clouds."""
    from tools.places.look import outline
    T = np.array([[[0, 0, 0], [100, 0, 0], [100, 100, 0]], [[0, 0, 0], [100, 100, 0], [0, 100, 0]]], float)

    def read(m, wood=False):
        return outline._TRIS.setdefault(m, T)
    monkeypatch.setattr(outline, "_TRIS", {"held.nif": T})
    monkeypatch.setattr(outline, "model_tris", read)
    monkeypatch.setattr(shape, "REAL", True)
    monkeypatch.setattr(shape, "cache_dir", lambda: tmp_path)
    monkeypatch.setattr(shape, "_glb_key", lambda m: (m.split(".")[0], None))
    monkeypatch.setattr(shape, "_MODEL", {})
    assert shape.model("fresh.nif").mesh and shape.model("held.nif").mesh
    assert list(outline._TRIS) == ["held.nif"]          # what another reader holds stays
