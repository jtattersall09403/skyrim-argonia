"""tools/savecarry: save-safe form ids (compat) and the carried playthrough's replay (carry)."""
from __future__ import annotations

import json

from tools.savecarry import carry, compat


def test_flatten_both_ledger_kinds():
    assert compat.flatten({"blocks": {}, "ids": {"q": {"a": "0x800001"}}}) == {"q/a": 0x800001}
    assert compat.flatten({"a": 2048}, "p:") == {"p:a": 2048}


def test_moved_gone_reused():
    old = {"a": 1, "b": 2, "c": 3}
    assert compat.faults(old, {"a": 1, "b": 2, "c": 3}) == []
    f = compat.faults(old, {"a": 9, "b": 2, "c": 3})
    assert len(f) == 1 and f[0].startswith("moved  a")
    f = compat.faults(old, {"a": 1, "b": 2})
    assert len(f) == 1 and f[0].startswith("gone   c")
    f = compat.faults(old, {"a": 1, "b": 2, "c": 3, "d": 2})
    assert len(f) == 1 and f[0].startswith("reused d")


def test_rename_keeps_the_record():
    # a reworded line's key: the old key gone, its id taken by the new key, the same record in the plugin
    assert compat.faults({"line:old words": 5}, {"line:new words": 5}) == []


def test_accepted_removal():
    assert compat.faults({"a": 1, "b": 2}, {"a": 1}, frozenset({"b"})) == []


def test_place_keys_carry_their_place():
    m = compat.plugin_map({"newworld/places/x/formids.json": {"k": 1}, "newworld/places/y/formids.json": {"k": 2}})
    assert m == {"x:k": 1, "y:k": 2}


def test_gone_rows_ids_parse():
    for r in compat.gone_rows():
        assert r["plugin"] in compat.LEDGERS and r["why"] and int(r["id"], 16) >= 0


STATE = {
    "schema": 1, "source_save": "Save12_copy.ess",
    "player": {"name": "Kei", "race": "013746:Skyrim.esm", "level": 7, "skills": {"OneHanded": 31.0},
               "attributes": {"Health": 150}, "perks": ["0BABE4:Skyrim.esm"], "spells": ["012FCD:Skyrim.esm"],
               "words": []},
    "quests": [{"edid": "ARG_MN01", "stage": 40, "objectives_done": [10], "objectives_shown": [20]}],
    "inventory": [{"form": "012EB7:Skyrim.esm", "count": 1, "equipped": True}, {"form": "00000F:Skyrim.esm", "count": 120}],
    "world": {"dead": ["0184E1:ArgoniaNWPlaces.esp"], "days_passed": 3.5, "hour": 14},
    "location": {"worldspace": "000800:ArgoniaNewWorld.esm", "worldspace_edid": "ArgoniaNewWorld", "cx": 1, "cy": -2,
                 "x": 4100.0, "y": -8000.0, "z": 120.5, "angle": 90},
}
PLUGINS = {"Skyrim.esm": 0, "ArgoniaNewWorld.esm": 0x1F, "ArgoniaNWPlaces.esp": 0x2A}


def test_state_shape():
    assert carry.faults(STATE) == []
    bad = json.loads(json.dumps(STATE))
    bad["inventory"][0]["form"] = "12EB7"
    del bad["location"]["z"]
    assert len(carry.faults(bad)) == 2


def test_replay_order_and_ids():
    lines = carry.replay(STATE, PLUGINS)
    steps = [i for i, x in enumerate(lines) if x.startswith("; ")]
    assert [lines[i] for i in steps] == ["; 1 quests", "; 2 character", "; 3 inventory", "; 4 world", "; 5 location"]
    assert "setstage ARG_MN01 40" in lines and "setobjectivecompleted ARG_MN01 10 1" in lines
    assert "player.addperk 000BABE4" in lines
    assert lines.index("player.removeallitems") < lines.index("player.additem 00012EB7 1")
    assert lines.index("player.additem 0000000F 120") < lines.index("player.equipitem 00012EB7")
    assert "prid 2A0184E1" in lines and "kill" in lines
    assert "cow ArgoniaNewWorld 1 -2" in lines and lines[-1] == "player.setangle z 90"


def test_replay_refuses_a_plugin_not_loaded():
    try:
        carry.ref("000001:Gone.esp", PLUGINS)
    except KeyError as e:
        assert "Gone.esp" in str(e)
    else:
        raise AssertionError("a plugin not loaded must refuse")
