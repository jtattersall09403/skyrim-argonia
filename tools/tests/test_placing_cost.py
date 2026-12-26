"""What makes a room cheap to place gives the same answers: the part of a shell near a thing, the proof of what moved alone,
the shapes kept on disk."""
import json

import numpy as np

from tools.places import interiors, shape, use_space
from tools.places.placing import kept, validate


def grid(x0, y0, x1, y1, z, step=20.0):
    out = []
    for x in np.arange(x0, x1, step):
        for y in np.arange(y0, y1, step):
            a, b, c, d = (x, y, z), (x + step, y, z), (x + step, y + step, z), (x, y + step, z)
            out += [(a, b, c), (a, c, d)]
    return np.array(out, float)


def wall(x, y0, y1, z0, z1, step=20.0):
    g = grid(y0, z0, y1, z1, 0.0, step)
    return np.stack([np.full(g.shape[:2], x), g[:, :, 0], g[:, :, 1]], -1)


def register(model, tris):
    shape.register(model, tris.reshape(-1, 3), np.arange(len(tris) * 3).reshape(-1, 3))


def piece(i, model, pos=(0, 0, 0), kind="furniture"):
    M = np.eye(4)
    M[:3, 3] = pos
    return dict(id=i, edid=i, model=model, kind=kind, m=M.tolist(), lo=[0, 0, 0], hi=[1, 1, 1], base=i)


def test_the_part_of_a_shell_near_a_thing_cuts_it_as_the_whole_shell_does(monkeypatch):
    shell = np.concatenate([grid(-1200, -1200, 1200, 1200, 0.0), wall(100, -1200, 1200, 0, 300)])
    register("shell.nif", shell)
    register("block.nif", shape.box_tris([-30, -30, 0], [30, 30, 60]))
    s = shape.posed(piece("s", "shell.nif"))
    assert len(s._mod.cols) >= shape.BIG
    said = []
    for x in (0, 60, 85, 100, 600):
        b = shape.posed(piece("b", "block.nif", (x, 0, 1)))
        near = s.near(b.lo, b.hi)
        whole = s.P[((s.P >= b.lo) & (s.P <= b.hi)).all(1)]
        assert np.array_equal(near.P, whole)
        with monkeypatch.context() as m:
            m.setattr(shape.Posed, "near", lambda self, lo, hi: self)
            full = interiors.shell_cut_depth(s, b)
        assert interiors.shell_cut_depth(s, b) == full
        said.append(full)
    assert max(said) > interiors.BLEED and min(said) == 0.0


def test_only_what_moved_and_what_stands_by_it_is_judged_again(monkeypatch):
    from tools.places import rooms_rest
    from tools.places.placing import scene
    register("block.nif", shape.box_tris([-30, -30, 0], [30, 30, 60]))
    at = {"a": 0.0, "b": 150.0, "c": 2000.0}
    asked = []

    class Room:
        pass

    def after(sc, ops):
        v = Room()
        v.pieces = [piece(i, "block.nif", (x, 0, 0)) for i, x in at.items()]
        return v

    def judge(v, also, only):
        asked.append(set(only))
        return [dict(id=i, rule="cuts", into=None, text=f"{i} {at[i]}") for i in sorted(only)]
    monkeypatch.setattr(scene, "look_of", lambda *a: Room())
    monkeypatch.setattr(rooms_rest, "after", after)
    monkeypatch.setattr(rooms_rest, "judge", judge)
    memo = {}
    validate.judge("p", "r", None, [], set(at), memo)
    at["a"] = 10.0
    got = validate.judge("p", "r", None, [], set(at), memo)
    assert asked == [{"a", "b", "c"}, {"a", "b"}]
    assert got["a"][0]["text"] == "a 10.0" and got["c"][0]["text"] == "c 2000.0"
    del at["a"]
    assert set(validate.judge("p", "r", None, [], set(at), memo)) == {"b", "c"} and asked[-1] == {"b"}
    validate.judge("p", "r", None, [], set(at), memo)
    assert len(asked) == 3                               # nothing moved: nothing is judged


