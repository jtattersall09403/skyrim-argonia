"""The bare stage (tools/places/draft/bare.py): grassless paint under a low deck, a fire and a bedroll from their
real triangles, none under a deck a storey up, none under a hand's paint, and a second run changes nothing."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.places import paint as pt  # noqa: E402
from tools.places.draft import bare  # noqa: E402

BARE_KEY, GRASS_KEY = "T.esm:000001", "T.esm:000002"


class Flat:
    def height(self, x, y):
        return 0.0

    def water(self, x, y):
        return None


def box(x0, y0, x1, y1, z0, z1):
    """A closed box's triangles."""
    c = np.array([[x, y, z] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], float)
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4),
         (1, 5, 7), (1, 7, 3)]
    return c[np.array(f)]


MODELS = {"deck.nif": box(-200, -100, 200, 100, 20, 40), "high.nif": box(-200, -100, 200, 100, 280, 300),
          "fire.nif": box(-30, -30, 30, 30, 0, 60), "bed.nif": box(-40, -90, 40, 90, 0, 8),
          "grass.nif": box(-5, -5, 5, 5, 0, 100)}


def standing(tmp_path, monkeypatch, paint=()):
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: MODELS.get(m))
    from tools.places import build
    monkeypatch.setattr(build, "path_road_set", lambda x, y: ("mud_track", "gravel_track", "verge"))
    sp = tmp_path / "ground" / "spaces" / "exterior"
    sp.mkdir(parents=True)
    sp.joinpath("terrain.json").write_text(json.dumps({"ltex": {
        BARE_KEY: {"edid": "ANW_Ground_mud_track", "grasses": []},
        GRASS_KEY: {"edid": "ANW_Ground_meadow", "grasses": [{"model": "grass.nif", "height_range": 0.5,
                                                              "units_from_water_type": "AboveAtLeast"}]}}}))
    bases = {"deck": {"edid": "MurkmirePlatformBase03", "model": "deck.nif"},
             "high": {"edid": "MurkmirePlatformBase02", "model": "high.nif"},
             "fire": {"edid": "ALPAFurnWoodBurner01", "model": "fire.nif"},
             "bed": {"edid": "AshlanderBedrollL", "model": "bed.nif"},
             "rope": {"edid": "MineScaffoldFreeRope01", "model": "deck.nif"}}
    ext = [{"id": "p.DECK", "base": "deck", "kind": "static", "pos": [1000.0, 1000.0, 0.0], "rot": [0, 0, 0]},
           {"id": "p.HIGH", "base": "high", "kind": "static", "pos": [3000.0, 1000.0, 0.0], "rot": [0, 0, 0]},
           {"id": "p.FIRE", "base": "fire", "kind": "clutter", "pos": [1000.0, 3000.0, 0.0], "rot": [0, 0, 0]},
           {"id": "p.BED", "base": "bed", "kind": "furniture", "pos": [3000.0, 3000.0, 0.0], "rot": [0, 0, 0.5]},
           {"id": "p.ROPE", "base": "rope", "kind": "clutter", "pos": [5000.0, 5000.0, 0.0], "rot": [0, 0, 0]}]
    return SimpleNamespace(place_id="p", pdir=tmp_path, ext=ext, bases=bases, G=Flat(), grd=SimpleNamespace(path=tmp_path / "ground"),
                           place={}, files={"paths": [], "paint": [dict(r) for r in paint]})


def test_the_tallest_grass_is_measured_from_its_model_and_range(tmp_path, monkeypatch):
    st = standing(tmp_path, monkeypatch)
    assert bare.tallest_grass(st.grd) == 150.0


def test_bare_paints_under_a_low_deck_a_fire_and_a_bedroll_and_not_a_deck_a_storey_up(tmp_path, monkeypatch):
    st = standing(tmp_path, monkeypatch)
    bare.apply(st, log=lambda *_: None)
    under = {r["under"] for r in st.files["paint"]}
    assert under == {"p.DECK", "p.FIRE", "p.BED"}
    for r in st.files["paint"]:
        pt.check_row(r)
        assert r["texture"] == BARE_KEY and r["stage"] == "bare" and r["brush"] == "hard"
    deck = next(r for r in st.files["paint"] if r["under"] == "p.DECK")
    X, Y = np.array([1000.0, 1000.0 + 200 + 70, 1000.0 + 200 + 400]), np.array([1000.0, 1000.0, 1000.0])
    a = pt.cover(deck, X, Y)
    assert a[0] == 1.0 and a[1] == 1.0 and a[2] == 0.0      # under it, 1 m beyond its edge, well past it
    # the footprint is the mesh's, every land vertex under it bared, none far off
    xs = [p[0] for p in deck["polygon"]]
    assert 400 + 2 * 70 <= max(xs) - min(xs) <= 400 + 2 * 70 + 2 * 128 + 1


