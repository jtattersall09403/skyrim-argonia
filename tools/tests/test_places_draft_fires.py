"""The camp fire recipe (tools/places/draft/fires.py): the cook fire laid whole passes its own check, and the check
fails a flame with no hearth, one on bare planks, one in the air, a pot off its fire and a fire pit with no flame."""
import math

import numpy as np

from tools.places.draft import fires

BASES = {fires.BURNER: {"edid": "ALPAFurnWoodBurner01", "model": "burner.nif",
                        "bounds": [[-26.5, -26.5, 0.2], [62.5, 26.4, 65.1]]},
         fires.FIRE: {"edid": "FXfireWithEmbersLogs01", "model": "fx.nif", "bounds": [[-80, -48, -30], [80, 48, 178]]},
         fires.EMBERS: {"edid": "FXFireEmbers02LP"},
         "Skyrim.esm:0B345B": {"edid": "LightCampFire01"},
         "Skyrim.esm:0AF8BA": {"edid": "LightCampFire01"},
         fires.STAND: {"edid": "CookingStand01WithStoneArgonian", "model": "stand.nif",
                       "bounds": [[-16.2, 28.7, 0.0], [26.1, 64.0, 67.2]]},
         "pot": {"edid": "CraftingCookingPotSmNoHandleArgonian", "model": "pot.nif",
                 "bounds": [[-13.2, 28.0, 42.4], [22.7, 64.5, 59.0]]},
         "deck": {"edid": "MurkmirePlatformBase03", "model": "deck.nif"}}


class Flat:
    def height(self, x, y):
        return 0.0


def row(rid, base, pos, kind="clutter", rot=(0, 0, 0)):
    return {"id": rid, "base": base, "kind": kind, "pos": list(pos), "rot": list(rot)}


def test_the_cook_fire_is_laid_whole_and_passes_its_own_check(monkeypatch):
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: None)
    rows = fires.cook_fire("p", "1", (1000.0, 2000.0), 0.0, 0.7, BASES, "pot")
    by = {r["id"].split("COOKFIRE1")[1]: r for r in rows}
    assert set(by) == {"HEARTH", "FIRE", "LIGHT", "EMBERS", "STAND", "POT"}
    assert by["FIRE"]["pos"][2] == fires.FIRE_UP and by["FIRE"]["pos"][:2] == by["HEARTH"]["pos"][:2]   # on its origin
    assert (by["HEARTH"]["scale"], by["FIRE"]["scale"]) == (fires.BURNER_SCALE, fires.FIRE_SCALE)   # the maker's scales
    assert by["STAND"]["pos"][2] == by["HEARTH"]["pos"][2] == 0.0                     # the stand on the floor beside it
    assert abs(math.dist(by["STAND"]["pos"][:2], (1000.0, 2000.0)) - fires.STAND_OFF) < 0.01
    assert by["POT"]["pos"] == by["STAND"]["pos"] and by["POT"]["rot"] == by["STAND"]["rot"]   # on the stand's origin
    assert fires.faults(rows, BASES, Flat()) == []


def test_the_check_fails_each_way_a_fire_goes_wrong(monkeypatch):
    deck = np.array([[[-300, -300, 40], [300, -300, 40], [300, 300, 40]], [[-300, -300, 40], [300, 300, 40], [-300, 300, 40]]],
                    float)
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: deck if m == "deck.nif" else None)
    refs = [row("p.BARE", fires.FIRE, (0, 0, 46), "static"),                              # no hearth
            row("p.DECK", "deck", (5000, 0, 0), "static"),
            row("p.PLANKS", fires.FIRE, (5000, 0, 86), "static"),                         # on the deck, no hearth
            row("p.HIGH", fires.FIRE, (9000, 0, 400), "static"), row("p.HIGHB", fires.BURNER, (8982, 0, 354)),
            row("p.OK", fires.FIRE, (0, 9000, 46), "static"), row("p.OKB", fires.BURNER, (0, 9000, 0)),
            row("p.POT", "pot", (0, 9100, 66), "furniture"),                             # on the burner's rim, in the air
            row("p.PIT", "Skyrim.esm:0AF8BA", (20000, 0, 60), "light")]                  # a fire pit's light, no flame
    got = "\n".join(fires.faults(refs, BASES, Flat()))
    assert "p.BARE: a flame with no hearth" in got
    assert "p.PLANKS: laid on deck planks" in got and "p.PLANKS: nothing under" not in got
    assert "p.HIGH: nothing under it (354 units of air" in got
    assert "p.OK:" not in got
    assert "pot p.POT: stands 66 over its hearth p.OKB's floor" in got
    assert "p.PIT: a camp fire's light with no flame" in got


def test_an_added_cook_pot_goes_on_a_stand_over_the_standing_fire_or_lays_its_own(monkeypatch):
    from types import SimpleNamespace

    from tools.places.draft import io, stages
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: None)
    monkeypatch.setattr(io, "catalogue_bases", lambda keys, path=None: {})
    flame, burner = row("p.F", fires.FIRE, (0, 0, 46), "static"), row("p.B", fires.BURNER, (0, 0, 0))
    pot = row("p.POT", "pot", (150, 0, 0), "furniture")
    st = SimpleNamespace(place_id="p", ext=[flame, burner, pot], bases=dict(BASES), G=Flat())
    laid = stages.cook_fire_under(st, pot, {"id": "p.cook"})
    assert [i.split("COOKFIRE")[1] for i in laid] == ["COOKSTAND"]
    assert fires.faults(st.ext, st.bases, st.G) == []
    far = row("p.POT2", "pot", (9000, 0, 0), "furniture")
    st.ext.append(far)
    laid = stages.cook_fire_under(st, far, {"id": "p.cook2"})
    assert len(laid) == 5 and fires.faults(st.ext, st.bases, st.G) == []


