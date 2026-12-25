"""The approach check (tools/places/approach.py) and the sight field it reads (tools/places/sightfield.py)."""
import json
import numpy as np

from tools.places import approach as A
from tools.places import sightfield as SF

M = 70.0


def street(id_, pts, style="street", width=256.0, name=None):
    return {"id": id_, "kind": "street", "style": style, "width": width, "name": name or id_, "points": pts}


def base_ctx(**kw):
    c = {"kind": "city", "file": None, "marker": {"x": 0.0, "y": 0.0}, "arrival": {"x": 0.0, "y": 0.0, "face": [0.0, 500.0]}, "paths": [], "services": [], "people": [],
         "ways_in": [], "place": {}, "road_share": lambda pts: 0.0, "refs": []}
    c.update(kw)
    return c


def designed(**kw):
    w = {"id": "south", "kind": "road", "road": "1", "threshold": [0, 0], "facing_deg": 0, "streets": ["s1"],
         "landmark": "pyramid", "route": [[0, -300 * M], [0, 0]]}
    w.update(kw)
    return {"heart": [0, 100 * M], "landmarks": [{"id": "pyramid", "name": "the pyramid"}], "ways": [w]}


def lamps(every_m, length_m):
    return [{"id": f"l{i}", "kind": "light", "pos": [300.0, i * every_m * M, 0]} for i in range(int(length_m / every_m) + 1)]


def test_a_town_with_no_file_fails_designed_and_a_blank_edge_arrival():
    ctx = base_ctx(marker={"x": 200 * 70.0, "y": 0.0}, paths=[street("s1", [[0, 0], [0, 7000]], style="trodden")])
    got = A.faults("t", ctx, sight=False)
    assert any(g.startswith("A1 designed") for g in got)
    assert any(g.startswith("A2 arrival") and "blank edge" in g for g in got)
    assert any(g.startswith("A3 street") and "trodden" in g for g in got)


def test_a_village_kind_outside_towns_is_not_checked():
    assert A.faults("t", base_ctx(kind="camp"), sight=False) == []


def test_a_designed_way_with_a_lit_painted_street_holds():
    ctx = base_ctx(file=designed(), paths=[street("s1", [[0, 0], [0, 100 * M]])], refs=lamps(20, 100),
                   people=[{"role": "guard", "work": {"pos": [100, 100]}}])
    assert A.faults("t", ctx, sight=False) == []


def test_arrival_facing_away_from_the_street_fails():
    ctx = base_ctx(file=designed(), arrival={"x": 0.0, "y": 0.0, "face": [0.0, -500.0]}, paths=[street("s1", [[0, 0], [0, 100 * M]])], refs=lamps(20, 100),
                   people=[{"role": "guard", "work": {"pos": [100, 100]}}])
    got = A.faults("t", ctx, sight=False)
    assert any("faces 180" in g for g in got)
    got = A.faults("t", dict(ctx, arrival=None), sight=False)
    assert any("no arrival.json" in g for g in got)


def test_dark_stretch_unsigned_service_and_unguarded_gate_fail():
    ctx = base_ctx(file=designed(), paths=[street("s1", [[0, 0], [0, 100 * M]])], refs=lamps(50, 100),
                   services=[{"kind": "trader-blacksmith", "who": "smith", "door_at": [5 * M, 50 * M]}])
    got = A.faults("t", ctx, sight=False)
    assert any(g.startswith("A5 lights") for g in got)
    assert any(g.startswith("A6 signs") for g in got)
    assert any(g.startswith("A7 guards") for g in got)


