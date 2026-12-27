"""Derived far-off models (tools/newworld/world/lodmodels.py): every vertex of a simplified shape is the source's own,
and a model that fails a check is never handed on."""
import collections
import struct

import numpy as np
import pytest

from tools.newworld.world import lodmodels, lodplan


def tube(n=24, rings=12, length=600.0, radius=40.0):
    """A log: a tube with a UV seam (the seam column's vertices doubled) and UVs tiling along it."""
    P, UV, I = [], [], []
    for r in range(rings + 1):
        for c in range(n + 1):  # column n repeats column 0's position with u = 1
            a = 2 * np.pi * (c % n) / n
            P.append([radius * np.cos(a), length * r / rings, radius * np.sin(a)])
            UV.append([c / n, 3.0 * r / rings])
    for r in range(rings):
        for c in range(n):
            a, b = r * (n + 1) + c, (r + 1) * (n + 1) + c
            I += [[a, b, a + 1], [a + 1, b, b + 1]]
    P = np.array(P)
    return {"P": P, "N": P / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-9), "UV": np.array(UV), "C": None,
            "I": np.array(I), "tex": ["textures\\bark.dds", "textures\\bark_n.dds"], "two_sided": False, "alpha_test": False,
            "area": 1.0}


def test_a_simplified_shape_keeps_only_the_sources_own_vertices():
    src = tube()
    out = lodmodels.simplify(src, 120)
    assert 0 < len(out["I"]) <= 140 < len(src["I"])
    have = {tuple(np.round(p, 3)) for p in src["P"]}
    assert all(tuple(np.round(p, 3)) in have for p in out["P"])  # positions: the bounds cannot grow
    uvs = {tuple(np.round(u, 5)) for u in src["UV"]}
    assert all(tuple(np.round(u, 5)) in uvs for u in out["UV"])  # UVs: none leaves the source's range
    assert out["I"].max() < len(out["P"]) and len(out["N"]) == len(out["P"])
    # the seam stays closed: every edge of the welded surface is still shared by two triangles, bar the two open ends
    w = {tuple(np.round(p, 3)): i for i, p in enumerate(out["P"])}
    weld = np.array([w[tuple(np.round(p, 3))] for p in out["P"]])
    edges = collections.Counter()
    for t in weld[out["I"]]:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges[(min(a, b), max(a, b))] += 1
    open_edges = [e for e, k in edges.items() if k == 1]
    ys = {round(float(out["P"][np.nonzero(weld == v)[0][0]][1])) for e in open_edges for v in e}
    assert ys <= {0, 600}


def test_a_shape_under_its_target_is_left_as_it_is():
    src = tube(n=6, rings=2)
    assert lodmodels.simplify(src, 500) is src


def test_the_shapes_file_is_what_niflod_reads():
    s = tube(n=4, rings=1)
    raw = lodmodels.shapes_file([s])
    assert raw[:4] == b"NLOD" and struct.unpack_from("<I", raw, 4)[0] == 1
    nv, nt, flags = struct.unpack_from("<III", raw, 8)
    assert (nv, nt, flags) == (len(s["P"]), len(s["I"]), 1)
    tex0 = struct.unpack_from("<H", raw, 20)[0]
    assert raw[22:22 + tex0] == b"textures\\bark.dds"
    assert len(raw) == 20 + 2 + tex0 + 2 + len(s["tex"][1]) + nv * 4 * (3 + 2 + 3) + nt * 3 * 2


def test_the_lod_model_goes_where_dyndolod_and_the_plan_look():
    assert lodmodels.lod_path("Argonia\\Trees\\LogLarge01.nif") == "lod\\argonia\\trees\\loglarge01_lod.nif"
    have = {"lod\\argonia\\trees\\loglarge01_lod.nif"}
    assert lodplan.lod_model("argonia\\trees\\loglarge01.nif", lambda p: b"x" if p in have else None) == "lod\\argonia\\trees\\loglarge01_lod.nif"


