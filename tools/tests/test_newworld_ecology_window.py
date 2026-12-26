"""The creature stage lays again only the cells whose own reads changed (tools/newworld/ecology/window.py): 26 Dec 2026, a
world run whose ground changed in 160 cells was about to lay all 37,000 again."""
import json

import numpy as np
import pytest

from tools.newworld.ecology import approach as A, foes, patch as EP, place as P, window as W

REC = {"code": "c", "rows": [], "ground": {"0,0": "a", "1,0": "a"}, "plants": {"0,0": "p"}, "landings": {}}
GROUND = "out:newworld/relief/read/done.json#content,off"


def test_only_the_cells_whose_ground_plants_or_landings_differ():
    now = dict(REC, ground={"0,0": "a", "1,0": "b"}, plants={"0,0": "p", "5,-6": "q"})
    assert W.moved(REC, now, [GROUND], lambda *a: None) == {(1, 0), (5, -6)}
    assert W.moved(REC, REC, ["src:tools/newworld/ecology/anim_audit.py", "code:tools.newworld.ecology.patch"], lambda *a: None) == set()


def test_a_read_that_is_no_cells_own_lays_every_cell():
    said = []
    assert W.moved(REC, dict(REC, code="d"), [GROUND], said.append) is None
    assert W.moved(REC, REC, ["src:newworld/sources/ecology/**/*"], said.append) is None
    assert W.moved(REC, dict(REC, rows=[{"op": "swap", "from": "a", "to": "b"}]), [W.ROWS], said.append) is None
    assert len(said) == 3
    gone = {"op": "remove", "base": "a", "cells": [[3, 4]]}
    assert W.moved(REC, dict(REC, rows=[gone]), [W.ROWS], said.append) == {(3, 4)}


def test_a_cell_of_height_changes_its_own_digest_alone(tmp_path):
    (tmp_path / "plugin/land").mkdir(parents=True)
    (tmp_path / "plugin/land/manifest.json").write_text(json.dumps({"grid": {"height": 97, "width": 97, "cx0": -1, "cy_top": 5}}))
    for f in W.RR.NAMES.values():
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        np.save(tmp_path / f, np.zeros((97, 97), np.float32))
    was = W.ground_cells(tmp_path)
    a = np.zeros((97, 97), np.float32)
    a[40, 50] = 8
    np.save(tmp_path / W.RR.NAMES["heightmap"], a)
    now = W.ground_cells(tmp_path)
    assert len(now) == 9 and {c for c in now if now[c] != was[c]} == {"0,4"}