def test_a_threshold_on_a_wardens_patrol_is_guarded():
    """Skyrim's guards patrol out from inside (Riften alone posts one at its gate): a patrol stop at the threshold,
    at a point or at a placed ref, guards it as a post does."""
    paths = [street("s1", [[0, 0], [0, 100 * M]])]
    by_pos = {"role": "guard", "work": {"space": "Barracks"},
              "routine": [{"kind": "patrol", "at": {"space": "exterior", "pos": [200, 100, 0]}}]}
    by_ref = {"role": "guard", "routine": [{"kind": "patrol", "at": {"space": "exterior", "ref": "stop1"}}]}
    far = {"role": "guard", "routine": [{"kind": "patrol", "at": {"space": "exterior", "pos": [0, 90 * M, 0]}}]}
    for people, refs, ok in (([by_pos], [], True), ([by_ref], [{"id": "stop1", "pos": [100, 0, 0]}], True), ([far], [], False)):
        got = A.faults("t", base_ctx(file=designed(), paths=paths, refs=lamps(20, 100) + refs, people=people), sight=False)
        assert any(g.startswith("A7 guards") for g in got) is not ok


def test_a_raised_walk_meets_the_main_street_width_on_a_deck_as_wide_as_morthals():
    """A walk line drawn narrow on a boardwalk: the deck under it counts, at Morthal's measured 256."""
    paths = [dict(street("s1", [[0, 0], [0, 100 * M]], width=128.0), kind="walkway")]
    guard = [{"role": "guard", "work": {"pos": [100, 100]}}]
    for deck, ok in ((256.0, True), (300.0, True), (160.0, False), (None, False)):
        got = A.faults("t", base_ctx(file=designed(), paths=paths, refs=lamps(20, 100), people=guard,
                                     deck_w={"s1": deck} if deck else {}), sight=False)
        assert any(g.startswith("A3 street") and "128.0 wide" in g for g in got) is not ok


def test_deck_width_reads_the_walked_surface_of_a_real_mesh():
    """deck_width measures the walked run across the line on the pieces' meshes (a 300-wide plank here)."""
    import numpy as np
    from tools.places import shape
    v = np.array([[-2000, -150, 0], [2000, -150, 0], [2000, 150, 0], [-2000, 150, 0]], float)
    shape.register("test/deck300.nif", v, np.array([[0, 1, 2], [0, 2, 3]]))
    refs = [{"id": "d", "model": "test/deck300.nif", "pos": [0, 0, 100], "rot": [0, 0, 0], "scale": 1.0}]
    w = A.deck_width([[-1500, 0], [1500, 0]], refs)
    assert w is not None and 270 <= w <= 330
    assert A.deck_width([[-1500, 5000], [1500, 5000]], refs) is None


def test_broken_streets_and_a_road_left_undesigned_fail():
    f = designed(streets=["s1", "s2"])
    ctx = base_ctx(file=f, paths=[street("s1", [[0, 0], [0, 50 * M]]), street("s2", [[0, 70 * M], [0, 100 * M]])],
                   refs=lamps(20, 100), people=[{"role": "guard", "work": {"pos": [0, 0]}}],
                   ways_in=[{"kind": "road", "road": "9", "at": [90000, 0], "label": "east road"}])
    got = A.faults("t", ctx, sight=False)
    assert any("streets break" in g for g in got)
    assert any(g.startswith("A1 designed") and "road 9" in g for g in got)


