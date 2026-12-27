"""One thing of a built place changed (tools/places/thing.py): what belongs to it goes with it, what it leaves is made good, what is in its new spot
makes way or stops it, and every other row of the place, in the same room and the same street too, is the very row it was."""
import copy
import json
import math
from types import SimpleNamespace as NS

import numpy as np
import pytest

from tools.places import edits, shape, thing as T, xform
from tools.places.placing import asked, moved, run

UNITS = 70.0


def box(x0, y0, z0, x1, y1, z1):
    p = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return p[np.array(f)]


SHAPES = {"house": box(-200, -150, -20, 200, 150, 300), "door": box(-30, -4, 0, 30, 4, 130), "sign": box(-20, -3, 0, 20, 3, 40), "barrel": box(-20, -20, 0, 20, 20, 60),
          "jug": box(-6, -6, 0, 6, 6, 14), "table": box(-50, -30, 0, 50, 30, 50), "chair": box(-14, -14, 0, 14, 14, 40), "bush": box(-20, -20, -5, 20, 20, 60), "bed": box(-40, -80, 0, 40, 80, 35)}


@pytest.fixture(autouse=True)
def shapes(monkeypatch):
    monkeypatch.setattr(shape, "REAL", False)
    shape._REG.update({k + ".nif": np.asarray(v, float) for k, v in SHAPES.items()})
    shape._MODEL.clear()
    shape._POSED.clear()
    monkeypatch.setattr("tools.places.use_space.markers", lambda m: [(0, 0, 0, 0, 1)] if str(m).startswith("chair") else [])
    monkeypatch.setattr("tools.places.use_space.SIT", 1)
    monkeypatch.setattr(T, "world_refs", lambda sc: sc.world_refs)
    yield
    for k in SHAPES:
        shape._REG.pop(k + ".nif", None)
    shape._MODEL.clear()
    shape._POSED.clear()


def ref(i, what, x, y, z=0.0, kind=None, yaw=0.0, **more):
    kind = kind or {"house": "building", "door": "door", "sign": "static", "bush": "plant", "table": "furniture", "chair": "furniture", "bed": "furniture"}.get(what, "clutter")
    return {"id": i, "base": f"S:{what}", "kind": kind, "pos": [x, y, z], "rot": [0.0, 0.0, yaw], "scale": 1.0, "layer": "place", "flags": [], "seat": {"mode": "free"}, **more}


class Fake:
    """A place's scene over boxes, on flat ground."""
    def __init__(self, files, space="exterior", world=()):
        self.place_id, self.space, self.files, self.world_refs, self.world = "town", space, edits.canonical(files), list(world), []
        self.refs = {r["id"]: copy.deepcopy(r) for r in self.files["spaces"][space]["refs"]}
        self.pieces = [p for p in map(self.piece, self.refs.values()) if p]
        self.by_id, self.bases, self.info = {p["id"]: p for p in self.pieces}, {}, {}
        self.ground = NS(height=lambda x, y: 0.0, floor=0.0)

    def piece(self, r):
        w = r["base"].split(":")[1]
        return {"id": r["id"], "kind": r["kind"], "edid": w, "model": w + ".nif", "m": xform.matrix(r["pos"], r["rot"], r["scale"]), "seat": r.get("seat"), "door": r.get("door")} if w in SHAPES else None

    def resolve(self, name):
        got = [p for p in self.pieces if p["id"].endswith(name)]
        if not got:
            raise KeyError(f"no thing named {name!r}")
        return {"pieces": got}


