"""A convex solid comes back closed from the walking mesh's reader, so a tilted slab or ramp keeps the face a person walks on."""
import numpy as np

from tools.navmesh import meshes, nif


def slab(n, tilt):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    p = np.array([(4 * np.cos(t), 3.5 * np.sin(t), z) for t in a for z in (0.0, -0.3)])
    c, s = np.cos(tilt), np.sin(tilt)
    return p @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T


def test_a_tilted_slab_keeps_its_top():
    p = slab(30, 0.36)
    t = nif._hull_tris(p, whole=True)
    assert nif.shut(t)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) / 2
    top = n[n[:, 2] > 0.9 * np.linalg.norm(n, axis=1)]
    want = 30 / 2 * 4 * 3.5 * np.sin(2 * np.pi / 30)
    assert abs(np.linalg.norm(top, axis=1).sum() - want) < 0.01 * want


def test_a_solid_that_closed_is_read_as_before(monkeypatch):
    monkeypatch.setattr(nif, "_closed_hull", lambda *a: 1 / 0)
    assert nif.shut(nif._hull_tris(np.array([(x, y, z) for x in (0, 2.0) for y in (0, 1.0) for z in (0, 0.5)]), whole=True))


def test_what_the_reader_before_kept_is_taken_over_but_for_an_open_solid(tmp_path, monkeypatch):
    monkeypatch.setattr(meshes, "COLLISION_CACHE", tmp_path)
    box = nif._box_tris(np.zeros(3), np.ones(3))
    for name, tris in ((b"no hull", box[:4]), (b"bhkConvexVerticesShape shut", box), (b"bhkConvexVerticesShape open", box[:-1])):
        with monkeypatch.context() as m:
            m.setattr(meshes, "_reader_key", lambda: meshes.BEFORE_SHUT)
            meshes.store_collision(name, nif.Collision(tris, np.ones(len(tris), np.uint8), {}))
    assert len(meshes.cached_collision(b"no hull").tris) == 4
    assert len(meshes.cached_collision(b"bhkConvexVerticesShape shut").tris) == 12
    assert len(meshes.cached_collision(b"bhkConvexVerticesShape open").tris) == len(box) - 1    # a carried model: as before
    assert len(meshes.cached_collision(b"bhkConvexVerticesShape shut", whole=True).tris) == 12
    assert meshes.cached_collision(b"bhkConvexVerticesShape open", whole=True) is None


def test_a_whole_reading_is_never_given_to_the_worlds_mesh(tmp_path, monkeypatch):
    """Teel-Fen, 2026-12-25: a kit model's whole reading was kept as the plain one, and every lane shares the store."""
    monkeypatch.setattr(meshes, "COLLISION_CACHE", tmp_path)
    whole, plain = (nif.Collision(np.zeros((n, 3, 3)), np.ones(n, np.uint8), {}) for n in (12, 10))
    meshes.store_collision(b"one mesh", whole, True)
    assert meshes.cached_collision(b"one mesh") is None
    meshes.store_collision(b"one mesh", plain)
    assert [len(meshes.cached_collision(b"one mesh", w).tris) for w in (True, False)] == [12, 10]


def test_only_our_kits_models_are_read_whole():
    """Every world cell under a cypress was made with the cypress as the reader first saw it (24 December 2026)."""
    assert meshes.own_kit("Argonia\\Gideon\\anything.nif") and meshes.own_kit("argonia/thorn/a.nif")
    for m in ("landscape\\trees\\cypress2.nif", "argonia\\trees\\cypress2.nif", "Argonia\\Road28\\bed.nif", "Argonia\\an-wamasu\\x.nif"):
        assert not meshes.own_kit(m)
    p = slab(30, 0.36)
    assert not nif.shut(nif._hull_tris(p))


def test_a_link_into_a_cell_beside_the_cut_is_not_a_difference():
    """`against`: a neighbour at the cut numbers its triangles its own way; the cell that links to it is unmoved."""
    import base64
    import struct

    import numpy as np

    from tools.navmesh import __main__ as M, nvnm

    def navm(tri, x=1.0):
        n = nvnm.Nvnm(60, (18, -33), None, np.array([[0, 0, 0], [x, 0, 0], [0, 1, 0]], "<f4"),
                      np.array([((0, 1, 2), (0, 1, -1), 3, 0)], nvnm.TRI), np.array([(0, 7, tri[0]), (0, 8, tri[1])], nvnm.LINK))
        body = nvnm.encode(n)
        return base64.b64encode(b"NAVM" + struct.pack("<IIIII", len(body) + 6, 0, 7, 0, 0) + b"NVNM" + struct.pack("<H", len(body)) + body).decode()
    assert M.form(navm((1, 2))) == 7
    assert M.plain(navm((1, 2)), {7}) == M.plain(navm((1, 5)), {7})       # 8 stands beside the cut
    assert M.plain(navm((1, 2)), {7}) != M.plain(navm((4, 2)), {7}) and M.plain(navm((1, 2)), {7}) != M.plain(navm((1, 2), 2.0), {7})


def test_a_creation_club_archive_is_read_for_its_meshes(tmp_path):
    """The net in its basket (ccBGSSSE001-Fish) was an invisible wall 234 units wide in our walking mesh: its archive was passed over."""
    from tools.navmesh import meshes
    for n in ("Skyrim - Meshes0.bsa", "Skyrim - Textures0.bsa", "Skyrim - Sounds.bsa", "ccBGSSSE001-Fish.bsa", "_ResourcePack.bsa"):
        (tmp_path / n).touch()
    assert [p.name for p in meshes.game_archives(tmp_path)] == ["Skyrim - Meshes0.bsa", "_ResourcePack.bsa", "ccBGSSSE001-Fish.bsa"]
