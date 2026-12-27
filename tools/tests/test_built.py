"""What is built stays built (tools/places/built.py, built_edit.py): a place's made parts are used as they are whatever the code, its
declared version, a record elsewhere or the world would now make of them; an edit makes only the parts it is asked for and those it
touches; and a made part altered on the disk fails the check. The maker here is a small one that says in every row it makes which code
made it, so a part made again by a newer code shows."""
import base64
import json
import struct
import subprocess
from types import SimpleNamespace as NS

import pytest

from tools.places import build as B, built as T, built_edit as E, outdoor

CELL = 4096
_IDS: dict = {}


def fk(name: str) -> str:
    return f"{B.PLUGIN}:{_IDS.setdefault(name, 0x800 + len(_IDS)):06X}"


def record_of(name: str) -> str:
    return base64.b64encode(b"NAVM" + bytes(8) + struct.pack("<I", int(fk(name)[-6:], 16)) + bytes(8)).decode()


def rows(text) -> list:
    return T.rows_in(text)


class Ids:
    def __init__(self):
        self.ids = {}

    def save(self):
        pass


class Maker:
    """What today's code makes of a place's files: `by` is the code, its version, the world and every table it reads, in one."""
    by = "the first code"
    trouble: list = []

    def plan(self, pid, files, mesh=lambda rooms: set(rooms)):
        refs, interiors, navm, rooms = [], [], [], {}
        for f, text in sorted(files.items()):
            if not f.endswith("refs.jsonl"):
                continue
            space = f.split("/")[1]
            for r in rows(text):
                refs.append({**r, "fk": fk(f"{pid}.{r['id']}"), "space": space, "by": self.by, "seen": None,
                             "cell": [r["pos"][0] // CELL, r["pos"][1] // CELL] if space == "exterior" else None})
            if space != "exterior":
                interiors.append({"space": space, "fk": fk(f"{pid}.cell.{space}"), "by": self.by})
                rooms[space] = T.sha(text)
        for s in sorted(mesh(rooms)):
            navm.append({"space": s, "record": record_of(f"{pid}.nav.{s}"), "doors": [], "of": rooms[s], "by": self.by})
        people = [{"fk": fk(f"{pid}.{p['id']}"), "edid": p["id"], "person": p["id"], "job": p["job"], "by": self.by} for p in json.loads(files["@people"])["people"]]
        stock = [{"fk": fk(f"{pid}.chest"), "gold": len(files["@stock"]), "by": self.by}]
        cells = {tuple(r["cell"]) for r in refs if r["cell"]}
        plan = {"refs": refs, "interiors": interiors, "own": [], "clear": [], "boats": [], "shrines": [], "notes": [], "travel_waiting": [],
                "land": [{"x": x, "y": y, "heights": {"deltas": files["land.jsonl"].decode(), "offset": 0}, "by": self.by} for x, y in sorted(cells)],
                "cells": [{"x": x, "y": y, "cell": fk(f"w{x},{y}")} for x, y in sorted(cells)],
                "navmesh": {"navm": navm, "masters": ["Skyrim.esm"]}, "people": {"npcs": people}, "stock": {"containers": stock},
                "world": {"asked": sorted(map(list, cells))}, "place": pid, "stats": {"by": self.by}}
        return {**plan, "_rooms": rooms, "_ids": Ids()}


@pytest.fixture
def town(tmp_path, monkeypatch):
    """A town built once: an inn and a shop, a dressed street, a wall and a well outside, two people, a chest."""
    monkeypatch.setenv("ARGONIA_BUILT", str(tmp_path / "store"))
    places = tmp_path / "newworld/places"
    t = NS(places=places, maker=Maker(), meshed=[], home=places / "town", extra={"@people": b"", "@stock": b"[1]"})

    def ref(i, x, **more):
        return {"id": i, "base": "S:1", "kind": "static", "pos": [x, 2000, 0], "rot": [0, 0, 0], **more}
    for space, rs in {"exterior": [ref("wall", 2000), ref("well", 3 * CELL + 2000), ref("stall", 2100, layout="market"), ref("barrel", 5 * CELL + 2000, layout="lane")],
                      "inn": [ref("bed", 1), ref("table", 2)], "shop": [ref("counter", 1)]}.items():
        (t.home / "spaces" / space).mkdir(parents=True)
        (t.home / "spaces" / space / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rs))
    (t.home / "land.jsonl").write_text("")
    t.extra["@people"] = json.dumps({"people": [{"id": "town.ANNA", "job": "innkeeper"}, {"id": "town.BRAM", "job": "smith"}]}).encode()

    def own_files(pid, at=places):
        return {str(p.relative_to(at / pid)): p.read_bytes() for p in sorted((at / pid).rglob("*.jsonl"))} | t.extra
    t.files = own_files
    monkeypatch.setattr(T, "own_files", own_files)
    monkeypatch.setattr(T, "own_lines", lambda pid, at: {})
    monkeypatch.setattr(T, "model_folders", lambda at=None: [])
    monkeypatch.setattr(T, "send", lambda: 0)
    monkeypatch.setattr(T, "send_models", lambda at=None: 0)
    monkeypatch.setattr(T, "derived", lambda: tmp_path / "derived")
    monkeypatch.setattr(B, "OUT", tmp_path / "out")
    (tmp_path / "out/tmp").mkdir(parents=True)

    def was(pid, rec, at):
        p = t.maker.plan(pid, T.files_of(rec), lambda rooms: set())
        return {"plan": E.clean(p), "rooms": p["_rooms"], "ids": {}, "problems": []}

    def plan_place(pid, pdir, out, mesh, plan_only=False):
        B.PROBLEMS.extend(t.maker.trouble)
        return t.maker.plan(pid, own_files(pid), mesh)

    def again(pid, cells, plans, at, work):
        t.meshed.append(sorted(cells))
        got = {c: {"space": "exterior", "cell": list(c), "record": record_of(f"mesh{c}"), "doors": [], "by": t.maker.by} for c in cells}
        return {pid: got}, []
    monkeypatch.setattr(E, "as_it_was", was)
    monkeypatch.setattr(B, "plan_place", plan_place)
    monkeypatch.setattr(outdoor, "again", again)
    monkeypatch.setattr(outdoor, "boxes_of", lambda plan, refs: [(*r["pos"][:2], *r["pos"][:2]) for r in refs])
    monkeypatch.setattr(outdoor, "neighbours", lambda *a: {})
    monkeypatch.setattr(B, "world_facts", lambda cells, tmp: {"by_cell": {}})
    from tools.places import variant
    monkeypatch.setattr(variant, "game_places", lambda at=None: ["town"])
    first = E.clean(t.maker.plan("town", own_files("town")))
    first["navmesh"]["navm"] += [{"space": "exterior", "cell": [x, 0], "record": record_of(f"mesh{(x, 0)}"), "doors": [], "by": t.maker.by} for x in range(7)]
    T.accept("town", first, [], "built the first time", places)

    def move(space, i, **to):
        f = t.home / "spaces" / space / "refs.jsonl"
        f.write_text("".join(json.dumps({**r, **to} if r["id"] == i else r) + "\n" for r in rows(f.read_bytes())))
    t.move = move
    t.parts = lambda: dict(T.record("town", places)["parts"])

    def edit(*named, **k):
        before = t.parts()
        rc = E.edit("town", list(named), "asked for", places=places, **k)
        now = t.parts()
        return rc, sorted(p for p in before.keys() | now.keys() if before.get(p) != now.get(p))
    t.edit = edit
    t.maker.by = "another code, another version, a moved world and a changed table"      # everything a key once read has moved
    return t


ALL = {"room:inn", "room:shop", "street:market", "street:lane", "outside:0,0", "outside:3,0", "ground:0,0", "mesh:inn", "mesh:shop", "mesh:0,0",
       "person:ANNA", "person:BRAM", "stock", "place"}


def test_nothing_built_is_made_again_whatever_moved_round_it(town, tmp_path):
    was = town.parts()
    assert ALL <= was.keys()
    assert T.check(["town"], town.places) == [] and T.unbuilt("town", town.places) == []
    plan = json.loads(T.lay("town", tmp_path / "out", town.places).read_text())
    assert {r["by"] for r in plan["refs"]} == {"the first code"}
    assert town.edit("--none")[1] == [] and town.parts() == was and town.meshed == []


@pytest.mark.parametrize("space, thing, part, more", [
    ("inn", "bed", "room:inn", ["mesh:inn"]),
    ("exterior", "stall", "street:market", ["mesh:0,0"]),
    ("exterior", "well", "outside:3,0", ["mesh:3,0"]),
])
def test_an_edit_makes_its_own_part_and_the_mesh_it_touches(town, space, thing, part, more):
    town.move(space, thing, rot=[0, 0, 1])
    assert T.unbuilt("town", town.places) == [("outside" if part.startswith("outside") else part, thing)]
    assert town.edit(part) == (0, sorted([part, *more]))
    made = T.plan_of("town", town.places)
    assert {r["id"]: r["by"] for r in made["refs"] if r["by"] != "the first code"} == {thing: town.maker.by}
    assert T.check(["town"], town.places) == []


def test_a_person_the_stock_and_the_ground_are_each_edited_alone(town):
    town.extra["@people"] = town.extra["@people"].replace(b"smith", b"baker")
    assert town.edit("person:BRAM") == (0, ["person:BRAM"])
    town.extra["@stock"] = b"[1, 2]"
    assert town.edit("stock") == (0, ["stock"])
    (town.home / "land.jsonl").write_text('{"id": "a dip"}\n')
    rc, moved = town.edit("ground")
    assert rc == 0 and {p.split(":")[0] for p in moved} == {"ground", "mesh"} and "mesh:inn" not in moved


def test_an_edit_that_leaves_out_what_the_files_say_is_refused(town, capsys):
    town.move("inn", "bed", rot=[0, 0, 1])
    town.move("shop", "counter", rot=[0, 0, 1])
    assert town.edit("room:inn") == (1, [])
    assert "room:shop" in capsys.readouterr().out
    assert town.edit("room:inn", "room:shop")[0] == 0


def test_a_part_is_made_again_whole_only_when_someone_asks(town, capsys):
    assert town.edit("room:inn") == (0, []) and "nothing to edit" in capsys.readouterr().out
    assert T.main(["edit", "town", "room:inn", "--again", "--why", "the tool is better now"]) == 1 and "when he asked" in capsys.readouterr().out
    assert town.edit("room:inn", again=True) == (0, ["mesh:inn", "room:inn"])
    assert town.edit("room:cellar", again=True)[0] == 1


def test_a_change_that_brings_a_problem_is_not_built(town, capsys):
    town.move("inn", "bed", rot=[0, 0, 1])
    town.maker.trouble = ["the bed stands in the wall"]
    assert town.edit("room:inn") == (1, []) and "the bed stands in the wall" in capsys.readouterr().out
    assert town.edit("room:inn", keep_going=True)[0] == 0


def test_every_edit_stands_with_its_reason(town):
    town.move("inn", "bed", rot=[0, 0, 1])
    town.edit("room:inn")
    e = [json.loads(ln) for ln in T.edits_file("town", town.places).read_text().splitlines()]
    assert e[-1]["why"] == "asked for" and e[-1]["parts"] == ["room:inn"] and e[-1]["made"] == ["mesh:inn", "room:inn"]


@pytest.mark.parametrize("part", ["room:inn", "street:market", "outside:3,0", "ground:0,0", "mesh:inn", "mesh:0,0", "person:ANNA", "stock", "place"])
def test_a_made_part_altered_on_the_disk_fails_the_check(town, part):
    import zlib
    f = T.blob(town.parts()[part])
    f.write_bytes(zlib.compress(zlib.decompress(f.read_bytes()).replace(b"first", b"worst") + b" "))
    bad = T.check(["town"], town.places)
    assert len(bad) == 1 and part in bad[0] and "changed on the disk" in bad[0]
    with pytest.raises(T.Lost):
        T.plan_of("town", town.places)
    f.unlink()
    assert "not in the store" in T.check(["town"], town.places)[0]


def test_a_plan_altered_where_the_tools_read_it_fails_the_check_and_is_laid_again(town, tmp_path):
    out = tmp_path / "out"
    f = T.lay("town", out, town.places)
    whole = f.read_bytes()
    f.write_bytes(whole.replace(b"innkeeper", b"queen"))
    assert "changed by a hand or a tool" in T.check(["town"], town.places, [out])[0]
    assert T.lay("town", out, town.places).read_bytes() == whole and T.check(["town"], town.places, [out]) == []


def test_a_kit_model_altered_on_the_disk_fails_the_check_until_an_edit_takes_it(town, tmp_path, monkeypatch):
    monkeypatch.setattr(T, "model_folders", lambda at=None: ["argonia-x"])
    m = tmp_path / "derived/argonia-x/meshes/wall.nif"
    m.parent.mkdir(parents=True)
    m.write_bytes(b"a wall")
    assert "have no record" in T.check([], town.places)[0]
    T.accept_models("argonia-x", "taken in", town.places)
    assert T.check([], town.places) == []
    m.write_bytes(b"a worse wall")
    assert "1 models are not the built ones" in T.check([], town.places)[0]
    assert T.accept_models("argonia-x", "a better wall", town.places) == ["meshes/wall.nif"] and T.check([], town.places) == []


def test_a_plan_comes_back_from_its_parts_byte_for_byte(town):
    plan = T.plan_of("town", town.places)
    assert T.text_of(T.whole(T.flat(plan))) == T.text_of(plan)
    parts = T.split(T.flat(plan))
    assert sum(map(len, parts.values())) == len(T.flat(plan))


def test_two_branches_that_each_edited_the_place_have_both_edits_and_nothing_else_is_made(town, tmp_path):
    def git(*a):
        return subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True, check=True).stdout.strip()

    def commit():
        git("add", "newworld")
        git("commit", "-qm", "x")
        return git("rev-parse", "HEAD")
    git("init", "-q")
    old, first = commit(), town.parts()
    town.move("shop", "counter", rot=[0, 0, 1])
    assert town.edit("room:shop")[0] == 0
    main, theirs = commit(), town.parts()
    git("checkout", "-q", old)
    town.move("inn", "bed", rot=[0, 0, 1])
    assert town.edit("room:inn")[0] == 0
    tree = commit()
    git("checkout", "-q", main)                 # the branch's own files over main's, as a rebase leaves them
    git("checkout", "-q", tree, "--", "newworld/places/town/spaces/inn", "newworld/built/edits")
    assert T.over(old, tree, main, town.places) == ["town"]
    now = town.parts()
    assert {k for k in first if now[k] != first[k]} == {"room:inn", "mesh:inn", "room:shop", "mesh:shop"} and now["room:shop"] == theirs["room:shop"]
    assert T.unbuilt("town", town.places) == [] and T.check(["town"], town.places) == []


def test_the_first_mesh_of_a_place_counts_only_the_plants_a_neighbour_cleared_near_it(monkeypatch, tmp_path):
    seen = {}
    far, near = {"pos": [9e5, 9e5, 0], "cell": [200, 200]}, {"pos": [5000, 0, 0], "cell": [1, 0]}
    beside = {"clear": [far, near], "land": [], "refs": [], "cells": []}
    for k, v in dict(neighbours=lambda *a: {"next": beside}, solids=lambda *a: [], heights=lambda p: {}, held=lambda p: {}, lines=lambda *a: []).items():
        monkeypatch.setattr(outdoor, k, v)
    monkeypatch.setattr(B, "collision_objects", lambda refs: (None, {}))
    monkeypatch.setattr(B, "source_navmesh", lambda P: False)
    monkeypatch.setattr("tools.places.navgroup.is_kit", lambda p: False)
    monkeypatch.setattr("tools.navmesh.world.road_polylines", lambda: [])
    monkeypatch.setattr(B, "exterior_doors", lambda S: [])

    def made(touched, objects, ground, lines, out, cleared, *a, **k):
        seen["cleared"] = cleared
        return [], {}
    monkeypatch.setattr(B, "exterior_navmesh", made)
    B.outdoor_navmesh("town", tmp_path / "town", {"walk": [], "people": []}, {"refs": []}, [{"pos": [1, 1, 1], "cell": [0, 0]}], {}, {(0, 0)}, tmp_path, [], {})
    assert seen["cleared"] == [[1, 1, 1], [5000, 0, 0]]


def test_somebody_added_since_is_in_no_table_of_the_place_as_it_was(tmp_path):
    """Thorn: a new carter's backstory and tie stood in the tables with no row of his own, and his edit could not be made."""
    old, new = '{"id": "town.a", "place_id": "town"}', '{"id": "town.b", "place_id": "town"}'
    (tmp_path / "person.jsonl").write_text(f"{old}\n{new}\n")
    (tmp_path / "person_note.jsonl").write_text('{"person_id": "town.a"}\n{"person_id": "town.b"}\n')
    (tmp_path / "place.jsonl").write_text('{"id": "town"}\n')
    assert E.without_the_new(tmp_path, {"person.jsonl": old}, "town") == {"person_note.jsonl": ['{"person_id": "town.a"}']}
    assert E.without_the_new(tmp_path, {"person.jsonl": f"{old}\n{new}"}, "town") == {} == E.without_the_new(tmp_path, {}, "town")
