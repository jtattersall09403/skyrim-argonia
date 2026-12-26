"""A road moved takes what belongs to it and nothing else (tools/newworld/road_move.py): where it is on the ground, on a small
landcover of its own."""
import json

import numpy as np
import pytest

from tools.newworld import landcover as L
from tools.newworld import road_move as M

N = 240


def line(x, cls="minor"):
    return {"cls": cls, "v": [[x * 128.0, y * 128.0, False] for y in range(20, 220, 20)]}


@pytest.fixture
def out(tmp_path):
    o = tmp_path / "out/newworld"
    for d in ("built", "landcover"):
        (o / d).mkdir(parents=True)
    (o / "landcover/legend.json").write_text(json.dumps({"origin_world": [0.0, (N - 1) * 128.0]}))
    stand = {"1": line(60), "2": line(150)}
    segs = [((N - 1) - a[1] / 128, a[0] / 128, (N - 1) - b[1] / 128, b[0] / 128, 2) for x in stand.values() for a, b in zip(x["v"], x["v"][1:])]
    rd, rc = L.road_field((N, N), segs)
    np.save(o / "landcover/road.npy", np.clip(np.rint(rd * L.M_PER_S * 10), 0, 6000).astype(np.uint16))
    np.save(o / "landcover/roadcls.npy", np.where(rd * L.M_PER_S < 100, rc, 0).astype(np.uint8))
    np.save(o / "landcover/flags.npy", (4 + 8 * (rd * L.M_PER_S < 2.0)).astype(np.uint8))
    (o / M.LINES).write_text(json.dumps(stand))
    return o


def edit(was, now):
    return {"id": "e", "cells": [], "roads": ["1"], "lines": {"1": {"was": was, "now": now}}}


def test_the_ground_forgets_the_old_line_and_learns_the_new_and_the_other_road_stands(out):
    was = {n: np.load(out / f"landcover/{n}.npy") for n in M.NAMES}
    assert M.fields(out, edit(line(60), line(80)), {"1", "2"}) > 0
    now = {n: np.load(out / M.READ / f"{n}.npy") for n in M.NAMES}
    assert (now["road"][120, 60], now["road"][120, 80]) == (round(20 * L.M_PER_S * 10), 0)
    assert not now["flags"][120, 60] & 8 and now["flags"][120, 80] & 8 and now["flags"][120, 60] & 4
    for n in M.NAMES:
        assert (now[n][:, 125:] == was[n][:, 125:]).all(), n              # beside the other road: to the byte
        assert (np.load(out / f"landcover/{n}.npy") == was[n]).all()        # and the base itself is never written
    assert json.loads((out / M.LINES).read_text())["1"] == line(80)


def test_moved_back_the_ground_is_what_it_was(out):
    was = {n: np.load(out / f"landcover/{n}.npy") for n in M.NAMES}
    M.fields(out, edit(line(60), line(80)), {"1", "2"})
    M.fields(out, edit(line(80), line(60)), {"1", "2"})
    r = np.load(out / M.READ / "road.npy")
    assert (r[:, 30:110] == was["road"][:, 30:110]).all() and (np.load(out / M.READ / "flags.npy") == was["flags"]).all()


def test_a_road_taken_away_leaves_open_ground(out):
    M.fields(out, edit(line(60), None), {"1", "2"})
    assert not (np.load(out / M.READ / "flags.npy")[:, 30:90] & 8).any() and "1" not in json.loads((out / M.LINES).read_text())


def test_a_line_that_did_not_move_changes_nothing(out):
    assert M.fields(out, edit(line(60), line(60)), {"1", "2"}) == 0
    assert not (out / M.READ / "road.npy").exists() and not (out / M.READ / "cells.json").exists()


def test_a_road_the_base_never_painted_changes_no_field_but_its_cells_are_known(out):
    assert M.fields(out, edit(line(60), line(80)), {"2"}) == 0
    assert (out / M.READ / "cells.json").exists()
