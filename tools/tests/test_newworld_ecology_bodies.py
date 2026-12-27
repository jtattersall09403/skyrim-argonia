"""A foe of the low danger bands is no longer than Skyrim's own foes of such ground (owner, #131 item 70)."""
import json

import numpy as np
import pytest

from tools.newworld.ecology import bodies as B, place as P

SERPENT = "Here There Be Monsters - Curse of Cipactli.esp:CIPHTBMSerpent"


@pytest.mark.parametrize("band,ok", [("D1", False), ("D2", False), ("D3", True), ("D5", True)])
def test_the_forty_metre_serpent_stands_only_from_d3(band, ok):
    assert B.fits(f"{SERPENT}@{band}/predator", band) is ok
    assert bool(P.fitting([SERPENT], band)) is ok


def test_every_record_a_hostile_kind_binds_has_a_measured_body():
    """A new record is measured (`bodies --write`) before it can be placed: an unmeasured one would pass every band."""
    kinds = {r["kind"] for f in (B.SRC / "regions").glob("*.json") for r in json.loads(f.read_text())["creatures"] if r["hostility"] == "hostile"}
    bind = json.loads((B.SRC / "bindings.json").read_text())["kinds"]
    held = json.loads(B.OUT.read_text())["kinds"]
    assert not {k: r for k in kinds & bind.keys() for r in bind[k].get("records", []) if r not in held.get(k, {})}


def test_the_check_fails_a_long_foe_and_passes_a_long_calm_beast():
    arr = {"flags": np.zeros((9, 9), int), "kind": np.zeros((9, 9), int), "slope": np.zeros((9, 9))}
    o = {"id": "x", "cell": [0, 0], "band": "D1", "hostile": True, "actor": f"{SERPENT}@D1", "size": "predator", "x": 0.0, "y": 0.0, "hab": "marsh"}
    acts = {o["actor"]: {"level": P.band_level("D1", "predator", {"D1": 3})}}

    def run(o):
        return P.row_faults(o, {(0, 0): {"danger_band_id": "D1"}}, acts, {"D1": 3}, {"origin_x": 0, "origin_y": 0}, arr, ["land"])
    assert len(run(o)) == 1 and "m long in D1" in run(o)[0]
    assert run(dict(o, hostile=False)) == []
