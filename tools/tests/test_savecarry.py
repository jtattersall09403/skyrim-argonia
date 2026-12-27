"""tools/savecarry: save-safe form ids (compat) and the carried playthrough's replay (carry)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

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


def test_an_alias_keeps_its_id_for_life():
    """#131 item 73: a door taken out of MN05 moved every later alias down one, so his save put Keel-Raa in Nesh-Deeka's place."""
    def ledger(**m):
        return {"f.json": {"aliases": {"mn05": m}}}
    old = ledger(door=1, keel=5, nesh=6)
    assert compat.alias_faults(old, ledger(door=1, keel=5, nesh=6, new=7)) == []
    assert compat.alias_faults(old, ledger(door=1, keel=4, nesh=6)) == ["moved  alias keel of mn05 (was 5, now 4)"]
    assert compat.alias_faults(old, ledger(keel=5, nesh=6)) == ["gone   alias door of mn05 (was 1)"]
    assert compat.alias_faults(old, ledger(door=1, keel=5, nesh=6, new=5)) == ["reused alias id 5 of mn05: keel and new"]


def test_every_quest_ledger_holds_its_aliases():
    for p in ("ArgoniaQuests.esp", "ArgoniaScenes.esp"):
        for doc in compat.read_tree(compat.LEDGERS[p][0]).values():
            assert doc["aliases"] and all(doc["aliases"].values())


def test_a_ledger_with_a_section_twice_is_refused(tmp_path):
    (tmp_path / "f.json").write_text('{"aliases": {}, "ids": {}, "aliases": {}}')
    with pytest.raises(SystemExit, match="aliases twice"):
        compat.read_tree("f.json", tmp_path)


def test_gone_rows_ids_parse():
    for r in compat.gone_rows():
        assert r["plugin"] in compat.LEDGERS and r["why"] and int(r["id"], 16) >= 0


REPO = Path(__file__).resolve().parents[2]


FIX = REPO / "skse/ArgoniaCarry/tests"


def sample_state(tmp_path=None) -> dict:
    """The state as the plugin's own JSON writer writes it: skse/check.sh proves emit_sample.cpp's output equals this
    file, so what the plugin writes is what these tests read."""
    return json.loads((FIX / "sample_state.json").read_text())


def test_the_plugins_capture_reads_back(tmp_path):
    st = sample_state(tmp_path)
    assert carry.faults(st) == []
    bad = json.loads(json.dumps(st))
    bad["inventory"][0]["form"] = "12EB7"
    del bad["location"]["z"]
    assert len(carry.faults(bad)) == 2


def test_replay_steps_ids_and_read_back(tmp_path):
    lines = carry.replay(sample_state(tmp_path))
    steps = [x for x in lines if x.startswith("; ")]
    assert steps == ["; 1 quests", "; 2 character", "; 3 inventory", "; 4 face", "; 5 world", "; 6 location", "; read back"]
    assert "setstage ARG_MN01 40" in lines and "setobjectivecompleted ARG_MN01 10 1" in lines
    assert "player.setrace ArgonianRace" in lines and "player.addperk {0BABE4:Skyrim.esm}" in lines
    assert lines.index("player.removeallitems") < lines.index("player.additem {012EB7:Skyrim.esm} 1")
    assert lines.index("player.additem {00000F:Skyrim.esm} 120") < lines.index("player.equipitem {012EB7:Skyrim.esm}")
    assert "@temper 012EB7:Skyrim.esm 1.4" in lines
    assert "@newenchant 012EB7:Skyrim.esm weapon 500 04605A:Skyrim.esm|10|0|1" in lines
    assert "@tint 0 6 80 120 60 0.8" in lines and lines.index("@weight 50") < lines.index("@face3d")
    assert "{0184E1:ArgoniaNWPlaces.esp}.kill" in lines and "@marker FF0010:ArgoniaNewWorld.esm" in lines
    assert "cow ArgoniaNewWorld 1 -2" in lines and "player.setangle z 90" in lines
    assert "@expect stage ARG_MN01 40" in lines and "@expect items 0000000F:Skyrim.esm 120" not in lines
    assert "@expect items 00000F:Skyrim.esm 120" in lines and "@expect pos 4100 -8000 120.5" in lines
    assert lines[-1] == "save ArgoniaCarry-replayed"
    assert all(x.split()[0] in carry_verbs() for x in lines if not x.startswith(("@", ";")) and "." not in x.split()[0])


def carry_verbs() -> set[str]:
    return {"setstage", "setobjectivecompleted", "setobjectivedisplayed", "completequest", "coc", "cow", "set", "save"}


def test_apply_fixture_is_what_the_replay_writes():
    """skse/check.sh parses sample_apply.txt with the plugin's own reader; it must be exactly what the replay writes."""
    assert carry.replay(sample_state()) == (FIX / "sample_apply.txt").read_text().splitlines()


def test_replay_refuses_a_bad_form():
    assert carry.ref("000001:Gone.esp") == "{000001:Gone.esp}"
    with pytest.raises(ValueError):
        carry.ref("12EB7")