def _line(i, c, actor="x@D1", **k):
    return json.dumps(dict({"id": i, "fid": i, "cell": c, "actor": actor, "kind": "k", "hostile": False, "x": c[0] * 4096. + 9, "y": 9., "z": 0.}, **k), sort_keys=True)


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A base of three cells with one animal each and a swap row; the run's reads are the test's own."""
    plugin = tmp_path / "plugin"
    base, out = plugin / "placed/ecology", plugin / "ecology"
    base.mkdir(parents=True)
    (base / "cy+000.jsonl").write_text("".join(_line(f"F0000{n}", [n, 0]) + "\n" for n in range(3)))
    (base / "actors.json").write_text(json.dumps({"actors": [{"name": "x@D1", "kind": "k", "hostile": False, "level": 1, "size": "game", "band": "D1"}]}))
    (base / "manifest.json").write_text("{}")
    rows = tmp_path / "rows.jsonl"
    rows.write_text(json.dumps({"op": "relabel", "kind": "k", "hostile": True, "why": "w", "by": "b"}) + "\n")
    rec = {"now": json.loads(json.dumps(REC)), "places": {}}
    for k, v in {"PLUGIN": plugin, "BASE": base, "OUT": out, "PATCHES": rows, "FIDS": tmp_path / "ecology-fids.json", "PREFIX": tmp_path / "prefix"}.items():
        monkeypatch.setattr(EP, k, v)
    monkeypatch.setattr(EP, "behave", lambda a: None)
    monkeypatch.setattr(EP, "prefix_key_of", lambda: None)
    monkeypatch.setattr(EP, "place_digests", lambda: rec["places"])
    monkeypatch.setattr(W, "take", lambda out, rows, ground=None: json.loads(json.dumps(rec["now"])))
    monkeypatch.delenv("NW_STAGE_CHANGED", raising=False)
    EP.apply(log=lambda *a: None)
    return out, rec


def test_a_run_lays_the_changed_cell_and_leaves_every_other_byte(world, monkeypatch):
    out, rec = world
    f = out / "cy+000.jsonl"
    # what stands in cells 0 and 2 is not what today's rules would lay: only a cell laid again loses it
    f.write_text("".join(_line(f"F0000{n}", [n, 0], hostile=True, mark="stood") + "\n" for n in range(3)))
    was = {json.loads(ln)["id"]: ln for ln in f.read_text().splitlines()}
    rec["now"]["ground"]["1,0"] = "b"
    monkeypatch.setenv("NW_STAGE_CHANGED", json.dumps([GROUND]))
    EP.apply(log=lambda *a: None)
    got = {json.loads(ln)["id"]: ln for ln in f.read_text().splitlines()}
    assert len(got) == 3 and all(got[k] == was[k] for k in ("F00000", "F00002"))
    assert json.loads(got["F00001"]) == json.loads(_line("F00001", [1, 0], hostile=True))


def test_a_run_whose_cells_all_stand_lays_nothing(world, monkeypatch):
    out, _ = world
    was = (out / "cy+000.jsonl").stat().st_mtime_ns
    monkeypatch.setenv("NW_STAGE_CHANGED", json.dumps(["code:tools.newworld.ecology.anim_audit"]))
    monkeypatch.setattr(EP, "patch", lambda *a, **k: pytest.fail("laid"))
    EP.apply(log=lambda *a: None)
    assert (out / "cy+000.jsonl").stat().st_mtime_ns == was


def _place(tmp_path, monkeypatch, plan, refs=()):
    d, s = tmp_path / "places/p", tmp_path / "shards/p"
    (d / "spaces/exterior").mkdir(parents=True, exist_ok=True)
    s.mkdir(parents=True, exist_ok=True)
    (d / "spaces/exterior/refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    (s / "plan.json").write_text(json.dumps({"refs": plan}))
    monkeypatch.setattr(A, "PLACES", tmp_path / "places")
    monkeypatch.setattr(P, "SHARDS", tmp_path / "shards")
    monkeypatch.setattr(A, "critter_bases", lambda *a: frozenset({"bug"}))
    return EP.place_digests()


def test_moved_dressing_lays_nothing_and_a_moved_wall_or_spawner_its_own_cells(tmp_path, monkeypatch):
    monkeypatch.setattr(foes, "legs", lambda: [])
    monkeypatch.setenv("NW_STAGE_CHANGED", json.dumps(["out:places/shards/*/plan.json#refs.pos"]))
    out = tmp_path / "eco"
    out.mkdir()
    wall, pot = {"kind": "building", "pos": [2000., 2000., 0.]}, {"kind": "clutter", "pos": [50000., 2000., 0.]}
    was = _place(tmp_path, monkeypatch, [wall, pot])
    (tmp_path / "ecology-places.json").write_text(json.dumps(was))
    cells = lambda now: EP.window_of(out, now, lambda *a: None, REC, REC)["cells"]
    assert cells(_place(tmp_path, monkeypatch, [wall, dict(pot, pos=[90000., 2000., 0.])])) == set()
    assert (0, 0) in cells(_place(tmp_path, monkeypatch, [dict(wall, pos=[2100., 2000., 0.]), pot]))
    got = cells(_place(tmp_path, monkeypatch, [wall, pot], [{"base": "bug", "pos": [-90000., 0., 0.]}, {"base": "mug", "pos": [90000., 0., 0.]}]))
    assert (-22, 0) in got and (21, 0) not in got