def street():
    """Two houses of a street, 14 m apart, a door, a sign and a barrel at the first, one of each at the second, somebody who works at the first's door."""
    def house(n, x):
        return [ref(f"town.{n}", "house", x, 0, kit={"section": f"House {n}"}), ref(f"town.{n}door", "door", x, -154, door={"to_space": f"In{n}", "to_ref": f"town.{n}in", "to_pos": [0, 0, 0], "to_rot": [0, 0, 0], "arrival": [x, -230, 0]}),
                ref(f"town.{n}sign", "sign", x + 80, -153, 180), ref(f"town.{n}barrel", "barrel", x + 150, -185, layout="lane"), ref(f"town.{n}jug", "jug", x + 150, -185, 60, layout="lane"),
                ref(f"town.{n}jugL", "none", x + 150, -185, 80, kind="light", seat={"mode": "on", "on": f"town.{n}jug"})]
    def inside(n, x):
        return {"space": {"space": f"In{n}"}, "refs": [ref(f"town.{n}in", "door", 0, 0, door={"to_space": "exterior", "to_ref": f"town.{n}door", "to_pos": [float(x), -230.0, 0.0], "to_rot": [0, 0, 3.0]})]}
    person = lambda i, x: {"id": i, "name": i, "role": "resident", "work": {"space": "exterior", "pos": [x, -260, 0]}, "routine": [{"start": 8, "at": {"space": "exterior", "pos": [x, -260, 0], "facing": 90}}]}  # noqa: E731
    return {"place": {"place_id": "town"}, "spaces": {"exterior": {"space": None, "refs": [*house("A", 0), *house("B", 1000), ref("town.lone", "barrel", 0, 2100, layout="yard"), ref("town.reeds", "bush", 60, 2000)]}, "InA": inside("A", 0), "InB": inside("B", 1000)},
            "clear": [{"base": "W:oak", "pos": [50, 20, 0], "by": "draft", "why": "inside a placed footprint", "ref": "w1"}, {"base": "W:oak", "pos": [1000, 0, 0], "by": "draft", "why": "inside a placed footprint", "ref": "w2"}],
            "paint": [{"id": "paint.0001", "under": "town.Abarrel", "texture": "S:dirt", "polygon": [[140, -200], [170, -200], [170, -170]]}, {"id": "paint.0002", "under": "town.Bbarrel", "texture": "S:dirt", "polygon": [[1140, -200], [1170, -200], [1170, -170]]}],
            "people": [person("anna", 0), person("bert", 1000)], "paths": [], "land": []}


OAKS = [{"id": "w1", "base": "W:oak", "kind": "tree", "pos": [50, 20, 0]}, {"id": "w2", "base": "W:oak", "kind": "tree", "pos": [1000, 0, 0]}, {"id": "w3", "base": "W:oak", "kind": "tree", "pos": [-60, 2050, 0]}, {"id": "w4", "base": "W:oak", "kind": "tree", "pos": [3000, 0, 0]}]


def changed(was, now) -> dict:
    """{file: the rows that are not what they were}, each row of each file compared whole."""
    out = {}
    def told(name, a, b, key=lambda r: r["id"]):
        a, b = {key(r): json.dumps(r, sort_keys=True) for r in a}, {key(r): json.dumps(r, sort_keys=True) for r in b}
        if got := {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}:
            out[name] = got
    was, now = edits.canonical(was), edits.canonical(now)
    for s in was["spaces"].keys() | now["spaces"].keys():
        told(s, was["spaces"][s]["refs"], now["spaces"][s]["refs"])
    for f in ("paint", "people", "paths"):
        told(f, was.get(f) or [], now.get(f) or [])
    told("clear", was["clear"], now["clear"], lambda r: r["ref"])
    return out


def after(files, c):
    ops = [{**o, "n": n, "stroke": 1, "at": "t"} for n, o in enumerate(c.ops)]
    out = edits.apply(files, ops)
    back = edits.apply(out, edits.invert(ops))
    assert changed(files, back) == {}         # and it can all be taken back
    return out


