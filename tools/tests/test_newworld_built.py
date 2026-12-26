"""What is built stays built (tools/newworld/built.py, edit.py): a layer's units held to their record, an edit that moves its
own cells and roads alone, everything outside it put back byte for byte, a red edit taken back whole."""
import dataclasses
import gzip
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from tools.newworld import built as B
from tools.newworld import edit as E
from tools.newworld import edited
from tools.newworld import worldfile as W

G = {"cells_x": 4, "cells_y": 3, "cx0": -1, "cx1": 2, "cy_top": 1, "cy_bottom": -1, "width": 129, "height": 97}


def rows(cells, note="", fid=0):
    return "".join(json.dumps({"base": f"b{x}{y}{note}", "x": x * 4096 + 9, "y": y * 4096 + 9, "cell": [x, y], "road": "7" if x > 0 else "8",
                               "fid": f"{fid + i:06X}"}, separators=(",", ":")) + "\n" for i, (x, y) in enumerate(cells))


@pytest.fixture
def world(tmp_path):
    """A repo and its out/newworld with one layer of each kind of part, recorded as built."""
    out = tmp_path / "out/newworld"
    for d in ("plugin/land", "plugin/tex", "plugin/refs/flora", "plugin/refs/roads", "plugin/patch/land", "plugin/navmesh/navm", "relief", "roadkit"):
        (out / d).mkdir(parents=True)
    (tmp_path / "newworld/sources").mkdir(parents=True)
    (tmp_path / E.LEDGER).write_text("")
    (out / "plugin/land/manifest.json").write_text(json.dumps({"grid": G, "key": "k"}))
    for y in (-1, 0, 1):
        (out / f"plugin/land/cy{y:+04d}.bin").write_bytes(bytes([y + 5]) * (4 * B.LAND_CELL))
        (out / f"plugin/refs/flora/cy{y:+04d}.jsonl").write_text(rows([(x, y) for x in range(-1, 3)], fid=(y + 2) * 16))
        (out / f"plugin/refs/roads/cy{y:+04d}.jsonl").write_text(rows([(x, y) for x in range(-1, 3)]).replace(',"fid"', ',"f"'))
        with gzip.open(out / f"plugin/navmesh/navm/cy{y:+04d}.jsonl.gz", "wt") as f:
            f.write("".join(json.dumps({"x": x, "y": y, "navm": "AA"}) + "\n" for x in range(-1, 3)))
    (out / "plugin/patch/land/cy+000.bin").write_bytes(bytes([5]) * B.LAND_CELL + bytes([9]) * B.LAND_CELL + bytes([5]) * (2 * B.LAND_CELL))
    (out / "plugin/patch/land/manifest.json").write_text(json.dumps({"base_key": "k", "cells": [[0, 0]], "shards": ["cy+000.bin"]}))
    (out / "plugin/refs/flora/bases.json").write_text(json.dumps({"bases": [{"key": "old"}]}))
    (out / "plugin/refs/flora/counts.json").write_text(json.dumps({f"{x},{y}": 1 for x in range(-1, 3) for y in (-1, 0, 1)}))
    (out / "plugin/refs/flora/manifest.json").write_text(json.dumps({"refs": 12, "shard_sha256": "0" * 16}))
    (out / "plugin/navmesh/navi.json").write_text(json.dumps({"navi": ""}))
    np.save(out / "relief/delta.npy", np.ones((97, 129), np.int16))
    return tmp_path


NAMES = ("relief-layer", "ground-patch", "edits", "road-pieces", "navmesh")


def record(repo, names=NAMES):
    out = repo / "out/newworld"
    for n in names:
        B.write(n, out, B.units(n, out), "first")
    B.write_pin(repo, out, names, "first")
    return out


def before(out, name, area):
    B.copy_before(name, out, out / "before", area)


def snap(out, *skip):
    return {str(p.relative_to(out)): p.read_bytes() for p in out.rglob("*") if p.is_file() and not any(s in str(p) for s in ("built/", "before/", *skip))}


