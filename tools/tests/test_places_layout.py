"""`tools.places layout`: a room's things placed by relation, as the owner's city kit places its parts. The parts
that need no kit checkout are tested here: a thing is refused a typed position, a piece's shape is handed over about
its footprint's middle and underside, and a placed thing comes back as a ref of ours whose real triangles stand
exactly where it was placed."""
import math

import numpy as np
import pytest

from tools.places import layout


def test_a_thing_with_a_typed_position_is_refused():
    with pytest.raises(SystemExit, match="relation"):
        layout.to_thing({"id": "t", "base": "X.esp:000001", "at": [1.0, 2.0]})
    with pytest.raises(SystemExit, match="relation"):
        layout.to_thing({"id": "t", "base": "X.esp:000001", "pos": [1.0, 2.0, 0.0]})


def test_a_thing_with_no_relation_is_refused():
    with pytest.raises(SystemExit, match="no relation"):
        layout.to_thing({"id": "t", "base": "X.esp:000001"})


def test_a_relation_passes_through_and_our_words_stay_behind():
    got = layout.to_thing({"id": "c", "base": "X.esp:000001", "at": {"of": "table", "side": "s"}, "why": "his seat"})
    assert got == {"id": "c", "at": {"of": "table", "side": "s"}}


def _piece():
    # a piece whose own origin is off its middle and under its feet
    tris = np.array([[[0.0, 0.0, -7.0], [140.0, 0.0, -7.0], [140.0, 70.0, 56.0]]])
    return {"tris": tris, "lo": tris.reshape(-1, 3).min(0), "hi": tris.reshape(-1, 3).max(0), "kind": "clutter"}


def test_a_shape_is_handed_over_about_its_footprints_middle_and_underside():
    P = layout.shape_of(_piece()).reshape(-1, 3)
    assert np.allclose(P.min(0), [-1.0, -0.5, 0.0]) and np.allclose(P.max(0), [1.0, 0.5, 0.9])


def test_a_placed_thing_becomes_a_ref_whose_triangles_stand_where_it_was_placed():
    m = _piece()
    a = math.pi / 2
    s = {"position": [3.0, -1.0, 0.5, a]}
    ref = layout.ref_of({"base": "X.esp:000001"}, s, m)
    got = layout.world_tris(ref, m).reshape(-1, 3)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    want = layout.shape_of(m).reshape(-1, 3) @ R.T + [3.0, -1.0, 0.5]
    assert np.allclose(got, want, atol=1e-3)


def test_a_makers_arrangement_becomes_its_anchor_and_members(monkeypatch):
    from tools.places import draft_bundle, furniture_kit, layout
    arr = {"id": "A1", "anchor": {"base": "T", "edid": "Table", "backed": {"-x": 0.1}},
           "at": [{"base": "C", "edid": "Chair", "seat": True, "side": "+y", "along": 0.1, "off": 0.4, "turn": 180.0,
                   "faces": "+y", "on": []},
                  {"base": "N", "edid": "NotHeld", "seat": False, "side": "-y", "along": 0, "off": 0.3, "turn": 0,
                   "faces": None, "on": []}],
           "on": [{"base": "P", "edid": "Plate", "u": 0.2, "v": 0.3, "up": 0.9, "turn": 10.0}]}
    monkeypatch.setattr(furniture_kit, "arrangement", lambda aid: arr)
    monkeypatch.setattr(furniture_kit, "fronts", lambda: {})
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {"T": {}, "C": {}, "P": {}})
    out, left = layout.expand([{"id": "t", "like": "A1", "walls": {"e": 0}}])
    by = {t["id"]: t for t in out}
    assert by["t"]["base"] == "T" and by["t"]["front"] == "+x"      # turned to its wall as its maker turned it
    assert by["t.1"]["at"] == {"of": "t", "side": "+y", "along": 0.1, "off": 0.4}
    assert by["t.1"]["users"] == ["side"] and not by["t.1"]["optional"]   # a seat is essential to its group
    assert by["t.2"]["on"] == "t" and by["t.2"]["where_own"] == [0.2, 0.3] and by["t.2"]["optional"]
    assert left == ["t: NotHeld left out (not held)"]