def test_a_kept_shape_goes_by_what_it_was_made_from(monkeypatch, tmp_path):
    from tools.places import draft_bundle
    made = [["a.nif", 1], 1]
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {"X:1": {"model": "a.nif", "edid": "A"}})
    monkeypatch.setattr(shape, "_made_from", lambda m: made and list(made))
    monkeypatch.setattr(shape, "cache_dir", lambda: tmp_path)
    runs = []

    def ask():
        return kept.kept("shape", "X:1", None, ("body.py",), lambda: runs.append(1) or len(runs))
    assert [ask(), ask()] == [1, 1]
    made[0] = ["a.nif", 2]                               # the model changed
    assert [ask(), ask()] == [2, 2]
    made.clear()                                         # nobody can say what it was made from: never kept
    assert [ask(), ask()] == [3, 4]


def test_a_bed_is_judged_the_same_with_the_near_part_of_its_room(monkeypatch):
    shell = np.concatenate([grid(-1200, -1200, 1200, 1200, 0.0), wall(60, -1200, 1200, 0, 300)])
    register("shell.nif", shell)
    register("bed.nif", shape.box_tris([-40, -80, 0], [40, 80, 30]))
    monkeypatch.setattr(use_space, "markers", lambda m: [(0, 0, 30, 0.0, use_space.SLEEP, 15)] if m == "bed.nif" else [])
    for x in (0, 15, 40, -300):
        bed, room = piece("bed", "bed.nif", (x, 0, 0)), piece("room", "shell.nif", kind="building")
        got = use_space.faults(bed, [bed, room])
        with monkeypatch.context() as m:
            m.setattr(shape.Posed, "near", lambda self, lo, hi: self)
            assert use_space.faults(bed, [bed, room]) == got


def test_a_room_done_is_let_go():
    from tools.places import use_space
    from tools.places.placing import rooms, scene
    scene._LOOK["room"] = use_space._FLOOR["room"] = 1
    assert rooms.forget() > 10_000 and not scene._LOOK and not use_space._FLOOR


def test_a_long_table_kept_on_disk_reads_as_the_dict_it_was(tmp_path, monkeypatch):
    from tools.places import cold
    monkeypatch.setattr(cold, "ROOT", tmp_path)
    monkeypatch.setattr(cold, "_on", False)
    whole = {f"Skyrim.esm:{n:06X}": {"n": n, "at": (n, 0.1), "said": "é" * (n % 5)} for n in range(3000, 0, -1)}
    assert cold.opened("t", 1, lambda: whole) is whole          # a program that goes over most of a table holds it whole
    cold.using()
    got = cold.opened("t", 1, lambda: whole)
    assert isinstance(got, cold.Cold) and list(got) == list(whole) and list(got.items()) == list(whole.items()) and dict(got) == whole
    assert got.get("none") is None and "none" not in got and got["Skyrim.esm:00000A"] is got["Skyrim.esm:00000A"]
    assert cold.opened("t", 1, None)["Skyrim.esm:000001"]["at"] == (1, 0.1)          # kept: not made again
    assert len(cold.opened("t", 2, lambda: {"a": 1})) == 1                            # made from something else: made again
    assert not cold.opened("t", 3, dict)


def test_a_room_read_again_with_other_things_in_it_keeps_its_walls(monkeypatch):
    from tools.places.placing import scene, space
    shell = np.concatenate([grid(-3, -3, 3, 3, 0.0, 0.5), wall(3, -3, 3, 0, 2.5, 0.5)])
    chest = shape.box_tris([0, 0, 0], [1, 0.5, 0.5])
    was = space.Space(scene.synthetic(shell, {"chest": chest}))
    again = space.Space(scene.synthetic(shell.copy()), was=was)
    assert again.survey is was.survey and again.fab is was.fab and again.by is was.by and not again.standing and was.standing
    fresh = space.Space(scene.synthetic(shell))
    assert len(fresh.near([2, 2, 0], [3, 3, 1])) == len(again.near([2, 2, 0], [3, 3, 1]))
    assert space.Space(scene.synthetic(shell + 0.01), was=was).survey is not was.survey
    assert space.Space(scene.synthetic(shell, marks={"arrival": [1.0, 0.0, 0.0]}), was=was).survey is not was.survey


