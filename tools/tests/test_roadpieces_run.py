"""A run of road bodies shares its length out, its chunks end inside it, what stands on a piece by its own foot is cleared,
and the stage judges its pieces on the land it laid them on (tools/newworld/roadpieces.py)."""
import json

import numpy as np

from tools.newworld import roadkit as rk
from tools.newworld import roadpieces as rp

U = rp.UPM
P = {"bodies": [{"key": "long", "length": 10.0, "model": "l.nif"}, {"key": "short", "length": 7.0, "model": "s.nif"}],
     "chunks": [{"key": "C", "model": "c.nif"}], "scale": (1.0, 1.0)}
SKIN = {"bodies": {"long": "L", "short": "S"}, "chunks": {"C": "C"}}


def _run(monkeypatch, metres):
    monkeypatch.setattr(rp, "body_on", lambda G, b, rid, spine, i, j, scale, L: (np.r_[(spine[i] + spine[j]) / 2, 0.0], (0, 0, 0), 0.0, 0.0))
    spine = np.c_[np.arange(0, metres * U + 1, rp.STEP), np.zeros(int(metres * U // rp.STEP) + 1)]
    return spine


def test_the_bodies_of_a_run_share_its_length(monkeypatch):
    """No body but a run too short to share lies further over its neighbour than Skyrim's own do, and that one lies lower."""
    monkeypatch.setattr(rp, "SLOT", 1e9)
    for metres in range(20, 90, 3):
        spine, out = _run(monkeypatch, metres), []
        rp.lay_dry(None, P, SKIN, "1", spine, 0, len(spine), out, [], {})
        half = {"L": 5.0 * U, "S": 3.5 * U}
        ends = [(r["x"] - half[r["base"]] * r["scale"], r["x"] + half[r["base"]] * r["scale"], r["z"]) for r in out]
        for a, b in zip(ends, ends[1:]):
            lap = a[1] - b[0]
            assert -rp.GAP_MAX - rp.STEP <= lap
            assert lap <= rp.LAP_MAX + rp.STEP or b[2] == a[2] - rp.LAP_SINK, (metres, lap / U)


def test_an_edge_chunk_ends_inside_its_run(monkeypatch):
    class G:
        def wet(self, x, y):
            return np.zeros(1, bool)
        built = wet
    monkeypatch.setattr(rp, "rim", lambda m: np.array([[-2 * U, -2 * U, 0], [2 * U, 2 * U, 0]]))
    monkeypatch.setattr(rp, "seat", lambda G, ch, p, h, s: (np.r_[p, 0.0], (0, 0, 0), 0.0, 0.0))
    monkeypatch.setattr(rp, "UNMET", [])
    spine, out = _run(monkeypatch, 40), []
    rp.lay_dry(G(), P, SKIN, "1", spine, 0, len(spine), out, [], {})
    ch = [r["x"] for r in out if r["cls"] == "road_chunk"]
    assert ch and min(ch) >= 2 * U + rp.CHUNK_IN - 1 and max(ch) <= spine[-1][0] - 2 * U - rp.CHUNK_IN + 1
    spine, out = _run(monkeypatch, 5), []
    rp.lay_dry(G(), P, SKIN, "1", spine, 0, len(spine), out, [], {})
    assert not [r for r in out if r["cls"] == "road_chunk"] and "shorter" in rp.UNMET[-1][3]


def test_a_bush_is_cleared_by_its_foot_not_its_point_alone(monkeypatch):
    """A clump whose stems stand on the road is cleared though its point lies beside it; a rock that laps the edge and
    a crown that hangs over it stay."""
    sq = np.array([[[-300, -300, 0], [300, -300, 0], [300, 300, 0]], [[-300, -300, 0], [300, 300, 0], [-300, 300, 0]]], float)
    monkeypatch.setattr(rk, "placed_tris", lambda r: sq)
    g = np.linspace(-1, 1, 9)
    plate = np.array([[a, b, 0.0] for a in g for b in g])
    shapes = {"bush": plate * [60, 60, 0] - [200, 0, 0], "rock": plate * [100, 100, 0], "crown": plate * [60, 60, 0] - [200, 0, -200]}
    monkeypatch.setattr(rp, "_verts", lambda m: shapes[m])
    at = {"bush": 420, "rock": 380, "crown": 420, "on": 0}
    pl = [dict(id=k, x=float(x), y=0.0, z=0.0, rx=0, ry=0, rz=0, scale=1.0, model="rock" if k == "on" else k) for k, x in at.items()]
    laid = [dict(cls=next(iter(rp.FLOOR_CLS)), road="9.2")]
    assert rp.plants_on_refs(pl, laid) == {"bush": "9", "on": "9"}


def test_the_check_judges_the_pieces_on_the_land_the_bed_leaves(monkeypatch, tmp_path):
    (tmp_path / "refs/roads").mkdir(parents=True)
    (tmp_path / "refs/roads/manifest.json").write_text(json.dumps({}))
    seen = []
    monkeypatch.setattr(rp, "tables", lambda: ({}, {}))
    monkeypatch.setattr(rp, "Ground", lambda: "raw")
    monkeypatch.setattr(rp, "finished", lambda g: ("bed", g))
    monkeypatch.setattr(rp, "read_refs", lambda out: [])
    monkeypatch.setattr(rp, "check_faults", lambda G, P, refs: seen.append(G) or [])
    monkeypatch.setattr(rp, "join_faults", lambda G, refs, kit: [])
    assert rp.check(tmp_path) == 0 and seen == [("bed", "raw")]


def test_a_stretch_no_body_fits_is_paved_with_chunks(monkeypatch):
    """Ground a place keeps lies past the road's edge and every body's skirt would hang over it: chunks, which have no
    skirt, pave that stretch, on the land with one bed on it; a body that hangs nowhere is laid as before."""
    monkeypatch.setattr(rp, "SLOT", 1e9)
    monkeypatch.setattr(rp, "OWED", [])
    spine, out, paved = _run(monkeypatch, 40), [], []
    monkeypatch.setattr(rp, "body_on", lambda G, b, rid, sp, i, j, scale, L: (np.r_[(sp[i] + sp[j]) / 2, 0.0], (0, 0, 0),
                                                                              1e3 if i <= 48 and j >= 32 else 0.0, 0.0))
    monkeypatch.setattr(rp, "misfit", lambda G, b, o, rot, scale: 1e3 if abs(o[0] - 20 * U) <= (b["length"] / 2 + 4) * U else 0.0)
    monkeypatch.setattr(rp, "patch", lambda G, P, skin, rid, sp, i, j, out, faults: paved.append((G, i, j)))

    class F:
        raw = "the land without its bed"
    rp.lay_dry(F(), P, SKIN, "1", spine, 0, len(spine), out, [], {})
    assert paved and len(paved) == len(rp.OWED) and all(g == F.raw and i <= 48 and j >= 32 for g, i, j in paved)
    assert len(out) >= 2 and all(abs(r["x"] - 20 * U) > 7 * U for r in out)