@pytest.mark.parametrize("name,file", [("relief-layer", "relief/delta.npy"), ("ground-patch", "plugin/patch/land/cy+000.bin"),
                                       ("edits", "plugin/refs/flora/cy+000.jsonl"), ("edits", "plugin/refs/flora/bases.json"),
                                       ("navmesh", "plugin/navmesh/navm/cy+000.jsonl.gz"), ("road-pieces", "plugin/refs/roads/cy-001.jsonl")])
def test_a_built_layer_changed_on_disk_with_no_edit_fails_the_check(world, name, file):
    out = record(world)
    assert B.check(out, world, NAMES, log=lambda *_: None) == []
    f = out / file
    if f.suffix == ".npy":
        a = np.load(f)
        a[40, 40] += 1
        np.save(f, a)
    elif f.suffix == ".gz":
        f.write_bytes(gzip.compress(gzip.decompress(f.read_bytes()).replace(b"AA", b"AB", 1)))
    elif f.suffix == ".json":
        f.write_text(json.dumps({"bases": []}))
    else:
        b = bytearray(f.read_bytes())
        b[12] ^= 1
        f.write_bytes(bytes(b))
    bad = B.check(out, world, NAMES, log=lambda *_: None)
    assert len(bad) == 1 and bad[0].startswith(name + ":")


def test_a_record_rewritten_by_hand_is_not_the_pins(world):
    out = record(world)
    doc = B.read("edits", out)
    doc["units"]["plugin/refs/flora"]["0,0"] = "x"
    B.write("edits", out, {k: doc[k] for k in ("units", "files")}, "sly")
    assert "not the one" in B.fault("edits", out, world)
    B.record_path("edits", out).unlink()
    assert "no record" in B.fault("edits", out, world)


def test_the_first_record_is_made_once(world):
    out = record(world)
    names = ["edits"]
    f = out / "plugin/refs/flora/cy+000.jsonl"
    f.write_text(f.read_text().replace("b00", "zz"))
    assert B.main(["accept", "--first", "--out", str(out), "--repo", str(world), *names]) == 0
    assert B.fault("edits", out, world)                      # still not as built: accept took nothing in
    assert B.main(["accept", "--out", str(out), "--repo", str(world), *names]) == 2


def test_an_edit_keeps_its_own_cells_and_puts_back_every_other_row(world):
    out = record(world)
    area = B.Area({(0, 0)})
    before(out, "edits", area)
    was = snap(out)
    for y in (-1, 0, 1):                                     # the tool makes every cell again, with a new base record
        (out / f"plugin/refs/flora/cy{y:+04d}.jsonl").write_text(rows([(x, y) for x in range(-1, 3)], "new", fid=(y + 2) * 16))
    (out / "plugin/refs/flora/bases.json").write_text(json.dumps({"bases": [{"key": "new"}]}))
    (out / "plugin/refs/flora/counts.json").write_text(json.dumps({f"{x},{y}": 5 for x in range(-1, 3) for y in (-1, 0, 1)}))
    back = B.keep_outside("edits", out, out / "before", area)
    assert len(back["plugin/refs/flora"]) == 11
    m = B.moved(B.read("edits", out), B.units("edits", out))
    assert m["plugin/refs/flora"] == ["0,0"]
    now = snap(out)
    assert now["plugin/refs/flora/cy+001.jsonl"] == was["plugin/refs/flora/cy+001.jsonl"]
    assert b"b00new" in now["plugin/refs/flora/cy+000.jsonl"] and b"b10new" not in now["plugin/refs/flora/cy+000.jsonl"]
    assert [b["key"] for b in json.loads(now["plugin/refs/flora/bases.json"])["bases"]] == ["old", "new"]    # both sides' records
    c = json.loads(now["plugin/refs/flora/counts.json"])
    assert c["0,0"] == 5 and c["1,0"] == 1
    assert json.loads(now["plugin/refs/flora/manifest.json"])["refs"] == 12