def test_code_that_lays_a_room_as_it_did_does_not_make_it_stale(monkeypatch, tmp_path):
    import hashlib
    import json

    from tools.places.placing import rooms
    (tmp_path / "space.py").write_bytes(b"new")
    git = hashlib.sha1(b"blob 3\0new").hexdigest()
    monkeypatch.setattr(rooms, "HERE", tmp_path)
    monkeypatch.setattr(rooms.subprocess, "run", lambda cmd, **k: type("R", (), dict(returncode=0, stdout=b"old " + cmd[-1].encode())))
    (tmp_path / "as_before.json").write_text(json.dumps({"space.py": [git, "blob0"]}))
    assert rooms._code(tmp_path / "space.py") == b"old blob0"
    (tmp_path / "space.py").write_bytes(b"newer")
    assert rooms._code(tmp_path / "space.py") == b"newer" and rooms._code(tmp_path / "gone.py") == b"-"


def test_a_free_bed_is_told_by_the_walls_that_come_near_it():
    register("shell2.nif", np.concatenate([grid(-1200, -1200, 1200, 1200, 0.0), wall(100, -1200, 1200, 0, 300)]))
    register("bed2.nif", shape.box_tris([-40, -80, 0], [40, 80, 30]))

    def said(x, *more):
        ps = [dict(piece("shell", "shell2.nif", kind="building"), edid="Room"), *(dict(piece(f"bed{n}", "bed2.nif", (q, 0, 0)), edid="CommonBed01") for n, q in enumerate((x, *more)))]
        return [(r["id"], r["dist"]) for r in interiors.blocking(ps) if r["rule"] == "free"]
    assert said(50) == [] and [i for i, _ in said(-400)] == ["bed0"] and [i for i, _ in said(50, -400)] == ["bed1"]
    assert said(-400)[0][1] == said(-400, 50)[0][1] == said(-400, -300)[0][1]


def test_a_palace_is_placed_by_a_process_of_its_own_kind_and_a_crash_is_said(tmp_path, monkeypatch):
    import io

    from tools.places.placing import rooms
    for n, area in (("Hut", 40), ("Inn", 350), ("Palace", 1088)):
        (tmp_path / n).mkdir()
        (tmp_path / n / "room.json").write_text(json.dumps({"rooms": [{"area": area / 2}, {"area": area / 2}]}))
    ran = []

    class Run:
        def __init__(self, cmd, **_):
            ran.append(cmd)
            mine = cmd[cmd.index("--rooms") + 1].split(",")
            self.stdout = io.StringIO("Fatal Python error: Segmentation fault\n" if "Palace" in mine else "".join(f"@@ {n} 1.0\n" for n in mine))

        def wait(self):
            return 0
    monkeypatch.setattr(rooms.subprocess, "Popen", Run)
    got = {n: (took, said) for n, took, said in rooms.place_all("thorn", tmp_path, tmp_path, ["Hut", "Palace", "Inn"], set(), None, 2)}
    assert got["Hut"] == got["Inn"] == (1.0, "") and "Segmentation" in got["Palace"][1]
    assert [("--great" in c, "Palace" in c[c.index("--rooms") + 1]) for c in ran].count((True, True)) == 1
    assert not any(("--great" in c) != ("Palace" in c[c.index("--rooms") + 1]) for c in ran)


def test_a_palace_has_more_pieces_than_the_ray_library_has_devices():
    from tools.places.placing.geom import Rays
    t = np.array([[(0, 0, 1), (1, 0, 1), (0, 1, 1)]], float)
    held = [Rays(t) for _ in range(3000)]         # with a device each it crashed before the two thousandth
    assert held[-1].cast([(0.2, 0.2, 0.0)], (0, 0, 1))[0][0] == 1.0


def test_a_form_is_cast_only_once_it_may_fit_and_once_a_turn():
    from tools.places.placing import lay
    from tools.places.placing.body import Body
    board, jar, chest = Body.box("board", 0.5, 0.3, 0.02), Body.box("jar", 0.1, 0.1, 0.2), Body.box("chest", 0.9, 0.5, 0.5)
    g = lay.Ground(board, 0.02, np.inf, board.lo[:2], board.hi[:2])
    big, small = lay.form(chest, 10.0), lay.form(jar, 10.0)
    assert not len(g.free(big)) and "mask" not in vars(big)
    assert len(g.free(small)) and lay.form(jar, 10.0) is small and lay.form(jar, 20.0) is not small
    assert small.mask.shape == tuple(small.n) and small.under[small.mask].max() < 1e-3 and abs(small.over[small.mask].min() - 0.2) < 1e-3


