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


def test_what_lies_by_a_walked_line_is_all_that_is_kept():
    rng = np.random.default_rng(3)
    at = rng.uniform(-20, 20, (4000, 1, 3))
    tri = at + rng.uniform(-0.6, 0.6, (4000, 3, 3))
    tri = np.concatenate([tri, [[[-30, -30, 0], [30, -30, 0], [30, 30, 0]]]])      # a floor of one great triangle
    line = {"way": [[-5, -5, 0], [3, 4, 0], [3, 9, 1]], "spot": [[12, 12, 0]]}
    got = validate.near_lines(tri, line)
    kept_ = {t.tobytes() for t in got}
    pts = np.concatenate([np.linspace(a, b, 200) for a, b in zip(line["way"], line["way"][1:])] + [line["spot"]])
    lo, hi = tri.min(1), tri.max(1)
    by = np.hypot(*np.maximum(np.maximum(lo[:, None, :2] - pts[:, :2], pts[:, :2] - hi[:, None, :2]), 0).transpose(2, 0, 1)) < validate.REACHED
    level = (hi[:, None, 2] > pts[:, 2] - validate.UNDER) & (lo[:, None, 2] < pts[:, 2] + validate.OVER)
    assert all(t.tobytes() in kept_ for t in tri[(by & level).any(1)])
    assert len(got) < len(tri) / 10


def test_a_line_is_swept_again_only_when_what_stands_by_it_changes():
    from types import SimpleNamespace
    asked = []

    def whole(tri, lines):
        asked.append(sorted(lines))
        return {k: len(tri) for k in lines}
    nav, swept = SimpleNamespace(direct=whole), {}
    lines = {"west": [[0, 0, 0], [2, 0, 0]], "east": [[20, 0, 0], [22, 0, 0]]}
    room = np.array([[[x, 0, 0], [x + 0.1, 0, 0], [x, 0.1, 0]] for x in (0, 1, 20, 21, 60)], float)

    def run(**things):
        asked.clear()
        stands = {k: SimpleNamespace(at=np.array([x, 0, 0]), yaw=0.0, box=lambda x=x: (np.array([x - 0.3, -0.3, 0]), np.array([x + 0.3, 0.3, 1]))) for k, x in things.items()}
        validate._near_direct(nav, room, stands, swept)
        assert set(nav.direct(np.concatenate([room, *(room[:1] + [x, 0, 0] for x in things.values())]), lines)) == set(lines)
        return list(asked)
    assert run(chair=1.0) == [["east", "west"]]
    assert run(chair=1.0) == []
    assert run() == [["west"]]
    assert run(chair=1.0, table=21.0) == [["east"]]
    assert run(chair=1.1) == [["west"]]                   # moved beside it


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
    assert again.survey is was.survey and again.fab is was.fab and again._cells is was._cells and not again.standing and was.standing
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
