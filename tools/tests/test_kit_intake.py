"""kit_intake: kit bases keep their keys across reruns, and a place's refs carry the kit's pose and our kit key."""
import json

from tools.places import kit_intake as K


def _draft(tmp, bases, refs):
    d = tmp / "ProjectDraft"
    (d / "refs").mkdir(parents=True)
    (d / "bases.json").write_text(json.dumps(bases))
    (d / "refs" / "cy-001.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    return d


def _base(sig="STAT"):
    return {"edid": "x", "sig": sig, "model": "Argonia\\Gideon\\x.nif", "obnd": [-1, -2, -3, 1, 2, 3]}


def test_keys_are_stable_and_new_models_append(tmp_path):
    table = tmp_path / "kit.json"
    d = _draft(tmp_path, {"b": _base(), "a": _base()}, [])
    first = K.statics(d, "gideon", table)
    assert sorted(first) == ["ArgoniaOwn.esp:0E0000", "ArgoniaOwn.esp:0E0001"]
    (d / "bases.json").write_text(json.dumps({"a": _base(), "b": _base(), "0new": _base("DOOR")}))
    second = K.statics(d, "gideon", table)
    assert {k: v["kit"] for k, v in second.items()} == {"ArgoniaOwn.esp:0E0000": "a", "ArgoniaOwn.esp:0E0001": "b",
                                                        "ArgoniaOwn.esp:0E0002": "0new"}
    assert second["ArgoniaOwn.esp:0E0000"]["model"] == "Argonia/Gideon/x.nif"
    assert second["ArgoniaOwn.esp:0E0000"]["bounds"] == [[-1, -2, -3], [1, 2, 3]]


def test_place_rows_take_their_sections(tmp_path):
    table = tmp_path / "kit.json"
    ref = {"id": "k1", "base": "ArgoniaOwn.esp:a", "pos": [1.23456, 2, 3], "rx": 0, "ry": 0, "rz": 1.5, "scale": 1,
           "section": "Watch tower"}
    d = _draft(tmp_path, {"a": _base()}, [ref, {**ref, "id": "k2", "section": "Gideon gate"}])
    t = K.statics(d, "gideon", table)
    rows = K.place_rows(d, "imperial-ruin-m25-m85", ["Watch"], [], "gideon", t)
    assert len(rows) == 1
    r = rows[0]
    assert r["base"] == "ArgoniaOwn.esp:0E0000" and r["rot"] == [0, 0, 1.5] and r["pos"] == [1.235, 2, 3]
    assert r["id"].startswith("imperial-ruin-m25-m85.") and r["seat"] == {"mode": "free"}
    assert rows == K.place_rows(d, "imperial-ruin-m25-m85", ["Watch"], [], "gideon", t)   # ids stable


def test_ground_cells_go_to_one_place_and_edges_agree():
    import numpy as np
    from tools.places.kit_ground import rows_by_place
    xs = np.arange(0, 4096 * 2 + 1, 128, dtype=float)
    X, Y = np.meshgrid(xs, xs)
    applied = np.full(X.shape, 1.0)          # one metre everywhere: 70 units -> 72 on the 8-unit step
    got = rows_by_place(X, Y, applied, {"a": (100.0, 100.0), "b": (8000.0, 8000.0)})
    cells_a = {tuple(r["cell"]) for r in got["a"]}
    cells_b = {tuple(r["cell"]) for r in got["b"]}
    assert not cells_a & cells_b and (1, 1) in cells_b and (0, 0) in cells_a
    r00 = next(r for r in got["a"] if r["cell"] == [0, 0])
    assert len(r00["verts"]) == 33 * 33 and {v[2] for v in r00["verts"]} == {72.0}


def test_studio_serves_a_kit_source_bundle_made_on_demand(tmp_path, monkeypatch):
    """The studio page asks for src.kit.<place> first; the server makes it as every other reader does."""
    import asyncio
    from types import SimpleNamespace

    from tools.places.studio import server

    made = []
    monkeypatch.setattr(K, "ensure_bundle", lambda bid, root: made.append((bid, root)) or True)
    cfg = SimpleNamespace(out=tmp_path)
    req = SimpleNamespace(match_info={"bundle_id": "src.kit.giovesse", "path": "bundle.json"}, app={"cfg": cfg})
    resp = asyncio.run(server.bundle_file(req))
    assert made == [("src.kit.giovesse", tmp_path / "bundles")]
    assert resp.status == 404   # nothing made in this empty folder: the usual answer, never an error


def test_paint_rows_go_to_the_nearest_place_with_our_texture():
    from tools.places.kit_intake import paint_rows
    intent = {"rows": [{"id": "paint.0001", "edid": "G", "brush": "soft", "strength": 1.0, "size": 100,
                        "polygon": [[0, 0], [10, 0], [10, 10]], "why": "w"},
                       {"id": "paint.0002", "edid": "G", "brush": "soft", "strength": 1.0, "size": 100,
                        "points": [[1000, 0, 1], [1010, 0, 1]], "why": "x"}]}
    out = paint_rows(intent, {"G": "P.esm:000001"}, {"a": (0, 0), "b": (1000, 0)})
    assert [r["id"] for r in out["a"]] == ["paint.0001"] and out["b"][0]["id"] == "paint.0001"
    assert out["b"][0]["texture"] == "P.esm:000001" and "edid" not in out["b"][0]
