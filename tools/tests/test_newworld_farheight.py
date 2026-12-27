"""The far trees against their full models: the leaves TexGen's fixed alpha test would drop (lodplan.leaf_kept,
recolour.leaf_alpha) and the height the laid LOD stands them at (farheight)."""
import json
import struct

import numpy as np

from tools.newworld.world import farheight, lodkeys, lodplan, recolour


def _dxt3(alpha):
    """A DXT3 DDS header over one 4x4 block a 4-bit alpha value."""
    blocks = b"".join(bytes([a | a << 4]) * 8 + b"\x11\x22\x33\x44\x00\x00\x00\x00" for a in alpha)
    return b"DDS " + b"\0" * 80 + b"DXT3" + b"\0" * 40 + blocks


def test_leaf_alpha_draws_the_same_texels_at_the_models_test_and_at_128():
    raw = _dxt3(range(16))
    out = recolour.leaf_alpha(raw, 70)
    a = np.frombuffer(raw, np.uint8, offset=128).reshape(-1, 16)
    b = np.frombuffer(out, np.uint8, offset=128).reshape(-1, 16)
    was, now = (a[:, 0] & 15).astype(int) * 17, (b[:, 0] & 15).astype(int) * 17
    assert np.array_equal(was > 70, now > 70) and np.array_equal(was > 70, now >= 128)
    assert np.array_equal(b[:, 0] & 15, b[:, 0] >> 4)
    assert np.array_equal(a[:, 8:], b[:, 8:]) and raw[:128] == out[:128]


def test_preflight_names_a_tree_whose_billboard_loses_its_leaves(monkeypatch):
    kept = {"bare.nif": (0.11, {"leaf.dds": (0.28, 0.02), "twig.dds": (0.18, 0.11)}), "green.nif": (0.9, {}), "rock.nif": None}
    monkeypatch.setattr(lodplan, "leaf_kept", lambda m, read, tex: kept[m])
    got = lodplan.bare_billboards([{"edid": e, "model": m} for e, m in (("A", "bare.nif"), ("B", "bare.nif"), ("C", "green.nif"), ("D", "rock.nif"))], None, None)
    assert len(got) == 1 and got[0].startswith("A, B:") and "leaf.dds" in got[0] and "twig.dds" not in got[0]


def test_every_corrected_leaf_texture_is_keyed_into_texgen():
    rows = json.loads(lodkeys.LEAVES.read_text())["textures"]
    assert {r["alpha_test"] for p, r in rows.items() if "gkbbranch1" in p} == {70}


REF = {"base": "b", "edid": "Mangrove", "x": 5000.0, "y": -3000.0, "z": 100.0, "scale": 8.0, "fid": "00ABCD", "low": -126.0}


def _btt(z):
    return struct.pack("<iii", 1, 0, 1) + struct.pack("<fffffIii", REF["x"], REF["y"], z, 0.0, 8.0, 0x0A00ABCD, 0, 0)


def test_an_unscaled_shift_fails_and_the_full_models_depth_passes(tmp_path):
    f = tmp_path / "W.4.0.-4.btt"
    f.write_bytes(_btt(100.0 - 126.0))          # DynDOLOD's own: the shift with no scale
    assert farheight.check(tmp_path, [REF], {}) == 1
    assert abs(farheight.measure(tmp_path, [REF], {})[0][1] - 882.0) < 1e-3
    f.write_bytes(_btt(100.0 - 126.0 * 8))
    assert farheight.check(tmp_path, [REF], {}) == 0


def test_a_billboard_in_object_lod_is_found_among_other_vertices():
    w, s = 630.0, 8.0
    lo, hi, h = 100.0 - 1008.0, 5000.0, w * s / 2
    c, n = np.cos(0.7) * h, np.sin(0.7) * h
    quad = [(5000 + a * c, -3000 + a * n, z) for a in (1, -1) for z in (lo, hi)] + [(5000 - a * n, -3000 + a * c, z) for a in (1, -1) for z in (lo + 80, hi)]
    other = [(5000 + h, -3000.0, -4000.0), (0.0, 0.0, -9000.0)]   # a lone vertex at the same distance has no opposite
    assert abs(farheight.quad_bottom(np.array(quad + other), REF, w) - (lo - 100.0) / s) < 1e-6    # in the ref's own frame
    assert farheight.quad_bottom(np.array(other), REF, w) is None
    # a tree that leans: its billboard leans with it and is found all the same
    from tools.navmesh import pose
    lean = {**REF, "rot": [0.12, -0.08, 2.0]}
    o = np.array([5000.0, -3000.0, 100.0])
    assert abs(farheight.quad_bottom((np.array(quad) - o) @ pose.rotation(*lean["rot"]).T + o, lean, w) - (lo - 100.0) / s) < 1e-3


def test_no_far_tree_found_is_a_failure(tmp_path):
    assert farheight.check(tmp_path, [REF], {}) == 1 and farheight.check(tmp_path, [], {}) == 0


def test_blocks_are_the_mainlands_own_that_hold_the_deep_trees():
    ls = [r"Meshes\terrain\W\Trees\W.4.0.-4.btt", r"Meshes\terrain\W\Objects\W.4.0.-4.bto", r"Meshes\terrain\W\Objects\W.8.0.-8.bto",
          r"Meshes\terrain\W\Objects\W.4.4.0.bto", r"Meshes\terrain\Isle\Objects\Isle.4.0.-4.bto"]
    assert farheight.pick(ls, [REF], "W") == [ls[0].replace("\\", "/"), ls[1].replace("\\", "/")]