def test_a_fires_light_over_its_flame_is_no_lamp(monkeypatch):
    """A light record named for a candle (BleakFallsCandleLight01NSDesat, a cook stand's measured light) hung over the
    flame is the fire's light, not a lamp whose own flame it would be (Reed-Sill Weir's cook fire)."""
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: None)
    bases = dict(BASES, candle={"edid": "BleakFallsCandleLight01NSDesat"})
    rows = fires.cook_fire("p", "1", (1000.0, 2000.0), 0.0, 0.7, bases, "pot")
    fire = next(r for r in rows if r["id"].endswith("FIRE"))
    rows.append(row("p.CANDLE", "candle", (fire["pos"][0] + 1, fire["pos"][1], fire["pos"][2] + 80), "light"))
    assert fires.faults(rows, bases, Flat()) == []


def test_a_stand_keeps_clear_of_a_fires_stones(monkeypatch):
    """A watch's patrol point, a work spot, a marker or a quest person's spot inside a fire's ring or within
    STAND_CLEAR of its stones puts the person's feet in the fire (Karsh-Naal 930: the watch at the logs)."""
    ring = np.array([[[100 * math.cos(a), 100 * math.sin(a), 0], [100 * math.cos(a + .3), 100 * math.sin(a + .3), 0],
                      [0, 0, 10]] for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)])
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: ring)
    bases = {"hearth": {"edid": "Campfire01LandBurningRocks01", "model": "campfire01landburning.nif",
                        "bounds": [[-100, -100, 0], [100, 100, 10]]},
             "mk": {"edid": "WarmHandsIdleMarker"}}
    refs = [row("H", "hearth", (0, 0, 0), kind="static"), row("M", "mk", (60, 0, 0), kind="marker")]
    folk = [{"name": "Watch", "patrol": {"points": [[0, 0], [300, 0]]},
             "work": {"space": "exterior", "pos": [130, 0], "radius": 256}}]
    quests = [{"id": "q/npc.g", "ref": "npc.g", "space": "exterior", "pos": [0, 400, 0]}]
    bad = fires.stand_faults(refs, bases, fires.stands_of(refs, bases, folk, quests))
    assert any("marker M" in b and "inside its ring" in b for b in bad)
    assert any("patrol point 0" in b for b in bad) and not any("patrol point 1" in b for b in bad)
    assert any("work spot" in b and "from its stones" in b for b in bad)
    assert not any("npc.g" in b for b in bad)


def test_a_room_fails_a_stand_on_its_burners_rim_and_a_pot_with_no_hearth():
    """As King of the Murkmire lays its cook fires: the stand on the floor about 98 from the burner's origin, the flame on
    that origin (the Stew Pot's stand stood on the rim, 66 over the floor, its feet in the air: 2026-12-10)."""
    bases = dict(BASES)
    laid = fires.cook_fire("p", "1", (0.0, 0.0), 0.0, 0.0, BASES, "pot")
    assert fires.faults(laid, bases, None, room="R") == []                       # the recipe's cook fire, in a room
    alone = [row("p.POT", "pot", (500, 500, 0), "furniture")]
    assert "no hearth beside it" in fires.faults(alone, bases, None, room="R")[0]
    rim = [row("p.B", fires.BURNER, (0, 0, 0)), row("p.POT", "pot", (0, 98, 66), "furniture")]
    assert "stands 66 over its hearth" in fires.faults(rim, bases, None, room="R")[0]
    carried = [row("Skyrim.esm:000123", "pot", (500, 500, 0), "furniture")]   # a maker's pot hangs as he hung it
    assert fires.faults(carried, bases, None, room="R") == []


def _disc(r, z, n=24):
    return np.array([[[0, 0, z], [r * math.cos(a), r * math.sin(a), z], [r * math.cos(a + 2 * math.pi / n),
                                                                          r * math.sin(a + 2 * math.pi / n), z]]
                     for a in np.linspace(0, 2 * math.pi, n, endpoint=False)], float)


def test_a_flames_ember_bed_lies_in_its_hearth(monkeypatch):
    """The Stew Pot's flame at scale 1 on a burner at 1: its ember disc, 184 across, hung past the 125-unit bowl
    (walk 2026-12-11, still 15808); the Causeway Watch's disc floated in the oven's arch. A bowl 60 round at 40 high,
    a bed 90 round at the flame's foot: past the rim; 40 round: in the bowl; the same 40 hung 30 over it: floating."""
    def tris(m, wood=False):
        return {"burner.nif": _disc(60, 40), "fx.nif": _disc(90, 0), "small.nif": _disc(40, 0)}.get(m)
    monkeypatch.setattr("tools.places.look.outline.model_tris", tris)
    bases = dict(BASES, small={"edid": "FXfireWithEmbersLogs01", "model": "small.nif"})
    burner = row("p.B", fires.BURNER, (0, 0, 0))
    wide = fires.faults([burner, row("p.F", fires.FIRE, (0, 0, 41), "static")], bases, None, room="R")
    assert any("past its hearth p.B's outline" in b for b in wide)
    assert fires.faults([burner, row("p.F", "small", (0, 0, 41), "static")], bases, None, room="R") == []
    high = fires.faults([burner, row("p.F", "small", (0, 0, 70), "static")], bases, None, room="R")
    assert any("floats 30 units over" in b for b in high)