def test_a_house_moved_in_its_street_takes_what_is_its_own_and_nothing_else_moves():
    files = street()
    sc = Fake(files, world=OAKS)
    w = T.Whole(sc, T.named(sc, "House A"))
    assert {i.removeprefix("town.") for i in w.ids} == {"A", "Adoor", "Asign", "Abarrel", "Ajug", "AjugL"}
    c = T.move(sc, w, [0, 2000], None, 90, "he asked")
    now = after(files, c)
    assert changed(files, now) == {
        "exterior": {"town.A", "town.Adoor", "town.Asign", "town.Abarrel", "town.Ajug", "town.AjugL", "town.lone", "town.reeds"},       # its own; the lone barrel aside, the reeds out
        "InA": {"town.Ain"}, "paint": {"paint.0001"} | {r["id"] for r in now["paint"]} - {"paint.0002"}, "people": {"anna"},
        "clear": {"w1", "w3"}}          # the old spot grows again, the new one is cleared
    rows = {r["id"]: r for r in now["spaces"]["exterior"]["refs"]}
    assert "town.reeds" not in rows and rows["town.A"]["pos"][:2] == [0, 2000]
    d = rows["town.Adoor"]
    assert d["pos"][:2] == pytest.approx([-154, 2000], abs=.01) and d["door"]["arrival"][:2] == pytest.approx([-230, 2000], abs=.01)        # turned clockwise about its middle
    way_out = now["spaces"]["InA"]["refs"][0]["door"]
    assert way_out["to_pos"][:2] == pytest.approx([-230, 2000], abs=.1) and way_out["to_rot"][2] == pytest.approx((3.0 + math.pi / 2) % (2 * math.pi), abs=1e-3)
    anna = next(p for p in now["people"] if p["id"] == "anna")
    assert anna["work"]["pos"][:2] == pytest.approx([-260, 2000], abs=.2) and anna["routine"][0]["at"]["facing"] == 180
    lone = rows["town.lone"]["pos"]
    assert math.dist(lone[:2], [0, 2100]) < T.FAR and not (abs(lone[0]) < 150 and abs(lone[1] - 2000) < 200)
    assert [r["pos"][:2] for r in now["clear"] if r["ref"] == "w3"] == [[-60, 2050]]


def test_a_house_is_not_put_into_another_or_onto_a_way_or_a_door():
    sc = Fake(street(), world=OAKS)
    with pytest.raises(T.No, match="town.B"):
        T.move(sc, T.Whole(sc, ["town.A"]), [900, 0], None, 0, "x")
    with pytest.raises(T.No, match="door"):
        T.move(sc, T.Whole(sc, ["town.A"]), [1000, -420], None, 0, "x")
    files = street()
    files["paths"] = [{"id": "town.way", "kind": "path", "width": 128, "points": [[-600, 2000], [600, 2000]]}]
    sc = Fake(files)
    with pytest.raises(T.No, match="town.way"):
        T.move(sc, T.Whole(sc, ["town.A"]), [0, 2000], None, 0, "x")


def test_a_house_taken_away_asks_for_its_rooms_and_its_people():
    files = street()
    sc = Fake(files, world=OAKS)
    w = T.Whole(sc, ["town.A"])
    with pytest.raises(T.No, match="InA"):
        T.remove(sc, w, "x", rooms=False)
    c, gone = T.remove(sc, w, "x", rooms=True)
    now = after(files, c)
    assert gone == ["InA"] and changed(files, now) == {"exterior": set(w.ids), "paint": {"paint.0001"}, "clear": {"w1"}}
    files["people"][0]["bed"] = {"space": "InA", "ref": "x"}
    sc = Fake(files)
    with pytest.raises(T.No, match="anna"):
        T.remove(sc, T.Whole(sc, ["town.A"]), "x", rooms=True)


def test_another_barrel_stands_where_it_was_asked():
    files = street()
    sc = Fake(files, world=OAKS)
    c = T.add(sc, T.Whole(sc, ["town.Abarrel"]), None, [3000, 10], 0, 1.0, "x")
    now = after(files, c)
    new = changed(files, now)
    assert new["clear"] == {"w4"} and len(new["exterior"]) == 3 and new.keys() == {"clear", "exterior"}


def room():
    """A full room: a table with a jug on it and a chair drawn up, a second table with its own, a bed, a barrel."""
    rows = [ref("LAYT1", "table", 0, 0), ref("LAYJ1", "jug", 10, 0, 50), ref("LAYC1", "chair", 0, -50), ref("LAYT2", "table", 300, 0), ref("LAYJ2", "jug", 310, 0, 50), ref("LAYC2", "chair", 300, -50),
            ref("LAYB", "bed", 0, 250), ref("LAYK", "barrel", 150, 0)]
    return {"place": {"place_id": "town"}, "spaces": {"exterior": {"space": None, "refs": []}, "Inn": {"space": {"space": "Inn"}, "refs": rows}}, "clear": [], "paths": [], "people": [], "land": []}


