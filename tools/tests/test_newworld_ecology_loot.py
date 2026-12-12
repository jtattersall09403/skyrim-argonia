"""The band copies' loot check (tools/newworld/ecology/loot_check.py): a copy is searchable as its source is."""
import struct

from tools.newworld.ecology import loot_check as L


def npc(flags=0, tflags=0, **subs):
    acbs = struct.pack("<IhhhhhhhHhH", flags, 0, 0, 1, 0, 0, 100, 0, tflags, 0, 0)   # template flags at 18
    return {"ACBS": [acbs], **{k: [v] for k, v in subs.items()}}


def test_a_copy_like_its_source_is_clean_and_band_fields_may_differ():
    src = npc(0x18, INAM=b"\x01\0\0\0", RNAM=b"\x02\0\0\0")
    cp = npc(0x08, INAM=b"\x01\0\0\0", RNAM=b"\x02\0\0\0", SPLO=b"\x09\0\0\0", DNAM=b"x")
    assert L.check({"X": src, "ANW_Eco_X_D2": cp}) == ([], 1)


def test_a_calm_kind_made_unaggressive_may_differ_in_aggression_alone():
    src = npc(0x18, 0x10, INAM=b"\x01\0\0\0", AIDT=b"\x02\x03\x32\0")
    calm = npc(0x08, 0x00, INAM=b"\x01\0\0\0", AIDT=b"\x00\x03\x32\0")
    assert L.check({"X": src, "ANW_Eco_X_D2": calm}) == ([], 1)
    braver = npc(0x08, 0x00, INAM=b"\x01\0\0\0", AIDT=b"\x00\x00\x32\0")
    faults, _ = L.check({"X": src, "ANW_Eco_X_D2": braver})
    assert any("AIDT" in f for f in faults) and any("template flags" in f for f in faults)


def test_a_calm_kind_may_lose_its_ring_and_shy_prey_take_encdeers():
    import struct
    def aidt(agg, conf, ring, w, wa, at):
        return bytes([agg, conf, 50, 0, 0, 1, ring, 0]) + struct.pack("<3I", w, wa, at)
    src = npc(0x18, 0x10, INAM=b"\x01\0\0\0", AIDT=aidt(2, 3, 1, 500, 1000, 2000))
    ringless = npc(0x08, 0x00, INAM=b"\x01\0\0\0", AIDT=aidt(0, 3, 0, 500, 1000, 2000))
    shy = npc(0x08, 0x00, INAM=b"\x01\0\0\0", AIDT=aidt(0, 0, 1, 0, 0, 1500))
    assert L.check({"X": src, "ANW_Eco_X_D2": ringless}) == ([], 1)
    assert L.check({"X": src, "ANW_Eco_X_D2": shy}) == ([], 1)
    odd = npc(0x08, 0x00, INAM=b"\x01\0\0\0", AIDT=aidt(0, 0, 1, 0, 0, 900))
    assert any("AIDT" in f for f in L.check({"X": src, "ANW_Eco_X_D2": odd})[0])


def test_summonable_a_lost_death_item_and_a_new_script_fail():
    src = npc(0x4018, INAM=b"\x01\0\0\0")
    faults, _ = L.check({"X": src, "ANW_Eco_X_D2": npc(0x4008, VMAD=b"s")})
    assert any("summonable" in f for f in faults) and any("INAM" in f for f in faults) and any("script" in f for f in faults)


def test_a_renamed_kinds_copies_carry_the_new_name_and_fail_with_the_old():
    src = npc(0x18, INAM=b"\x01\0\0\0", FULL=b"Spike-Ox\0")
    new = npc(0x08, INAM=b"\x01\0\0\0", FULL=b"Spike Lizard\0")
    old = npc(0x08, INAM=b"\x01\0\0\0", FULL=b"Spike-Ox\0")
    shown = {"Trike": "Spike Lizard"}
    assert L.check({"Trike": src, "ANW_Eco_Trike_D1": new}, shown=shown) == ([], 1)
    assert any("shown name" in f for f in L.check({"Trike": src, "ANW_Eco_Trike_D1": old}, shown=shown)[0])
    assert any("FULL differs" in f for f in L.check({"Trike": src, "ANW_Eco_Trike_D1": new})[0])


def test_the_shown_names_table_reads_the_bindings_the_rename_uses():
    assert any(v == "Spike Lizard" for v in L.shown_names().values())
