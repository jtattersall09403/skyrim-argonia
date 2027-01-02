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


def test_a_spell_that_was_never_meant_mustnt_leave_a_needed_thing_out():
    leap = lambda *how: D.faults(GATE | {"links": GATE["links"] + [[1, 3, {}, "break", *how]]})
    assert "a jump spell gets somebody from 1 to 3, which leaves out 'pull'" in leap("a jump spell")[0]
    assert not leap("Levitate", "it costs more than the lever, and nothing later waits for it")
    assert "doesn't say with what" in leap()[0]
    assert "breaks the order" in D.faults(GATE | {"links": GATE["links"] + [[1, 9, {}, "break", "a jump spell"]]})[0]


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
    pool = {"name": "pool", "heights": [-9, 0], "out": [["steps", -12, -2, "south side", 3]]}
    assert D.faults(GATE | {"waters": [pool]}) == ["pool has no way out with its water at 0"]
    assert not D.faults(GATE | {"waters": [pool | {"out": [["stair", -12, 1, "south side", 3]]}]})
    assert "isn't a way out" in D.faults(GATE | {"waters": [pool | {"out": [["wall", -12, 1, "a climb", 3]]}]})[0]


def test_an_attack_that_isnt_on_the_creatures_record_is_a_fault():
    beast = lambda *attacks, **more: D.faults(GATE | {"creatures": [{"race": "WamasuRace", "attacks": list(attacks), **more}]})
    assert not beast("Attack1", "Attack2")
    assert "no attack called Charge" in beast("Charge")[0]
    assert "does no harm" in beast("ForwardPower")[0]
    assert "never chooses AttackLeft1" in beast("AttackLeft1")[0]
    assert not beast("AttackLeft1", changed=["AttackLeft1"])
    assert "no attack named" in beast()[0]
    assert not D.faults(GATE | {"creatures": [{"race": "SlaughterfishRace", "attacks": ["AttackStart_LSlash"]}]})   # Skyrim's own, known by a mod's creature with the same attacks
    assert "isn't a creature" in D.faults(GATE | {"creatures": [{"race": "WormOfMine", "attacks": ["Bite"]}]})[0]


def test_a_way_out_of_water_has_room_to_stand_up_in():
    shelf = lambda *out: D.faults(GATE | {"waters": [{"name": "pool", "heights": [-9], "out": [["ledge", *out]]}]})
    assert "only 0.6 m to stand up in" in shelf(-11, -8.6, "shelf", -8)[0]
    assert not shelf(-11, -10, "shelf, a metre under", -8)
    assert "no way out" in shelf(-11, -10.5, "shelf, too deep to stand on", -8)[0]
    assert "how high the ceiling is" in shelf(-11, -8, "shelf")[0]


def test_a_beast_has_to_fit_where_it_hides():
    hole = lambda *size: D.faults(GATE | {"boxes": [["hole", 0, 0, *size]], "creatures": [{"race": "WamasuRace", "attacks": ["Attack1"], "hides": ["hole"]}]})
    assert "doesn't fit in hole" in hole(10, 5, -4, 0)[0]
    assert "doesn't fit in hole" in hole(14, 5, -3, 0)[0]
    assert not hole(5, 14, -4, 0)
    assert "no such box" in D.faults(GATE | {"creatures": [{"race": "WamasuRace", "attacks": ["Attack1"], "hides": ["den"]}]})[0]


def test_a_puzzle_has_to_be_solved_and_its_clue_seen():
    one = {"no": 1, "do": "pull", "clue": "hall", "light": "a lamp", "wrong": "pushing", "under": "pull", "stops": "the gate falls again", "asks": 2, "alive": [], "broken": "Levitate: the gate is shut to the roof"}
    ask = lambda *ps, **more: D.faults(GATE | more | {"puzzles": list(ps)})
    assert not ask(one, one | {"no": 2, "do": 2})
    assert "where there's no light" in ask(one | {"light": "None"})[0]
    assert "no wrong idea" in ask(one | {"wrong": ""})[0]
    assert "walks at everything" in ask(one | {"stops": ""})[0]
    assert "neither an act nor a room" in ask(one | {"do": "dance"})[0]
    assert "where its question is first met" in ask(one | {"asks": None})[0]
    assert "needs something that lives or walks: a dead guard" in ask(one | {"alive": "a dead guard"})[0]
    assert "doesn't say whether it needs anything" in ask({k: v for k, v in one.items() if k != "alive"})[0]
    assert "tried to get round it with" in ask(one | {"broken": ""})[0]
    assert "'sing' is neither" in ask(one | {"asks": "sing"})[0]
    look = {"at": 2, "do": "look", "set": {}, "once": True}
    first = [{**GATE["acts"][0], "if": {"seen": 1}}, {**look, "set": {"seen": 1}}]
    assert "before its question has been met: 'pull' without 'look'" in ask(one | {"asks": "look"}, acts=GATE["acts"] + [look])[0]
    assert not ask(one | {"asks": "look"}, acts=first, state={"gate": "shut", "seen": 0})
    assert "nobody has to solve it" in ask(one | {"do": 4}, links=GATE["links"] + [[2, 4, {}]])[0]
    assert "puzzles 1, 2, 3 all come down to the same thing" in ask(one, one | {"no": 2}, one | {"no": 3})[0]


def test_a_lock_that_can_be_picked_leaves_nothing_out():
    lock = lambda kind, key="gate": D.faults(GATE | {"locks": [[2, 3, kind, key]]})
    assert not lock("key only")
    assert "can be picked, which leaves out 'pull'" in lock("plain")[0]
    assert "no link there asks for" in lock("plain", "key")[0]
    assert "isn't plain or key only" in lock("rusty")[0]