def test_a_second_run_changes_nothing_and_a_hands_paint_is_left(tmp_path, monkeypatch):
    hand = {"id": "paint.0001", "texture": GRASS_KEY, "brush": "hard", "size": 64, "softness": 0, "by": "owner",
            "polygon": [[2600, 2600], [3400, 2600], [3400, 3400], [2600, 3400]]}
    st = standing(tmp_path, monkeypatch, paint=[hand])
    bare.apply(st, log=lambda *_: None)
    first = json.dumps(st.files["paint"], sort_keys=True)
    assert "p.BED" not in {r.get("under") for r in st.files["paint"]}     # the owner painted there already
    assert st.files["paint"][0] == hand
    bare.apply(st, log=lambda *_: None)
    assert json.dumps(st.files["paint"], sort_keys=True) == first
    st.ext = [r for r in st.ext if r["id"] != "p.FIRE"]                    # a piece gone takes its row with it
    bare.apply(st, log=lambda *_: None)
    assert "p.FIRE" not in {r.get("under") for r in st.files["paint"]}


def test_a_road_way_in_is_painted_in_the_roads_own_texture_from_its_threshold_to_the_street(tmp_path, monkeypatch):
    st = standing(tmp_path, monkeypatch)
    (tmp_path / "approaches.json").write_text(json.dumps({"ways": [
        {"id": "road", "kind": "road", "threshold": [8000, 0], "route": [[20000, 0], [12000, 0]]}]}))
    st.files["paths"] = [{"id": "p.path.01", "points": [[6000.0, 0.0], [6000.0, 900.0]], "width": 128}]
    bare.apply(st, log=lambda *_: None)
    road = [r for r in st.files["paint"] if r["under"] == "way.road"]
    assert len(road) == 1 and road[0]["texture"] == BARE_KEY
    X, Y = np.array([7000.0, 7000.0, 7000.0, 9500.0]), np.array([0.0, 128 + 70.0, 600.0, 0.0])
    assert pt.cover(road[0], X, Y).tolist() == [1.0, 1.0, 0.0, 0.0]   # on it, 1 m past its edge, well off it, outside
    first = json.dumps(st.files["paint"], sort_keys=True)
    bare.apply(st, log=lambda *_: None)
    assert json.dumps(st.files["paint"], sort_keys=True) == first


def test_a_brazier_is_a_fire_set_bared_under():
    # a low stone brazier stood in reeds reads as a pale lump on the reed tops: its ground is bared like a fire's
    assert bare.what({"kind": "static", "base": "b"}, {"edid": "XanmeerBrazier",
                                                       "model": "architecture/xanmeer/furniture/xanmeer_murkmire_brazier.nif"}) == "fire"


def test_bare_ground_is_the_grassless_twin_of_the_ground_round_it_and_a_kept_row_takes_it(tmp_path, monkeypatch):
    st = standing(tmp_path, monkeypatch)
    TWIN_KEY = "T.esm:000003"
    t = tmp_path / "ground" / "spaces" / "exterior" / "terrain.json"
    d = json.loads(t.read_text())
    d["ltex"][TWIN_KEY] = {"edid": "ANW_Ground_meadow~nograss", "grasses": []}
    d["ltex"][GRASS_KEY]["edid"] = "ANW_Ground_meadow~valley"
    # cell 0,0 grows the meadow over its whole land: its base layer (the decks and the fire stand in it)
    d["cells"] = [{"cell": [0, 0], "layers": [{"quad": q, "layer": -1, "tex": GRASS_KEY}
                                              for q in ("BottomLeft", "BottomRight", "TopLeft", "TopRight")]}]
    t.write_text(json.dumps(d))
    bare.apply(st, log=lambda *_: None)
    tex = {r["under"]: r["texture"] for r in st.files["paint"]}
    assert tex["p.DECK"] == TWIN_KEY and tex["p.FIRE"] == TWIN_KEY
    for r in st.files["paint"]:
        r["texture"] = BARE_KEY                    # rows laid before: the street's texture
    bare.apply(st, log=lambda *_: None)
    assert {r["under"]: r["texture"] for r in st.files["paint"]}["p.DECK"] == TWIN_KEY


