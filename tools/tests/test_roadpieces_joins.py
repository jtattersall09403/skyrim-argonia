"""The road pieces check finds a torn end, an island and a bridge end standing sheer (tools/newworld/roadpieces.py)."""
import numpy as np

from tools.newworld import roadpieces as rp

U = rp.UPM


class FlatG:
    def built(self, x, y):
        return np.zeros(np.size(x), bool)


def _setup(monkeypatch, spines, builders):
    monkeypatch.setattr(rp, "spines", lambda: (spines, {}, {}))
    monkeypatch.setattr(rp, "tables", lambda: ({"elsewhere": {}}, builders))
    rp._LEN.update({"c.nif": 3 * U, "b.nif": 8 * U})


def ref(road, x, y, cls="road_chunk", model="c.nif"):
    return {"road": road, "x": x, "y": y, "cls": cls, "model": model, "base": "b", "scale": 1.0}


def test_island_and_touching(monkeypatch):
    _setup(monkeypatch, {}, {})
    refs = [ref("1", 0, 0, "road_body", "b.nif"), ref("1", 5 * U, 0), ref("1", 40 * U, 0)]
    f = rp.join_faults(FlatG(), refs, None)
    assert len(f) == 1 and "island" in f[0] and f"({40 * U:.0f}, 0)" in f[0]


def test_torn_end(monkeypatch):
    a = np.array([[0.0, 0.0], [10 * U, 0.0], [20 * U, 0.0], [30 * U, 0.0], [40 * U, 0.0]])
    b = np.array([[40 * U, 2 * U], [40 * U, 30 * U], [40 * U, 60 * U], [40 * U, 90 * U], [40 * U, 120 * U]])
    main = {"class": "main", "builder": "native"}
    _setup(monkeypatch, {"a": a, "b": b}, {"a": main, "b": main})
    torn = [ref("a", 38 * U, 0, "road_body", "b.nif"), ref("b", 40 * U, 60 * U, "road_body", "b.nif")]
    assert any("torn end" in f for f in rp.join_faults(FlatG(), torn, None))
    met = [ref("a", 38 * U, 0, "road_body", "b.nif"), ref("b", 40 * U, 6 * U, "road_body", "b.nif")]
    assert not any("torn end" in f for f in rp.join_faults(FlatG(), met, None))
