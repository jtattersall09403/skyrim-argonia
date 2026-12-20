"""The measured pairing of light sources and their lights (tools/places/light_pairs.py), used by the lights stage
(draft/lights.py station_lights) and the agent's `look place`."""
import math

from tools.places import light_pairs as lp
from tools.places.draft import lights


def test_table_keeps_bases_placed_with_a_light_and_says_why_others_are_left_out():
    ev = {"plugins": [], "lights": 9, "bound": 8, "bases": [
        {"base": "S:1", "edid": "CandleHorn", "type": "STAT", "placed": 10,
         "lights": [["L:1", 0, 0, 10], ["L:1", 0, 0, 12], ["L:2", 0, 0, 30], ["L:1", 2, 0, 11]]},
        {"base": "S:2", "edid": "Crate01", "type": "STAT", "placed": 400, "lights": [["L:1", 50, 0, 0]]},
        {"base": "S:3", "edid": "LanternGlow", "type": "STAT", "placed": 12, "lights": []}]}
    t, left = lp.table(ev)
    assert t == {"S:1": {"light": "L:1", "offset": [0, 0, 11], "how": "measured", "lit": 4, "placed": 10,
                         "edid": "CandleHorn", "class": "flame"}}
    assert [r["base"] for r in left] == ["S:3"] and "no mesh" in left[0]["why"]


def test_never_lit_sources_take_their_class_light_at_their_own_mesh_offset_and_unlit_ones_are_named_out():
    ev = {"plugins": [], "lights": 9, "bound": 8, "bases": [
        {"base": "S:1", "edid": "CandleHorn", "model": "horn.nif", "type": "STAT", "placed": 10,
         "lights": [["L:1", 0, 0, 10], ["L:1", 0, 0, 12], ["L:1", 2, 0, 11]]},
        {"base": "S:2", "edid": "CandleLantern02", "model": "candle2.nif", "type": "STAT", "placed": 3, "lights": []},
        {"base": "S:3", "edid": "CandleLampOff", "model": "off.nif", "type": "STAT", "placed": 3, "lights": []},
        {"base": "S:4", "edid": "FirewoodPile01", "model": "wood.nif", "type": "STAT", "placed": 3, "lights": []},
        {"base": "S:5", "edid": "RareCandle", "model": "r.nif", "type": "STAT", "placed": 40, "lights": [["L:2", 1, 1, 30]]}]}
    meshes = {"horn.nif": ([0, 0, 0], 40.0), "candle2.nif": ([1.0, 2.0, 33.0], 45.0)}
    t, left = lp.table(ev, lambda m: meshes.get(m))
    assert t["S:2"] == {"light": "L:1", "offset": [1.0, 2.0, 33.0], "how": "by class", "lit": 0, "placed": 3,
                        "edid": "CandleLantern02", "class": "flame", "like": "S:1"}
    assert t["S:5"]["how"] == "measured, rarely" and t["S:5"]["light"] == "L:2"
    assert {r["base"]: r["why"].split(" (")[0] for r in left} == {"S:3": "an unlit variant", "S:4": "not a light source"}


def test_a_mushroom_its_makers_place_often_and_never_light_stays_dark():
    ev = {"plugins": [], "lights": 3, "bound": 3, "bases": [
        {"base": "S:1", "edid": "GlowingMushroom", "model": "g.nif", "type": "STAT", "placed": 10,
         "lights": [["L:1", 0, 0, 10], ["L:1", 0, 0, 12], ["L:1", 0, 0, 11]]},
        {"base": "S:2", "edid": "FloraMushroom01SmallMud", "model": "m.nif", "type": "STAT", "placed": 4, "lights": []},
        {"base": "S:3", "edid": "OurMushroom", "model": "o.nif", "type": "STAT", "placed": 1, "lights": []}]}
    t, left = lp.table(ev, lambda m: ([0, 0, 5.0], 20.0))
    assert set(t) == {"S:1", "S:3"}
    assert [r["base"] for r in left] == ["S:2"] and "never lit" in left[0]["why"]
    assert "King of the Murkmire.esp:046143" not in lp.pairs()   # the committed table agrees


def test_the_committed_table_lights_a_burning_campfire():
    t = lp.pairs()
    assert len(t) > 100
    fire = t["Skyrim.esm:035F49"]   # Campfire01Burning
    assert fire["lit"] >= 50 and fire["offset"][2] > 40


