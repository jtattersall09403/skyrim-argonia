"""The plan checker finds the faults it is for, a climber's among them, and the guide's own examples have none."""
import json
from pathlib import Path

import pytest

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


def test_a_determined_climber_may_break_the_order_but_is_never_left_stuck():
    over = GATE | {"links": GATE["links"] + [[1, 3, {}, "climb"]]}
    assert not D.faults(over)      # past the lever by a hard climb: allowed, and the lever is still needed by everybody else
    pit = GATE | {"links": GATE["links"] + [[1, 9, {}, "climb"]]}
    assert "climbs" in D.faults(pit)[0]
    assert D.faults(pit | {"links": pit["links"] + [[9, 2, {}, "climb"]]})      # out only by another climb, and the potion is drunk
    assert not D.faults(pit | {"links": pit["links"] + [[9, 2, {}, "oneway"]]})


def test_a_climber_who_leaves_a_needed_thing_behind_is_found():
    late = {"id": "l", "name": "L", "start": 1, "goal": 4, "state": {"key": 0}, "levels": [],
            "links": [[1, 2, {}], [2, 3, {"key": 1}, "oneway"], [3, 4, {"key": 1}]],
            "acts": [{"at": 2, "do": "take the key", "set": {"key": 1}}], "needed": ["take the key"]}
    assert not D.faults(late)
    assert D.faults(late | {"links": late["links"] + [[1, 3, {}, "climb"]]})
    assert not D.faults(late | {"links": late["links"] + [[1, 3, {}, "climb"], [3, 2, {}, "oneway"]]})


def test_a_link_of_an_unknown_kind_is_refused():
    with pytest.raises(ValueError):
        D.faults(GATE | {"links": GATE["links"] + [[1, 3, {}, "clmb"]]})


def test_rooms_that_run_into_each_other_are_a_fault():
    hall, cellar = ["hall", 0, 0, 10, 8, 0, 4], ["cellar", 2, 2, 5, 5, -4, -0.2]
    assert D.clashes({"boxes": [hall, cellar]}) == ["hall and cellar have only 0.2 m between them"]
    assert D.clashes({"boxes": [hall, [*cellar[:6], 1]]}) == ["hall and cellar run into each other"]
    assert not D.clashes({"boxes": [hall, [*cellar[:6], 1]], "open": [["hall", "cellar"]]})
    assert not D.clashes({"boxes": [hall, [*cellar[:6], -0.5]]})
    assert D.clashes({"boxes": [hall], "open": [["hall", "attic"]]}) == ["'open' names attic, and there's no such box"]


def test_the_rooms_a_fall_skips_are_named():
    d = {"start": "top", "goal": "end", "state": {}, "acts": [], "links": [["top", "guards", {}], ["guards", "end", {}], ["top", "end", {}, "oneway"]]}
    assert D.skipped(d) == ["guards"]
    assert D.skipped(d | {"links": d["links"][:2]}) == []


def test_somebody_too_weak_for_the_boss_has_to_have_a_way_back_out():
    pit = {"start": "door", "goal": "end", "state": {"boss": "up"}, "levels": [], "fights": ["beat the boss"],
           "links": [["door", "pit", {}, "oneway"], ["pit", "end", {"boss": "dead"}], ["end", "door", {}, "oneway"]],
           "acts": [{"at": "pit", "do": "beat the boss", "set": {"boss": "dead"}}]}
    assert "too weak" in D.faults(pit)[0]
    assert not D.faults(pit | {"links": pit["links"] + [["pit", "door", {}, "oneway"]]})
    assert not D.faults(pit | {"outside": ["pit"]})
    assert not D.faults(pit | {"locked": ["pit"]})
    hole = [["door", "hole", {}, "oneway"], ["hole", "pit", {}]]
    assert "the first at hole" in D.faults(pit | {"links": pit["links"][1:] + hole, "locked": ["pit"]})[0]


def test_water_that_nobody_can_get_out_of_is_a_fault():
    pool = {"name": "pool", "heights": [-9, 0], "out": [["steps", -12, -8, "south side"]]}
    assert D.faults(GATE | {"waters": [pool]}) == ["pool has no way out with its water at 0"]
    assert not D.faults(GATE | {"waters": [pool | {"out": [["stair", -12, 1, "south side"]]}]})
    assert "isn't a way out" in D.faults(GATE | {"waters": [pool | {"out": [["wall", -12, 1, "a climb"]]}]})[0]


def test_an_attack_that_isnt_on_the_creatures_record_is_a_fault():
    beast = lambda *attacks, **more: D.faults(GATE | {"creatures": [{"race": "WamasuRace", "attacks": list(attacks), **more}]})
    assert not beast("Attack1", "Attack2")
    assert "no attack called Charge" in beast("Charge")[0]
    assert "does no harm" in beast("ForwardPower")[0]
    assert "never chooses AttackLeft1" in beast("AttackLeft1")[0]
    assert not beast("AttackLeft1", changed=["AttackLeft1"])
    assert "no attack named" in beast()[0]
    assert "isn't a creature" in D.faults(GATE | {"creatures": [{"race": "WormOfMine", "attacks": ["Bite"]}]})[0]
