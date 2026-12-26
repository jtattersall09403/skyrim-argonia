"""The relief layer: laid by the ground patch under its rows, only in the cells it changes, removed by its switch;
its noise anchored to the picture's grid, so a block's lift is the province's."""
from __future__ import annotations

import json
import shutil

import numpy as np
import pytest

from tools.newworld.world import patches as P
from tools.newworld.world import relief_layer as RL
from tools.newworld.world import relief_local as RLO
from tools.newworld.world import relief_read as RR
from tools.tests.test_newworld_ground_base import _plugin


def _cover(plugin):
    """The terrain heights and landcover arrays a reader of heights opens, flat land, beside the plugin."""
    out = plugin.parent
    lim = np.load(plugin / "land/limited.npy")
    (out / "terrain").mkdir(exist_ok=True)
    np.save(out / "terrain/heightmap.npy", lim.astype(np.float32) * 8)
    lc = out / "landcover"
    lc.mkdir(exist_ok=True)
    for n, dt in (("slope", np.uint8), ("relief", np.int8), ("habitat", np.uint8), ("flags", np.uint8)):
        np.save(lc / f"{n}.npy", np.zeros(lim.shape, dt) + (1 if n == "habitat" else 0))
    (lc / "legend.json").write_text(json.dumps({"habitats": ["none", "meadow", "cliff_face"], "origin_world": [0.0, 0.0],
                                                "sample_units": 128.0, "shape": list(lim.shape)}))