def test_a_twin_never_makes_a_seventh_texture_in_a_quadrant(tmp_path, monkeypatch):
    # cell 0,0's bottom-left quadrant already carries six textures; the fire's twin would be a seventh, so the fire
    # takes a grassless texture the quadrant already carries
    st = standing(tmp_path, monkeypatch)
    st.ext = [r for r in st.ext if r["id"] == "p.FIRE"]
    t = tmp_path / "ground" / "spaces" / "exterior" / "terrain.json"
    d = json.loads(t.read_text())
    d["ltex"][GRASS_KEY]["edid"] = "ANW_Ground_meadow~valley"
    d["ltex"]["T.esm:000003"] = {"edid": "ANW_Ground_meadow~nograss", "grasses": []}
    others = [f"T.esm:00001{i}" for i in range(5)]
    for i, k in enumerate(others):
        d["ltex"][k] = {"edid": f"ANW_Ground_other{i}", "grasses": d["ltex"][GRASS_KEY]["grasses"]}
    import base64
    a = base64.b64encode(np.full(289, 20, np.uint8).tobytes()).decode()
    d["cells"] = [{"cell": [0, 0], "layers": [{"quad": "BottomLeft", "layer": -1, "tex": GRASS_KEY}]
                   + [{"quad": "BottomLeft", "layer": i, "tex": k, "alpha": a} for i, k in enumerate(others)]}]
    t.write_text(json.dumps(d))
    # five textures painted by hand across the quadrant, the street's among them
    hand = [{"id": f"paint.000{i + 1}", "texture": k, "brush": "hard", "size": 64, "softness": 0, "by": "owner",
             "polygon": [[x, 200], [x + 200, 200], [x + 200, 500], [x, 500]]}
            for i, (k, x) in enumerate(zip([BARE_KEY] + others[:4], (100, 500, 900, 1300, 1700)))]
    st.files["paint"] = [dict(r) for r in hand]
    st.ext[0]["pos"] = [1000.0, 1000.0, 0.0]

    def painted(rows):
        got = set()
        for r in rows:
            if ((0, 0), 0) in bare._touches(r):
                got.add(r["texture"])
        return got

    def build_rule(rows):   # the build's six: the corners' meadow, then the painted textures, the lightest lost
        heavy = sorted(painted([r for r in rows if r.get("stage") != "bare"]))   # the hand's, broad strokes
        keep = list(dict.fromkeys([GRASS_KEY] + heavy + sorted(painted(rows))))
        return {((0, 0), 0): (keep[:6], keep[6:])} if len(keep) > 6 else {}
    monkeypatch.setattr(bare, "build_judge", lambda st: build_rule)
    bare.apply(st, log=lambda *_: None)
    fire = next(r for r in st.files["paint"] if r.get("under") == "p.FIRE")
    assert fire["texture"] == BARE_KEY                 # the street's grassless texture the quadrant already carries
    assert build_rule(st.files["paint"]) == {}


def test_a_kits_piece_one_walks_inside_is_a_floor_and_a_solid_one_is_not(monkeypatch):
    """Teel-Fen's hollow crocodile: marsh grass stood through its mud floor, for no word in its name says floor."""
    out = lambda *a: box(*a)[:, ::-1]          # its faces look outwards, as a model's do  # noqa: E731
    hollow = np.concatenate([out(-200, -200, 200, 200, 0, 10), out(-200, -200, 200, 200, 250, 260)])
    low = np.concatenate([out(-200, -200, 200, 200, 0, 10), out(-200, -200, 200, 200, 90, 100)])
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: {"h.nif": hollow, "l.nif": low, "s.nif": out(-200, -200, 200, 200, 0, 300)}.get(m))
    bare.walked_inside.cache_clear()
    kind = lambda m, **r: bare.what({"kind": "static", "base": "b", **r}, {"edid": "ArgoniaKitBeast", "model": m})  # noqa: E731
    assert [kind(m, kit={"id": "x"}) for m in ("h.nif", "l.nif", "s.nif")] == ["deck", None, None]
    assert kind("h.nif") is None          # a carried piece is known by its maker's name for it
    bare.walked_inside.cache_clear()