def test_a_measure_is_kept_through_a_change_of_what_it_does_not_use(tmp_path, monkeypatch):
    monkeypatch.setattr(kept, "HERE", tmp_path)
    f = tmp_path / "a.py"
    f.write_text("N = 1\ndef used(): return N\ndef asked(): return used()\ndef other(): return 2\n")
    was = kept._used("a.py", "asked")
    f.write_text("N = 1\ndef used(): return N  # said better\ndef asked(): return used()\ndef other(): return 3\n")
    assert kept._used("a.py", "asked") == was
    f.write_text("N = 4\ndef used(): return N\ndef asked(): return used()\ndef other(): return 3\n")
    assert kept._used("a.py", "asked") != was


def test_a_shell_is_surveyed_once_and_read_back_the_same(tmp_path, monkeypatch):
    from tools.places.placing.body import Body
    from tools.places.placing.survey import Survey
    monkeypatch.setenv("PLACING_CACHE", str(tmp_path))
    room = np.concatenate([grid(0, 0, 4, 4, 0.0, 0.5), grid(0, 0, 4, 4, 3.0, 0.5)[:, ::-1], wall(0, 0, 4, 0, 3, 0.5), wall(4, 0, 4, 0, 3, 0.5)])
    marks = {"arrival": [2.0, 2.0, 0.0]}
    one, first, again = Survey(room, None, marks), Survey.of(room, None, marks), Survey.of(room, None, marks)
    assert len(list((tmp_path / "shell").iterdir())) == 1 and one.surfaces
    for got in (first, again):
        assert vars(got).keys() == vars(one).keys() and got.shape == one.shape and np.array_equal(got.fab.bits, one.fab.bits)
        assert [(s.kind, s.z, s.area) for s in got.surfaces] == [(s.kind, s.z, s.area) for s in one.surfaces]
        assert [(f.id, f.length) for f in got.faces] == [(f.id, f.length) for f in one.faces]
        assert np.array_equal(got.rays.cast([[2, 2, 1.0]], [0, 0, -1.0])[0], one.rays.cast([[2, 2, 1.0]], [0, 0, -1.0])[0])
    monkeypatch.setattr(Survey, "_surfaces", None)          # read back, never made again
    assert Survey.of(room, None, marks).surfaces
    t = grid(1, 1, 2, 2, 0.8, 0.25)
    a, b, c = Body.measure("top", t), Body.where_it_stands("top", t), Body.where_it_stands("top", t)
    assert all(len(x.tops) == 1 and x.tops[0].z == a.tops[0].z and np.array_equal(x.tris, a.tris) and np.array_equal(x.feet, a.feet) for x in (b, c))


def test_a_floors_triangles_about_a_point_are_those_whose_box_holds_it():
    from tools.places.look.room import Floor
    t = np.concatenate([grid(-300, -200, 300, 200, 0.0), grid(-100, -100, 100, 100, 150.0), [[(-900, -900, 5), (900, -900, 5), (0, 900, 5)]]])
    f = Floor(t.reshape(-1, 3), np.arange(3 * len(t)).reshape(-1, 3))
    lo, hi = t.min(1), t.max(1)
    for x, y in [*np.random.default_rng(3).uniform(-320, 320, (60, 2)), (64.0, 64.0), (-128.0, 0.0), (0.0, 0.0), (5000.0, 0.0)]:
        want = np.nonzero((lo[:, 0] <= x) & (x <= hi[:, 0]) & (lo[:, 1] <= y) & (y <= hi[:, 1]))[0]
        assert np.array_equal(f.at(x, y), want)
    assert f.height_below(10.0, 10.0, 20.0) == 5.0 and f.height_below(10.0, 10.0, 160.0) == 150.0


def test_our_convolution_is_scipys_own_number_for_number():
    from scipy.signal import fftconvolve

    from tools.places.placing import shelving
    r = np.random.default_rng(5)
    for a, b in (((60, 41), (17, 9)), ((30, 30), (30, 12)), ((12, 1), (5, 1)), ((9, 14), (1, 6)), ((4, 5), (1, 1))):
        x, y = (r.random(a) > 0.6).astype(np.float32), (r.random(b) > 0.4).astype(np.float32)
        assert np.array_equal(shelving.fftconvolve(x > 0, y.astype(float), mode="valid"), fftconvolve(x > 0, y.astype(float), mode="valid"))
        assert np.array_equal(shelving.fftconvolve(x, y, mode="valid"), fftconvolve(x, y, mode="valid")), (a, b)


