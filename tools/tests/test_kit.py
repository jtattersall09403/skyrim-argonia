"""tools.places.kit: openings, phase, cells and pivot of a kit piece, on a made hall and on Skyrim's Imperial halls."""
from pathlib import Path

import numpy as np
import pytest

from tools.places import kit


def _hall(length=256.0, width=256.0, height=320.0, step=32.0):
    """A straight hall along Y, centred on the origin: floor, ceiling and two walls 16 thick (inner face, outer face,
    the strips that close them at the top, the bottom and both ends), both ends of the hall open."""
    xs, ys, zs = np.arange(-width / 2, width / 2 + 1, step), np.arange(-length / 2, length / 2 + 1, step), \
        np.arange(0, height + 1, step)
    verts, tris = [], []

    def quad_grid(a, b, f):
        base = len(verts)
        for u in a:
            for w in b:
                verts.append(f(u, w))
        n = len(b)
        for i in range(len(a) - 1):
            for j in range(n - 1):
                p = base + i * n + j
                tris.extend([(p, p + n, p + 1), (p + 1, p + n, p + n + 1)])
    quad_grid(xs, ys, lambda x, y: (x, y, 0.0))
    quad_grid(xs, ys, lambda x, y: (x, y, height))
    th = np.array([0.0, 16.0])
    for sx in (-1, 1):
        x0 = sx * width / 2
        quad_grid(ys, zs, lambda y, z: (x0, y, z))
        quad_grid(ys, zs, lambda y, z: (x0 + sx * 16, y, z))
        quad_grid(th, ys, lambda d, y: (x0 + sx * d, y, 0.0))
        quad_grid(th, ys, lambda d, y: (x0 + sx * d, y, height))
        for y0 in (-length / 2, length / 2):
            quad_grid(th, zs, lambda d, z: (x0 + sx * d, y0, z))
    return np.asarray(verts, float), np.asarray(tris, np.int64)


def test_a_straight_hall_opens_at_both_ends():
    v, t = _hall()
    ops = kit.openings(v, kit.rim_mask(v, t))
    assert sorted(o.dir for o in ops) == ["+Y", "-Y"]
    assert kit.phase([o.plane for o in ops], 128) == (0.0, True)
    assert kit.cells(-128, 128, 128) == [-1, 0]


def test_skyrims_imperial_halls():
    data = Path.home() / "games/skyrimse/Data/Skyrim - Meshes1.bsa"
    from tools.places.assets.nifglb import NIFDUMP
    if not data.exists() or not NIFDUMP.exists():
        pytest.skip("needs the game's archives and nifdump")
    from tools.places.assets.resolve import default
    r = default()
    want = {"imphall1way01": ["+Y", "-Y"], "imphall2way01": ["+Y", "-X"], "imphall3way01": ["+X", "+Y", "-Y"],
            "imphall4way01": ["+X", "+Y", "-X", "-Y"], "imphalldeadend01": ["-Y"]}
    for name, dirs in want.items():
        k = kit.measure(r.read(f"meshes\\dungeons\\imperial\\smallhall\\{name}.nif"))
        assert sorted(o["dir"] for o in k["openings"]) == sorted(dirs), name
        assert k["phase"] == [0.0, 0.0] and k["phase_agrees"] and k["pivot"] == [128.0, 128.0], name
    # A cross with a straight hall turned 90 to its east: the hall's west end meets the cross's east side.
    cross = kit.placed(kit.measure(r.read("meshes\\dungeons\\imperial\\smallhall\\imphall4way01.nif")), (0, 0), 0)
    hall = kit.placed(kit.measure(r.read("meshes\\dungeons\\imperial\\smallhall\\imphall1way01.nif")), (256, 256), 90)
    assert hall["pos"] == [384.0, 128.0]
    east = next(o for o in cross["openings"] if o["dir"] == "+X")
    west = next(o for o in hall["openings"] if o["dir"] == "-X")
    assert east["plane"] == west["plane"] == 256.0
    short = kit.measure(r.read("meshes\\dungeons\\imperial\\smallhall\\imphall1way64short01.nif"))
    assert not short["phase_agrees"]  # a half-module piece: off the 128 grid, on its 16-unit shifts


def test_a_two_room_ayleid_ruin_from_king_of_the_murkmire():
    """The marsh's Ayleid interior kit (King of the Murkmire, also in BM&V): two dead-end chambers joined by a wide
    hall close with no hole; without the second chamber the hall's end is the one hole."""
    from tools.places.assets.nifglb import NIFDUMP
    from tools.places.assets.resolve import default
    r = default()
    base = "meshes\\argonia\\ayleidruins\\interior\\widehalls\\"
    chamber, hall = (r.read(base + n) for n in ("arwhallcatacombwall01.nif", "arwhall01.nif"))
    if chamber is None or not NIFDUMP.exists():
        pytest.skip("needs King of the Murkmire's meshes and nifdump")
    c, h = kit.measure(chamber), kit.measure(hall)
    assert h["cells"] == [4, 4] and h["pivot"] == [256.0, 256.0]  # a 512 grid: four cells of 128 a side
    a = kit.placed(c, (0, 256), 180)
    b = kit.placed(h, (0, 256), 90)
    z = kit.placed(c, (512, -256), 0)
    assert (a["pos"], b["pos"], z["pos"]) == ([-256.0, 0.0], [256.0, 0.0], [768.0, 0.0])
    assert kit.unjoined([a, b, z]) == []
    left = kit.unjoined([a, b])
    assert [(i, o["dir"], o["plane"]) for i, o in left] == [(1, "+X", 512.0)]


