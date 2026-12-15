"""tools/savecarry: save-safe form ids (compat) and the carried playthrough's replay (carry)."""
from __future__ import annotations

import json
import shutil
import subprocess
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


def test_gone_rows_ids_parse():
    for r in compat.gone_rows():
        assert r["plugin"] in compat.LEDGERS and r["why"] and int(r["id"], 16) >= 0


REPO = Path(__file__).resolve().parents[2]


_SAMPLE: list[dict] = []


def sample_state(tmp_path) -> dict:
    """The state as the plugin's own JSON writer writes it (skse/ArgoniaCarry/tests/emit_sample.cpp), compiled once."""
    if not _SAMPLE:
        cxx = shutil.which("c++")
        if not cxx:
            pytest.skip("no C++ compiler")
        exe = tmp_path / "emit"
        core = REPO / "skse/ArgoniaCarry"
        subprocess.run([cxx, "-std=c++23", "-I", str(core / "core"), str(core / "tests/emit_sample.cpp"), "-o", str(exe)], check=True)
        _SAMPLE.append(json.loads(subprocess.run([str(exe)], capture_output=True, text=True, check=True).stdout))
    return json.loads(json.dumps(_SAMPLE[0]))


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


def test_apply_file_parses_in_the_plugins_reader(tmp_path):
    """Every line the replay writes is one the plugin's parser takes as meant: console, wait, expect or native."""
    lines = carry.replay(sample_state(tmp_path))
    (tmp_path / "apply.txt").write_text("\n".join(lines) + "\n")
    src = tmp_path / "parse.cpp"
    src.write_text('#include "carry.h"\n#include <fstream>\n#include <iostream>\n#include <iterator>\n'
                   'int main(int, char** v){std::ifstream in(v[1]);std::string t((std::istreambuf_iterator<char>(in)),{});'
                   'for(auto& l: argonia::carry::parse(t)) std::cout<<int(l.kind)<<" "<<l.verb<<"\\n";}')
    exe = tmp_path / "parse"
    subprocess.run([shutil.which("c++"), "-std=c++23", "-I", str(REPO / "skse/ArgoniaCarry/core"), str(src), "-o", str(exe)], check=True)
    kinds = subprocess.run([str(exe), str(tmp_path / "apply.txt")], capture_output=True, text=True, check=True).stdout.split("\n")
    for line, k in zip(lines, kinds):
        want = "0" if line.startswith(";") else "1" if line.startswith("@wait") else "2" if line.startswith("@expect") \
            else "3" if line.startswith("@") else "4"
        assert k.split()[0] == want, line


def test_replay_refuses_a_bad_form():
    assert carry.ref("000001:Gone.esp") == "{000001:Gone.esp}"
    with pytest.raises(ValueError):
        carry.ref("12EB7")
