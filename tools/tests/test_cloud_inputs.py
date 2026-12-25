"""The small files a cloud session works from (tools/cloud_inputs.py): what is in them, and what never may be."""
import json

import numpy as np
import pytest

from tools import cloud_inputs as C


def test_the_land_window_holds_the_place_and_whole_steps():
    d = np.load(C.DATA / "land" / "giovesse.npz")
    x0, y0, x1, y1 = d["cell"]
    assert d["steps"].dtype == np.int16 and d["steps"].shape == ((y1 - y0 + 1) * 32 + 1, (x1 - x0 + 1) * 32 + 1)
    at = [json.loads(r)["pos"] for r in (C.ROOT / "newworld/places/giovesse/spaces/exterior/refs.jsonl").open() if r.strip()]
    assert all(x0 < p[0] / 4096 < x1 and y0 < p[1] / 4096 < y1 for p in at)


def test_the_walk_of_a_carried_place_is_never_written():
    assert not C.kit_built("helstrom")
    with pytest.raises(SystemExit, match="carried from a source"):
        C.walk("helstrom", __file__)


def test_tables_hold_facts_of_records_alone():
    for f, may in (("ids.jsonl", {"key", "sig", "edid", "name"}),
                   ("goods.jsonl", {"key", "edid", "name", "type", "keywords", "teaches", "source"})):
        rows = [json.loads(r) for r in (C.DATA / f).open()]
        assert rows and all(set(r) <= may for r in rows)
