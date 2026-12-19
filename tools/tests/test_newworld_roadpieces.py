"""The road-pieces stage's geometry and tables (tools/newworld/roadpieces.py)."""
import json
import math

import numpy as np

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
        assert r["class"] in ("main", "trail") and r["reason"] and r["cite"]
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