@pytest.fixture
def judged(monkeypatch):
    from tools.places import rooms_rest

    def then(sc, ops):
        return Fake(edits.apply(sc.files, [{**o, "n": n, "stroke": 1, "at": "t"} for n, o in enumerate(ops)]), "Inn")

    def judge(sc):
        s = [(p["id"], shape.posed(p)) for p in sc.pieces]
        return [{"id": a, "rule": "through", "into": b, "text": f"{a} is in {b}"} for n, (a, x) in enumerate(s) for b, y in s[n + 1:] if (got := shape.overlap(x, y, 4.0)) and got["depth"] > 4]
    monkeypatch.setattr(rooms_rest, "after", then)
    monkeypatch.setattr(rooms_rest, "judge", judge)
    monkeypatch.setattr(rooms_rest, "added", lambda sc, ops: [f for f in judge(then(sc, ops)) if f not in judge(sc)])
    monkeypatch.setattr(rooms_rest, "_key", lambda f: f["text"])
    monkeypatch.setattr("tools.places.look.capture.shell", lambda p: False)
    monkeypatch.setattr(moved, "world", lambda p: (SHAPES[p["edid"]].reshape(-1, 3) @ np.asarray(p["m"])[:3, :3].T + np.asarray(p["m"])[:3, 3]).reshape(-1, 3, 3))


def test_a_table_moved_in_a_full_room_takes_its_jug_and_its_chair_and_nothing_else(judged):
    files = room()
    sc = Fake(files, "Inn")
    w = T.Whole(sc, ["LAYT1"])
    assert set(w.ids) == {"LAYT1", "LAYJ1", "LAYC1"}
    now = after(files, T.move(sc, w, None, [0, 100], 0, "x"))
    assert changed(files, now) == {"Inn": {"LAYT1", "LAYJ1", "LAYC1"}}
    rows = {r["id"]: r["pos"] for r in now["spaces"]["Inn"]["refs"]}
    assert rows["LAYT1"] == [0, 100, 0] and rows["LAYJ1"] == [10, 100, 50]


def test_a_table_asked_for_where_a_barrel_stands_goes_to_the_nearest_free_place(judged):
    files = room()
    sc = Fake(files, "Inn")
    c = T.move(sc, T.Whole(sc, ["LAYT1"]), None, [110, 0], 0, "x")
    now = after(files, c)
    assert changed(files, now) == {"Inn": {"LAYT1", "LAYJ1", "LAYC1"}} and any("left no room" in s for s in c.said)       # the barrel keeps its place
    assert math.dist(next(r for r in now["spaces"]["Inn"]["refs"] if r["id"] == "LAYT1")["pos"][:2], [110, 0]) < 210


def test_a_way_moved_takes_its_verge_and_its_walkers_and_no_other_way():
    files = street()
    old = [[-3000, 0, 0], [-3000, 500, 0], [-3000, 1000, 0], [-3000, 1500, 0]]
    files["paths"] = [{"id": "town.lane", "kind": "path", "width": 128, "points": old}, {"id": "town.other", "kind": "path", "width": 128, "points": [[-5000, 0, 0], [-5000, 900, 0]]}]
    files["spaces"]["exterior"]["refs"] += [ref("town.v1", "barrel", -2900, 500, layout="lane"), ref("town.v2", "barrel", -2900, 1450, layout="lane"), ref("town.o1", "barrel", -4900, 500, layout="lane"), ref("town.f", "bush", -2600, 700)]
    files["people"].append({"id": "carl", "name": "carl", "role": "guard", "routine": [{"start": 8, "at": {"space": "exterior", "pos": [-3000, 750, 0]}}]})
    files["clear"] += [{"base": "W:oak", "pos": [-3000, 700, 0], "by": "draft", "why": "street", "ref": "w5"}]
    sc = Fake(files, world=[*OAKS, {"id": "w5", "base": "W:oak", "kind": "tree", "pos": [-3000, 700, 0]}, {"id": "w6", "base": "W:oak", "kind": "tree", "pos": [-2650, 600, 0]}])
    line = [[-3000, 0], [-2600, 500], [-2600, 900], [-3000, 1200], [-3000, 1500]]
    c = T.way(sc, "move", "lane", line, None, None, "dirt", [], [], "x")
    now = after(files, c)
    got = changed(files, now)
    assert got["paths"] == {"town.lane"} and got["people"] == {"carl"} and got["clear"] == {"w5", "w6"}
    assert {"town.v1", "town.f"} <= got["exterior"] <= {"town.v1", "town.v2", "town.f"} and got.keys() == {"paths", "people", "clear", "exterior"}
    c = T.way(Fake(files), "remove", "lane", None, None, None, "", [], [], "x")
    assert changed(files, after(files, c))["exterior"] == {"town.v1", "town.v2"}


