"""Run a piece of the placing package in the owner's city kit's interpreter, where it lives (Embree, shapely), from
a test in ours: the arrays go over in a file, the code's `out` comes back as JSON."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
KIT_PY = Path("/home/ubuntu/codex-city-kit-builder/.venv/bin/python")
needs_kit = pytest.mark.skipif(not KIT_PY.exists(), reason="the kit is not staged on this machine")

PRELUDE = """
import json, sys
import numpy as np
sys.path.insert(0, {root!r})
A = dict(np.load({arrays!r}, allow_pickle=False))
from tools.places.placing import geom
from tools.places.placing.geom import box
out = None
"""


def kit_eval(tmp_path: Path, code: str, **arrays):
    """Run `code` in the kit's interpreter with the arrays as dict `A`; returns what it left in `out`."""
    f = tmp_path / "arrays.npz"
    np.savez(f, **{k: np.asarray(v) for k, v in arrays.items()})
    src = PRELUDE.format(root=str(ROOT), arrays=str(f)) + code + "\nprint('\\n@@' + json.dumps(out))\n"
    got = subprocess.run([str(KIT_PY), "-c", src], capture_output=True, text=True, cwd=str(tmp_path))
    assert got.returncode == 0, got.stderr[-3000:]
    return json.loads(got.stdout.rsplit("\n@@", 1)[1])


def box(x0, y0, z0, x1, y1, z1) -> np.ndarray:
    p = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
         (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return p[np.array(f)]


def room(w=6.0, d=5.0, h=2.6, t=0.2, z=0.0) -> np.ndarray:
    """A plain room about the origin: a floor slab, four walls and a ceiling, each a box."""
    x, y = w / 2, d / 2
    return np.concatenate([box(-x - t, -y - t, z - t, x + t, y + t, z), box(-x - t, -y - t, z + h, x + t, y + t, z + h + t),
                           box(-x - t, y, z, x + t, y + t, z + h), box(-x - t, -y - t, z, x + t, -y, z + h),
                           box(-x - t, -y, z, -x, y, z + h), box(x, -y, z, x + t, y, z + h)])


def turn(tri: np.ndarray, deg: float) -> np.ndarray:
    a = np.radians(deg)
    r = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    return tri @ r.T
