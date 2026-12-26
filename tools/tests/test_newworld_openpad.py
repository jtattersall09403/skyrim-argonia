"""The open country of a place's circle given back to the world's plants (tools/newworld/place/openpad.py)."""
from types import SimpleNamespace

import numpy as np

from tools.newworld.place import openpad as O

NAMES = ["none", "rainforest_floor", "open_still_water"]


def world(circle: np.ndarray):
    """A block of 3 x 3 cells, its south-west corner at cell (0, 0), one habitat, the circle's flag where told."""
    z = np.zeros((96, 96), "u1")
    return SimpleNamespace(ox=0.0, oy=3 * 4096.0, legend={"habitats": NAMES}, habitat=z + 1, flags=circle.astype("u1") * 2, kind=z,
                           canopy=z.copy(), road=np.full((96, 96), 9999, "u2"), run=np.full((96, 96), 9999, "u2"))


PAL = SimpleNamespace(hab={"rainforest_floor": {"density_per_ha": 100, "water": None}}, kind_flows=np.zeros(256, bool))


def test_a_mask_reads_back_as_written():
    m = np.random.default_rng(1).random((32, 32)) > .5
    assert (O.unbits(O.bits(m)) == m).all()


def test_only_the_open_ground_of_the_circle_is_lifted_and_grows_trees():
    W = world(np.ones((96, 96), bool))
    m = np.zeros((32, 32), bool)
    m[:4, :8] = True                                    # the cell's north edge, its west end
    n = O.lift(W, PAL, [{"open": {"1,0": [O.bits(m), bytes([150] * 16).hex()]}}])
    s = O.window(W, 1, 0)
    assert s == (slice(64, 96), slice(32, 64)) and n == 32
    assert (W.flags[64:68, 32:40] == 0).all() and int((W.flags == 0).sum()) == 32
    assert (W.canopy[64:68, 32:40] == 150).all() and int((W.canopy > 0).sum()) == 32     # .25 + 100 / 200, of 200


def test_a_second_reading_and_a_world_without_the_cell_change_nothing():
    W = world(np.ones((96, 96), bool))
    row = [{"open": {"1,0": [O.bits(np.ones((32, 32), bool)), bytes([150] * 16).hex()], "40,40": ["ff" * 128, "96" * 16]}}]
    assert O.lift(W, PAL, row) == 1024 and O.lift(W, PAL, row) == 0
    assert O.lift(world(np.ones((96, 96), bool)), PAL, [{"cells": [[0, 0]]}]) == 0


def test_a_plant_a_hand_took_out_stays_out(tmp_path):
    """Tsonac's tree over the road and the one before the Thorn Gate: the next run lays neither again."""
    import json

    from tools.newworld.place import openpad
    rows = [{"id": "t.BANK01"}, {"id": "t.BANK02"}]
    (tmp_path / "place.json").write_text(json.dumps({"kit": {"plants_out": ["t.BANK01"]}}))
    assert openpad.kept(rows, tmp_path) == [{"id": "t.BANK02"}]
    (tmp_path / "place.json").write_text("{}")
    assert openpad.kept(rows, tmp_path) == rows


def test_no_bank_plant_stands_on_the_worlds_road():
    road = lambda xy: (np.abs(xy[:, 0]) < 300).astype(float)      # noqa: E731 - a road along y, 600 across
    rows = [{"id": i, "pos": [x, 0.0, 0.0]} for i, x in (("on", 0), ("edge", 450), ("clear", 700))]
    assert [r["id"] for r in O.off_road(rows, road)] == ["clear"]
    assert O.off_road([], road) == []
