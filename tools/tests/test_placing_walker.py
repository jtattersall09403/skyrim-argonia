"""The walking check asked many times of one room says what the kit's own says each time (tools/places/placing/walker.py)."""
import os
import sys
from pathlib import Path

import numpy as np
import pytest

from tools.places.placing import walker
from tools.places.placing.body import Body, Posed
from tools.places.placing.geom import box

KIT = Path(os.environ.get("ARGONIA_KIT") or Path.home() / "codex-city-kit-builder")
WORK = KIT / "work" / "Gideon"


@pytest.fixture(scope="module")
def nav():
    if not (WORK / "src" / "roomcheck.py").exists() or not (KIT / "work" / "scratch" / "recast").exists():
        pytest.skip("the kit's walking check is not here")
    pytest.importorskip("embreex")
    sys.path.insert(0, str(WORK / "src"))
    here = os.getcwd()
    os.chdir(WORK)
    try:
        import roomcheck
        yield roomcheck
    finally:
        os.chdir(here)
        sys.path.remove(str(WORK / "src"))


def room():
    walls = [box(-4, -3, -0.2, 4, 3, 0.0), box(-4.2, -3, 0, -4, 3, 3), box(4, -3, 0, 4.2, 3, 3), box(-4, 3, 0, 4, 3.2, 3), box(-4, -3.2, 0, 4, -3, 3),
             box(-0.1, -3, 0, 0.1, 0.4, 3), box(-0.1, 1.8, 0, 0.1, 3, 3)]       # two rooms and a doorway between them
    return np.concatenate(walls).astype("f")


def plain(got: dict) -> dict:
    """The answer with each contact told by where it is on the line and how near: of two faces as near as each other either may be the one said."""
    return {**got, "direct": {k: {**v, "contacts": [(c["segment"], c["distance"]) for c in v["contacts"]]} for k, v in got["direct"].items()}}


def test_every_asking_is_the_kits_own_answer(nav, tmp_path):
    assert walker.known(nav), "the kit's check has changed: write walker.py from it again, and its WROTE"
    marks = {"arrival": [-3.0, 0.0, 0.0], "bed": [3.0, 1.0, 0.0], "desk": [3.0, -2.0, 0.0]}
    lines = {"way": [[-2.0, 1.0, 0.0], [2.0, 1.0, 0.0]]}
    R = room()
    _key, driver = nav.recast(tmp_path)
    ask = walker.Walker(nav, driver, tmp_path, R)
    crate = Body.box("crate", 0.9, 0.9, 0.9)
    table = Body.box("table", 1.2, 0.7, 0.8)
    said = []
    for stands in ({}, {"a": Posed(crate, (0.0, 1.1, 0.0), 20.0)}, {"b": Posed(table, (2.0, -1.0, 0.0))}, {"a": Posed(crate, (0.0, 1.1, 0.0), 20.0), "b": Posed(table, (2.0, -1.0, 0.0))},
                   {"a": Posed(crate, (-3.0, -2.0, 0.0))}, {}, {"far": Posed(crate, (5.5, 0.0, 0.0))}):
        mesh = np.concatenate([R, *(p.tris().astype("f") for p in stands.values())])
        want = nav.validate(np.ascontiguousarray(mesh, "f"), driver, 4, marks, lines, "Room")
        assert plain(ask(stands, marks, lines, "Room")) == plain(want)
        said.append(tuple(want["issues"]))
    assert not said[0] and "reach/bed" in said[1] and not said[2] and said[3]
    ask.spans.close()
