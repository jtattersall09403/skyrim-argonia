import numpy as np

from tools.newworld import roadkit, roadpieces


def test_simplify_keeps_ends_and_corners():
    p = np.array([[0, 0], [1, 0.01], [2, 0], [2, 1], [2, 2]], float)
    q = roadkit.simplify(p, 0.1)
    assert (q[0] == p[0]).all() and (q[-1] == p[-1]).all()
    assert any((q == [2, 0]).all(1))
    assert not any((q == [1, 0.01]).all(1))


def test_held_run_mask_takes_the_longest_run():
    s = np.arange(10)[:, None] * np.ones((1, 2))
    k = np.array([1, 1, 0, 1, 1, 1, 1, 0, 1, 0], bool)
    assert (roadpieces.held_run_mask(s, k)[:, 0] == [3, 4, 5, 6]).all()


def test_pieces_split_to_the_edge_limit():
    # the kit-side shim imports the kit at load; its pieces() is plain numpy: read it by source
    src = roadkit.SHIM.read_text()
    a = src.index("PIECE = ")
    b = src.index("def worn(")
    ns = {"np": np, "W": {}}
    exec(src[a:b], ns)
    tris = ns["pieces"]([np.array([[0, 0, 0], [5, 0, 0], [0, 5, 0]], float)])
    assert all(max(np.linalg.norm(t[(i + 1) % 3] - t[i]) for i in range(3)) <= ns["PIECE"] for t in tris)
    assert abs(sum(np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) / 2 for t in tris) - 12.5) < 1e-6


def test_shim_key_moves_only_for_the_code_a_route_runs(tmp_path, monkeypatch):
    # a route on committed levels never runs the kit's settle; one with no crossing never runs the spans hook
    import json
    shim = tmp_path / "shim.py"
    base = roadkit.SHIM.read_text()
    shim.write_text(base)
    monkeypatch.setattr(roadkit, "SHIM", shim)
    plans = {"surveyed": [[0, 0, 1], [10, 0, 1]], "spans": [[0, 0, 1], [10, 0, 1]], "plan": [[0, 0], [10, 0]]}
    dirs = {}
    for name, line in plans.items():
        d = tmp_path / name
        d.mkdir()
        prm = {"line": line, **({"spans": [{"from": 2, "to": 8}]} if name == "spans" else {})}
        (d / "plan.json").write_text(json.dumps({"site": [{"parameters": prm}]}))
        dirs[name] = d

    def keys():
        roadkit._shim_key.cache_clear()
        return {k: roadkit.shim_key(d) for k, d in dirs.items()}
    k0 = keys()
    shim.write_text(base.replace("    total = float(roadway.chain(", "    total = float(roadway.chain(  # edit\n        ", 1))
    k1 = keys()
    assert k1["surveyed"] == k0["surveyed"] and k1["spans"] == k0["spans"] and k1["plan"] != k0["plan"]
    shim.write_text(base.replace('        if key == "Viaduct":', '        if key == "Viaduct":  # edit', 1))
    k2 = keys()
    assert k2["surveyed"] == k0["surveyed"] and k2["spans"] != k0["spans"] and k2["plan"] != k0["plan"]


def test_the_cut_layer_carries_a_proof_of_its_level_lines(tmp_path, monkeypatch):
    """road-levels is proved by its layer's key (worldfile.py proof): current on its own lines, stale when one moves or
    the layer is touched, never stale for want of a stamp."""
    import hashlib
    import json
    from tools.newworld import roadkit as K
    lv = tmp_path / "levels"
    lv.mkdir()
    (lv / "38.json").write_text('{"z": [1, 2]}')
    layer = tmp_path / "ground_patches.jsonl"
    monkeypatch.setattr(K, "LEVELS", lv)
    monkeypatch.setattr(K, "LAYER", layer)
    monkeypatch.setattr(K, "LAYER_KEY", tmp_path / "ground_patches.key.json")
    monkeypatch.setattr(K, "ground_id", lambda: "hills 1")
    assert K.layer_current()                                   # no layer, no key
    layer.write_text('{"id":"roadkit.1.2"}\n')
    K.LAYER_KEY.write_text(json.dumps({"key": K.layer_key(), "body": hashlib.sha256(layer.read_bytes()).hexdigest()}))
    assert K.layer_current() is None
    (lv / "38.json").write_text('{"z": [1, 3]}')
    assert "level line" in K.layer_current()
    (lv / "38.json").write_text('{"z": [1, 2]}')
    monkeypatch.setattr(K, "ground_id", lambda: "hills 2")
    assert K.layer_current()                                   # the land under the roads moved
    monkeypatch.setattr(K, "ground_id", lambda: "hills 1")
    assert K.layer_current() is None
    layer.write_text("")
    assert "changed" in K.layer_current()
