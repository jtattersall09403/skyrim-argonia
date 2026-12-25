"""The kit's ground tools read one place's window of the land where a machine has no land of the world (kit_land, kit_banks)."""
import json

import numpy as np
import pytest

from tools import cloud_inputs
from tools.places import build, kit_banks, kit_land

CX0, CY0, WIDE, HIGH = -9, 4, 10, 9          # the made-up land: its south-west cell, and its cells each way


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A made-up land with two places on it, each with its window cut by the tool that cuts the real ones; -> its folder."""
    plugin = tmp_path / "out/newworld/plugin"
    (plugin / "land").mkdir(parents=True)
    steps = np.random.default_rng(1).integers(-700, 700, (HIGH * 32 + 1, WIDE * 32 + 1)).astype("i2")
    np.save(plugin / "land/limited.npy", steps)
    (plugin / "land/manifest.json").write_text(json.dumps({"build_id": "b", "key": "k", "grid": {
        "width": WIDE * 32 + 1, "height": HIGH * 32 + 1, "origin_x": CX0 * 4096, "origin_y": (CY0 + HIGH) * 4096, "water": -14.0}}))
    for m in (cloud_inputs, kit_land):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    monkeypatch.setattr(cloud_inputs, "DATA", tmp_path / "small")
    monkeypatch.setattr(cloud_inputs, "ROUND", 1)
    monkeypatch.setattr(kit_land, "SMALL", tmp_path / "small/land")
    monkeypatch.setattr(build, "WORLD_DIR", plugin)
    for place, cells in {"west": [(-7, 7), (-6, 8)], "east": [(-5, 7)]}.items():
        d = tmp_path / "newworld/places" / place / "spaces/exterior"
        d.mkdir(parents=True)
        (d / "refs.jsonl").write_text("".join(json.dumps({"pos": [x * 4096 + 9., y * 4096 + 9., 0.]}) + "\n" for x, y in cells))
        cloud_inputs.land(place)
    kit_land.steps_of.cache_clear()
    yield plugin
    kit_land.steps_of.cache_clear()


def gone(plugin):
    (plugin / "land/manifest.json").unlink()


WEST = (-8 * 32, 6 * 32), (-4 * 32, 10 * 32)      # the window's first and last vertex: its cells -8 to -5 and 6 to 9


def every(at, lo, hi):
    return np.array([[at(x, y) for x in range(lo[0], hi[0] + 1)] for y in range(lo[1], hi[1] + 1)])


def test_the_window_gives_the_lands_own_height_at_every_vertex_its_edges_too(world, capsys):
    total = {(-200, 230): -16.0}
    own, water = every(kit_land.ground(total, ["west"]), *WEST), kit_land.water()
    assert not capsys.readouterr().err                     # the machine's own land is read, though the small file is there
    gone(world)
    at = kit_land.ground(total, ["west"])
    assert np.array_equal(every(at, *WEST), own) and len(np.unique(own)) > 1000
    said = capsys.readouterr().err
    assert said.count("\n") == 1 and "west.npz" in said
    assert kit_land.water() == water == -14.0
    (x0, y0), (x1, y1) = WEST
    for v in ((x0 - 1, y0), (x0, y0 - 1), (x1 + 1, y1), (x1, y1 + 1)):
        with pytest.raises(SystemExit, match="outside .*west.npz"):
            at(*v)


def test_the_banks_read_the_same_land_from_the_window(world, monkeypatch):
    """A piece in the middle of the window: what the banks look at reaches 60 vertices past it on each side."""
    monkeypatch.setattr(kit_banks, "load", dict)
    monkeypatch.setattr(kit_banks.K, "rows_of", lambda p: [{"rot": [0, 0, 0], "scale": 1, "pos": at}])
    monkeypatch.setattr(kit_banks.K, "model_file", lambda r, t: "m")
    monkeypatch.setattr(kit_banks.K, "once", lambda f: (f, f))
    monkeypatch.setattr(kit_banks.K, "faces", lambda f: (np.array([[[0, 0, 0], [1, 0, 0], [0, 1, 0]]]), None))
    at = [-6 * 4096., 8 * 4096., 0.]
    own = kit_banks.ground(["west"])
    gone(world)
    small = kit_banks.ground(["west"])
    assert np.array_equal(own[0], small[0]) and own[0].dtype == small[0].dtype and own[2:] == small[2:]
    at = [-7 * 4096., 8 * 4096., 0.]
    with pytest.raises(SystemExit, match="outside .*west.npz"):
        kit_banks.ground(["west"])


def test_of_several_places_the_first_window_that_covers_them_all_is_read(world, capsys):
    gone(world)
    assert [f.stem for f in kit_land.Window(["east", "west"]).box] == ["west"]      # the east's ends short of the west's things
    assert [f.stem for f in kit_land.Window(["east"]).box] == ["east"]
    (kit_land.SMALL / "west.npz").unlink()
    with pytest.raises(SystemExit, match="covers east and west"):
        kit_land.ground({}, ["east", "west"])


def test_a_tool_that_names_no_place_reads_the_windows_that_hold_the_vertex(world):
    v = (-5 * 32, 7 * 32)                                   # in both
    own = kit_land.ground({})(*v)
    gone(world)
    assert kit_land.ground({})(*v) == own
    f = kit_land.SMALL / "east.npz"
    z = dict(np.load(f))
    np.savez(f, **z | {"steps": z["steps"] + 1})
    kit_land.steps_of.cache_clear()
    with pytest.raises(SystemExit, match="different heights"):
        kit_land.ground({})(*v)


def test_with_neither_the_command_stops_and_says_which_file_is_missing(world):
    gone(world)
    for f in kit_land.SMALL.glob("*.npz"):
        f.unlink()
    for ask in (lambda: kit_land.ground({}, ["west"]), kit_land.water, lambda: kit_land.ground({})):
        with pytest.raises(SystemExit, match=r"missing: there is no .*manifest\.json.*\.npz"):
            ask()


def test_the_banks_stop_for_the_missing_land_before_any_model_is_read(world, monkeypatch):
    gone(world)
    monkeypatch.setattr(kit_banks, "load", lambda: pytest.fail("the models were read first"))
    with pytest.raises(SystemExit, match="missing: there is no"):
        kit_banks.ground(["north"])
