"""The `edge` verb: one run of dressing along a stretch of a structure's measured foot (Giovesse's seams, 2026-12-20:
370 pieces laid by a private loop left 124 pairs at one point)."""
import math

import numpy as np
import pytest

from tools.places import shape
from tools.places.look import edge, verbs
from tools.tests.test_places_room_new import _solid


@pytest.fixture(autouse=True)
def meshes(monkeypatch):
    shape.register("test/ed_house.nif", *_solid(400, 200, 300))
    shape.register("test/ed_grass.nif", *_solid(12, 12, 20))
    shape.register("test/ed_crate.nif", *_solid(100, 100, 100))
    monkeypatch.setattr(edge, "PALETTES", {"grass": ["T.esp:G1", "T.esp:G2", "T.esp:G3"]})


def _piece(i, model, kind, x, y, half, h):
    m = np.eye(4)
    m[:3, 3] = (x, y, 0)
    return {"id": i, "model": f"test/ed_{model}.nif", "kind": kind, "m": m.tolist(), "lo": [-half, -half, 0],
            "hi": [half, half, h]}


def _scene(extra=()):
    class Ground:
        def height(self, x, y):
            return 0.0

    class Sc:
        space, place_id, ground, walks = "exterior", "tp", Ground(), []
    sc = Sc()
    sc.pieces = [_piece("house", "house", "static", 0, 0, 400, 300)] + list(extra)
    sc.refs = {p["id"]: {"id": p["id"], "base": "T.esp:H", "kind": p["kind"], "pos": [p["m"][0][3], p["m"][1][3], 0],
                         "rot": [0, 0, 0], "scale": 1} for p in sc.pieces}
    sc.refs["door"] = {"id": "door", "base": "T.esp:D", "kind": "door", "pos": [0, -205, 0], "rot": [0, 0, 0]}
    sc.bases = {f"T.esp:G{i}": {"model": "test/ed_grass.nif", "kind": "plant"} for i in (1, 2, 3)}
    grass = {"model": "test/ed_grass.nif", "kind": "plant", "lo": [-12, -12, 0], "hi": [12, 12, 20]}

    def piece(r):
        m = np.eye(4)
        m[:3, 3] = r["pos"]
        return dict(grass, id=r["id"], m=m.tolist())
    sc.piece = piece
    return sc


def _laid(ops):
    return [o["ref"] for o in ops if o["op"] == "ref.add"]


def test_a_run_lays_one_side_a_metre_apart_off_the_foot_varied_and_never_at_a_door():
    sc = _scene()
    ops = verbs._edge(sc, ["house"], {"side": "s", "palette": "grass", "every": "1", "why": "seam"}, {"strokes": [], "n": 0})
    rows = _laid(ops)
    assert len(rows) >= 3 and ops[0]["_edge"]["structure"] == "house"
    for r in rows:   # on the south side, half a metre out from the foot, never within 2 m of the door
        assert r["pos"][1] == pytest.approx(-200 - edge.OFFSET, abs=17) and math.dist(r["pos"][:2], (0, -205)) > 140
    xs = sorted(r["pos"][0] for r in rows)
    assert min(b - a for a, b in zip(xs, xs[1:])) >= edge.SPACING - 1   # never two at one point
    bases = [r["base"] for r in rows]
    assert all(a != b for a, b in zip(bases, bases[1:]))                 # never the same twice running
    again = verbs._edge(_scene(), ["house"], {"side": "s", "palette": "grass", "every": "1", "why": "seam"},
                        {"strokes": [], "n": 0})
    assert [r["base"] for r in _laid(again)] == bases                   # seeded: the same run twice


def test_a_point_already_dressed_is_skipped_and_one_that_would_cut_is_refused_with_why():
    tuft = _piece("tuft", "grass", "plant", 240, -235, 12, 20)
    crate = _piece("crate", "crate", "container", -150, -300, 100, 100)
    sc = _scene([tuft, crate])
    ops = verbs._edge(sc, ["house"], {"side": "s", "palette": "grass", "every": "1", "why": "seam"}, {"strokes": [], "n": 0})
    acc = ops[0]["_edge"]
    assert acc["already_dressed"] >= 1 and all(math.dist(r["pos"][:2], (240, -235)) >= edge.SPACING / 2 for r in _laid(ops))
    assert acc["refused"] and "crate" in acc["refused"][0] and "away in plan" in acc["refused"][0]


def test_a_whole_place_or_a_crowded_spacing_is_never_one_call():
    with pytest.raises(ValueError, match="one stretch"):
        verbs._edge(_scene(), ["house"], {"palette": "grass", "every": "1", "why": "w"}, {"strokes": [], "n": 0})
    with pytest.raises(ValueError, match="two pieces at one point"):
        verbs._edge(_scene(), ["house"], {"side": "s", "palette": "grass", "every": "0.5", "why": "w"}, {"strokes": [], "n": 0})


def test_a_point_is_dressed_only_as_the_seams_check_counts_it():
    """A tuft a metre and a quarter off the seam (inside a metre of the offset point, outside a metre of the seam) leaves
    the point bare by the seams check, so the run dresses it."""
    from tools.places import seams
    tuft = _piece("tuft", "grass", "plant", 240, -200 - seams.REACH - 18, 12, 20)
    ops = verbs._edge(_scene([tuft]), ["house"], {"side": "s", "palette": "grass", "every": "1", "why": "seam"},
                      {"strokes": [], "n": 0})
    assert any(abs(r["pos"][0] - 240) < 40 for r in _laid(ops))

