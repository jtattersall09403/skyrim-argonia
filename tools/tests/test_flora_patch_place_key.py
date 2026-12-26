"""A patched cell's key never moves with the place table: the placing reads places only through the road dressing,
which a patched cell takes from the base (tools/newworld/place/patch.py common_key)."""
import types

import numpy as np

from tools.newworld import worldfile as rebuild
from tools.newworld.place import patch as T


def test_the_place_table_and_the_relief_record_are_not_in_the_common_key(monkeypatch):
    monkeypatch.setattr(T, "palette_key", lambda: "p")
    monkeypatch.setattr(T.P, "_W", types.SimpleNamespace(grid={}, build_id="b", ox=0, oy=0, h=np.zeros((2, 2))))
    seen = {"place": "one"}
    moving = (rebuild.PLACE_SPOT, "out:newworld/relief/read/done.json")

    def digest(self, spec):
        return seen["place"] if spec in moving else "fixed"
    monkeypatch.setattr(rebuild.Tree, "digest", digest)
    a = T.common_key()
    seen["place"] = "two"
    assert T.common_key() == a
    monkeypatch.setattr(rebuild.Tree, "digest", lambda self, spec: "other" if spec == "out:newworld/landcover/legend.json" else digest(self, spec))
    assert T.common_key() != a
