"""The road-pieces stage's geometry and tables (tools/newworld/roadpieces.py)."""
import json
import math

import numpy as np
import pytest

from tools.newworld import roadpieces as RP


def test_pose_turns_y_along_heading_and_z_onto_the_normal():
    for heading in (0.0, 0.7, 2.5, -1.2):
        n = np.array([0.1, -0.2, 1.0])
        rot = RP.pose_for(heading, n)
        m = RP.rotation(*rot)
        assert np.allclose(m[:, 2], n / np.linalg.norm(n), atol=1e-4)
        u = n / np.linalg.norm(n)
        want = np.array([math.cos(heading), math.sin(heading), 0.0])
        want -= u * want.dot(u)
        assert np.allclose(m[:, 1], want / np.linalg.norm(want), atol=1e-4)


def test_pose_x_turns_x_along_heading():
    rot = RP.pose_x(1.0, np.array([0.0, 0.0, 1.0]))
    m = RP.rotation(*rot)
    assert np.allclose(m[:2, 0], [math.cos(1.0), math.sin(1.0)], atol=1e-4)


def test_flat_yaw_matches_pose():
    m = RP.rotation(0, 0, RP.yaw(0.3))
    assert np.allclose(m[:2, 1], [math.cos(0.3), math.sin(0.3)], atol=1e-9)


def test_runs_and_chord():
    assert RP.runs(np.array([1, 1, 0, 0, 0, 1])) == [(0, 2, True), (2, 5, False), (5, 6, True)]
    straight = np.column_stack([np.arange(40) * RP.STEP, np.zeros(40)])
    assert RP.chord_ok(straight, 0, 39)
    bent = straight.copy()
    bent[20, 1] = 2 * RP.DEVIATE
    assert not RP.chord_ok(bent, 0, 39)


def test_tops_reads_the_highest_face():
    tris = np.array([[[0, 0, 1], [10, 0, 1], [0, 10, 1]], [[0, 0, 3], [10, 0, 3], [0, 10, 3]]], float)
    z = RP.tops(tris, np.array([[1.0, 1.0], [20.0, 20.0]]))
    assert z[0] == 3 and np.isnan(z[1])


def test_every_road_has_a_builder_and_every_builder_a_way_laid():
    P, B = RP.tables()
    roads = [json.loads(ln)["id"] for ln in (RP.DB / "road.jsonl").read_text().splitlines() if ln.strip()]
    assert set(roads) == set(B)
    for r in B.values():
        assert r["class"] in ("main", "trail", "place") and r["reason"] and r["cite"]
        assert r["builder"] in P["skins"] or r["builder"] in P.get("elsewhere", {})
    for name, skin in P["skins"].items():
        assert skin["wet"] in P["wet"], name
        assert set(skin["bodies"]) == {b["key"] for b in P["bodies"]}, name
        assert set(skin["chunks"]) <= {c["key"] for c in P["chunks"]}, name
        assert any(k.startswith("ChunkL") for k in skin["chunks"]), name


def test_one_skin_per_base():
    """A base carries one skin (its copy's alternate textures), so no two skins share a base."""
    P, _ = RP.tables()
    owner = {}
    for name, skin in P["skins"].items():
        for base in [*skin["bodies"].values(), *skin["chunks"].values(), skin["junction"]]:
            key = (base, json.dumps([skin.get("surface"), skin.get("skirt")]))
            assert owner.setdefault(base, key) == key, base