def test_a_wall_point_is_judged_against_the_plan_at_its_own_height():
    """A barrel is narrower at its foot than at its belly: a skirting beside its foot is not inside it."""
    import numpy as np

    from tools.places import interiors

    class B:
        pass
    ang = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    ring = lambda r, z: np.c_[r * np.cos(ang), r * np.sin(ang), np.full(48, z)]   # noqa: E731
    b = B()
    b.P = np.concatenate([ring(20, z) for z in (0, 4, 8, 12, 16)] + [ring(30, z) for z in (32, 40, 48)])
    hull = np.array([[-30, -30], [30, -30], [30, 30], [-30, 30]], float)
    foot = interiors._plan_at_height(b, np.array([[24.0, 0.0, 10.0]]), 8.0, hull)
    belly = interiors._plan_at_height(b, np.array([[24.0, 0.0, 40.0]]), 8.0, hull)
    assert foot[0] < 0 < belly[0]


def test_a_floor_thing_beds_where_the_kit_beds_its_own_and_nowhere_else_of_the_kits():
    site = {"prefix": "ARGGid", "dir": None, "project": None}

    def name(stem):
        return layout.bed_name({"model": f"Argonia\\Gideon\\{stem}.nif"}, site)
    assert name("ARGGidYardW4N0") is None and name("ARGGidApron2") is None       # a court's paving, a quay apron
    assert name("ARGGidLaneW3N0") == "street with its pavement (LaneW3N0)"       # the owner keeps pavements free
    assert name("ARGGidStoopSet") == "StoopSet" and name("ARGGidCoverRound") == "CoverRound"
    assert name("ARGGidDoorFlagsSet") == "DoorFlagsSet" and name("ARGGidQuayFlight") == "QuayFlight"
    assert name("UpperCrate01") is None                       # a thing of ours or a maker's is no kept piece
    # at a place no kit built, a piece named as a way is kept free
    assert layout.bed_name({"model": "x\\ImpBridge01.nif", "edid": None}, None) == "ImpBridge01"
    assert layout.bed_name({"model": "x\\Crate01.nif", "edid": "Crate01"}, None) is None


