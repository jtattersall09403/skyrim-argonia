"""An added piece laid through another by their real triangles (tools/places/interiors.crossings, read by `look probe`
and `interiors check`): a thin blade through a lit candle on a counter is found however thin both are; the blade
seated on the counter's top, clear of the candle, crosses nothing."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.places import interiors, shape, xform  # noqa: E402


def _box(hx, hy, h):
    """A closed box's twelve triangles, from z 0 to h."""
    x, y = (-hx, hx), (-hy, hy)
    V = [(a, b, c) for c in (0, h) for b in y for a in x]
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    T = [t for a, b, c, d in q for t in ((a, b, c), (a, c, d))]
    return np.asarray(V, float), np.asarray(T)


def _piece(pid, model, kind, x, y, z, half, h, edid):
    return {"id": pid, "model": model, "kind": kind, "edid": edid, "m": xform.matrix([x, y, z], [0, 0, 0], 1),
            "lo": [-half[0], -half[1], 0], "hi": [half[0], half[1], h]}


def _room(blade_x):
    shape.register("test/xcounter.nif", *_box(120, 30, 90))
    shape.register("test/xcandle.nif", *_box(3, 3, 24))
    shape.register("test/xblade.nif", *_box(45, 2, 1.5))
    counter = _piece("counter", "test/xcounter.nif", "furniture", 0, 0, 0, (120, 30), 90, "Counter")
    candle = _piece("candle", "test/xcandle.nif", "light", -60, 0, 90, (3, 3), 24, "CandleLanternwithcandle")
    blade = _piece("blade", "test/xblade.nif", "clutter", blade_x, 0, 90, (45, 2), 1.5, "SaxhleelSabre")
    return [counter, candle, blade]


def test_a_blade_laid_across_a_candle_crosses_it():
    got = interiors.crossings(_room(-60), {"blade"})
    assert [(c["id"], c["into"]) for c in got] == [("blade", "candle")]
    assert got[0]["into_added"] is False


def test_a_blade_seated_on_the_counter_clear_of_the_candle_crosses_nothing():
    assert interiors.crossings(_room(40), {"blade"}) == []


def test_a_blade_a_hair_into_the_counter_top_is_resting_not_crossing():
    pieces = _room(40)
    pieces[2]["m"] = xform.matrix([40, 0, 89.2], [0, 0, 0], 1)
    assert interiors.crossings(pieces, {"blade"}) == []


def test_a_pieces_own_probe_names_a_cross_either_way_round():
    """`probe --all` names the blade through the candle; the candle's own probe names it too (crossings_of), and the
    blade's names the same one."""
    pieces = _room(-60)
    pieces[1]["kind"] = "static"   # a thing a hand does not lay: read only as what is crossed
    every = {frozenset((c["id"], c["into"])) for c in interiors.crossings(pieces, {"blade"})}
    assert every == {frozenset(("blade", "candle"))}
    for pid in ("candle", "blade"):
        assert {frozenset((c["id"], c["into"])) for c in interiors.crossings_of(pieces, pid)} == every, pid
    assert interiors.crossings(pieces, {"candle"}) == []   # the old single probe: nothing from the candle's side