def test_a_cask_set_down_in_the_grass_has_a_trodden_patch_and_one_on_bare_ground_none(tmp_path, monkeypatch):
    """Highwater, 2026-12-26: reeds stood up through a cask's lid."""
    st = standing(tmp_path, monkeypatch)
    MODELS["cask.nif"] = box(-30, -30, 30, 30, 0, 90)
    st.bases["cask"] = {"edid": "OakBarrel", "model": "cask.nif"}
    st.ext += [{"id": "p.A", "base": "cask", "kind": "static", "layout": "yard", "pos": [6400.0, 6400.0, 0.0], "rot": [0, 0, 0]},
               {"id": "p.B", "base": "cask", "kind": "container", "layout": "yard", "pos": [6410.0, 6400.0, 0.0], "rot": [0, 0, 0]},
               {"id": "p.C", "base": "cask", "kind": "static", "layout": "yard", "pos": [9600.0, 6400.0, 0.0], "rot": [0, 0, 0]},
               {"id": "p.D", "base": "cask", "kind": "static", "pos": [6400.0, 9600.0, 0.0], "rot": [0, 0, 0]}]

    class Twins(bare.GroundTwins):
        def __init__(self, grd):
            super().__init__(grd)
            self.at = {(i, j): GRASS_KEY if i < 60 else BARE_KEY for i in range(40, 90) for j in range(40, 90)}
    monkeypatch.setattr(bare, "GroundTwins", Twins)
    monkeypatch.setattr(bare, "build_judge", lambda st: None)
    st.only = {"goods", "paving"}
    bare.apply(st, log=lambda *_: None)
    assert [r["under"] for r in st.files["paint"]] == ["p.A"]       # its neighbour stands on the same patch; the deck is not asked about
    before = json.dumps(st.files["paint"])
    bare.apply(st, log=lambda *_: None)
    assert json.dumps(st.files["paint"]) == before
    # Gideon's east road, 2026-12-26: cattails stood through its paving
    st.bases["lane"] = {"edid": "ArgoniaKitGideon_ARGGidLaneE0N1", "model": "Argonia/Gideon/ARGGidLaneE0N1.nif"}
    MODELS["Argonia/Gideon/ARGGidLaneE0N1.nif"] = box(-300, -300, 300, 300, 0, 9)
    st.ext.append({"id": "p.L", "base": "lane", "kind": "static", "kit": {"id": "x"}, "pos": [6400.0, 8000.0, 0.0], "rot": [0, 0, 0]})
    bare.apply(st, log=lambda *_: None)
    assert {r["under"] for r in st.files["paint"]} == {"p.A", "p.L"}


def test_the_judge_lays_the_neighbours_ground_in_as_the_build_does(tmp_path, monkeypatch):
    """Castle Giovesse's build of 2026-12-26 stopped at a quadrant Gideon paints too: the stage had judged it alone."""
    from types import SimpleNamespace
    from tools.places import build, neighbour_land
    from tools.places.draft import walkclear
    far = {"place": "q", "paths": [], "paint": [{"id": "paint.0001", "texture": "T.esm:000009"}], "cells": {(9, 9)}}
    seen = {}
    monkeypatch.setattr(neighbour_land, "ground_rows", lambda pid, places: [dict(far)])
    monkeypatch.setattr(build, "world_facts", lambda ask, tmp: seen.update(ask=ask) or {"ltex": []})
    monkeypatch.setattr(walkclear, "walks", lambda pid, places: [])
    monkeypatch.setattr(walkclear, "zero_vertices", lambda walks, rows, bare: set())
    monkeypatch.setattr(build, "plan_paths", lambda paths, facts, walked, rows, zero, others=None, pid="":
                        seen.update(others=others, pid=pid) or {})
    judge = bare.build_judge(SimpleNamespace(place_id="p", pdir=tmp_path / "p", ext=[{"pos": [0, 0, 0]}],
                                             files={"paint": [], "paths": []}))
    assert judge([]) == {} and seen["pid"] == "p" and (9, 9) in seen["ask"]
    assert [m["place"] for m in seen["others"]] == ["q"] and seen["others"][0]["zero"] == set()
    assert judge.around == far["paint"]


def test_rows_of_one_texture_give_it_up_together_and_a_neighbours_paint_is_kept():
    """Seven of Castle Giovesse's patches under trees shared one texture, so each saw the others lay it and none gave way."""
    def patch(i, tex, **more):
        x = 200 + 300 * i
        return {"id": f"paint.{i:04}", "texture": tex, "brush": "hard", "size": 64, "softness": 0,
                "polygon": [[x, 200], [x + 200, 200], [x + 200, 500], [x, 500]], **more}
    ours = [patch(i, "wet", stage="bare", by="agent") for i in range(3)]
    road, theirs = patch(4, "road"), patch(5, "sedge")

    def judge(rows):
        tex = [t for t in ("wet", "road", "sedge") if t in {r["texture"] for r in [*rows, theirs]}]
        return {((0, 0), 0): (tex[:2], tex[2:])} if len(tex) > 2 else {}
    judge.around = [theirs]
    assert bare.fit([*ours, road], judge, {"wet", "road"}, "road", log=lambda *_: None) == 3
    assert {r["texture"] for r in ours} == {"road"} and theirs["texture"] == "sedge"


def test_a_patch_under_goods_is_let_go_where_no_texture_frees_the_slot():
    ours = [{"id": "paint.0001", "texture": "wet", "brush": "hard", "size": 64, "softness": 0, "stage": "bare", "by": "agent",
             "why": "bare ground under Tree (goods): x", "polygon": [[200, 200], [400, 200], [400, 500], [200, 500]]}]
    rows = list(ours)
    judge = lambda rows: {((0, 0), 0): (["road"], ["sedge"])} if rows else {}   # noqa: E731
    assert bare.fit(rows, judge, {"wet", "road"}, "road", log=lambda *_: None) == 1 and rows == []