def test_a_ways_end_stays_at_its_door():
    files = street()
    files["paths"] = [{"id": "town.lane", "kind": "path", "width": 128, "from": "town.Adoor", "points": [[0, -230, 0], [0, -900, 0]]}]
    with pytest.raises(T.No, match="town.Adoor"):
        T.way(Fake(files), "move", "lane", [[500, -600], [0, -900]], None, None, "", [], [], "x")


def test_somebody_who_serves_the_place_is_not_taken_away_and_a_spot_moves_whole(monkeypatch):
    files = street()
    files["people"][1]["services"] = [{"kind": "smith"}]
    monkeypatch.setattr(T, "scene", lambda place, r: Fake(files))
    c = T.person("town", "move", "anna", "exterior", [0, -500], 45, "x")
    now = after(files, c)
    assert changed(files, now) == {"people": {"anna"}}
    a = next(p for p in now["people"] if p["id"] == "anna")
    assert a["work"]["pos"][:2] == [0, -500] == a["routine"][0]["at"]["pos"][:2] and a["routine"][0]["at"]["facing"] == 135
    with pytest.raises(T.No, match="stands there"):
        T.person("town", "move", "anna", "exterior", [1150, -185], 0, "x")
    with pytest.raises(T.No, match="smith"):
        T.person("town", "remove", "bert", "exterior", None, 0, "x")


# ---- a list's rows edited ------------------------------------------------------------------------------------------------

def test_only_the_rows_of_a_list_that_an_edit_says_are_placed_and_what_stands_is_what_they_stand_by():
    from tools.places.layout import ref_id
    things = [{"id": "table", "stands": {}, "takes": ["middle"]}, {"id": "table~0", "on": "table", "laid": [0, 0, 1, 0]}, {"id": "bench-1", "at": {"of": "table", "side": "+y"}}, {"id": "bench-2", "stands": {"like": {"table": 4}}}, {"id": "new", "stands": {}}]
    stand = {ref_id("Inn", i) for i in ("table", "table~0", "bench-1", "bench-2", "old")}
    got, gone, lost = run.alone(things, {"new", "bench-1", "old"}, "Inn", stand)
    t = ref_id("Inn", "table")
    assert [q["id"] for q in got] == ["bench-1", "new"] and got[0]["at"]["of"] == t and got[0]["takes"] == ["middle"]
    assert gone == {ref_id("Inn", "bench-1"), ref_id("Inn", "old")} and lost == {"old"}
    got, gone, _ = run.alone(things, {"table~"}, "Inn", stand)          # what lies on it, and not the table
    assert [(q["id"], q["on"]) for q in got] == [("table~0", t)] and gone == {ref_id("Inn", "table~0")}
    got, gone, _ = run.alone(things, {"bench"}, "Inn", stand)
    assert {q["id"] for q in got} == {"bench-1", "bench-2"} and got[1]["stands"]["like"] == {t: 4}
    got, gone, _ = run.alone(things, {"table"}, "Inn", stand, lies_on=lambda i: [f"x.{ref_id('Inn', 'bench-2')}"] if i == t else ())
    assert {q["id"] for q in got} == {"table", "table~0", "bench-2"} and ref_id("Inn", "bench-1") not in gone


