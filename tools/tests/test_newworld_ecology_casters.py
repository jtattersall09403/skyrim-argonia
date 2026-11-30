"""The hostile people who cast (newworld/sources/magic/magic.json `hostile_spells`, docs/phases/nw-magic.md M15)."""
import json
from pathlib import Path

from tools.newworld.ecology import place

REPO = Path(__file__).resolve().parents[2]


def test_every_casting_group_is_a_bound_group_and_names_plugin_and_spell():
    cast = place.hostile_spells()
    groups = json.loads((REPO / "newworld/sources/ecology/bindings.json").read_text())["npc_groups"]
    assert cast
    for key, spells in cast.items():
        assert groups.get(key, {}).get("records"), key
        for s in spells:
            plugin, rec = s.split(":", 1)
            assert plugin.endswith((".esm", ".esp")) and rec, s
            if rec.startswith("#"):
                int(rec[1:], 16)


def test_two_groups_drawing_one_face_get_two_records_and_a_quiet_group_none():
    cast = {"a|raiders": ["Skyrim.esm:#012FD0"], "b|bandits": ["Magic.esp:aaaPoisonSpraySpell"], "c|quiet": []}
    ta, tb = place.cast_tag("a|raiders", cast), place.cast_tag("b|bandits", cast)
    assert ta and tb and ta != tb and ta.startswith("+")
    assert place.cast_tag("c|quiet", cast) == "" and place.cast_tag("d|unknown", cast) == ""
