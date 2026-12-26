"""A room made new from a kit: an empty copy of a source cell (its header, none of its refs) entered by an added door
(place-rooms, A room made new; place-kit-rooms)."""
import json
import math
from types import SimpleNamespace

import pytest

from tools.places import build, check, draft_bundle
from tools.places.draft import adds, interiors, io

EMPTY = {"empty": True}
SRC_ROWS = [{"id": "s:000001", "kind": "static", "base": "hall", "pos": [0, 0, 0]},
            {"id": "s:000002", "kind": "light", "base": "torch", "pos": [64, 0, 128]},
            {"id": "s:000003", "kind": "door", "base": "gate", "pos": [-200, 0, 0],
             "door": {"to_space": "exterior", "to_ref": "w:1"}}]


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    cell = tmp_path / "src.s" / "spaces" / "Hall"
    cell.mkdir(parents=True)
    (cell / "refs.jsonl").write_text("\n".join(json.dumps(r) for r in SRC_ROWS))
    monkeypatch.setattr(io, "BUNDLES", tmp_path)
    interiors._cut_ids.cache_clear()
    yield tmp_path
    interiors._cut_ids.cache_clear()


def test_an_empty_copy_keeps_the_header_and_no_refs(bundle):
    assert interiors.kept("s/Hall", None, EMPTY) == frozenset()
    assert not any(build.in_cut(EMPTY, r["pos"]) for r in SRC_ROWS)
    ours = [{"id": "p.a", "base": "kit", "kind": "static", "pos": [0, 0, 0]}]
    got = draft_bundle.copy_space({"copy_of": "s/Hall", "cut": EMPTY}, ours, bundle / "src.p")
    assert [r["id"] for r in got] == ["p.a"]


def _src():
    sp = SimpleNamespace(refs=[dict(r) for r in SRC_ROWS], meta={"name": "Loreisian"})
    return SimpleNamespace(spaces={"Hall": sp}, bases={})


def _ground():
    return SimpleNamespace(height=lambda x, y: 10.0)


def test_a_room_whose_only_door_is_added_is_paired_both_ways(bundle):
    outer = {"id": "p.out", "base": "gate", "kind": "door", "pos": [1000.0, 2000.0, 10.0], "rot": [0.0, 0.0, 0.0]}
    inner = {"id": "p.in", "base": "gate", "kind": "furniture", "pos": [0.0, 0.0, 96.0],
             "rot": [0.0, 0.0, math.pi / 2]}
    spec = {"copy_of": "s/Hall", "space": "NewRuin", "cut": EMPTY, "door": "k1", "arrival": [1000.0, 1850.0]}
    row = {"key": "k1", "space": "NewRuin", "arrival": [128.0, 0.0, 96.0]}
    added = {"p.in": ("NewRuin", inner, row), "k1": ("NewRuin", inner, row)}
    sid, info, refs = adds.room("p", outer, spec, _src(), {}, set(), _ground(), added=added)
    assert sid == "NewRuin" and info["cut"] == EMPTY and info["door_in"] == "p.in" and info["room"] is None
    assert refs == []                                     # nothing of the source cell: not even its own way out
    assert outer["door"]["to_space"] == "NewRuin" and outer["door"]["to_ref"] == "p.in"
    assert outer["door"]["to_rot"] == [0.0, 0.0, round(math.pi / 2, 5)]   # facing into the room
    assert outer["door"]["to_pos"] == [128.0, 0.0, 96.0] and outer["door"]["arrival"] == [1000.0, 1850.0, 10.0]
    assert inner["door"] == {"to_space": "exterior", "to_ref": "p.out", "to_pos": [1000.0, 1850.0, 10.0],
                             "to_rot": [0.0, 0.0, 3.14159], "flags": "0"}   # facing the yard, away from the door
    assert inner["kind"] == "door" and "persistent" in inner["flags"] and "persistent" in outer["flags"]


