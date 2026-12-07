"""tools/places/draft/doorplants.py: a plant is in a doorway when its drawn mesh hangs in the door's way in, wherever
its root stands (a frond from a palm three metres off), never judged by its root or collision; the clearance stage's
rows for world plants and the draft check's ratchet."""
import json

import numpy as np
import pytest

from tools.places import shape
from tools.places.draft import doorplants


def _reg(name, *boxes):
    T = np.concatenate([shape.box_tris(lo, hi) for lo, hi in boxes])
    shape.register(name, T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))


@pytest.fixture(autouse=True)
def meshes(monkeypatch):
    monkeypatch.setattr(shape, "REAL", False)
    _reg("t/door.nif", ((0, -4, 0), (100, 4, 180)))
    # a palm: a trunk at its root and a frond reaching 300 units out along -y at 120 to 160 high
    _reg("t/palm.nif", ((-10, -10, 0), (10, 10, 200)), ((-40, -300, 120), (40, 0, 160)))
    _reg("t/moss.nif", ((-60, -60, 0), (60, 60, 4)))
    yield


BASES = {"door": {"model": "t/door.nif"}, "palm": {"model": "t/palm.nif"}, "moss": {"model": "t/moss.nif"}}


def door():
    # the door's leaf along x from 0 to 100 at y 0; one steps out to -y
    return {"id": "d1", "base": "door", "kind": "door", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1,
            "door": {"to_space": "Inside", "arrival": [50, -120, 0]}}


def palm(pid, x, y, layer=None):
    r = {"id": pid, "base": "palm", "kind": "tree", "pos": [x, y, 0], "rot": [0, 0, 0], "scale": 1}
    if layer:
        r["layer"] = layer
    return r


def test_a_frond_over_the_door_from_a_root_well_off_it_is_found():
    # rooted 280 out from the door's plane, beyond the root-distance clearance (192); its frond reaches back over it
    refs = [door(), palm("p1", 50, 400)]
    refs[1]["rot"] = [0, 0, 0]
    got = doorplants.found(refs, [], set(), BASES)
    assert got == []                                       # behind the door, its frond reaching away: no fault
    refs[1]["pos"] = [50, -280, 0]
    refs[1]["rot"] = [0, 0, np.pi]                         # turned, its frond reaches back across the door
    got = doorplants.found(refs, [], set(), BASES)
    assert [g["plant"] for g in got] == ["p1"] and got[0]["layer"] == "place"


def test_flat_ground_cover_on_the_threshold_is_no_block():
    refs = [door(), {"id": "m1", "base": "moss", "kind": "groundcover", "pos": [50, -60, 0], "rot": [0, 0, 0],
                     "scale": 1}]
    assert doorplants.found(refs, [], set(), BASES) == []


def test_the_clearance_switches_off_a_world_plant_and_the_check_ratchets(tmp_path):
    w = palm("w1", 50, -280, layer="world")
    w["rot"] = [0, 0, np.pi]
    rows = doorplants.clear_rows([door()], [w], set(), BASES)
    assert rows == [{"base": "palm", "pos": [50, -280, 0], "by": "draft", "why": doorplants.WHY, "ref": "w1"}]
    assert doorplants.found([door()], [w], {"w1"}, BASES) == []          # once cleared, no fault
    found = doorplants.faults(doorplants.found([door()], [w], set(), BASES))
    assert len(found) == 1 and doorplants.ratchet(found, tmp_path) == found
    (tmp_path / doorplants.OWED).write_text(json.dumps({"key": doorplants.key_of(found[0])}) + "\n")
    assert doorplants.ratchet(found, tmp_path) == []
