"""The voice-slot guard on every power we author (tools/newworld/power_slot.py; walk fault jal-veesa F060)."""
from pathlib import Path

from tools.newworld import power_slot as ps


def test_built_power_in_a_hand_slot_is_named():
    powers = [{"edid": "ANW_Travel", "formkey": "020BF9:ArgoniaNewWorld.esm", "type": "LesserPower", "equip": "013F45:Skyrim.esm"},
              {"edid": "ANW_Light", "formkey": "000001:ArgoniaNewWorld.esm", "type": "LesserPower", "equip": ps.VOICE},
              {"edid": "ANW_Ab", "formkey": "000002:ArgoniaNewWorld.esm", "type": "Ability", "equip": "013F44:Skyrim.esm"}]
    assert ps.off_voice(powers, copies=set()) == ["ANW_Travel (020BF9:ArgoniaNewWorld.esm): LesserPower in 013F45:Skyrim.esm"]


def test_carried_copy_keeps_its_authors_slot():
    powers = [{"edid": "ANW_D_crSprigganHeal03", "formkey": "02009D:ArgoniaNewWorld.esm", "type": "Power",
               "equip": "013F43:Skyrim.esm"}]
    assert ps.off_voice(powers, copies={0x02009D}) == []
    assert ps.off_voice(powers, copies=set()) != []
    assert 0x02009D in ps.copied_ids()


def test_source_power_without_the_voice_slot_is_named(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(ps, "REPO", tmp_path)
    (tmp_path / "Bad.cs").write_text('var s = new Spell(k)\n{ Type = SpellType.LesserPower };\n'
                                     's.EquipmentType.SetTo(FormKey.Factory("013F45:Skyrim.esm"));\nmod.Spells.Add(s);\n')
    (tmp_path / "Good.cs").write_text('var s = new Spell(k)\n{ Type = SpellType.Power };\n'
                                      's.EquipmentType.SetTo(Magic.VoiceSlot);\nmod.Spells.Add(s);\n'
                                      'var a = new Spell(k) { Type = SpellType.Ability };\nmod.Spells.Add(a);\n')
    assert ps.source_off_voice(tmp_path) == ["Bad.cs:1"]


def test_yaml_power_without_the_voice_slot_is_named(tmp_path: Path):
    (tmp_path / "ARG_A - 900001_Argonia.esp.yaml").write_text("EditorID: ARG_A\nType: Power\nEquipmentType: 013F44:Skyrim.esm\n")
    (tmp_path / "ARG_B - 900002_Argonia.esp.yaml").write_text("EditorID: ARG_B\nType: Power\nEquipmentType: 025BEE:Skyrim.esm\n")
    (tmp_path / "aaaMark - 000A8C_Magic.esp.yaml").write_text("EditorID: aaaMark\nType: Power\nEquipmentType: 013F45:Skyrim.esm\n")
    assert ps.yaml_off_voice(tmp_path) == ["ARG_A - 900001_Argonia.esp.yaml: Power in 013F44:Skyrim.esm"]


def test_every_power_we_author_today_is_in_the_voice_slot():
    assert ps.source_off_voice() == []
    assert ps.yaml_off_voice() == []
