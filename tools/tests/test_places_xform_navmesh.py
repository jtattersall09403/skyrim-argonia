"""The rotation rule every tool shares is the engine's: Bethesda's navmesh over its own tilted pieces chooses it
(tools/places/xform_navmesh.py; the evidence measured on Skyrim.esm is kept as numbers in xform_navmesh_evidence.json)."""
import json

import numpy as np

from tools.navmesh import placed
from tools.places import xform, xform_navmesh as XN


def test_the_recorded_evidence_chooses_the_rule_every_tool_uses():
    ev = json.loads(XN.EVIDENCE.read_text())
    assert ev["winner"] == xform.CONVENTION
    t = ev["totals"]
    assert t["best:" + xform.CONVENTION] > 0.9 * ev["pieces"]
    for k in xform.CANDIDATES:
        if k != xform.CONVENTION:
            assert t[k] * 10 < t[xform.CONVENTION], k
    for piece in ev["telling"]:          # each telling piece (two large tilts and a turn) is seated by our rule alone
        assert max(piece["hits"], key=piece["hits"].get) == xform.CONVENTION, piece["base"]


def test_every_tool_poses_by_that_rule():
    for p in json.loads(XN.EVIDENCE.read_text())["telling"]:
        want = np.asarray(xform.CANDIDATES[xform.CONVENTION](*p["rot"]))
        assert np.allclose(np.asarray(xform.rotation(p["rot"])), want)          # the studio's pair, the look tools
        assert np.allclose(placed.rotation(*p["rot"]), want)                     # the build and the navmesh


def test_the_measure_seats_a_slab_only_under_the_right_reading():
    """A flat slab tilted on two axes and turned: points on its top under the rule are found on it by that reading."""
    tri = np.array([[[-100, -100, 0], [100, -100, 0], [100, 100, 0]], [[-100, -100, 0], [100, 100, 0], [-100, 100, 0]]], float)
    rot = [0.7, -0.6, 2.2]
    M = np.asarray(xform.CANDIDATES[xform.CONVENTION](*rot))
    pts = np.array([[x, y, 0.0] for x in (-60, 0, 60) for y in (-60, 0, 60)]) @ M.T + [500, 500, 50]
    h = XN.hits(tri, [500, 500, 50], rot, 1.0, pts)
    assert h[xform.CONVENTION] == 9 and all(v < 9 for k, v in h.items() if k != xform.CONVENTION)