def test_loreisian_entrance_grown_by_the_ayleid_kit():
    """King of the Murkmire's Loreisian (LoreisianInt01): its own entrance and first small hall, as KotM placed them,
    meet; grown east by a narrow-to-wide transition, a large hall and a dead end, nothing is left open."""
    from tools.places.assets.nifglb import NIFDUMP
    from tools.places.assets.resolve import default
    r = default()
    c = "meshes\\creationclub\\_shared\\dungeons\\ayleidruins\\interior\\"
    names = ["arnhallstairsentrance01", "arnhall01", "arwhalltransnarrow01", "arwhall01", "arwhalldeadend01"]
    got = [r.read(c + n + ".nif") for n in names]
    if None in got or not NIFDUMP.exists():
        pytest.skip("needs the Ayleid kit's meshes and nifdump")
    m = [kit.measure(b) for b in got]
    assert (m[3]["pivot"], m[3]["phase"]) == ([192.0, 256.0], [64.0, 0.0])
    lay = [kit.placed_at(m[0], (-288, 2992, 224), 0), kit.placed_at(m[1], (288, 2992, 96), 270),   # KotM's own refs
           kit.placed_at(m[2], (864, 2992, 96), 0), kit.placed_at(m[3], (1248, 2992, 96), 0),
           kit.placed_at(m[4], (1760, 2992, 96), 0)]
    assert kit.unjoined(lay[:2]) == [(1, lay[1]["openings"][0])]   # the source's pair meets; the hall's far end open
    assert kit.unjoined(lay) == []
    assert [(i, o["dir"], o["plane"]) for i, o in kit.unjoined(lay[:4])] == [(3, "+X", 1568.0)]


def _box(drop: str | None = None, size=512.0, height=320.0):
    """A closed room as triangles (n, 3, 3): floor, ceiling and four walls; `drop` leaves one wall out (+X)."""
    s, h = size / 2, height
    q = {"floor": [(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], "ceil": [(-s, -s, h), (s, -s, h), (s, s, h), (-s, s, h)],
         "+X": [(s, -s, 0), (s, s, 0), (s, s, h), (s, -s, h)], "-X": [(-s, -s, 0), (-s, s, 0), (-s, s, h), (-s, -s, h)],
         "+Y": [(-s, s, 0), (s, s, 0), (s, s, h), (-s, s, h)], "-Y": [(-s, -s, 0), (s, -s, 0), (s, -s, h), (-s, -s, h)]}
    tris = []
    for k, (a, b, c, d) in q.items():
        if k != drop:
            tris += [(a, b, c), (a, c, d)]
    return np.asarray(tris, float)


def test_a_closed_room_is_sealed_and_a_missing_wall_leaks():
    assert kit.leaks(_box(), [[0, 0, 96]]) == []
    got = kit.leaks(_box("+X"), [[0, 0, 96]])
    assert len(got) == 1 and all(d[0] > 0 for d in got[0]["dirs"])     # every leak looks out through the +X side
    assert len(kit.floor_points(_box())) == 16                          # the floor's 128 squares, one point each


def test_world_tris_turn_as_a_reference_turns():
    v = np.array([[0.0, 100.0, 0.0], [1.0, 100.0, 0.0], [0.0, 101.0, 0.0]])
    w = kit.world_tris(v, np.array([[0, 1, 2]]), [10, 0, 0], np.pi / 2)
    assert np.allclose(w[0, 0], [110.0, 0.0, 0.0], atol=1e-6)          # at 90 degrees +Y faces +X


def test_kit_faces_reads_a_one_sided_wall_and_its_top():
    """A retaining face: one quad facing -X is finished from -X and an open back from +X; a floor is a top."""
    from tools.places.kit import faces

    wall = np.array([[[0, -128, 0], [0, -128, 256], [0, 128, 256]], [[0, -128, 0], [0, 128, 256], [0, 128, 0]]], float)
    floor = np.array([[[0, -128, 256], [256, -128, 256], [256, 128, 256]], [[0, -128, 256], [256, 128, 256], [0, 128, 256]]], float)
    tris = np.concatenate([wall, floor])
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    normals[:2] = -np.abs(normals[:2])  # the wall faces -X
    normals[2:] = np.abs(normals[2:])  # the floor faces up
    s = faces.sides(tris, normals, grid=4)
    assert s["-X"]["finished"] > 0.9
    assert s["+X"]["finished"] == 0 and s["+X"]["back"] > 0
    t = faces.tops(tris, normals)
    assert t[0]["z"] == 256.0 and t[0]["area"] == 65536


def test_room_walk_makes_its_work_folder_in_a_fresh_out(tmp_path, monkeypatch):
    """A fresh worktree's out/places has no tmp/ yet: room_walk makes it, never fails on a missing folder."""
    from tools.places import build
    from tools.places.draft import io
    monkeypatch.setattr(io, "BUNDLES", tmp_path / "places" / "bundles")
    monkeypatch.setattr(kit, "room_rows", lambda place, space: [])
    seen = {}

    def recast(rows, work, space, **kw):
        seen["work"] = work
        assert work.is_dir()
        return [(0.0, 0.0, 0.0), (64.0, 0.0, 0.0), (0.0, 64.0, 0.0)], [(0, 1, 2)]
    monkeypatch.setattr(build, "recast_refs", recast)
    kit.room_walk("p", "s", [])
    assert seen["work"].parent == tmp_path / "places" / "tmp"