def test_an_added_light_source_carries_its_light_turned_with_it():
    fix = {"id": "p.F", "base": "Skyrim.esm:05D6EA", "kind": "static", "pos": [100.0, 200.0, 300.0],
           "rot": [0.0, 0.0, math.pi / 2], "scale": 1.0, "layer": "place"}
    off = lp.pairs()["Skyrim.esm:05D6EA"]["offset"]
    row = lp.light_row(fix, "p.L")
    # a quarter clockwise turn takes the fixture's +X to -Y and its +Y to +X
    assert abs(row["pos"][0] - (100 + off[1])) < 0.02 and abs(row["pos"][1] - (200 - off[0])) < 0.02
    assert row["seat"] == {"mode": "on", "on": "p.F", "dz": round(off[2], 2)}
    got = lights.station_lights("p", [fix], {})
    assert len(got) == 1 and got[0]["base"] == row["base"] and got[0]["seat"]["on"] == "p.F"
    # a source row, or one already lit, gets none
    assert lights.station_lights("p", [dict(fix, src="s.1")], {}) == []
    assert lights.station_lights("p", [fix, dict(row, id="x")], {}) == []
    # a fixture on a quest state's enable parent (a living Hist's lantern) takes its light with it
    ep = {"ref": "p.STATE.HIST", "flags": "0"}
    assert lp.light_row(dict(fix, enable_parent=ep), "p.L")["enable_parent"] == ep
    assert "enable_parent" not in row


def test_a_second_run_keeps_the_lights_the_first_added():
    """The lights stage's own lights never count as a source already lit: running it again keeps them (it had dropped
    them, and a third run added them back)."""
    from tools.places.draft import lights
    fix = {"id": "p.F", "base": "Skyrim.esm:05D6EA", "kind": "static", "pos": [100.0, 200.0, 300.0],
           "rot": [0.0, 0.0, 0.0], "scale": 1.0, "layer": "place"}
    first = lights.station_lights("p", [fix], {})
    assert len(first) == 1
    again = lights.station_lights("p", [fix, *first], {}, {r["id"] for r in first})
    assert [r["id"] for r in again] == [r["id"] for r in first]
    assert lights.station_lights("p", [fix, *first], {}) == []   # a light the stage did not add does count as lit


def test_a_lamp_set_copied_with_its_free_light_is_lit_and_a_bare_fire_is_not():
    """A lamp set duplicated whole carries its own light seated on nothing: that light is the set's by nearness, as a
    source light is its fixture's, so neither the lamp nor its flame takes a second light; a fire with no light near
    it still gets its own."""
    lamp = {"id": "p.L", "base": "Skyrim.esm:05D6EA", "kind": "static", "pos": [0.0, 0.0, 0.0],
            "rot": [0.0, 0.0, 0.0], "scale": 1.0, "layer": "place"}
    flame = dict(lamp, id="p.F", pos=[2.0, 2.0, 50.0])
    light = {"id": "p.X", "base": "Skyrim.esm:075C32", "kind": "light", "pos": [10.0, 12.0, 58.0],
             "rot": [0.0, 0.0, 0.0], "scale": 1.0, "layer": "place", "seat": {"mode": "free"}}
    assert lights.station_lights("p", [lamp, flame, light], {}) == []
    far = dict(flame, id="p.G", pos=[1000.0, 0.0, 0.0])
    got = lights.station_lights("p", [lamp, flame, light, far], {})
    assert [r["seat"]["on"] for r in got] == ["p.G"]


def test_a_critter_spawner_or_a_firefly_is_no_light_source():
    """Fireflies glow by their own effect, never by a placed light: Skyrim places critterSpawnDragonfliesFireflies24x7
    74 times and never with a light."""
    ev = {"plugins": [], "lights": 9, "bound": 8, "bases": [
        {"base": "S:1", "edid": "Campfire01", "model": "fire.nif", "type": "STAT", "placed": 10,
         "lights": [["L:1", 0, 0, 10], ["L:1", 0, 0, 12], ["L:1", 2, 0, 11]]},
        {"base": "S:2", "edid": "critterSpawnDragonfliesFireflies24x7", "model": "m.nif", "type": "ACTI", "placed": 74,
         "lights": []},
        {"base": "S:3", "edid": "critterSpawnFirefly24x7", "model": "m.nif", "type": "ACTI", "placed": 106,
         "lights": [["L:1", 0, 0, 10], ["L:1", 0, 0, 10], ["L:1", 0, 0, 10]]}]}
    t, _ = lp.table(ev, lambda m: ([0, 0, 0], 40.0))
    assert "S:2" not in t and "S:3" not in t
    assert all(lp.kind_of(v["edid"], "") != "not a source" or v["how"] == "measured" for v in lp.pairs().values())