@pytest.mark.skipif(not lodmodels.NIFLOD.exists(), reason="niflod not built (tools/newworld/niflod/build.sh)")
def test_a_written_model_reads_back_as_skyrims_lod_models_are_laid_out(tmp_path):
    import subprocess
    s = lodmodels.simplify(tube(), 100)
    (tmp_path / "s.bin").write_bytes(lodmodels.shapes_file([s]))
    subprocess.run([str(lodmodels.NIFLOD), str(tmp_path / "s.bin"), str(tmp_path / "o.nif")], check=True, capture_output=True)
    inf = lodmodels.info(tmp_path / "o.nif")
    assert inf["root"] == "BSFadeNode" and set(inf["blocks"]) == {"BSFadeNode", "BSTriShape", "BSLightingShaderProperty", "BSShaderTextureSet"}
    sh = inf["shapes"][0]
    assert sh["tris"] == len(s["I"]) and sh["parent"] == "BSFadeNode" and sh["shader_type"] == 0
    assert (sh["flags1"], sh["flags2"]) == (0x80400300, 0x8001) and sh["tex"][:2] == s["tex"] and sh["normals"] and sh["tangents"]
    # and the checks refuse a model that is not the source's shape
    nums, faults = lodmodels.verify((tmp_path / "o.nif").read_bytes(), [tube(length=2000.0)], 100, lambda t: b"x")
    assert any("fall short" in f for f in faults)
    nums, faults = lodmodels.verify((tmp_path / "o.nif").read_bytes(), [tube()], 100, lambda t: None)
    assert nums["triangles"] == len(s["I"]) and all("texture not in the profile" in f for f in faults) and faults


def test_targets_keep_every_block_within_the_budget_or_give_none():
    def row(src, model, tris):
        return {"mech": "none", "heavy": True, "source": src, "model": model, "triangles": tris}
    rows = [row("a", "log.nif", 4000), row("b", "stump.nif", 3000), row("c", "root.nif", 2000)]
    blocks = {"a": {4: collections.Counter({(0, 0): 5})}, "b": {4: collections.Counter({(0, 0): 10, (1, 0): 40})},
              "c": {4: collections.Counter({(5, 5): 5000})}}
    load = {4: collections.Counter({(1, 0): 1327}), 8: collections.Counter()}
    t = lodplan.lod_targets(rows, blocks, load)
    assert t["log.nif"] == round(4000 * lodplan.LOD_RATIO)  # Skyrim's own share where there is room
    assert t["stump.nif"] == (lodplan.BUDGET[4] - 1327) // 40  # lowered to fit its densest block beside the full-model rules
    assert "root.nif" not in t  # 5,000 refs in a block: under LOD_MIN triangles each, so none
    for k in ((0, 0), (1, 0)):
        assert load[4][k] + sum(blocks[r["source"]][4][k] * t.get(r["model"], 0) for r in rows) <= lodplan.BUDGET[4]


class Plan:
    """A plugin folder whose plan asks for far models, with the maker and the store stood in for."""

    def __init__(self, tmp, monkeypatch):
        self.tmp, self.made, self.kept = tmp, [], {}
        (tmp / "plugin/map").mkdir(parents=True)
        monkeypatch.setattr(lodmodels, "NIFLOD", tmp)

        def make(raw, target, read_tex, square=False):
            self.made.append(raw)
            return raw + b" far", {"triangles": 50}, []
        monkeypatch.setattr(lodmodels, "make", make)

    def store(self, f, digest, back=False):
        if back and digest in self.kept:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(self.kept[digest])
        elif not back:
            self.kept[digest] = f.read_bytes()
        return digest in self.kept

    def build(self, targets, source=lambda m: m.encode(), **kw):
        import json
        (self.tmp / "plugin/map/lodplan.json").write_text(json.dumps({"lod_targets": targets}))
        self.made.clear()
        return lodmodels.build(self.tmp / "plugin", self.tmp / "out", source, lambda t: b"", store=self.store, **kw)


def test_a_far_model_once_made_is_used_as_made_whatever_moves(tmp_path, monkeypatch):
    p = Plan(tmp_path, monkeypatch)
    a = p.build({"a.nif": 60, "b.nif": 60})
    assert p.made == [b"a.nif", b"b.nif"]
    b = p.build({"a.nif": 40, "c.nif": 60}, source=lambda m: m.encode() + b" new version")
    assert p.made == [b"c.nif new version"]                       # only the one never made
    assert b["models"]["a.nif"]["sha256"] == a["models"]["a.nif"]["sha256"] and "b.nif" in b["models"]
    assert len(b["moved"]) == 2 and all("a.nif" in m for m in b["moved"])          # its source and its target: said, not done


def test_an_edit_makes_the_far_model_it_is_for_and_no_other(tmp_path, monkeypatch):
    p = Plan(tmp_path, monkeypatch)
    p.build({"a.nif": 60, "b.nif": 60})
    with pytest.raises(SystemExit, match="--why"):
        p.build({"a.nif": 60, "b.nif": 60}, again=("a.nif",))
    p.build({"a.nif": 60, "b.nif": 60}, source=lambda m: m.encode() + b"2", again=("a.nif",), why="its full model was edited")
    assert p.made == [b"a.nif2"]


