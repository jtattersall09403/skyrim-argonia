"""A plant roots in land, or in the joints of what is laid on it: never in the planks of a jetty (placing/growth.py, roots.py)."""
from types import SimpleNamespace as NS

import numpy as np
import pytest

pytest.importorskip("embreex")

import shapely as sh  # noqa: E402

from tools.places.placing import growth, roots  # noqa: E402
from tools.places.placing.geom import Rays, box  # noqa: E402
from tools.places.placing.outdoors import under_water  # noqa: E402

parts = [("ARGThoIslandLandings", box(0, 0, -.2, 5, 5, 0)), ("ARGThoStoneQuay", box(5, 0, -.2, 10, 5, 0)), ("ARGThoStiltDeck", box(10, 0, -.2, 15, 5, 0)), ("ARGThoPaveSetts_1_1", box(15, 0, -.2, 20, 5, 0)),
         ("the land", box(-5, 0, -.2, 0, 5, 0))]
SC = NS(fabric=np.concatenate([t for _n, t in parts]), owner=np.concatenate([np.full(len(t), i) for i, (_n, t) in enumerate(parts)]), owners=[n for n, _t in parts],
        deep=lambda x, y: x < 10, origin=np.zeros(3), area=sh.box(0, 0, 20, 5))


def test_a_tree_roots_in_the_land_and_a_fern_in_stone():
    none = growth.rootless(SC, Rays(np.asarray(SC.fabric, "f")))
    assert [none((x, 2, 0), True) for x in (2, 7, 12, 17, -2)] == [True, True, True, False, False]
    assert [none((x, 2, 0)) for x in (2, 7, 12, 17, -2)] == [True, False, True, False, False]


def test_the_plants_of_a_place_that_root_in_nothing_are_told():
    rows = [dict(id=f"{b}{x}", base=b, pos=[x * 70, 140, 0], layout="quay") for b in ("tree", "fern") for x in (2, 7, 17)] + [dict(id="own", base="tree", pos=[140, 140, 0])]
    assert roots.of(SC, rows, {"tree": {}, "fern": {}}, {"tree"}) == ["tree2", "tree7", "fern2"]


def test_the_seas_level_is_a_level():
    g = NS(height=lambda x, y: -90.0 if x else 40.0, water=lambda x, y: 0.0)
    assert under_water(g, 1, 0) and not under_water(g, 0, 0) and not under_water(NS(height=lambda x, y: -5.0, water=lambda x, y: None), 0, 0)
