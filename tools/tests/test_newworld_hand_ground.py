"""Ground laid by hand (newworld/sources/ground_patches.jsonl) is part of the ground every layer reads, in the cells an
edit named; a row landed for another edit waits; what stands on the ground rides with it."""
import json

import numpy as np
import pytest

from tools.newworld.place import patch as FP
from tools.newworld.world import relief_read as RR


def row(cx, cy, dz=80.0, verts=None, i="r"):
    return {"id": f"{i}.{cx}.{cy}", "why": "w", "cell": [cx, cy], "verts": verts or [[16, 16, dz]]}


@pytest.fixture
def out(tmp_path, monkeypatch):
    monkeypatch.delenv("NW_EDIT", raising=False)
    o = tmp_path / "out/newworld"
    (o / "built").mkdir(parents=True)
    (o / "relief").mkdir()
    (o / "landcover").mkdir()
    (tmp_path / "newworld/sources").mkdir(parents=True)
    np.save(o / "relief/delta.npy", np.zeros((65, 97), np.int16))
    (o / "relief/manifest.json").write_text(json.dumps({"enabled": True, "key": "k", "cells": []}))
    (o / "landcover/legend.json").write_text(json.dumps({"origin_world": [0.0, 8192.0], "sample_units": 128.0}))
    return o


def src(out, *rows):
    (out.parents[1] / "newworld/sources/ground_patches.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def edit(out, monkeypatch, *cells):
    f = out / "built/open.json"
    f.write_text(json.dumps({"id": f"e{cells}", "cells": [list(c) for c in cells], "roads": []}))
    from tools.newworld import edited
    edited._read.cache_clear()
    monkeypatch.setenv("NW_EDIT", str(f))


def test_a_row_is_ground_only_once_an_edit_of_its_cell_lays_it(out, monkeypatch):
    a, b = row(0, 0), row(2, 1)
    src(out, a, b)
    (out / "built/ground_rows.jsonl").write_text(json.dumps(a) + "\n")
    (out / "built/ground-patch.json").write_text("{}")
    assert RR.hand_rows(out) == [a]                         # b has landed and nobody has laid it
    edit(out, monkeypatch, (2, 1))
    assert RR.hand_rows(out) == [a, b]
    src(out, b)                                             # a's row taken out: it stays until its own cell is edited
    assert RR.hand_rows(out) == [a, b]
    edit(out, monkeypatch, (0, 0))
    assert RR.hand_rows(out) == []


def test_things_rise_with_the_ground_laid_under_them(out):
    src(out, row(1, 0))
    lift = RR.Lift(out)
    x, y = 4096 + 16 * 128, 16 * 128
    assert lift(x, y) == 80 and lift(x + 64, y) == 40 and lift(x + 500, y) == 0
    got = json.loads(FP.risen_with({"pos": [x, y, 5.0], "z": 5.0, "cell": [1, 0]}, lift))
    assert got["pos"][2] == 85 and got["z"] == 85


def test_a_row_on_a_cells_edge_reaches_the_cell_that_shares_it(out):
    src(out, row(1, 0, verts=[[0, 32, 8.0]]))
    assert RR.hand_cells(out) == [(1, -1), (1, 0), (2, -1), (2, 0)]


def test_with_no_row_the_ground_is_what_it_was(out):
    src(out)
    assert RR.hand_rows(out) == [] and RR.hand_steps(out, (65, 97), 0.0, 8192.0) is None and RR.Lift(out)(4096, 4096) == 0


def test_a_row_landed_before_any_edit_of_the_ground_is_not_ground_yet(out, monkeypatch):
    src(out, row(1, 0))
    (out / "built/ground-patch.json").write_text("{}")         # the world stands to its record, which holds no row
    assert RR.hand_rows(out) == []
    edit(out, monkeypatch, (1, 0))
    assert RR.hand_rows(out) == [row(1, 0)]
