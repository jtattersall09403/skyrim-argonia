"""The held-person block's cage keeps a player out by its collision: MetalCage01's solid collision closes every side
but its doorway, and MetalCageDoor01's collision, hung at the cage's own origin and turn, closes the doorway; both read
from the meshes' real collision triangles."""
import numpy as np
import pytest

from tools.navmesh import nif
from tools.places import assets

CAGE, DOOR = "clutter/common/metalcage01.nif", "clutter/common/metalcagedoor01.nif"


def _tris(model, solid_only=True):
    raw = assets.resolver().read(assets.norm(model, "meshes"))
    if raw is None:
        pytest.skip(f"needs {model}")
    c = nif.collision(raw)
    keep = [i for i, layer in enumerate(c.layers) if not solid_only or layer in nif.SOLID_LAYERS]
    return c.tris[keep]


def _hits(t, a, b):
    """Whether the segment a-b crosses any triangle of t (n, 3, 3)."""
    d, e1, e2 = b - a, t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = a - t[:, 0]
    u = (s * p).sum(1) * inv
    q = np.cross(s, e1)
    v = (q * d).sum(1) * inv
    w = (e2 * q).sum(1) * inv
    return bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (w >= 0) & (w <= 1)).any())


def _open(t, lo, hi, z):
    """The crossings from the cage's middle out through each side, at height z, every 10 units along it, that meet no
    collision: {side: [along, ...]}."""
    mid = (lo + hi) / 2
    out = {}
    for side, (ax, sgn) in {"-x": (0, -1), "+x": (0, 1), "-y": (1, -1), "+y": (1, 1)}.items():
        o = 1 - ax
        gaps = []
        for f in np.arange(lo[o] + 20, hi[o] - 20, 10.0):
            a = np.array([mid[0], mid[1], z])
            a[o] = f
            b = a.copy()
            b[ax] = hi[ax] + 30 if sgn > 0 else lo[ax] - 30
            if not _hits(t, a, b):
                gaps.append(round(float(f)))
        out[side] = gaps
    return out


def _passable(gaps, step=10, width=30):
    """The runs of open crossings at least a player's width (a standing actor's capsule is wider than 30 units)."""
    runs, run = [], []
    for g in gaps:
        if run and g - run[-1] > step:
            runs.append(run)
            run = []
        run.append(g)
    runs += [run] if run else []
    return [r for r in runs if r[-1] - r[0] + step >= width]


def test_the_cage_is_closed_but_for_its_doorway_and_the_door_closes_that():
    cage = _tris(CAGE)
    assert len(cage), "MetalCage01 carries solid collision"
    lo, hi = cage.reshape(-1, 3).min(0), cage.reshape(-1, 3).max(0)
    for z in (0.0, 60.0):   # a standing player's knees and chest, the cage's floor at about -88
        gaps = _open(cage, lo, hi, z)
        assert not any(_passable(gaps[k]) for k in ("-x", "+x", "-y")), gaps
        assert _passable(gaps["+y"]), "the doorway is in the +y side"
        door = _tris(DOOR, solid_only=False)
        assert len(door), "MetalCageDoor01 carries collision"
        both = np.concatenate([cage, door])
        assert not _passable(_open(both, lo, hi, z)["+y"]), "the door, at the cage's origin and turn, closes the doorway"