def test_a_never_lit_lantern_takes_no_light_from_a_base_lit_only_once():
    """A tall standing lantern took a sunlight bounce from a glow lantern lit once beside one; a base measured rarely
    lends nothing, so it takes the light of the measured lantern."""
    ev = {"plugins": [], "lights": 9, "bound": 8, "bases": [
        {"base": "S:1", "edid": "LanternRope05", "model": "rope.nif", "type": "STAT", "placed": 10,
         "lights": [["L:fire", 0, 0, 10], ["L:fire", 0, 0, 12], ["L:fire", 2, 0, 11]]},
        {"base": "S:2", "edid": "LanternGlow03", "model": "glow.nif", "type": "STAT", "placed": 13,
         "lights": [["L:sun", 72, 56, 16]]},
        {"base": "S:3", "edid": "ArgonianLantern02", "model": "tall.nif", "type": "STAT", "placed": 2, "lights": []}]}
    meshes = {"rope.nif": ([0, 0, 0], 60.0), "glow.nif": ([0, 0, 0], 190.0), "tall.nif": ([0, 0, -143.0], 190.0)}
    t, _ = lp.table(ev, lambda m: meshes.get(m))
    assert t["S:2"]["how"] == "measured, rarely"
    assert t["S:3"]["light"] == "L:fire" and t["S:3"]["like"] == "S:1"


def test_a_regeneration_keeps_the_row_of_a_base_a_place_sets():
    """2026-12-18: a fresh table would have changed the Skaal forge's light in Helstrom unseen."""
    from tools.places import light_pairs as LP
    committed = {"forge": {"light": "fire512"}, "lamp": {"light": "l"}, "gone": {"light": "g"}}
    fresh = {"forge": {"light": "candle256"}, "lamp": {"light": "l2"}}
    kept = LP.keep_placed(fresh, committed, placed={"forge", "gone"})
    assert fresh == {"forge": {"light": "fire512"}, "lamp": {"light": "l2"}, "gone": {"light": "g"}}
    assert set(kept) == {"forge", "gone"} and kept["gone"][1] is None


def test_an_unlit_variant_carries_no_light(monkeypatch):
    from tools.places import light_pairs as lp
    monkeypatch.setattr(lp, "_cache", {"X:1": {"light": "S:2", "offset": [0, 0, 0], "class": "unlit"},
                                       "X:3": {"light": "S:2", "offset": [0, 0, 5], "class": "flame"}})
    fix = {"id": "p.a", "base": "X:1", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    assert lp.light_row(fix, "p.aL") is None
    assert lp.light_row(dict(fix, base="X:3"), "p.aL")["pos"] == [0, 0, 5]


def test_a_kit_lamp_takes_the_light_of_the_measured_lamp_nearest_its_size(monkeypatch):
    monkeypatch.setattr(lp, "pairs", lambda: {
        "S:1": {"light": "S:L1", "offset": [0, 0, 10], "how": "measured", "class": "lamp", "edid": "LanternSmall"},
        "S:2": {"light": "S:L2", "offset": [0, 0, 90], "how": "measured", "class": "lamp", "edid": "LampPostTall"},
        "S:3": {"light": "S:L3", "offset": [0, 0, 5], "how": "measured, rarely", "class": "lamp", "edid": "LampOnce"}})
    bases = [{"base": "K:1", "edid": "Kit_WallLamp", "model": "kit/walllamp.nif"},
             {"base": "K:2", "edid": "Kit_ochrelight", "model": "kit/ochrelight.nif"},
             {"base": "S:1", "edid": "LanternSmall", "model": "x.nif"}]
    got = lp.add_by_class(bases, {"S:1": 40.0, "S:2": 300.0, "S:3": 45.0}, shapes=lambda m: ([1.0, 2.0, 30.0], 50.0))
    assert set(got) == {"K:1"}
    assert got["K:1"]["light"] == "S:L1" and got["K:1"]["offset"] == [1.0, 2.0, 30.0] and got["K:1"]["how"] == "by class"