def _relief(plugin, delta, enabled=True):
    d = plugin.parent / "relief"
    d.mkdir(exist_ok=True)
    np.save(d / "delta.npy", delta.astype(np.int16))
    g, _ = P._grid(plugin)
    cells = sorted({(int(g.cx0 + c // 32), int(g.cy_top - r // 32)) for r, c in np.argwhere(delta != 0)})
    (d / "manifest.json").write_text(json.dumps({"key": "k", "enabled": enabled, "cells": [list(c) for c in cells]}))


def test_the_layer_changes_only_its_cells_and_its_switch_gives_the_base_back(tmp_path):
    plugin = _plugin(tmp_path)
    _cover(plugin)
    lim = np.load(plugin / "land/limited.npy")
    delta = np.zeros(lim.shape, np.int16)
    delta[40:52, 70:84] = 30                     # inside cell column 2, cell row 1 from the north
    _relief(plugin, delta)
    patches = tmp_path / "p.jsonl"
    patches.write_text("")
    doc = P.apply(plugin, patches)
    assert doc["cells"] and doc["relief_key"] == "k"
    assert P.check(plugin, patches) == []
    g, _ = P._grid(plugin)
    near = {(cx + dx, cy + dy) for cx, cy in [tuple(c) for c in doc["cells"]] for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    for p in (plugin / "patch/land").glob("cy*.bin"):
        base = (plugin / "land" / p.name).read_bytes()
        got, cy = p.read_bytes(), int(p.name[2:-4])
        for i in range(g.cells_x):
            if (g.cx0 + i, cy) not in near:
                assert got[i * P.CELL_BYTES:(i + 1) * P.CELL_BYTES] == base[i * P.CELL_BYTES:(i + 1) * P.CELL_BYTES]
    _relief(plugin, delta, enabled=False)        # switched off: the base alone
    assert P.apply(plugin, patches)["cells"] == [] and not list((plugin / "patch/land").glob("cy*.bin"))


def test_noise_is_the_same_whatever_block_it_is_made_in():
    R, C = np.ogrid[100:164, 200:264]
    whole = RL.fbm(R.astype(float), C.astype(float), 300, 5)
    R2, C2 = np.ogrid[132:164, 232:264]
    part = RL.fbm(R2.astype(float), C2.astype(float), 300, 5)
    assert np.array_equal(whole[32:, 32:], part)


def test_every_reader_reads_the_new_heights_while_on_and_the_base_while_off(tmp_path):
    plugin = _plugin(tmp_path)
    _cover(plugin)
    out = plugin.parent
    lim = np.load(plugin / "land/limited.npy")
    delta = np.zeros(lim.shape, np.int16)
    delta[:, 66:90] = np.arange(24) * 60         # a ramp of 75 degrees inside one cell column, past landcover's cliff slope
    delta[:, 90:] = 23 * 60
    _relief(plugin, delta)
    patches = tmp_path / "p.jsonl"
    patches.write_text("")
    P.apply(plugin, patches)
    hm = np.load(RR.path(out, "heightmap"))
    want = np.where(delta != 0, (lim + delta) * 8.0, np.load(out / "terrain/heightmap.npy"))
    assert np.array_equal(hm, want.astype(np.float32))
    assert np.array_equal(np.load(RR.path(out, "limited")), lim + delta)
    slope, hab = np.load(RR.path(out, "slope")), np.load(RR.path(out, "habitat"))
    assert slope[44:48, 70:86].min() > 45 and slope[:10, :10].max() == 0
    assert (hab[44:48, 70:86] == 2).all() and (hab[:10, :10] == 1).all()
    assert abs(RR.Lift(out)(76 * 128.0, -45 * 128.0) - 10 * 60 * 8) < 1e-6
    m = out / "relief/manifest.json"            # the hills made again: no reader is given ground that owes them
    m.write_text(json.dumps(dict(json.loads(m.read_text()), key="moved", content="moved")))
    for read in (lambda: RR.path(out, "heightmap"), lambda: RR.lc(out / "landcover", "slope")):
        with pytest.raises(RR.StaleGround):
            read()
    _relief(plugin, delta, enabled=False)
    P.apply(plugin, patches)
    assert RR.path(out, "heightmap") == out / "terrain/heightmap.npy" and RR.Lift(out)(76 * 128.0, -45 * 128.0) == 0


@pytest.fixture()
def hills(tmp_path, monkeypatch):
    """A small province, 20 m of hill all over it, shaped round one built place, one unbuilt and one road, and kept."""
    n, src, db, repo = 32 * 20 + 1, tmp_path / "src", tmp_path / "db", tmp_path / "repo"
    for d in (src, db, repo / "newworld/places"):
        d.mkdir(parents=True)
    lim = np.full((n, n), 100, np.int32)
    lim[0] = 0                                                    # water along the north edge

    class W:
        H = W = n
        ox = oy = 0.0
        cx0, cy_top, land_key, regions = 0, -1, "L", []
        flags, region = np.full((n, n), 2, np.uint8), np.zeros((n, n), np.uint8)
        rc, window, cell_of = RL.World.rc, RL.World.window, RL.World.cell_of

        def __init__(self, out=None):
            self.lim = lim

    def F(self, r0, r1, c0, c1):
        dw = np.broadcast_to(np.arange(r0, r1)[:, None] * RL.M, (r1 - r0, c1 - c0)).astype(np.float32)
        return (20 * RL.sstep((dw - 20) / 30)).astype(np.float32), dw, lim[r0:r1, c0:c1] > 0
    monkeypatch.setattr(RL.Ctx, "F", F)
    monkeypatch.setattr(RL, "World", W)
    for k, v in (("SRC", src), ("DB", db), ("REPO", repo)):
        monkeypatch.setattr(RL, k, v)
    at = lambda r, c: {"world_x": c * 128.0, "world_y": -r * 128.0}
    t = {"place": [dict(at(150, 150), id="free", name="A", footprint_radius_m=40.0, siting="island", on_water=False),
                   dict(at(450, 450), id="home", name="B", footprint_radius_m=40.0, siting="island", on_water=False)],
         "road": [{"id": "r", "road_class_id": "minor", "from_node_id": "a", "to_node_id": "b"}],
         "road_vertex": [dict(at(300, 20), road_id="r", seq=0), dict(at(300, 620), road_id="r", seq=1)],
         "road_node": [], "road_class": [{"id": "minor", "grade_max": 0.2, "width_m": 4.0}]}

    def write():
        for k, rows in t.items():
            (db / f"{k}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    write()
    (src / "landforms.json").write_text('{"regions": {}}')
    (src / "forms.jsonl").write_text("")
    (src / "layers.json").write_text('{"enabled": true, "regions": null}')
    out = tmp_path / "out"
    quiet = lambda *_: None
    RL.build(out, log=quiet)
    (src / "kept.json").write_text(json.dumps(RLO.record(RL.content(out / "relief/delta.npy"), "L", "x")))
    kept = tmp_path / "bucket"
    shutil.copytree(out / "relief", kept)
    monkeypatch.setattr(RLO, "_fetch", lambda c, to: [shutil.copy(f, to) for f in kept.iterdir()])

    def lay():
        write()
        RL.build(out, log=quiet)
        assert RL.current(out) and RL.main(["check", "--out", str(out)]) == 0
        return np.load(out / "relief/delta.npy")
    return type("H", (), {"t": t, "lay": staticmethod(lay), "was": np.load(kept / "delta.npy"), "repo": repo, "out": out,
                          "places": staticmethod(lambda: RLO.changed(json.loads((src / "kept.json").read_text())))})


def _away(moved, r, c):
    rr, cc = np.nonzero(moved)
    return float((np.hypot(rr - r, cc - c) * RL.M).max())


def _stand(h, pid, cells=()):
    d = h.repo / "newworld/places" / pid / "spaces/exterior"
    d.mkdir(parents=True)
    (d / "refs.jsonl").write_text("")
    (d.parents[1] / "land.jsonl").write_text("".join(json.dumps({"cell": c}) + "\n" for c in cells))


def test_a_field_that_shapes_no_hill_moves_no_vertex(hills):
    assert (hills.was > 0).any() and hills.was[150, 150] == 0 and hills.was[300, 300] > 0
    hills.t["place"][0].update(name="Another", population=90)
    hills.t["road"][0]["length_m"] = 5.0
    assert hills.places() == ([], []) and np.array_equal(hills.lay(), hills.was)


def test_a_place_now_built_or_with_more_ground_of_its_own_moves_no_vertex(hills):
    """2026-12-26: a run took up to 29 m of hill from under ten places because they were now built."""
    _stand(hills, "home", [[12, -13], [13, -13], [14, -14]])
    hills.t["place"][1]["footprint_radius_m"] = 90.0              # a built place's own size is no reason either
    assert np.array_equal(hills.lay(), hills.was)


def test_a_places_hill_field_moves_only_its_own_reach_and_never_a_built_places_ground(hills):
    hills.t["place"][0]["footprint_radius_m"] = 60.0
    new = hills.lay()
    moved = new != hills.was
    assert moved.any() and _away(moved, 150, 150) <= 1.3 * 60 + RL.BAND_MAX_M + RLO.EDGE_M
    _stand(hills, "home", [[5, -5]])                              # own ground beside it: rows 128 to 160, columns 160 to 192
    beside = hills.lay()
    assert np.array_equal(beside[128:161, 160:193], hills.was[128:161, 160:193]) and (beside != hills.was).any()
    hills.t["place"][0]["footprint_radius_m"] = 40.0              # put back: the kept hills to the byte
    assert np.array_equal(hills.lay(), hills.was)


def test_a_new_road_moves_only_the_ground_along_it(hills):
    hills.t["road"].append({"id": "n", "road_class_id": "minor", "from_node_id": "c", "to_node_id": "d"})
    hills.t["road_vertex"] += [{"road_id": "n", "seq": 0, "world_x": 450 * 128.0, "world_y": -12 * 128.0},
                               {"road_id": "n", "seq": 1, "world_x": 450 * 128.0, "world_y": -120 * 128.0}]
    moved = hills.lay() != hills.was
    rr, cc = np.nonzero(moved)
    assert len(rr) and (abs(cc - 450) * RL.M).max() <= RL.BAND_MAX_M + RLO.EDGE_M + 5 and rr.max() < 300


def test_the_regions_forms_and_a_wrong_kept_copy_are_refused(hills, monkeypatch):
    d = hills.out / "relief/delta.npy"
    before = d.read_bytes()
    shutil.rmtree(hills.out / "relief/kept", ignore_errors=True)
    monkeypatch.setattr(RLO, "_fetch", lambda c, to: np.save(to / "delta.npy", hills.was * 0 + 7))
    with pytest.raises(RuntimeError, match="not the kept hills"):
        hills.lay()
    (RL.SRC / "forms.jsonl").write_text('{"id": "x"}\n')
    with pytest.raises(RuntimeError, match="the owner's order"):
        hills.lay()
    assert d.read_bytes() == before


def test_the_worlds_own_hills_are_kept_ones():
    k = json.loads((RL.SRC / "kept.json").read_text())
    assert k["content"] and k["forms"] == RLO.forms_digest() and len(k["places"]) == 260