def _site_module():
    import importlib.util
    import pytest
    pytest.importorskip("shapely")   # the kit's python holds it; ours may not
    spec = importlib.util.spec_from_file_location("layout_site", layout.KIT_SIDE.with_name("layout_site.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_a_things_outline_is_its_real_triangles_from_above_not_the_box_round_them():
    import numpy as np
    LS = _site_module()
    # an L of two slabs: the box round it holds the empty corner, the outline does not
    def slab(x0, y0, x1, y1):
        return [[(x0, y0, 0), (x1, y0, 0), (x1, y1, 0)], [(x0, y0, 0), (x1, y1, 0), (x0, y1, 0)]]
    plan = LS.outline(np.array(slab(0, 0, 2, 0.5) + slab(0, 0, 0.5, 2), float))
    assert abs(plan.area - 1.75) < 1e-3
    stood = LS.standing(plan, [10.0, 0.0, 0.0, np.pi / 2])   # turned a quarter and moved
    assert abs(stood.area - 1.75) < 1e-3 and abs(stood.bounds[0] - 8.0) < 1e-6 and abs(stood.bounds[2] - 10.0) < 1e-6


def test_what_the_kit_keeps_clear_is_judged_against_the_outline_with_its_clearance():
    import numpy as np
    LS = _site_module()
    sh = LS.sh
    site = LS.Site.__new__(LS.Site)
    site.kept = [("road/Toll Lane", sh.LineString([(0, 0), (10, 0)]), 1.9),
                 ("Tenement 15/CatchFine/3295", sh.Point(5, 6), 1.24)]
    site.tree, site.reach = sh.STRtree([b[1] for b in site.kept]), 1.9
    crate = LS.outline(np.array([[(-.5, -.3, 0), (.5, -.3, 0), (.5, .3, 0)], [(-.5, -.3, 0), (.5, .3, 0), (-.5, .3, 0)]]))
    assert site.blocked(LS.standing(crate, [5, 2.0, 0, 0]))[0] == "road/Toll Lane"       # at the cartway's edge
    assert site.blocked(LS.standing(crate, [5, 5.2, 0, 0]))[0] == "Tenement 15/CatchFine/3295"   # by the drain
    assert site.blocked(LS.standing(crate, [8, 4.0, 0, 0])) is None                     # the court's open paving
    assert LS.plain("road/Toll Lane") == "the street Toll Lane"
    assert LS.plain("entrance/Tenement 15/0") == "the door ground of Tenement 15"
    assert LS.plain("Tenement 15/CatchFine/3295") == "CatchFine of Tenement 15"


def test_a_kit_pitch_is_a_reserve_whose_open_side_is_a_things_front():
    LS = _site_module()
    site = LS.Site.__new__(LS.Site)
    site.pitches = [dict(role="fish stall", zone="Fish court", position=[1, 2, 0.5, 0.3], size=[2.4, 1.4], actor=[1, 0, 0.5]),
                    dict(role="fish stall", zone="Fish court", position=[8, 2, 0.5, 0.3], size=[2.4, 1.4], actor=[8, 0, 0.5])]
    (a, actor), (b, _) = site.reserves()
    assert a["id"] == "kit:fish stall" and b["id"] == "kit:fish stall 2"       # each its own name
    assert a["extent"] == [2.4, 1.4, 1.0] and a["position"] == [1, 2, 0.5, 0.3] and actor == [1, 0, 0.5]


def test_a_placed_thing_is_never_written_as_a_building():
    m = dict(_piece(), kind="building")   # a wall sconce the catalogue files as a building
    ref = layout.ref_of({"id": "sconce", "base": "B"}, {"position": [0.0, 0.0, 1.5, 0.0]}, m)
    assert ref["kind"] == "static"


def test_a_thing_in_a_pitch_steps_clear_of_kept_ground_by_how_far_it_reached_and_never_leaves_the_pitch():
    LS = _site_module()
    sh = LS.sh
    site = LS.Site.__new__(LS.Site)
    site.kept = [("road/Toll Lane", sh.LineString([(-5, 0), (5, 0)]), 1.9)]
    site.tree, site.reach = sh.STRtree([b[1] for b in site.kept]), 1.9
    table = sh.box(-0.5, 1.8, 0.5, 2.4)                      # 0.1 m into the street's clear ground
    step = site.step_clear(table, sh.box(-0.7, 1.7, 0.7, 2.6))
    assert abs(step[0]) < 1e-6 and 0.1 < step[1] < 0.13      # straight off it, by what it reached in
    assert site.step_clear(table, sh.box(-0.7, 1.7, 0.7, 2.45)) is None   # no room in the pitch: refused, not forced


def _lay(tid, room="Room", **more):
    return {"id": layout.ref_id(room, tid), "base": "X", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], **more}


def test_a_layout_owns_only_its_own_earlier_pieces():
    mine, theirs, legacy = _lay("a", layout="kitchen"), _lay("b", layout="loft"), _lay("c")
    hand = {"id": "gideon.LOOK230BQPLACE", "pos": [0, 0, 0]}
    refs = [mine, theirs, legacy, hand]
    assert layout.owned(refs, "kitchen", True, set(), None) == [mine]
    assert layout.owned(refs, "Room", False, set(), None) == [legacy]   # the room's unnamed layout: the unmarked ones
    # a piece this layout writes again is its own whatever its mark; one outside an outdoor layout's box is not
    assert layout.owned(refs, "kitchen", True, {legacy["id"]}, None) == [mine, legacy]
    far = _lay("d", pos=[900.0, 0.0, 0.0])
    assert layout.owned([legacy, far], "exterior@0,0", False, set(), [-10, -10, 10, 10]) == [legacy]
    assert layout.owned([_lay("e", layout="exterior@0,0", pos=[900.0, 0, 0])], "exterior@0,0", False, set(),
                        [-10, -10, 10, 10])   # a marked piece is its layout's wherever the box now lies


def test_a_height_of_nought_is_a_height():
    assert layout.height_at(lambda x, y: 0.0, [0, 0, 50.0], [1.0, 2.0]) == 0.0
    assert layout.height_at(lambda x, y: None, [0, 0, 50.0], [1.0, 2.0]) == 50.0
    assert layout.height_at(None, [0, 0, 50.0], [1.0, 2.0, 0.0]) == 0.0


def _stub(monkeypatch, tmp_path, old):
    seen = {}

    def standing(place, room, own, kit, ops=None, box=None, site=None, owner=None, named=False, replaces=()):
        seen.update(ops=ops, owner=owner)
        return np.zeros((0, 3, 3)), [[0.0, 0.0, 0.0]], old, np.zeros(3), None, (np.zeros(0, np.int32), [], None, np.zeros(0, np.int32), []), []
    monkeypatch.setattr(layout, "kit_work", lambda place, room: (None, tmp_path))
    monkeypatch.setattr(layout, "kit_python", lambda: (tmp_path, tmp_path))
    monkeypatch.setattr(layout, "standing", standing)
    monkeypatch.setattr(layout, "session_ops", lambda place: [{"op": "a stroke of the session"}])
    monkeypatch.setattr(layout, "run_kit", lambda work, py, job: {
        "things": [], "pairs": [], "blocked_users": [], "walking": {"status": "clear"}, "datums": {}})
    return seen


def test_a_plan_is_read_only_and_writes_no_strokes(monkeypatch, tmp_path):
    _stub(monkeypatch, tmp_path, [_lay("a")])
    assert layout.main(["plan", "p", "Room", "--out", str(tmp_path / "o")]) == 0
    assert not (tmp_path / "o" / "ops.json").exists()


def test_a_check_is_made_against_the_session_as_it_stands_and_marks_what_it_writes(monkeypatch, tmp_path):
    seen = _stub(monkeypatch, tmp_path, [_lay("a")])
    full = layout.check("p", "Room", {"things": []}, tmp_path / "o")
    assert seen["ops"] == [{"op": "a stroke of the session"}] and seen["owner"] == "Room"
    ops = __import__("json").loads((tmp_path / "o" / "ops.json").read_text())
    assert [o["op"] for o in ops] == ["ref.remove"] and full["layout"] == "Room"


def test_a_rooms_plan_is_drawn_from_its_points_a_part_at_a_time():
    """2026-12-23: the plan's drawing held every point of the room at once (Gaol: 0.5 GB of work grew to 2.5). The
    parts give the same points, the same metre squares and the same extents as the whole."""
    import ast
    from pathlib import Path

    import numpy as np
    src = (Path(__file__).resolve().parents[1] / "places/layout_kit.py").read_text()
    ns = {"np": np}
    for f in ast.parse(src).body:
        if isinstance(f, ast.FunctionDef) and f.name in ("cloud", "clouds", "by_cell"):
            exec(ast.unparse(f), ns)
    rng = np.random.default_rng(3)
    tri = (rng.uniform(-6, 6, (230, 1, 3)) + rng.uniform(-0.6, 0.6, (230, 3, 3))).astype("f")
    parts = list(ns["clouds"](tri, part=40))
    whole = ns["cloud"](tri)
    order = lambda P: P[np.lexsort(P.T)]   # noqa: E731
    assert len(parts) == 6 and max(map(len, parts)) < len(whole) / 3
    assert (order(np.concatenate(parts)) == order(whole)).all()
    occ, span = ns["by_cell"](parts, [0.0, 3.0])
    cell = np.floor(whole[:, :2]).astype(int)
    band = ((whole[:, 2] > -0.3) & (whole[:, 2] < 1.9)) | ((whole[:, 2] > 2.7) & (whole[:, 2] < 4.9))
    assert occ == {tuple(int(v) for v in c) for c in np.unique(cell[band], axis=0)}
    assert set(span) == {tuple(int(v) for v in c) for c in np.unique(cell, axis=0)}
    c = next(iter(occ))
    mine = whole[(cell == c).all(1)][:, :2]
    assert (span[c][0] == mine.min(0)).all() and (span[c][1] == mine.max(0)).all()


def test_mist_smoke_and_glow_are_no_wall_and_no_obstacle_but_a_fires_logs_are():
    from tools.places import layout
    for edid in ("FXMistLow01HalfVis", "FXAmbBeamSmoke02", "FXGlowFillRoundMid"):
        assert layout.bodiless({"edid": edid, "model": f"effects/{edid}.nif"})
    assert not layout.bodiless({"edid": "FXfireWithEmbersLogs01", "model": "effects/fxfirewithemberslogs01.nif"})
    assert not layout.bodiless({"edid": "OrcTableRound01", "model": "furniture/orctableround01.nif"})