def test_an_edit_of_the_ground_keeps_its_cells_with_their_ring_and_a_row_nothing_reaches_goes(world):
    out = record(world)
    area = B.Area({(2, 0)})                                  # its ring: 1..3, -1..1
    before(out, "ground-patch", area)
    d = out / "plugin/patch/land"
    for y in (-1, 0, 1):
        (d / f"cy{y:+04d}.bin").write_bytes(b"\x07" * B.LAND_CELL + bytes([y + 5]) * (2 * B.LAND_CELL) + (b"\x08" if y == 0 else bytes([y + 5])) * B.LAND_CELL)
    B.keep_outside("ground-patch", out, out / "before", area)
    b = (d / "cy+000.bin").read_bytes()
    cell = [b[i * B.LAND_CELL] for i in range(4)]
    assert cell == [5, 9, 5, 8]                              # the west cell and the old patch as built, the edit's own made
    assert not (d / "cy-001.bin").exists() and not (d / "cy+001.bin").exists()       # only cells outside the edit differed there


def test_hills_outside_an_edit_keep_every_height(world):
    out = record(world)
    area = B.Area({(0, 0)})
    before(out, "relief-layer", area)
    np.save(out / "relief/delta.npy", np.full((97, 129), 4, np.int16))
    B.keep_outside("relief-layer", out, out / "before", area)
    a = np.load(out / "relief/delta.npy")
    assert (a[32:65, 32:65] == 4).all() and (a == 4).sum() == 33 * 33


def test_a_road_edit_moves_its_own_road_alone(world):
    out = record(world)
    area = B.Area({(x, y) for x in range(-1, 3) for y in (-1, 0, 1)}, {"7"})
    before(out, "road-pieces", area)
    for f in (out / "plugin/refs/roads").glob("cy*.jsonl"):
        f.write_text(f.read_text().replace('"base":"b', '"base":"n'))
    B.keep_outside("road-pieces", out, out / "before", area)
    got = [json.loads(ln) for f in (out / "plugin/refs/roads").glob("cy*.jsonl") for ln in f.read_text().splitlines()]
    assert {r["base"][0] for r in got if r["road"] == "7"} == {"n"} and {r["base"][0] for r in got if r["road"] == "8"} == {"b"}


def test_a_walking_mesh_that_moves_outside_the_edit_refuses_it(world):
    out = record(world)
    area = B.Area({(-1, -1)})
    before(out, "navmesh", area)
    f = out / "plugin/navmesh/navm/cy+001.jsonl.gz"
    f.write_bytes(gzip.compress(gzip.decompress(f.read_bytes()).replace(b"AA", b"AB")))
    with pytest.raises(B.Clash, match="outside the edit"):
        B.keep_outside("navmesh", out, out / "before", area)


def test_one_form_id_for_a_thing_inside_and_one_outside_refuses_the_edit(world):
    out = record(world)
    area = B.Area({(0, 0)})
    before(out, "edits", area)
    f = out / "plugin/refs/flora/cy+000.jsonl"
    f.write_text(f.read_text().replace('"fid":"000021"', '"fid":"000020"'))
    with pytest.raises(B.Clash, match="form id"):
        B.keep_outside("edits", out, out / "before", area)


# ---- the edit whole, on stub tools --------------------------------------------------------------------------------------

TOOL = """import json, os, sys
from pathlib import Path
d = Path("out/newworld/plugin/refs/flora")
json.loads(open(os.environ["NW_EDIT"]).read())
for f in d.glob("cy*.jsonl"):
    f.write_text(f.read_text().replace('"base":"b', '"base":"n'))
"""