def test_a_model_looked_up_is_written_once_beside_what_others_wrote(tmp_path, monkeypatch):
    import json

    from tools.places import shape
    monkeypatch.setattr(shape, "cache_dir", lambda: tmp_path)
    monkeypatch.setattr(shape, "_INDEX", None)
    monkeypatch.setattr(shape, "_LEARNT", {})
    f = tmp_path / "index.json"
    f.write_text(json.dumps({"a.nif": {"key": "1", "from": [["bsa", "x", 1, 2], 12]}}))
    shape._index()
    f.write_text(json.dumps({"b.nif": {"key": "2", "from": [["bsa", "x", 3, 4], 12]}}))       # another run's, meanwhile
    shape._learn("c.nif", {"key": "3", "from": [["loose", "/one/meshes/c.nif", 5, 6], 12]})
    assert set(json.loads(f.read_text())) == {"b.nif"}
    shape._save_index()
    assert set(json.loads(f.read_text())) == {"b.nif", "c.nif"}
    monkeypatch.setattr(shape, "_made_from", lambda m: [["loose", "/two/Meshes/C.nif", 5, 6], 12])
    assert shape._index_key("c.nif") == "3"           # the same file, reached by another folder
    monkeypatch.setattr(shape, "_made_from", lambda m: [["loose", "/two/meshes/c.nif", 5, 7], 12])
    assert shape._index_key("c.nif") is None


def test_what_was_said_of_a_pose_is_said_again_unasked_and_of_another_is_asked(monkeypatch):
    from tools.places.placing import clash
    from tools.places.placing.body import Body, Posed
    monkeypatch.setattr(clash, "MET", {})
    asked, was = [], clash._meets
    monkeypatch.setattr(clash, "_meets", lambda *a: asked.append(1) or was(*a))
    a, b = Body.box("a", 1.0, 1.0, 1.0), Body.box("b", 0.4, 0.4, 0.4)
    first = clash.meets(Posed(a, (0, 0, 0)), Posed(b, (0.5, 0, 0.2)))
    assert first and clash.meets(Posed(a, (0, 0, 0)), Posed(b, (0.5, 0, 0.2))) == first and len(asked) == 1
    clash.meets(Posed(a, (0, 0, 0)), Posed(b, (0.5, 0, 0.2), 30.0)), clash.meets(Posed(a, (0, 0, 0)), Posed(b, (0.5, 0, 0.2)), resting=True)
    assert len(asked) == 3
    b.soft = True
    clash.meets(Posed(a, (0, 0, 0)), Posed(b, (0.5, 0, 0.2)))
    assert len(asked) == 4


def test_a_turned_body_is_as_wide_by_its_outermost_points_as_by_all():
    import math
    from types import SimpleNamespace as N

    from tools.places.placing import lay
    r = np.random.default_rng(3)
    t = r.normal(size=(3000, 3, 3)) * 0.2
    flat = np.stack([np.linspace(0, 1, 60)] * 3, 1).reshape(-1, 3, 3)
    for tris in (t, flat, t[:4]):
        b = N(tris=tris, lo=tris.min((0, 1)), hi=tris.max((0, 1)), _own={})
        P = tris.reshape(-1, 3)
        for yaw in r.random(40) * 360:
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            q = np.column_stack((P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c))
            f = lay.Form(b, yaw)
            assert np.array_equal(f.lo, np.floor(q.min(0) / lay.CELL).astype(int)) and np.array_equal(f.lo + f.n, np.ceil(q.max(0) / lay.CELL).astype(int))
        assert len(b._own["rim"]) <= len(P)
    assert len(lay.rim(N(tris=t, _own={}))) < 200


def test_a_thing_moved_is_drawn_where_it_stands_now():
    from tools.places.placing import gives

    class T:
        piece = dict(layers=[dict(outlines=[[[0, 0], [1, 0], [1, 1], [0, 1]]])])
        pose = [0.0, 0.0, 0.0, 0.0]

        def world(self, p):
            return np.asarray(p, float) + self.pose[:2]
    t = T()
    a = gives._shape(t)
    assert gives._shape(t) is a
    t.pose = [3.0, 0.0, 0.0, 0.0]
    assert gives._shape(t).bounds == (3.0, 0.0, 4.0, 1.0)