def test_a_run_lays_again_only_the_roads_whose_key_moved(tmp_path, monkeypatch):
    import numpy as np
    from tools.newworld import roadpieces as R
    sp = {"1": np.array([[0.0, 0.0], [35.0, 0.0]]), "2": np.array([[0.0, 9.0], [35.0, 9.0]]), "10": np.array([[1.0, 1.0], [2.0, 2.0]])}
    laid = []

    def one(G, P, builders, rid, s, cut, out, faults):
        laid.append(rid)
        out.append({"road": rid, "kind": builders[rid]["builder"], "x": float(s[0, 0])})
        R.BARE.append([rid, 0, 0, 1.0])
    monkeypatch.setattr(R, "spines", lambda db: (dict(sp), {}, {}))
    monkeypatch.setattr(R, "held_run", lambda G, s: s)
    monkeypatch.setattr(R, "junction_pass", lambda *a: ([{"junction": 1}], {}))
    monkeypatch.setattr(R, "common_key", lambda G, P: "c")
    monkeypatch.setattr(R, "one", one)
    builders = {r: {"builder": "native", "class": "main"} for r in sp}

    def whole():
        return R.lay(None, {}, builders), list(R.BARE)
    store, n = tmp_path / "store", {}
    monkeypatch.setattr(R, "LEVELS", tmp_path / "none")
    first = R.lay(None, {}, builders, store=store, counts=n), list(R.BARE)
    assert n == {"laid": 3, "kept": 0} and first == whole()
    laid.clear()
    again = R.lay(None, {}, builders, store=store, counts=n), list(R.BARE)
    assert laid == [] and n == {"laid": 0, "kept": 3} and again == first
    builders["2"] = {"builder": "imperial", "class": "main"}          # one road given to another builder
    laid.clear()
    narrow = R.lay(None, {}, builders, store=store, counts=n), list(R.BARE)
    assert laid == ["2"] and narrow == whole()
    from tools.newworld import roadkit as rk
    monkeypatch.setattr(rk, "patch_dz", lambda x, y: np.where(np.asarray(x) == 2.0, -9.0, 0.0))
    laid.clear()
    R.lay(None, {}, builders, store=store, counts=n)                  # the bed under one road cut lower
    assert laid == ["10"]
    monkeypatch.setattr(R, "LEVELS", tmp_path)
    (tmp_path / "p1.json").write_text("{}")                           # one road's level line changed
    laid.clear()
    R.lay(None, {}, builders, store=store, counts=n)
    assert laid == ["1"]
    del sp["10"]                                                      # a road gone leaves no store behind
    R.lay(None, {}, builders, store=store)
    assert sorted(f.stem for f in store.glob("*.json")) == ["1", "2"]


# the ground each road texture's stones are set in, as the records that use it pair them on RoadStraight01's surface and
# skirt (Dragonborn.esm:031B39, _ResourcePack.esl:000131): under any other skirt the model's stone-by-stone cut shows
SET_IN = {"dlc2road01ash01.dds": "volcanic_ash_01.dds", "road01marshmud02_d.dds": "marshmud02_d.dds"}


def test_a_skins_skirt_is_the_ground_its_stones_are_set_in():
    skins = json.loads(RP.PIECES.read_text())["skins"]
    for name, s in skins.items():
        surface, skirt = (s[k][0].split("\\")[-1] for k in ("surface", "skirt"))
        assert SET_IN[surface] == skirt, name


def test_a_road_the_small_worlds_edge_cuts_keeps_its_committed_level(monkeypatch):
    """The bed under it is the province's, cut to that level: a level set anew from the block's land leaves the bodies
    under the bed (road 365, 2.2 m)."""
    from tools.newworld import roadpieces as R
    line = np.column_stack([np.arange(0.0, 7000.0, 35.0), np.zeros(200)])

    class Block:
        def held(self, x, y):
            return np.atleast_1d(x) < 3500.0

        def built(self, x, y):
            return np.zeros(len(np.atleast_1d(x)), bool)
    asked, runs_ = [], []

    def dry(F, P, skin, rid, s, a, c, out, faults, L):
        runs_.append((a, c))
        out += [{"x": float(s[i, 0]), "y": 0.0} for i in range(a, c + 5)]
    monkeypatch.setattr(R, "finished", lambda G: G)
    monkeypatch.setattr(R, "committed_level", lambda rid, s, b: asked.append(len(s)) or {"spans": [], "crossings": []})
    monkeypatch.setattr(R, "level_line", lambda *a: pytest.fail("the committed level was not taken"))
    monkeypatch.setattr(R, "lay_dry", dry)
    monkeypatch.setattr(R, "join_kit", lambda *a: None)
    P = {"skins": {"native": {"wet": "w"}}, "wet": {"w": {}}}
    out = []
    R.one(Block(), P, {"1": {"builder": "native", "class": "main"}}, "1", line[:100], {}, out, [], whole=line)
    assert asked == [200] and runs_ == [(0, 100)] and out and max(q["x"] for q in out) < 3500.0


def test_every_committed_level_line_stands_for_its_road():
    """The bed is cut to a road's committed line and its pieces are laid on it: a line that no longer stands for its
    road lays the pieces off their own bed. A renamed place never moves the key; a moved spine asks for new levels."""
    import json
    from tools.newworld import roadpieces as rp
    _, builders = rp.tables()
    sp, _, _ = rp.spines()
    off = [f.stem for f in sorted(rp.LEVELS.glob("p*.json"))
           if rp.committed_level(f.stem[1:], sp[f.stem[1:]], builders[f.stem[1:]]) is None]
    assert not off, f"run roadpieces.levels for {off}: their road moved since their level line was set"
    rid = next(iter(json.loads(f.read_text())["road_id"][1:] for f in sorted(rp.LEVELS.glob("p*.json"))))
    told = dict(builders[rid], **{"from": "another name", "reason": "another reason"})
    assert rp.pieces_key(rid, sp[rid], told) == rp.pieces_key(rid, sp[rid], builders[rid])