@pytest.fixture
def tree(world, monkeypatch):
    record(world, ("edits",))
    (world / "tool.py").write_text(TOOL)
    (world / "gate").write_text("ok")
    subprocess.run(["git", "init", "-q", str(world)], check=True)
    chk = ("bash", "-c", "grep -q ok gate")
    s = W.Stage("edits", built=True, what="things", cmds=((W.PY, "tool.py"),), checks=(chk,), reads=("src:tool.py",),
                writes=("out:newworld/plugin/refs/flora/manifest.json",))
    w = W.Stage("esm", "the file", cmds=(("bash", "-c", "cat out/newworld/plugin/refs/flora/cy*.jsonl > out/newworld/world.txt"),),
                checks=(("bash", "-c", "! grep -q poison gate"),), reads=("out:newworld/plugin/refs/flora", "src:gate"), writes=("out:newworld/world.txt",))
    monkeypatch.setitem(E.KINDS, "plants", ("edits",))
    monkeypatch.setattr(W, "preflight", lambda *_: [])      # a stub repo has no origin, no game and no database
    return W.Tree(repo=world, stages=(s, w), py=sys.executable)


def test_an_edit_changes_its_cells_records_itself_and_writes_the_file(tree, world):
    assert E.make(tree, "plants", "a tree moved, asked by the owner", B.Area({(1, 1)})) == 0
    out = world / "out/newworld"
    assert (out / "world.txt").read_text().count('"base":"n') == 1
    led = [json.loads(ln) for ln in (world / E.LEDGER).read_text().splitlines()]
    assert len(led) == 1 and led[0]["cells"] == [[1, 1]] and led[0]["changed"]["edits"]["plugin/refs/flora"] == 1
    assert B.fault("edits", out, world) is None and E.opened(tree) is None
    assert B.pin(world)["edits"]["edit"] == led[0]["id"]


def test_changed_code_tables_or_sources_make_nothing_again(tree, world):
    assert W.write(tree) == 0
    was = snap(world / "out/newworld", "rebuild/")
    (world / "tool.py").write_text(TOOL + "# changed\nraise SystemExit('never run')\n")
    assert [r["state"] for r in W.plan(tree)] == ["built", "current"]
    assert W.write(tree) == 0
    assert snap(world / "out/newworld", "rebuild/") == was


def test_a_red_check_or_a_trial_leaves_the_world_as_it_was(tree, world):
    was = snap(world / "out/newworld", "rebuild/")
    assert E.make(tree, "plants", "try", B.Area({(1, 1)}), trial=True) == 0
    assert snap(world / "out/newworld", "rebuild/") == was
    (world / "gate").write_text("no")
    assert E.make(tree, "plants", "try", B.Area({(1, 1)})) == 1
    assert snap(world / "out/newworld", "rebuild/") == was and (world / E.LEDGER).read_text() == ""
    assert B.fault("edits", world / "out/newworld", world) is None and E.opened(tree) is None


def test_a_file_that_will_not_write_leaves_the_edit_open_to_finish_or_undo(tree, world):
    was = snap(world / "out/newworld", "rebuild/", "world.txt")
    (world / "gate").write_text("ok poison")
    assert E.make(tree, "plants", "try", B.Area({(1, 1)})) == 1
    assert E.opened(tree) and E.make(tree, "plants", "another", B.Area({(0, 0)})) == 2
    (world / "gate").write_text("ok")
    assert E.finish(tree) == 0 and E.opened(tree) is None
    (world / "gate").write_text("ok poison")
    assert E.make(tree, "plants", "second", B.Area({(0, 0)})) == 1
    (world / "gate").write_text("ok")
    assert E.undo(tree) == 0
    now = snap(world / "out/newworld", "rebuild/", "world.txt")
    assert [k for k in was if now[k] != was[k] and k.endswith(".jsonl")] == ["plugin/refs/flora/cy+001.jsonl"]           # the first edit alone stands


def test_the_file_is_not_written_from_a_world_that_is_not_as_built(tree, world):
    f = world / "out/newworld/plugin/refs/flora/cy+000.jsonl"
    f.write_text(f.read_text().replace("b00", "zz"))
    assert W.write(tree) == 2 and not (world / "out/newworld/world.txt").exists()
    assert E.make(tree, "plants", "try", B.Area({(1, 1)})) == 2


