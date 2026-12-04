"""The light model keeps a mesh's seams shut (a rock split at its UV seams fell into plates with sky between them:
desertrockscliff05.nif at Karsh-Naal), and a skinned shape the reader could not pose is flagged, never trusted."""
import numpy as np

from tools.places.assets import nifglb


def _sphere(n=24):
    """A closed sphere whose every triangle has its own three vertices (split everywhere, as at a UV seam)."""
    V, T = [], []
    th = np.linspace(0, np.pi, n)
    ph = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False)
    G = np.array([[np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)] for a in th for b in ph]) * 100
    m = len(ph)
    for i in range(n - 1):
        for j in range(m):
            a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + j, (i + 1) * m + (j + 1) % m
            for tri in ((a, c, b), (b, c, d)):
                if len({tuple(np.round(G[k], 3)) for k in tri}) == 3:
                    T.append([len(V), len(V) + 1, len(V) + 2])
                    V += [G[k] for k in tri]
    P = np.asarray(V, np.float32)
    return {"name": "s", "P": P, "I": np.asarray(T, np.uint32), "N": P / 100, "UV": np.zeros((len(P), 2), np.float32),
            "C": None, "verts": len(P), "tris": len(T)}


def _open_edges(P, I):
    _, inv = np.unique(np.round(P.astype(float), 3), axis=0, return_inverse=True)
    W = inv.reshape(-1)[I.astype(int)]
    E = np.sort(np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]]), axis=1)
    _, n = np.unique(E, axis=0, return_counts=True)
    return int((n == 1).sum())


def test_a_split_mesh_thinned_for_the_light_model_stays_closed():
    s = _sphere()
    assert _open_edges(s["P"], s["I"]) == 0
    t = nifglb._simplify(s, 0.75)
    assert t["tris"] <= s["tris"] * 0.3 and _open_edges(t["P"], t["I"]) == 0


def _head(skinned, posed):
    s = _sphere(6)
    s.update({"block": "BSTriShape", "hidden": False, "skinned": skinned, "posed": posed, "moves": False,
              "m": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], "tex": ["", ""], "shader": {"type": "BSLightingShaderProperty"}})
    return {"shapes": [s]}


def test_a_skinned_shape_left_in_its_bind_pose_is_flagged():
    assert nifglb.build(_head(True, False))[1].get("pose_not_shown") is True
    assert "pose_not_shown" not in nifglb.build(_head(True, True))[1]
    assert "pose_not_shown" not in nifglb.build(_head(False, False))[1]


def test_a_banner_hangs_plumb_as_the_game_rests_it():
    """GenericBannerRed01 leans 27 degrees in its bind pose; carried by its bones it hangs plumb (needs the reader
    and the game's files: skipped where they are not)."""
    import pytest
    if not nifglb.NIFDUMP.exists():
        pytest.skip("nifdump not built here")
    try:
        from tools.places.assets import resolve
        raw = resolve.default().read("meshes/clutter/banners/genericbannerred01.nif")
    except Exception:  # noqa: BLE001
        raw = None
    if not raw:
        pytest.skip("no game files here")
    s = nifglb.dump(raw)["shapes"][0]
    assert s["skinned"] and s.get("posed")
    M = np.array(s["m"]).reshape(3, 4)
    P = s["P"] @ M[:, :3].T + M[:, 3]
    c = P - P.mean(0)
    ax = np.linalg.eigh(c.T @ c)[1][:, 2]
    assert np.degrees(np.arccos(abs(ax[2]))) < 10