def test_a_made_new_room_needs_an_added_door(bundle):
    outer = {"id": "p.out", "base": "gate", "kind": "door", "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0]}
    with pytest.raises(ValueError, match="added door"):
        adds.room("p", outer, {"copy_of": "s/Hall", "space": "R", "cut": EMPTY, "arrival": [0, -100]},
                  _src(), {}, set(), _ground(), added={})
    inner = {"id": "p.in", "base": "gate", "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0]}
    with pytest.raises(ValueError, match="not in the room"):
        adds.room("p", outer, {"copy_of": "s/Hall", "space": "R", "cut": EMPTY, "door": "p.in", "arrival": [0, -100]},
                  _src(), {}, set(), _ground(), added={"p.in": ("Other", inner, {})})


def test_the_rooms_and_doors_checks_pass_on_a_made_new_room(bundle, tmp_path, monkeypatch):
    pdir = tmp_path / "place"
    (pdir / "spaces" / "NewRuin").mkdir(parents=True)
    (pdir / "spaces" / "NewRuin" / "refs.jsonl").write_text("")
    (pdir / "spaces" / "NewRuin" / "space.json").write_text(json.dumps({"cut": EMPTY}))
    plan = {"refs": [{"fk": "P:000010", "id": "p.out", "space": "exterior", "kind": "door"},
                     {"fk": "P:000011", "id": "p.in", "space": "NewRuin", "kind": "door"}],
            "interiors": [{"space": "NewRuin", "copy": {"plugin": "s.esp", "cell": "s:000100"}, "copy_of": "s/Hall"}]}
    dump = {"refs": [{"fk": "P:000010", "space": "exterior", "pos": [0, 0, 0], "persistent": True,
                      "door": {"to_ref": "P:000011", "to_pos": [128, 0, 96]}},
                     {"fk": "P:000011", "space": "NewRuin", "pos": [0, 0, 96], "persistent": True,
                      "door": {"to_ref": "P:000010", "to_pos": [0, -150, 0]}}], "actors": [], "npcs": []}
    ctx = {"plan": plan, "dump": dump, "navs": {}, "place_dir": str(pdir), "room_refs": {"s/Hall": SRC_ROWS}}
    assert check.check_rooms(ctx) == []
    monkeypatch.setattr(check, "nav_index", lambda ctx: SimpleNamespace(at=lambda space, p: 1))
    assert check.check_doors(ctx) == []
    dump["refs"][1]["door"]["to_ref"] = "P:000099"
    assert any("does not lead back" in b for b in check.check_doors(ctx))


def test_a_made_new_rooms_floor_is_its_laid_pieces():
    """The look tools judge a room made new on its own pieces' floor, never on its source cell's navmesh."""
    import numpy as np
    from tools.places import shape
    from tools.places.look import room
    v = np.array([[0, 0, 0], [256, 0, 0], [256, 256, 0], [0, 256, 0]], float)
    shape.register("test/kitfloor.nif", v, np.array([[0, 1, 2], [0, 2, 3]]))
    m = np.eye(4)
    m[:3, 3] = [1000.0, 0.0, 96.0]
    f = room.pieces_floor([{"id": "a", "kind": "static", "model": "test/kitfloor.nif", "m": m.tolist()}])
    assert f.height(1128.0, 128.0) == pytest.approx(96.0, abs=1.0)
    assert f.height(500.0, 128.0) is None


def test_a_kit_shells_floor_is_its_lowest_floor_never_its_roof():
    """A kit room is one shell holding floor, walls and roof: its floor is the floor, never the roof walked over it
    (the roof put every view of a kit room over the building, drawn black)."""
    import numpy as np
    from tools.places import shape
    from tools.places.look import room
    v, t = _quads([[[0, 0, 0], [512, 0, 0], [512, 512, 0], [0, 512, 0]],
                   [[0, 0, 400], [512, 0, 400], [512, 512, 400], [0, 512, 400]]])
    shape.register("test/kitshell.nif", v, t)
    f = room.pieces_floor([{"id": "s", "kind": "static", "model": "test/kitshell.nif", "m": np.eye(4).tolist()}])
    assert f.floor == pytest.approx(0.0, abs=1.0)
    assert f.height(256.0, 256.0) == pytest.approx(0.0, abs=1.0)


def _quads(qs):
    import numpy as np
    V, T = [], []
    for q in qs:
        b = len(V)
        V += q
        T += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
    return np.asarray(V, float), np.asarray(T)


def _solid(hx, hy, h):
    """A closed box (a jar, a bed) whose faces all turn outward, as a modelled thing's skin does."""
    import numpy as np
    x, y = (-hx, hx), (-hy, hy)
    qs = [[(x[0], y[0], 0), (x[1], y[0], 0), (x[1], y[1], 0), (x[0], y[1], 0)],
          [(x[0], y[0], h), (x[1], y[0], h), (x[1], y[1], h), (x[0], y[1], h)],
          [(x[0], y[0], 0), (x[1], y[0], 0), (x[1], y[0], h), (x[0], y[0], h)],
          [(x[0], y[1], 0), (x[1], y[1], 0), (x[1], y[1], h), (x[0], y[1], h)],
          [(x[0], y[0], 0), (x[0], y[1], 0), (x[0], y[1], h), (x[0], y[0], h)],
          [(x[1], y[0], 0), (x[1], y[1], 0), (x[1], y[1], h), (x[1], y[0], h)]]
    out = []
    for q in qs:
        a, b, c = (np.asarray(v, float) for v in q[:3])
        if np.dot(np.cross(b - a, c - a), np.mean(q, axis=0) - (0, 0, h / 2)) < 0:
            q = q[::-1]
        out.append(q)
    return _quads(out)


def test_a_thing_in_a_kit_hall_bleeds_only_into_its_real_walls_and_floor():
    """A jar standing in a hall's open middle is no bleeder (the hall's box holds it, its walls do not); pushed
    into a wall it is."""
    import numpy as np
    from tools.places import interiors, shape
    s, h, t = 256.0, 320.0, 96.0
    walls = []
    for x0 in (-s - t, s):     # two thick side walls along Y, each face turned out of the solid
        x1 = x0 + t
        walls += [[(x0, -s, h), (x0, s, h), (x0, s, 0), (x0, -s, 0)], [(x1, -s, 0), (x1, s, 0), (x1, s, h), (x1, -s, h)],
                  [(x0, -s, h), (x1, -s, h), (x1, s, h), (x0, s, h)]]
    floor = [[(-s - t, -s, 0), (s + t, -s, 0), (s + t, s, 0), (-s - t, s, 0)]]
    vault = [[(-s, -s, h), (-s, s, h), (s, s, h), (s, -s, h)]]    # faces down, into the room
    shape.register("test/khall.nif", *_quads(floor + walls + vault))
    shape.register("test/kjar.nif", *_solid(20, 20, 60))
    eye = np.eye(4)

    def piece(i, model, kind, x, lo, hi):
        m = eye.copy()
        m[0, 3] = x
        return {"id": i, "model": model, "kind": kind, "m": m.tolist(), "lo": lo, "hi": hi, "edid": i}
    hall = piece("hall", "test/khall.nif", "static", 0.0, [-s - t, -s, 0], [s + t, s, h])
    assert interiors.bleeders([hall, piece("jar", "test/kjar.nif", "clutter", 0.0, [-20, -20, 0], [20, 20, 60])]) == []
    got = interiors.bleeders([hall, piece("jar", "test/kjar.nif", "clutter", 260.0, [-20, -20, 0], [20, 20, 60])])
    assert [(b["id"], b["into"]) for b in got] == [("jar", "hall")]


def test_a_stair_with_risers_over_the_climb_is_walked_as_a_ramp(monkeypatch):
    """Eight treads of 48 rise each (over the agent's 32 climb) along the piece's +X, turned 90 (so along +Y in the
    room): one ramp strip from the lowest tread to the highest, facing up; a flat landing gets none."""
    import numpy as np
    from tools.places import build
    from tools.places.draft import io
    monkeypatch.setattr(io, "catalogue_bases", lambda keys, path=None: {"stair": {"edid": "AYLDIntLrgHallStairs01"},
                                                                        "flat": {"edid": "AYLDIntLrgHall01"}})
    treads = []
    for k in range(8):
        x0, x1, z = -256 + 64 * k, -192 + 64 * k, 48.0 * k
        treads += [[(x0, -200, z), (x1, -200, z), (x1, 200, z)], [(x0, -200, z), (x1, 200, z), (x0, 200, z)]]
    local = np.asarray(treads, float)

    def coll(r):
        rz = r["rot"][2]
        c, s = np.cos(-rz), np.sin(-rz)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        z = local if r["base"] == "stair" else local * [1, 1, 0]
        return z @ R.T + np.asarray(r["pos"], float)
    rows = [{"base": "stair", "kind": "static", "pos": [1000.0, 0.0, 0.0], "rot": [0.0, 0.0, np.pi / 2]},
            {"base": "flat", "kind": "static", "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0]}]
    got = build.stair_ramps(rows, coll)
    assert len(got) >= 2
    n = np.cross(got[:, 1] - got[:, 0], got[:, 2] - got[:, 0])
    assert (n[:, 2] > 0).all()                                     # wound to face up
    P = got.reshape(-1, 3)
    assert abs(P[:, 2].min() - 0.0) < 1 and abs(P[:, 2].max() - 336.0) < 1   # tread to tread
    assert np.ptp(P[:, 1]) > 400 and np.ptp(P[:, 0]) < 400          # runs along +Y in the room
    steep = np.degrees(np.arctan2(np.ptp(P[:, 2]), np.ptp(P[:, 1])))
    assert steep < 45


def test_a_made_new_rooms_mesh_keeps_only_what_its_way_in_reaches():
    from tools.places import build
    V = [[0, 0, 100], [100, 0, 100], [0, 100, 100], [0, 0, -200], [100, 0, -200], [0, 100, -200]]
    T = [[0, 1, 2], [3, 4, 5]]                    # a floor at 100 and the ground plane's remnant under it
    v, t = build.reached_only(V, T, [[20, 20, 110]])
    assert len(t) == 1 and all(p[2] == 100 for p in v)


def test_a_moved_doors_spur_starts_at_its_new_arrival():
    street = {"id": "p.street", "kind": "path", "points": [[0, 0], [1000, 0]]}
    st = SimpleNamespace(place_id="p", files={"paths": [street]})
    door = {"id": "p.DOOR", "door": {"arrival": [100.0, 300.0, 0.0]}}
    adds.spurs(st, [door], log=lambda m: None)
    door["door"]["arrival"] = [600.0, 300.0, 0.0]
    adds.spurs(st, [door], log=lambda m: None)
    spur = next(p for p in st.files["paths"] if p["id"] == "p.path.add.DOOR")
    assert spur["points"][0] == [600.0, 300.0]


def test_an_eye_in_a_room_that_sees_the_void_fails():
    import numpy as np
    from tools.places.look import capture
    ids = np.full((10, 10), 100, np.int64)
    ids[6:, :] = capture.NOTHING                   # the lower part of the frame shows nothing
    table = [("hall", None)]
    s = capture.score(ids, table, 100, set(), None, {}, ground_needed=False, backdrop={"hall"}, eye_in_room=True)
    assert s["capture"] == "failed" and "void" in s["why"]
    ids[6:, :] = 100
    assert capture.score(ids, table, 100, set(), None, {}, ground_needed=False, backdrop={"hall"},
                         eye_in_room=True)["capture"] == "good"


def test_a_hall_down_a_stair_is_one_walk_only_with_its_ramp(tmp_path, monkeypatch):
    """The recipe's walk on a small fixture, no world: a lower hall, a stair of eight 40-unit risers (over the 32
    climb), an upper hall. Meshed as the build meshes a room, it is two islands; with the stair walked as a ramp it is
    one from the lower hall's far end to the upper's, and the reach-only rule drops a remnant no way in reaches."""
    import numpy as np
    from tools.navmesh.__main__ import NAV_BIN
    from tools.places import build, kit
    from tools.places.draft import io
    if not NAV_BIN.exists():
        pytest.skip("needs the built ArgoniaNav")
    monkeypatch.setattr(io, "catalogue_bases", lambda keys, path=None: {"stair": {"edid": "AYLDIntLrgHallStairs01"}})

    def quad(x0, x1, z, y0=-200.0, y1=200.0):
        return [[(x0, y0, z), (x1, y0, z), (x1, y1, z)], [(x0, y0, z), (x1, y1, z), (x0, y1, z)]]
    treads = sum((quad(64 * k, 64 * k + 64, 40.0 * k) for k in range(9)), [])
    risers = sum(([[(64 * k, -200, 40.0 * (k - 1)), (64 * k, 200, 40.0 * k), (64 * k, -200, 40.0 * k)],
                   [(64 * k, -200, 40.0 * (k - 1)), (64 * k, 200, 40.0 * (k - 1)), (64 * k, 200, 40.0 * k)]]
                  for k in range(1, 9)), [])
    stair_local = np.asarray(treads + risers, float) - [288.0, 0, 0]      # the piece's origin mid-run
    halls = np.asarray(quad(-512, 0, 0) + quad(576, 1088, 320) + quad(3000, 3200, 0), float)   # the last: a remnant
    row = {"base": "stair", "kind": "static", "pos": [288.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0]}
    stair = stair_local + row["pos"]
    ramp = build.stair_ramps([row], lambda r: stair)
    assert len(ramp)
    ends = [[-400.0, 0.0, 0.0], [1000.0, 0.0, 320.0]]

    def one(tris):
        V, T = build._recast_refs(np.concatenate(tris), tmp_path, "fixture", ground=False)
        comp = kit._components(T)
        Va = np.asarray(V, float)
        under = []
        for p in ends:
            near = min(range(len(T)), key=lambda i: np.linalg.norm(Va[T[i]].mean(0) - p))
            under.append(comp[near])
        return V, T, len(set(under)) == 1
    assert not one([halls, stair])[2]                  # the risers cut the walk
    V, T, joined = one([halls, stair, ramp])
    assert joined                                     # the ramp joins the halls
    v2, t2 = build.reached_only(V, T, ends)
    assert len(kit.islands(v2, t2)) == 1 and len(t2) < len(T)   # the remnant at x 3000 is gone


def test_a_room_walks_side_look_into_its_own_wall_is_a_wall_not_a_failure():
    from tools.places.look import playwalk
    ev = {"near": {"edid": "AYLDIntLrgHallDeadEnd02", "kind": "static", "share": 0.9, "dist": 60.0}}
    assert playwalk.classify("left", "at a hall", ev, inside=True)["verdict"] == "wall"
    assert playwalk.classify("left", "at a hall", ev, inside=False)["verdict"] == "failed"


def test_a_bed_under_a_thatch_domes_curve_is_in_its_air_and_one_through_it_bleeds():
    """A carried hut's shell is a dome curving down to its floor round the whole room: a bed under the curve near the
    edge stands in the room's air, never in the shell; a bed pushed out through the dome is in it."""
    import numpy as np
    from tools.places import interiors, shape
    R, rings, segs = 400.0, 12, 32
    V = [(0.0, 0.0, R)]
    for a in range(1, rings + 1):
        el = np.pi / 2 * (1 - a / rings)          # from the crown down to the floor
        for k in range(segs):
            az = 2 * np.pi * k / segs
            V.append((R * np.cos(el) * np.cos(az), R * np.cos(el) * np.sin(az), R * np.sin(el)))
    T = []
    for k in range(segs):                         # wound to face into the dome (its inside is the room)
        T.append((0, 1 + (k + 1) % segs, 1 + k))
    for a in range(rings - 1):
        for k in range(segs):
            p, q = 1 + a * segs + k, 1 + a * segs + (k + 1) % segs
            T += [(p, q, q + segs), (p, q + segs, p + segs)]
    base = len(V)
    V += [(-R, -R, 0.0), (R, -R, 0.0), (R, R, 0.0), (-R, R, 0.0)]
    T += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    Va, Ta = np.asarray(V, float), np.asarray(T)
    n = np.cross(Va[Ta[:, 1]] - Va[Ta[:, 0]], Va[Ta[:, 2]] - Va[Ta[:, 0]])
    c = Va[Ta].mean(1)
    assert (np.einsum("ij,ij->i", n[:segs * rings], c[:segs * rings]) < 0).all()   # the dome faces inward
    shape.register("test/dome.nif", Va, Ta)
    shape.register("test/bed.nif", *_solid(90, 50, 60))

    def piece(i, model, kind, x, lo, hi):
        m = np.eye(4)
        m[0, 3] = x
        return {"id": i, "model": model, "kind": kind, "m": m.tolist(), "lo": lo, "hi": hi, "edid": i}
    dome = piece("dome", "test/dome.nif", "static", 0.0, [-R, -R, 0], [R, R, R])
    assert interiors.bleeders([dome, piece("bed", "test/bed.nif", "furniture", 250.0, [-90, -50, 0], [90, 50, 60])]) == []
    got = interiors.bleeders([dome, piece("bed", "test/bed.nif", "furniture", 390.0, [-90, -50, 0], [90, 50, 60])])
    assert [(b["id"], b["into"]) for b in got] == [("bed", "dome")]


def test_a_bed_free_under_a_low_sloping_roof_is_clean_wherever_it_stands():
    """Helstrom's huts: a bed standing free under the low side of a sloping roof, with a loft face over its head, is no
    bleeder wherever it is moved; the roof's eave brought down through the bed is."""
    import numpy as np
    from tools.places import interiors, shape
    # the hut's shell: a floor, a lean-to roof from 300 high at x -400 down to 90 at x +400, a loft board at 75 over x 300..400
    shell = [[(-400, -300, 0), (400, -300, 0), (400, 300, 0), (-400, 300, 0)],
             [(-400, -300, 300), (-400, 300, 300), (400, 300, 90), (400, -300, 90)],
             [(300, -300, 75), (400, -300, 75), (400, 300, 75), (300, 300, 75)]]
    shape.register("test/leanto.nif", *_quads(shell))
    shape.register("test/bed2.nif", *_solid(90, 50, 60))

    def piece(i, model, kind, x, z, lo, hi):
        m = np.eye(4)
        m[0, 3], m[2, 3] = x, z
        return {"id": i, "model": model, "kind": kind, "m": m.tolist(), "lo": lo, "hi": hi, "edid": i}
    hut = piece("hut", "test/leanto.nif", "static", 0.0, 0.0, [-400, -300, 0], [400, 300, 300])
    for x in (-150.0, 0.0, 120.0, 180.0):          # free on the floor under the slope: never in the shell
        assert interiors.bleeders([hut, piece("bed", "test/bed2.nif", "furniture", x, 0.0, [-90, -50, 0], [90, 50, 60])]) == []
    got = interiors.bleeders([hut, piece("bed", "test/bed2.nif", "furniture", 300.0, 30.0, [-90, -50, 0], [90, 50, 60])])
    assert [(b["id"], b["into"]) for b in got] == [("bed", "hut")]   # raised into the loft board: the board cuts it


def test_a_kit_hall_is_the_rooms_shell_and_never_a_blocker():
    import numpy as np
    from tools.places.look import capture
    m = np.eye(4).tolist()
    hall = {"kind": "static", "model": "x.nif", "m": m, "lo": [-192, -256, -8], "hi": [320, 256, 320]}
    jar = {"kind": "static", "model": "y.nif", "m": m, "lo": [-20, -20, 0], "hi": [20, 20, 60]}
    plinth = {"kind": "static", "model": "z.nif", "m": m, "lo": [-150, -150, 0], "hi": [150, 150, 40]}
    assert capture.shell(hall) and not capture.shell(jar) and not capture.shell(plinth)


def test_a_low_shell_piece_of_the_kits_is_judged_by_its_own_faces_not_the_room_between():
    """A vault's piers are one model, too low to read as a hall: named as the kit's fabric, what stands between them is
    free, and what stands in one is cut."""
    import numpy as np
    from tools.places import interiors, shape
    one, t = _solid(20, 20, 100)
    spots = [(x, y, 0) for x in (-180, 180) for y in (-180, 180)]
    shape.register("test/kpiers.nif", np.concatenate([one + np.array(q) for q in spots]),
                   np.concatenate([t + i * len(one) for i in range(4)]))
    shape.register("test/kcounter.nif", *_solid(20, 20, 60))

    def piece(i, model, kind, x, y, lo, hi):
        m = np.eye(4)
        m[:2, 3] = x, y
        return {"id": i, "model": model, "kind": kind, "m": m.tolist(), "lo": lo, "hi": hi, "edid": i}
    piers = piece("piers", "test/kpiers.nif", "static", 0, 0, [-200, -200, 0], [200, 200, 100])
    at = lambda x, y: [piers, piece("counter", "test/kcounter.nif", "furniture", x, y, [-20, -20, 0], [20, 20, 60])]   # noqa: E731
    assert interiors.bleeders(at(0, 0), fabric={"piers"}) == []
    assert [b["into"] for b in interiors.bleeders(at(160, 160), fabric={"piers"})] == ["piers"]


def test_a_stair_that_winds_round_a_well_gets_no_straight_ramp(monkeypatch):
    """Coldbrine's shaft stair goes round its pool: a straight ramp from its lowest tread to its highest walked people
    over the open water."""
    import numpy as np

    from tools.places import build
    from tools.places.draft import io
    monkeypatch.setattr(io, "catalogue_bases", lambda keys, path=None: {"wound": {"edid": "MineStair"}})
    ring = []
    for k in range(48):
        a, b = 2 * np.pi * k / 48, 2 * np.pi * (k + 1) / 48
        p = [(r * np.cos(t), r * np.sin(t), 12.0 * k) for t in (a, b) for r in (600.0, 760.0)]
        ring += [[p[0], p[1], p[3]], [p[0], p[3], p[2]]]
    row = {"base": "wound", "kind": "static", "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0]}
    assert len(build.stair_ramps([row], lambda r: np.asarray(ring, float))) == 0