def test_an_altered_far_model_stops_the_run_and_a_lost_one_comes_back(tmp_path, monkeypatch):
    p = Plan(tmp_path, monkeypatch)
    d = p.build({"a.nif": 60})
    f = tmp_path / "out/meshes" / d["models"]["a.nif"]["lod"].replace("\\", "/")
    was = f.read_bytes()
    f.unlink()
    p.build({"a.nif": 60})
    assert f.read_bytes() == was and not p.made
    f.write_bytes(b"other")
    with pytest.raises(SystemExit, match="altered with no edit"):
        p.build({"a.nif": 60})


def house(at=(0.0, 0.0), seed=0):
    """A house in one soup: four walls and a pitched roof cut into many small squares, a jug inside that nobody sees."""
    quads = []
    x0, y0 = at
    for a, b in (((0, 0), (600, 0)), ((600, 0), (600, 400)), ((600, 400), (0, 400)), ((0, 400), (0, 0))):
        quads.append(((*a, 0), (b[0] - a[0], b[1] - a[1], 0), (0, 0, 300)))
    quads += [((0, 0, 300), (600, 0, 0), (0, 200, 150)), ((600, 400, 300), (-600, 0, 0), (0, -200, 150)), ((250, 180, 20), (30, 0, 0), (0, 0, 30))]
    P, I, UV = [], [], []
    for o, u, v in quads:
        n = 12
        for i in range(n):
            for j in range(n):
                k = len(P)
                for s, t in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    q = np.array(o, float) + np.array(u) * s / n + np.array(v) * t / n
                    P.append(q + (x0, y0, 0))
                    UV.append((np.linalg.norm(np.array(u)) * s / n / 100, np.linalg.norm(np.array(v)) * t / n / 100))
                I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return {"P": np.array(P), "UV": np.array(UV), "I": np.array(I), "N": None, "C": None, "tex": ["a.dds", "a_n.dds"],
            "two_sided": False, "alpha_test": False, "area": 1.0}


def test_a_city_square_is_drawn_by_its_flat_faces_and_what_is_never_seen_is_left_out():
    from tools.newworld.world import squares
    src = house()
    done, share = squares.far([src], 40, rays=200)
    P, n = done[0]["P"], sum(len(p["I"]) for p in done)
    assert n <= 14 and share > 0.95                                 # six faces, not 2,016 triangles
    assert np.abs(P.min(0) - src["P"].min(0)).max() < 20 and np.abs(P.max(0) - src["P"].max(0)).max() < 20
    # the texture keeps its size on the faces: 100 units a repeat
    for p in done:
        for t in p["I"]:
            e = np.linalg.norm(p["P"][t[1]] - p["P"][t[0]])
            assert abs(np.linalg.norm(p["UV"][t[1]] - p["UV"][t[0]]) * 100 - e) < 0.05 * e
    few, less = squares.far([src], 4, rays=200)
    assert sum(len(p["I"]) for p in few) <= 4 and less < share      # the faces seen most first


def test_the_kits_models_are_told_apart_by_what_they_draw():
    from tools.newworld.world import squares
    assert squares.is_square("Argonia/Gideon/blocks/gideon_m2_m1.nif") and not squares.is_square("Argonia\\Gideon\\ARGGidHouse.nif")
    assert squares.is_carrier("Argonia\\Joined\\solids\\57aa.nif") and not squares.is_joined("Argonia\\Joined\\solids\\57aa.nif")
    assert squares.is_joined("Argonia\\Joined\\57aa.nif")


def test_no_far_model_stands_for_a_tree_of_the_forest_and_an_old_name_is_given_todays(tmp_path, monkeypatch):
    import json
    p = Plan(tmp_path, monkeypatch)
    p.build({"rock.nif": 60, "hist.nif": 60})
    mf = tmp_path / "out/manifest.json"
    d = json.loads(mf.read_text())
    old = tmp_path / "out/meshes/lod/rock_lod_0.nif"
    (tmp_path / "out/meshes/lod/rock_lod.nif").rename(old)
    d["models"]["rock.nif"]["lod"] = "lod\\rock_lod_0.nif"
    mf.write_text(json.dumps(d))
    (tmp_path / "plugin/map/lodplan.json").write_text(json.dumps({"lod_targets": {"rock.nif": 60}, "tree_models": ["hist.nif"]}))
    p.made.clear()
    b = lodmodels.build(tmp_path / "plugin", tmp_path / "out", lambda m: m.encode(), lambda t: b"", store=p.store)
    assert not p.made and list(b["models"]) == ["rock.nif"] and b["models"]["rock.nif"]["lod"] == "lod\\rock_lod.nif"
    assert not old.exists() and [f.name for f in (tmp_path / "out/meshes/lod").iterdir()] == ["rock_lod.nif"]
