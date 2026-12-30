"""The plan checker finds the three faults it is for, and the guide's own examples have none."""
import json
from pathlib import Path

from tools.newworld import dungeon_plan as D

ROOT = Path(__file__).resolve().parents[2]
GATE = {"id": "t", "name": "T", "start": 1, "goal": 3, "state": {"gate": "shut"}, "levels": [],
        "links": [[1, 2, {}], [2, 3, {"gate": "open"}]], "acts": [{"at": 2, "do": "pull", "set": {"gate": "open"}}], "needed": ["pull"]}


def test_a_good_dungeon_has_no_fault():
    assert not D.faults(GATE)


def test_a_way_round_a_trap_for_ever_and_no_way_at_all_are_found():
    assert D.faults(GATE | {"links": GATE["links"] + [[1, 3, {}]]})
    assert D.faults(GATE | {"links": GATE["links"] + [[1, 9, {}, "oneway"]]})
    assert D.faults(GATE | {"acts": [], "needed": []})


def test_the_examples_can_be_played():
    for d in json.loads((ROOT / "newworld/proposals/issue-166/dungeon-examples.json").read_text())["dungeons"]:
        assert not D.faults(d), d["id"]