def town(root, **spaces):
    base = root / "newworld/places/town"
    for n, rows in spaces.items():
        (base / "spaces" / n).mkdir(parents=True, exist_ok=True)
        (base / "spaces" / n / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (root / "newworld/built/places").mkdir(parents=True, exist_ok=True)
    (root / "newworld/built/places/town.json").write_text("{}")
    return base


def test_what_an_edit_of_some_things_writes_of_the_rest_of_their_room_is_put_back(tmp_path):
    a, b = {"id": "LAY1", "layout": "A", "pos": [1]}, {"id": "LAY2", "layout": "A", "pos": [1]}
    base = town(tmp_path, A=[a, b])
    with asked.alone("town", ["A"], root=tmp_path, ids=lambda: {"LAY1"}):
        town(tmp_path, A=[dict(a, pos=[2]), {"id": "LAY1L", "pos": [2]}, dict(b, pos=[3]), {"id": "LAY9", "pos": [4]}])
    assert (base / "spaces/A/refs.jsonl").read_text() == json.dumps(b) + "\n" or {r["id"]: r["pos"] for r in map(json.loads, (base / "spaces/A/refs.jsonl").read_text().splitlines())} == {"LAY1": [2], "LAY1L": [2], "LAY2": [1]}


def test_any_command_over_a_built_place_writes_only_what_its_call_says(tmp_path, capsys):
    a, b = {"id": "town.a", "pos": [1]}, {"id": "town.b", "pos": [1]}
    base = town(tmp_path, exterior=[a, b], A=[{"id": "q", "pos": [1]}])
    was = (base / "spaces/exterior/refs.jsonl").read_bytes()

    def tool():
        town(tmp_path, exterior=[dict(a, pos=[2]), dict(b, pos=[2])], A=[{"id": "q", "pos": [2]}])
    with pytest.raises(SystemExit), asked.guarded(["rest", "town", "--set"], tmp_path):
        tool()
    assert (base / "spaces/exterior/refs.jsonl").read_bytes() == was and "town.a" in capsys.readouterr().out
    with pytest.raises(SystemExit), asked.guarded(["rest", "town", "--only", "town.a", "--rooms", "A"], tmp_path):
        tool()
    assert [r["pos"] for r in map(json.loads, (base / "spaces/exterior/refs.jsonl").read_text().splitlines())] == [[2], [1]]
    assert json.loads((base / "spaces/A/refs.jsonl").read_text())["pos"] == [2]
    (base / "spaces/exterior/refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (a, b)))
    with asked.guarded(["idles", "town", "--labour", "town.a", "7", "farm", "reed"], tmp_path):      # one new thing of a person it says, wherever the file's order puts it
        town(tmp_path, exterior=[{"id": "town.LABOUR1", "pos": [3], "for": "town.a"}, a, b])
    assert len((base / "spaces/exterior/refs.jsonl").read_text().splitlines()) == 3
    town(tmp_path, exterior=[a, b])
    with asked.guarded(["rest", "town", "--set", "--asked", 'he said "seat the whole town again"'], tmp_path):
        tool()
    assert [r["pos"] for r in map(json.loads, (base / "spaces/exterior/refs.jsonl").read_text().splitlines())] == [[2], [2]]


def test_a_whole_room_is_laid_anew_only_on_his_quoted_words(monkeypatch):
    assert asked.takes_whole(["A", "B"], {"A"}, "a cure of the tool") == ["A"]
    assert asked.takes_whole(["A", "B"], {"A"}, 'the owner: "please redo the inn whole"') == [] == asked.takes_whole(["A"], {"A"}, "", first=["A"])
    monkeypatch.setenv(asked.THINGS, "a,b")
    assert asked.takes_whole(["A"], {"A"}, "") == []


def test_after_a_hand_moved_a_house_the_ground_follows_it():
    files = street()
    was = copy.deepcopy(edits.canonical(files))
    house = next(r for r in files["spaces"]["exterior"]["refs"] if r["id"] == "town.A")
    house["pos"] = [0.0, 2000.0, 0.0]
    c = T.followed(Fake(files, world=OAKS), was["spaces"]["exterior"]["refs"], was["clear"], "his edits")
    assert changed(files, after(files, c)) == {"clear": {"w1", "w3"}}
    files["clear"] = [r for r in files["clear"] if r["ref"] != "w1"]          # he brought that one back himself: nothing is left to follow but the new spot
    again = T.followed(Fake(files, world=OAKS), was["spaces"]["exterior"]["refs"], was["clear"], "his edits")
    assert changed(files, after(files, again)) == {"clear": {"w3"}}
    still = copy.deepcopy(was)
    assert T.followed(Fake(still, world=OAKS), was["spaces"]["exterior"]["refs"], was["clear"], "x").ops == []


def test_a_studio_save_brings_the_ground_after_it_before_it_is_built(monkeypatch, tmp_path):
    from tools.places import built, finalise
    monkeypatch.setattr(built, "record", lambda *a: {"parts": {}})
    names = [n for n, _ in finalise.build_plan(tmp_path, "town", "his edits")]
    assert names.index("seat") < names.index("follow") < names.index("build")
    monkeypatch.setattr(built, "record", lambda *a: None)
    assert "follow" not in [n for n, _ in finalise.build_plan(tmp_path, "town", "x")]


def terrace():
    """A paved terrace two metres and more over the ground, an awning over part of it, a bench with a jug on it, and the ground beside."""
    rows = [ref("T.TERRACE", "house", 0, 0, -120), ref("T.AWNING", "house", 0, 0, 340), ref("T.BENCH", "table", -100, 0, 180), ref("T.JUG", "jug", -90, 0, 230)]
    return {"place": {"place_id": "town"}, "spaces": {"exterior": {"space": None, "refs": rows}}, "clear": [], "paths": [], "people": [], "land": []}


def test_what_stands_under_an_awning_goes_along_its_paving_and_never_off_its_edge_unsaid():
    files = terrace()
    sc = Fake(files)
    w = T.Whole(sc, ["T.BENCH"])
    c = T.move(sc, w, None, [60, 0], 0, "x")
    at = {r["id"]: r["pos"] for r in after(files, c)["spaces"]["exterior"]["refs"]}
    assert at["T.BENCH"] == [-40, 0, 180] and at["T.JUG"] == [-30, 0, 230]            # the awning over it is nothing it stood on
    with pytest.raises(T.No, match="over an edge"):
        T.move(sc, w, None, [1200, 0], 0, "x")
    at = {r["id"]: r["pos"] for r in after(files, T.move(sc, w, None, [1200, 0, -180], 0, "x"))["spaces"]["exterior"]["refs"]}
    assert at["T.BENCH"] == [1100, 0, 0]                                            # the height was said: that is where it is wanted


def test_a_chair_in_a_room_with_a_storey_over_it_stays_on_its_own_floor(judged, monkeypatch):
    files = room()
    files["spaces"]["Inn"]["refs"].append(ref("SHELL", "house", 0, 0))
    slab = lambda z: [[[-500, -500, z], [500, -500, z], [500, 500, z]], [[-500, -500, z], [500, 500, z], [-500, 500, z]]]  # noqa: E731
    monkeypatch.setattr("tools.places.look.capture.shell", lambda p: p["id"] == "SHELL")
    one = moved.world
    monkeypatch.setattr(moved, "world", lambda p: np.array([*slab(0), *slab(230), *slab(470)], float) if p["id"] == "SHELL" else one(p))
    sc = Fake(files, "Inn")
    sc.ground = NS(height=lambda x, y: 230.0 if x > 150 else 0.0, floor=0.0)         # the storey over part of it
    w = T.Whole(sc, ["LAYK"])
    assert T.height(w, T.Turned([150, 0], [0, 40], 0), None) == 0.0
    assert w.floor(150, 0, 12, but=w.ids) == 0.0 and w.floor(150, 0, 240, but=w.ids) == 230.0


def test_what_is_laid_on_a_barrel_leaves_the_barrel_under_it():
    for z, gone in ((60.5, []), (30.0, ["LAYK"])):
        files = room()
        files["spaces"]["Inn"]["refs"].append(ref("new", "jug", 150, 0, z))
        sc = Fake(files, "Inn")
        w = T.Whole(sc, ["new"])
        assert T.in_the_way(sc, w, {"new": {}}, w.print)["loose"] == gone


def test_a_thing_nobody_knows_is_said_and_nothing_breaks(monkeypatch, capsys):
    monkeypatch.setattr(T, "scene", lambda place, room: Fake(street()))
    for what in ("", "nosuch"):
        assert T.main(["town", "what", what]) == 1
    out = capsys.readouterr().out
    assert "say which thing" in out and "nosuch" in out
