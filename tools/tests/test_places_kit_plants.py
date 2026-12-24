"""A kit's plants at the intake (tools/places/kit_plants.py): a held plant for each row, of its kind, height and room."""
import json

import pytest

from tools.places import kit_plants

FERN = {"id": "f", "kind": "fern", "at": [2.0, 1.0, .5], "tall": .9, "fixture": "PlantPot"}


def test_a_row_becomes_a_held_plant_of_its_height():
    r, = kit_plants.rows([FERN], "p", "Inn")
    k = next(k for k in kit_plants.KINDS["fern"] if k["base"] == r["base"])
    assert r["pos"] == [140.0, 70.0, 35.0] and r["scale"] * k["tall"] == pytest.approx(.9, abs=.01) and r["kind"] == "plant"
    assert kit_plants.rows([FERN], "p", "Inn") == [r]      # the same on every rebuild
    out, = kit_plants.rows([{**FERN, "kind": "tallpalm", "tall": 14.0, "fixture": None, "turn": 1.0, "wide": 11.0}], "p", "exterior")
    assert out["pos"][:2] == [2.0, 1.0] and out["rot"][2] == -1.0 and out["kind"] == "tree"      # Skyrim turns clockwise


def test_a_pot_takes_only_what_stands_in_one_and_a_wall_keeps_its_room():
    pots = {kit_plants.choose({**FERN, "id": str(i), "kind": "shrub", "tall": 1.2})["base"] for i in range(40)}
    open_ground = {kit_plants.choose({"id": str(i), "kind": "shrub", "tall": 1.2})["base"] for i in range(40)}
    assert len(pots) == 1 and len(open_ground) == 3
    assert all(kit_plants.choose({"id": str(i), "kind": "tree", "tall": 6.0, "wide": 3.0})["across"] < 5.4 for i in range(20))


def test_every_height_the_kit_may_ask_has_a_plant():
    ask = {"fern": (.45, 1.3), "leafy": (.65, 2.2), "shrub": (.65, 2.2), "flowering": (.65, 3.4), "palm": (1.0, 2.6), "banana": (4.2, 10.0),
           "slim": (3.6, 11.0), "tree": (3.6, 13.0), "tallpalm": (6.0, 19.0)}      # KINDS in the kit's kits/core/lite/plants.py
    assert set(ask) == set(kit_plants.KINDS)
    for kind, (lo, hi) in ask.items():
        for i in range(21):
            assert kit_plants.choose({"id": "x", "kind": kind, "tall": lo + (hi - lo) * i / 20}), (kind, lo + (hi - lo) * i / 20)


@pytest.mark.parametrize("row, words", [({**FERN, "kind": "rose"}, "no held plant"), ({**FERN, "tall": 4.0}, "4.0 m tall in a pot"),
                                        ({**FERN, "wide": .3}, "within 0.3 m")])
def test_a_plant_it_cannot_find_stops_the_intake(row, words):
    with pytest.raises(SystemExit, match=words):
        kit_plants.rows([row], "p", "Inn")


def test_the_outside_reads_its_file(tmp_path):
    assert kit_plants.outside(tmp_path, "p") == []
    (tmp_path / "plants.json").write_text(json.dumps([{**FERN, "section": "A1"}, {**FERN, "id": "g", "section": "B1"}]))
    assert len(kit_plants.outside(tmp_path, "p")) == 2 and len(kit_plants.outside(tmp_path, "p", ["A"])) == 1