def test_an_edit_says_why_and_where(tree):
    assert E.make(tree, "plants", " ", B.Area({(1, 1)})) == 2
    assert E.make(tree, "plants", "why", B.Area()) == 2


# ---- the real table --------------------------------------------------------------------------------------------------------

def test_every_built_layer_is_a_step_marked_built_and_no_other_is():
    assert {s.name for s in W.STAGES if s.built} == set(B.LAYERS)
    assert not [s.name for s in W.STAGES if s.built and s.base]


def test_every_kind_of_edit_names_built_layers_in_the_order_they_are_laid():
    for k in E.KINDS:
        got = E.layers_of(k, B.Area({(0, 0)}, {"1"}))
        assert set(got) == set(E.KINDS[k]) and set(got) <= set(B.LAYERS)


def test_the_old_run_is_refused_and_points_to_the_edit():
    for argv in ([], ["run"], ["run", "--patch", "border"]):
        r = subprocess.run(["bash", str(W.REPO / "tools/newworld/rebuild.sh"), *argv], capture_output=True, text=True)
        assert r.returncode == 2 and "edit.sh" in r.stderr


def test_a_tool_reads_the_edit_in_hand_and_none_outside_one(tmp_path, monkeypatch):
    monkeypatch.delenv("NW_EDIT", raising=False)
    assert edited.cells() is None and edited.roads() is None and edited.kept_code("x", "today") == "today"
    f = tmp_path / "open.json"
    f.write_text(json.dumps({"id": "e", "cells": [[3, 4]], "roads": ["9"]}))
    (tmp_path / "code.json").write_text(json.dumps({"x": "then"}))
    monkeypatch.setenv("NW_EDIT", str(f))
    assert edited.cells() == {(3, 4)} and len(edited.cells(1)) == 9 and edited.rows() == {4} and edited.roads() == {"9"}
    assert edited.kept_code("x", "today") == "then"


def test_paths_of_a_layer_lie_under_out(tmp_path):
    for n in B.LAYERS:
        assert all(p.is_relative_to(tmp_path) for p in B.paths(n, Path(tmp_path)))


def test_a_cell_west_or_south_of_the_origin_is_read_as_a_cell(monkeypatch):
    got = {}
    monkeypatch.setattr(E, "make", lambda tree, kind, why, area, *a: got.update(kind=kind, cells=area.cells) or 0)
    assert E.main(["mist", "--why", "w", "--cells", "-77,19", "-3,-4:-2,-4"]) == 0
    assert got == {"kind": "mist", "cells": {(-77, 19), (-3, -4), (-2, -4)}}