def flat_field(wall_at=None):
    F = SF.Field(-1000.0, -30000.0, 70, 1000)
    F.land[:] = 0.0
    if wall_at is not None:
        j = int((wall_at - F.y0) // SF.CELL)
        F.under[:, j] = 0.0
        F.top[:, j] = 900.0
    return F


def test_sight_field_sees_over_open_ground_and_not_through_a_wall():
    eye, target = (0, -20000, 120), (0, 1000, 600)
    assert flat_field().seen(eye, target)
    assert not flat_field(wall_at=-5000).seen(eye, target)


def test_sight_field_sees_under_a_crown():
    F = flat_field()
    j = int((-5000 - F.y0) // SF.CELL)
    F.under[:, j] = 300.0     # a crown from 300 up: a walker's eye at 120 passes under it to a low target
    F.top[:, j] = 900.0
    assert F.seen((0, -20000, 120), (0, 1000, 120))
    assert not F.seen((0, -20000, 120), (0, 1000, 1200))


def test_landmark_hidden_from_every_station_and_inside_fails_a4_but_one_station_is_enough():
    ctx = base_ctx(file=designed(), paths=[street("s1", [[0, 0], [0, 100 * M]])], refs=lamps(20, 100),
                   people=[{"role": "guard", "work": {"pos": [0, 0]}}], field=flat_field(wall_at=-100 * M),
                   landmark_points={"pyramid": [[0, 1000, 600]]})
    assert not any(g.startswith("A4") for g in A.faults("t", ctx, sight=True))   # seen from 60 m and inside
    ctx["field"] = flat_field(wall_at=-10 * M)                                    # a wall at the gate hides it out there
    got = A.faults("t", ctx, sight=True)
    assert any(g.startswith("A4 landmark") and "any station" in g for g in got)
    assert not any("first view inside" in g for g in got)
    ctx["field"] = flat_field(wall_at=20 * M)                                     # a wall inside hides it within
    ctx["landmark_points"] = {"pyramid": [[0, 60 * M, 600]]}
    assert any("first view inside" in g for g in A.faults("t", ctx, sight=True))


def test_an_arrival_by_boat_is_judged_from_where_it_lands():
    f = designed()
    f["ways"][0].update(kind="boat")
    f["ways"][0].pop("route", None)
    ctx = base_ctx(file=f, paths=[street("s1", [[0, 0], [0, 100 * M]])], refs=lamps(20, 100),
                   people=[{"role": "guard", "work": {"pos": [0, 0]}}], field=flat_field(wall_at=-100 * M),
                   landmark_points={"pyramid": [[0, 1000, 600]]})
    assert not any("shorter than its stations" in g for g in A.faults("t", ctx, sight=True))


def test_the_first_view_inside_a_raised_walk_stands_on_its_deck():
    """A walk line carrying its deck's height puts the first view's eye on the deck, over a wall that hides the
    landmark from the ground under it."""
    ctx = base_ctx(file=designed(), refs=lamps(20, 100), people=[{"role": "guard", "work": {"pos": [0, 0]}}],
                   field=flat_field(wall_at=20 * M), landmark_points={"pyramid": [[0, 60 * M, 600]]},
                   paths=[street("s1", [[0, 0], [0, 100 * M]])])
    assert any("first view inside" in g for g in A.faults("t", ctx, sight=True))
    ctx["paths"] = [street("s1", [[0, 0, 1000], [0, 100 * M, 1000]])]
    assert not any("first view inside" in g for g in A.faults("t", ctx, sight=True))


def test_a_glimpse_of_the_landmark_is_not_a_reveal_a_fifth_of_it_is():
    F = flat_field()
    j = int((-5000 - F.y0) // SF.CELL)
    F.under[:, j] = 0.0       # a screen of trunks up to 700: only the landmark's points above it are in sight
    F.top[:, j] = 700.0
    eye = (0, -20000, 120)
    glimpse = [[0, 1000, 2000]] + [[0, 1000, 400]] * 9                # one point of ten over the screen
    assert F.seen_any(eye, glimpse) and F.seen_share(eye, glimpse) < A.SEEN_SHARE
    ctx = base_ctx(file=designed(), paths=[street("s1", [[0, 0], [0, 100 * M]])], refs=lamps(20, 100),
                   people=[{"role": "guard", "work": {"pos": [0, 0]}}], field=flat_field(wall_at=-10 * M),
                   landmark_points={"pyramid": [[0, 60 * M, 3000]] + [[0, 60 * M, 600]] * 9})
    ctx["field"].under[:, int((-10 * M - ctx["field"].y0) // SF.CELL)] = 0.0
    ctx["field"].top[:, int((-10 * M - ctx["field"].y0) // SF.CELL)] = 700.0
    got = A.faults("t", ctx, sight=True)
    assert any(g.startswith("A4 landmark") and "any station" in g and "10% of it is in sight" in g for g in got)
    ctx["landmark_points"] = {"pyramid": [[0, 60 * M, 3000]] * 3 + [[0, 60 * M, 600]] * 7}   # three in ten: a reveal
    assert not any("any station" in g for g in A.faults("t", ctx, sight=True))


def test_first_seen_finds_the_far_sighting():
    F = flat_field()
    route = [[0, 0], [0, -25000]]
    assert SF.first_seen(F, route, [[0, 1000, 600]]) > 20000
    assert np.isclose(SF.length(route), 25000)


def test_an_arrival_outside_the_gate_faces_the_gate():
    ok = base_ctx(file=designed(), arrival={"x": 0.0, "y": -100 * M, "face": [0.0, 0.0]},
                  paths=[street("s1", [[0, 0], [0, 100 * M]])], refs=lamps(20, 100), people=[{"role": "guard", "work": {"pos": [0, 0]}}])
    assert A.faults("t", ok, sight=False) == []
    bad = dict(ok, arrival={"x": 0.0, "y": -100 * M, "face": [5000.0, -100 * M]})
    assert any("faces the gate" in g for g in A.faults("t", bad, sight=False))


def test_music_starting_out_on_the_road_fails_a8_and_at_the_threshold_holds():
    from tools.places import music_cells as MC
    far = [[x, y] for x in (-1, 0) for y in range(-3, 3)]   # cells reaching ~190 m south of the threshold at (0, 0)
    got = A.faults("t", base_ctx(file=designed(), music_cells=far), sight=False)
    assert any(g.startswith("A8 music") for g in got)
    near = MC.from_thresholds(designed())
    assert MC.starts_m(near, designed()["ways"][0]["route"], [0, 0]) <= A.MUSIC_R
    got = A.faults("t", base_ctx(file=designed(), music_cells=near), sight=False)
    assert not any(g.startswith("A8 music") for g in got)
    # the place's own building out on the road: its cell plays the music, and A8 judges the outline's start alone
    route = designed()["ways"][0]["route"]
    out = MC.cell_of(*route[0][:2])
    if list(out) not in near:
        ctx = base_ctx(file=designed(), music_cells=near + [list(out)])
        ctx["refs"] = (ctx.get("refs") or []) + [{"kind": "building", "pos": [route[0][0], route[0][1], 0]}]
        got = A.faults("t", ctx, sight=False)
        assert not any(g.startswith("A8 music") for g in got), got
        ctx["refs"] = ctx["refs"][:-1]   # with no building there, the same cell is music out on the road
        assert any(g.startswith("A8 music") for g in A.faults("t", ctx, sight=False))


def test_music_cells_hold_every_threshold_and_the_middle():
    from tools.places import music_cells as MC
    f = {"heart": [0, 0], "ways": [{"threshold": [-20000, 0]}, {"threshold": [20000, 0]}, {"threshold": [0, 20000]}]}
    c = set(MC.from_thresholds(f))
    assert {MC.cell_of(-20000, 0), MC.cell_of(20000, 0), MC.cell_of(0, 20000), (0, 1)} <= c
    assert (0, -3) not in c


def test_music_cells_add_every_cell_of_the_places_own_buildings_and_doors(tmp_path):
    from tools.places import music_cells as MC
    f = {"heart": [0, 0], "ways": [{"threshold": [-20000, 0]}, {"threshold": [20000, 0]}, {"threshold": [0, 20000]}]}
    (tmp_path / "p/spaces/exterior").mkdir(parents=True)
    (tmp_path / "p/approaches.json").write_text(json.dumps(f))
    rows = [{"kind": "building", "pos": [100, -30000, 0]}, {"kind": "door", "pos": [-60000, 100, 0]},
            {"kind": "tree", "pos": [90000, 90000, 0]}]
    (tmp_path / "p/spaces/exterior/refs.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    cells, src = MC.cells_for("p", tmp_path)
    assert set(MC.from_thresholds(f)) <= set(cells) and {(0, -8), (-15, 0)} <= set(cells)
    assert (21, 21) not in cells and src == "thresholds+buildings"
    (tmp_path / "p/approaches.json").unlink()   # no ways designed yet: its buildings and doors alone
    assert MC.cells_for("p", tmp_path) == ([(-15, 0), (0, -8)], "buildings")


def test_the_check_brings_the_draft_bundle_level_before_reading_the_map(monkeypatch):
    """A committed lamp or move must count at once: the check rebuilds a stale draft bundle before the map."""
    from tools.places import draft_bundle, placemap
    calls = []
    monkeypatch.setattr(placemap, "BUNDLES", A.ROOT / "out" / "bundles")
    monkeypatch.setattr(draft_bundle, "build", lambda pid, places, bundles: calls.append(("bundle", pid)))
    A.level_bundle("x")
    assert calls == [("bundle", "x")]


def test_sight_field_sees_between_a_rock_and_a_crown_over_the_same_square():
    """Two pieces over one square keep their own spans: a line passing over a low rock and under a crown is open."""
    F = flat_field()
    j = int((-5000 - F.y0) // SF.CELL)
    cells = np.arange(F.nx) * F.ny + j
    F.under[:, j], F.top[:, j] = -50.0, 900.0            # the merged span: the quick reject only
    c = np.concatenate([cells, cells])
    u = np.concatenate([np.full(F.nx, -50.0), np.full(F.nx, 300.0)]).astype(np.float32)
    t = np.concatenate([np.full(F.nx, 80.0), np.full(F.nx, 900.0)]).astype(np.float32)
    o = np.argsort(c, kind="stable")
    F.spans = (c[o], u[o], t[o])
    assert F.seen((0, -20000, 120), (0, 1000, 120))       # over the rock (to 80), under the crown (from 300)
    assert not F.seen((0, -20000, 120), (0, 1000, 1200))  # up into the crown


def test_a_guard_posted_at_the_gate_for_part_of_his_day_guards_it():
    """A guard whose day has a work stop at the threshold (his main post elsewhere) is the threshold's guard."""
    far = {"pos": [9000.0, 9000.0]}
    g = {"role": "guard", "work": far, "routine": [{"kind": "work", "start": 9, "hours": 6, "at": {"pos": [100, 100]}}]}
    ctx = base_ctx(file=designed(), paths=[street("s1", [[0, 0], [0, 100 * M]])], refs=lamps(20, 100), people=[g])
    assert not any(x.startswith("A7") for x in A.faults("t", ctx, sight=False))
    ctx["people"] = [{"role": "guard", "work": far}]
    assert any(x.startswith("A7") for x in A.faults("t", ctx, sight=False))


def test_an_arrival_at_the_heart_faces_its_landmark_not_back_down_the_street():
    """A rootworm surfacing at the heart looks at the tree it came to, whatever way the street runs off."""
    f = designed(kind="rootworm", threshold=[0, 100 * M], facing_deg=90)
    f["landmarks"] = [{"id": "pyramid", "name": "the pyramid", "refs": ["tree"]}]
    refs = lamps(20, 100) + [{"id": "tree", "kind": "tree", "pos": [30 * M, 100 * M, 0]}]
    ctx = base_ctx(file=f, paths=[street("s1", [[0, 100 * M], [0, 0]])], refs=refs)
    assert not any("faces 90" in g for g in A.faults("t", ctx, sight=False))
    f["ways"][0]["facing_deg"] = 180      # back down the street, away from the tree
    assert any("faces 180" in g for g in A.faults("t", ctx, sight=False))


def test_a_gate_needs_a_wall_and_a_way_with_no_wall_has_no_stockade():
    stub = {"id": "p.STOCK", "base": "King of the Murkmire.esp:055575", "pos": [300.0, 0.0, 0.0]}
    way = {"id": "south", "name": "the South Way", "threshold": [0.0, 0.0]}
    assert A.gate_faults([way], []) == []
    assert any("stretch of stockade" in f for f in A.gate_faults([way], [stub]))
    gate = dict(way, name="the South Gate")
    assert any("called a gate" in f for f in A.gate_faults([gate], []))
    walled = dict(gate, wall={"left": "the river", "right": "the cliff"})
    assert A.gate_faults([walled], [stub]) == []


def test_a_quest_states_switched_off_ref_stands_in_no_line_and_the_landmark_in_any_state_never_hides_itself(tmp_path, monkeypatch):
    """The dead Hist waiting on its ending is off at the start: it is no blocker. The sick Hist the game starts with
    stands where the landmark's healed Hist stands: it is the landmark, not a blocker of it."""
    import json
    from tools.places import placemap
    d = tmp_path / "p"
    d.mkdir()
    (d / "states.jsonl").write_text(json.dumps({"id": "sick", "default": True, "parents": {"p.DEAD": False, "p.HEALED": False}})
                                    + "\n" + json.dumps({"id": "dead", "parents": {"p.DEAD": True, "p.SICK": False}}) + "\n")
    monkeypatch.setattr(placemap, "PLACES", tmp_path)
    hist = [1.0, 2.0, 3.0]
    refs = [{"id": "p.HIST", "pos": hist, "enable_parent": {"ref": "p.HEALED", "flags": "0"}},
            {"id": "p.DEADHIST", "pos": hist, "enable_parent": {"ref": "p.DEAD", "flags": "0"}},
            {"id": "p.SICKHIST", "pos": hist, "enable_parent": {"ref": "p.SICK", "flags": "0"}},
            {"id": "p.HUT", "pos": [500.0, 0.0, 0.0]}]
    assert {r["id"] for r in A.at_start("p", refs)} == {"p.SICKHIST", "p.HUT"}
    assert A.landmark_own({"landmarks": [{"id": "hist", "refs": ["p.HIST"]}]}, refs) == {"p.HIST", "p.DEADHIST", "p.SICKHIST"}


def test_a_pieces_columns_are_kept_on_disk_and_the_field_is_the_same_warm_or_cold(tmp_path, monkeypatch):
    """2026-12-08: Helstrom's sight field posed its 4,509 pieces again on every check (136 s) and kept each pose for
    the run (1.1 GB). A piece's columns are kept on disk by its model's content, its pose and the code; the field read
    from them is the one posed afresh, to the byte, and no pose is kept for the run."""
    from tools.places import shape
    v = np.array([[0, 0, 0], [300, 0, 0], [300, 300, 0], [0, 300, 0], [0, 0, 400], [300, 0, 400], [300, 300, 400],
                  [0, 300, 400]], float)
    f = np.array([[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6]])
    shape.register("test/box300.nif", v, f)
    monkeypatch.setattr(SF, "COLS_CACHE", tmp_path / "sight")
    monkeypatch.setattr(shape, "REAL", True)   # other test files set it False at import, for the whole run
    monkeypatch.setattr(shape, "_index_key", lambda mk: "k-" + mk.replace("/", "_"))
    # the registered mesh stands in for a converted model: read through posing, then from the kept file
    real_model = shape.model
    monkeypatch.setattr(shape, "model", lambda n, lo=None, hi=None: real_model("test/box300.nif" if n == "test/real300.nif" else n, lo, hi))
    pieces = [{"id": f"p{i}", "model": "test/real300.nif", "m": [[1, 0, 0, 200 * i], [0, 1, 0, 50 * i], [0, 0, 1, 0], [0, 0, 0, 1]]}
              for i in range(3)]
    box = (-500.0, -500.0, 1500.0, 1500.0)
    shape._POSED.clear()
    cold = SF.Field.build(pieces, lambda x, y: 0.0, box)
    assert len(list((tmp_path / "sight").rglob("*.npz"))) == 3 and not shape._POSED
    warm = SF.Field.build(pieces, lambda x, y: 0.0, box)
    for a, b in zip(cold.spans, warm.spans):
        assert np.array_equal(a, b)
    assert np.array_equal(cold.owner, warm.owner) and np.array_equal(cold.top, warm.top)