def test_an_edit_stopped_from_outside_ends_its_tool_and_puts_everything_back(world):
    record(world, ("edits",))
    was = snap(world / "out/newworld", "rebuild/")
    (world / "tool.py").write_text(TOOL + "print('half', flush=True)\nimport time\ntime.sleep(60)\nPath('out/newworld/late').write_text('x')\n")
    subprocess.run(["git", "init", "-q", str(world)], check=True)
    main = f"""
import sys
from tools.newworld import built as B, edit as E, worldfile as W
s = W.Stage("edits", built=True, what="t", cmds=((W.PY, "tool.py"),), reads=("src:tool.py",), writes=("out:newworld/plugin/refs/flora/manifest.json",))
E.KINDS["plants"] = ("edits",)
E.make(W.Tree(repo={str(world)!r}, stages=(s,), py=sys.executable), "plants", "w", B.Area({{(1, 1)}}))
"""
    p = subprocess.Popen([sys.executable, "-u", "-c", main], cwd=W.REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for ln in p.stdout:
        if "half" in ln:
            break
    p.terminate()
    out, _ = p.communicate(timeout=50)
    assert "everything is back as it was" in out and p.returncode
    assert snap(world / "out/newworld", "rebuild/") == was


def test_an_edit_answers_for_its_own_faults_alone(tree, world):
    chk = json.dumps(list(tree.by_name["edits"].checks[0]))
    say = lambda *f: (world / "say.sh").write_text("".join(f"echo '  FAIL {x}'\n" for x in f) + "exit 1\n")  # noqa: E731
    s = tree.by_name["edits"]
    t = W.Tree(repo=world, stages=(dataclasses.replace(s, checks=(("bash", "say.sh"),)), tree.by_name["esm"]), py=sys.executable)
    chk = json.dumps(["bash", "say.sh"])
    f = world / "out/newworld/built/faults.json"
    f.write_text(json.dumps({chk: {"faults": ["FAIL an old one"], "totals": []}}))
    say("an old one")
    assert E.make(t, "plants", "w", B.Area({(1, 1)})) == 0
    say("an old one", "a new one")
    assert E.make(t, "plants", "w", B.Area({(0, 0)})) == 1


def test_where_a_check_names_only_the_first_faults_their_number_tells_a_new_one(tree, world):
    e = E.Edit(tree, {"id": "e", "cells": [[0, 0]], "roads": [], "layers": ["edits"]})
    named = [f"  FAIL thing {i}" for i in range(20)]
    f = world / "out/newworld/built/faults.json"
    f.write_text(json.dumps({json.dumps(["c"]): {"faults": [x.strip() for x in named], "totals": ["check: 40 faults"]}}))
    assert e.stood(("c",), [*named, "check: 40 faults"]) and not e.stood(("c",), [*named, "check: 41 faults"])


def test_what_stands_on_ground_that_moved_rides_with_it_and_what_floats_stays(world):
    out = record(world)
    was = np.zeros((97, 129), np.float32)
    was[:, 64:] = -80.0                                       # east of the second cell: under water
    now = was + 40.0
    d = out / "plugin/refs/flora"
    f = d / "cy+000.jsonl"
    f.write_text("".join(json.dumps({**json.loads(ln), "z": 5.0}, separators=(",", ":")) + "\n" for ln in f.read_text().splitlines()))
    g = {**G, "origin_x": -4096.0, "origin_y": 8192.0}
    assert B.carry("edits", out, B.Area({(0, 0), (2, 0)}), was, now, g) == 1
    z = {tuple(json.loads(ln)["cell"]): json.loads(ln)["z"] for ln in f.read_text().splitlines()}
    assert z == {(-1, 0): 5.0, (0, 0): 45.0, (1, 0): 5.0, (2, 0): 5.0}


def test_a_trial_copy_never_writes_outside_its_own_tree(tree, world, monkeypatch):
    ran = world / "sent"
    up = W.Stage("upload", "the bucket", cmds=(("touch", str(ran)),), reads=("out:newworld/world.txt",))
    t = W.Tree(repo=world, stages=(*tree.stages, up), py=sys.executable)
    monkeypatch.setattr(W, "trial", lambda t: True)
    assert W.write(t) == 0 and not ran.exists() and (world / "out/newworld/world.txt").exists()
    monkeypatch.setattr(W, "trial", lambda t: False)
    assert W.write(t) == 0 and ran.exists()


def test_the_steps_that_leave_the_tree_are_named():
    out = {s.name for s in W.STAGES if not s.base and any("upload" in " ".join(c) or "stack.py" in " ".join(c) or "terrain_upload" in " ".join(c) for c in s.cmds)}
    assert out == set(W.LEAVES_THE_TREE)


def test_a_change_of_ground_lays_no_plant_anew():
    got = E.layers_of("ground", B.Area({(0, 0)}))
    assert not {"flora-patch", "edits", "ecology-patch", "dressing"} & set(got)
    assert {"flora-patch", "edits", "ecology-patch", "dressing", "signposts", "caches"} <= set(E.STANDS_ON_GROUND)


def test_an_edit_says_how_many_things_it_took_out_put_in_and_changed(world):
    out = record(world)
    d = out / "plugin/refs/flora"
    f = d / "cy+000.jsonl"
    f.write_text("".join(json.dumps({"id": i, "cell": [0, 0], "x": 1, "y": 1, "fid": i}) + "\n" for i in "abc"))
    before(out, "edits", B.Area({(0, 0)}))
    f.write_text("".join(json.dumps({"id": i, "cell": [0, 0], "x": x, "y": 1, "fid": i}) + "\n" for i, x in (("b", 1), ("c", 2), ("d", 1), ("e", 1))))
    assert B.things_changed("edits", out, out / "before") == "1 taken out, 2 put in, 1 changed"


def test_a_road_laid_as_it_was_reads_as_unchanged_where_another_shares_its_cells():
    old = [json.dumps({"road": r, "cell": [c, 0], "n": n}) for c in (0, 1) for n, r in enumerate("7878")]
    other = [ln.replace('"n"', '"m"') if '"8"' in ln else ln for ln in old]            # the tool lays the other road otherwise
    got = B._mix_road_lines(old, other, {"7"})
    assert got == old
    assert B._mix_road_lines([], [old[0]], {"7"}) == [old[0]] and B._mix_road_lines(old[:4], [], {"7"}) == [old[1], old[3]]


def test_a_roads_shipped_models_go_back_with_it_and_no_other_roads_move(world, monkeypatch):
    out = world / "out/newworld"
    ship = world / "derived/argonia-roads/meshes/Argonia"
    monkeypatch.setenv("ARGONIA_DERIVED", str(world / "derived"))
    for r in ("7", "8"):
        d = out / "roadkit" / r / "ProjectDraft"
        d.mkdir(parents=True)
        (d / "bases.json").write_text(json.dumps({"a": {"model": f"Argonia\\Road{r}\\a.nif"}}))
        (ship / f"Road{r}").mkdir(parents=True)
        (ship / f"Road{r}/a.nif").write_text("as built")
    area = B.Area({(0, 0)}, {"7"})
    B.copy_before("road-kit", out, out / "before", area)
    (ship / "Road7/a.nif").write_text("made anew")
    (ship / "Road7/b.nif").write_text("made anew")
    (ship / "Road8/a.nif").write_text("another's own change")
    B.put_back("road-kit", out, out / "before", area)
    assert [f.name for f in (ship / "Road7").iterdir()] == ["a.nif"] and (ship / "Road7/a.nif").read_text() == "as built"
    assert (ship / "Road8/a.nif").read_text() == "another's own change"


def rows_of(out, *things):
    d = out / "plugin/refs/flora"
    (d / "cy+000.jsonl").write_text("".join(json.dumps({"id": i, "base": b, "x": x, "y": 9, "cell": [0, 0], "fid": f"{ord(i):06X}"}) + "\n"
                                            for i, b, x in things))


def test_an_edit_of_one_thing_leaves_its_neighbours_in_the_same_cell_alone(world):
    """The tool makes the whole cell otherwise by today's rules: only the thing asked about takes it."""
    out = record(world)
    rows_of(out, ("a", "tree", 1), ("b", "tree", 2), ("c", "rock", 3), ("d", "rock", 4))
    was = out / "was"
    B.copy_before("edits", out, was, B.Area({(0, 0)}))
    rows_of(out, ("a", "tree", 50), ("b", "tree", 60), ("d", "rock", 4), ("e", "fern", 7), ("f", "fern", 8))
    n = B.keep_things("edits", out, was / "edits", B.Area({(0, 0)}), lambda o: o["id"] in ("b", "e"))
    got = [(o["id"], o["x"]) for ln in (out / "plugin/refs/flora/cy+000.jsonl").read_text().splitlines() for o in [json.loads(ln)]]
    assert got == [("a", 1), ("b", 60), ("c", 3), ("d", 4), ("e", 7)] and n == 2


def test_a_thing_edit_is_about_the_rows_no_edit_has_laid(tree, world):
    src = world / W.EDITS_FILE
    a = {"n": 1, "op": "move", "id": "flora/1,1/aaaaaaaaaa", "base": "x", "to": {"pos": [1, 2, 3]}}
    b = {"n": 2, "op": "remove", "id": "flora/1,1/bbbbbbbbbb", "base": "x", "origin": [5000.0, 5000.0, 0.0]}
    src.write_text(json.dumps(a) + "\n" + json.dumps(b) + "\n")
    (world / "out/newworld" / B.LAID_EDITS).write_text(json.dumps(a) + "\n")
    assert E.new_rows(tree) == [b]
    assert (1, 1) in E.cells_of_rows([b])
    ours = E.Edit(tree, {"id": "e", "kind": "thing", "cells": [[1, 1]], "roads": [], "layers": ["edits"]}).about("edits")
    assert ours({"id": b["id"], "base": "x", "cell": [1, 1]}) and not ours({"id": a["id"], "base": "x", "cell": [1, 1]})


def test_a_swap_of_one_kind_of_creature_is_about_that_kind_and_its_markers_alone(tree, world):
    out = world / "out/newworld"
    (world / W.ECOLOGY_PATCHES).write_text(json.dumps({"op": "swap", "from": "A.esm:Croc", "to": "B.esp:Croc", "why": "w", "by": "b"}) + "\n")
    d = out / "built/before/ecology-patch/plugin/ecology/critters"
    d.mkdir(parents=True)
    (d / "cy+000.jsonl").write_text(json.dumps({"id": "s", "base": "A.esm:Croc", "cell": [0, 0]}) + "\n")
    e = E.Edit(tree, {"id": "e", "kind": "creatures", "cells": [[0, 0]], "roads": [], "layers": ["ecology-patch"]})
    ours = e.about("ecology-patch")
    at = {"cell": [0, 0], "id": "x"}
    assert ours({**at, "actor": "A.esm:Croc@D2"}) and ours({**at, "actor": "B.esp:Croc~mid@D2"}) and ours({**at, "id": "s/landing/0", "base": "M"})
    assert not ours({**at, "actor": "A.esm:Crocodile@D2"}) and not ours({**at, "actor": "A.esm:Croc@D2", "cell": [1, 0]}) and not ours({**at, "actor": "C.esm:Wolf"})
    (world / W.ECOLOGY_PATCHES).write_text(json.dumps({"op": "replace", "cells": [[0, 0]], "why": "w", "by": "b"}) + "\n")
    assert e.about("ecology-patch") is None                      # those cells are asked for whole


def test_a_track_goes_through_no_step_of_the_imperial_roads(tree, world):
    b = world / "newworld/sources/roads/builders.jsonl"
    b.parent.mkdir(parents=True)
    b.write_text("".join(json.dumps(r) + "\n" for r in ({"road_id": "1", "builder": "imperial", "class": "main"}, {"road_id": "2", "builder": "native", "class": "trail"},
                                                        {"road_id": "3", "builder": "imperial", "class": "trail"})))
    assert E.kit_roads(tree, {"1", "2", "3"}) == {"1"}
    (world / "out/newworld/roadkit/3").mkdir(parents=True, exist_ok=True)
    (world / "out/newworld/roadkit/3/done.json").write_text("{}")
    assert E.kit_roads(tree, {"2", "3"}) == {"3"}                # laid by the kit once: its pieces are the kit's to take up


def test_the_first_record_of_a_world_makes_its_own_folder(world):
    out = world / "out/newworld"
    (out / "landcover").mkdir()
    for n in ("road", "roadcls", "flags"):
        np.save(out / f"landcover/{n}.npy", np.ones((97, 129), np.uint8))
    db = world / "newworld/story/data/db"
    db.mkdir(parents=True)
    (db / "road.jsonl").write_text('{"id":"1","road_class_id":"minor"}\n')
    (db / "road_vertex.jsonl").write_text('{"road_id":"1","seq":0,"world_x":1,"world_y":2,"on_water":false}\n')
    assert not (out / "built").exists()
    names = ["road-lines", "ground-patch", "edits"]
    assert B.main(["accept", "--first", "--out", str(out), "--repo", str(world), *names]) == 0
    assert B.check(out, world, names, log=lambda *_: None) == [] and (out / B.LAID_EDITS).exists()
