"""A kit's fires at the intake (tools/places/kit_fires.py) and the check that each lies on what the kit built for it."""
import math
import re

import numpy as np
import pytest

from tools.places import kit_fires
from tools.places.draft import fires, lights

HEARTH = {"id": "h", "kind": "hearth", "at": [2.0, 1.0, 0.5], "width": 1.1, "light": True, "shadow": True, "fixture": "Oven"}


def by_part(rows):
    return {("light" if r["kind"] == "light" else "flame"): r for r in rows}


def test_a_hearth_becomes_skyrims_flame_and_light():
    got = by_part(kit_fires.rows([HEARTH], "p", "Inn"))
    assert got["flame"]["base"] == "Skyrim.esm:04318B" and got["flame"]["pos"] == [140.0, 70.0, 35.0]
    assert got["flame"]["scale"] == pytest.approx(1.1 * 70 / 96, abs=.001)
    assert got["light"]["base"] == "Skyrim.esm:059B71" and got["light"]["pos"][2] > 60
    plain = by_part(kit_fires.rows([{**HEARTH, "shadow": False}], "p", "Inn"))
    assert plain["light"]["base"] == "Skyrim.esm:0CD065"
    assert [r["id"] for r in kit_fires.rows([HEARTH], "p", "Inn")] == [r["id"] for r in kit_fires.rows([HEARTH], "p", "Inn")]
    logs = by_part(kit_fires.rows([{**HEARTH, "own_logs": True}], "p", "Inn"))
    assert logs["flame"]["base"] == "Skyrim.esm:033DA4"


def test_the_outside_is_in_world_units_with_its_own_lights():
    bowl = {"id": "b", "kind": "brazier", "at": [1000.0, 2000.0, 90.0], "width": .85, "light": True, "light_at": [1000.0, 2010.0, 150.0]}
    got = by_part(kit_fires.rows([bowl], "p", "exterior"))
    assert got["flame"]["pos"] == [1000.0, 2000.0, 90.0] and got["light"]["base"] == "Skyrim.esm:0C9F38"
    assert got["light"]["pos"] == [1000.0, 2010.0, 150.0]


def test_a_lantern_is_a_light_alone_smoke_a_plume_alone_and_a_torch_faces_out():
    a = kit_fires.rows([{"id": "l", "kind": "lantern", "at": [0, 0, 2], "light": True}, {"id": "s", "kind": "smoke", "at": [0, 0, 6]},
                         {"id": "o", "kind": "shut", "at": [0, 0, 1]}], "p", "Inn")
    assert [r["kind"] for r in a] == ["light", "other"]
    t = by_part(kit_fires.rows([{"id": "t", "kind": "torch", "at": [0, 0, 2], "out": [1, 0], "light": True}], "p", "Inn"))
    assert t["flame"]["rot"][2] == pytest.approx(math.pi / 2, abs=1e-4) and t["light"]["pos"][:2] == [70.0, 0.0]


@pytest.mark.parametrize("row, words", [({**HEARTH, "kind": "bonfire"}, "no flame of Skyrim's"), ({**HEARTH, "width": 4.0}, "needs the flame at"),
                                        ({**HEARTH, "light": False}, "says no reason"), ({"id": "t", "kind": "torch", "at": [0, 0, 1], "light": True}, "out from its wall")])
def test_a_fire_it_cannot_map_stops_the_intake(row, words):
    with pytest.raises(SystemExit, match=words):
        kit_fires.rows([row], "p", "Inn")


def slab(z, half):
    return np.array([[[-half, -half, z], [half, -half, z], [half, half, z]], [[-half, -half, z], [half, half, z], [-half, half, z]]], float)


@pytest.mark.parametrize("z, half, words", [(35, 60, None), (15, 60, "over what"), (45, 60, "inside what"), (35, 22, "wider than")])
def test_a_kits_flame_lies_on_its_bed(monkeypatch, z, half, words):
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: slab(z, half) if m == "house.nif" else None)
    bases = {"house": {"edid": "ArgoniaKitTsonac_House", "model": "house.nif", "bounds": [[-60, -60, 0], [60, 60, 60]]},
             "Skyrim.esm:033DA4": {"edid": "FXfireWithEmbersHeavy", "model": "fx.nif"}}
    fire = {"id": "b", "kind": "brazier", "at": [0, 0, .5], "width": .9, "light": False, "why": "a test"}
    live = [{"id": "p.house", "base": "house", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]}, *kit_fires.rows([fire], "p", "Inn")]
    got = fires.faults(live, bases, None, room="Inn")
    assert (not got) if words is None else (len(got) == 1 and words in got[0])
    assert lights.station_lights("p", live, {}) == []      # a fire the kit leaves without a light gets none


def test_a_bed_against_a_hearths_back_wall_and_a_candle_on_its_wax_are_held(monkeypatch):
    back = np.array([[[-60, 20, 0], [60, 20, 0], [60, 20, 90]], [[-60, 20, 0], [60, 20, 90], [-60, 20, 90]]], float)
    floor = slab(35, 60)
    floor[..., 1] = np.minimum(floor[..., 1], 20)
    tris = {"hearth.nif": np.concatenate([floor, back]), "candle.nif": slab(20, 3)}
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: tris.get(m))
    bases = {"hearth": {"edid": "ArgoniaKitThorn_Hearth", "model": "hearth.nif", "bounds": [[-60, -60, 0], [60, 20, 90]]},
             "wax": {"edid": "ArgoniaKitThorn_Wax", "model": "candle.nif", "bounds": [[-3, -3, 0], [3, 3, 20]]},
             "Skyrim.esm:033DA4": {"edid": "FXfireWithEmbersHeavy", "model": "fx.nif"},
             "Skyrim.esm:0B9FAD": {"edid": "TESTCandleFlame01", "model": "Effects/FXCandleFlame01.nif"}}
    burn = [{"id": "h", "kind": "brazier", "at": [0, 0, .5], "width": .9, "light": False, "why": "a test"},
            {"id": "c", "kind": "candle", "at": [5, 5, 20 / 70], "light": False, "why": "a test"}]
    live = [{"id": "p.h", "base": "hearth", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]},
            {"id": "p.w", "base": "wax", "kind": "static", "pos": [350, 350, 0], "rot": [0, 0, 0]}, *kit_fires.rows(burn, "p", "Inn")]
    assert fires.faults(live, bases, None, room="Inn") == []


@pytest.mark.parametrize("kind, width, bad", [("brazier", .9, True), ("cook", .9, False)])
def test_a_flame_taller_than_its_oven_is_refused(monkeypatch, kind, width, bad):
    oven = np.concatenate([slab(35, 60), slab(80, 60)])
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: oven if m == "oven.nif" else None)
    bases = {"oven": {"edid": "ArgoniaKitTsonac_Oven", "model": "oven.nif", "bounds": [[-60, -60, 0], [60, 60, 80]]},
             "Skyrim.esm:033DA4": {"edid": "FXfireWithEmbersHeavy", "model": "fx.nif"},
             "Skyrim.esm:033DA9": {"edid": "FXfireWithEmbersLight", "model": "fxl.nif"}}
    fire = {"id": "b", "kind": kind, "at": [0, 0, .5], "width": width, "light": False, "why": "a test"}
    live = [{"id": "p.o", "base": "oven", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]}, *kit_fires.rows([fire], "p", "Inn")]
    got = fires.faults(live, bases, None, room="Inn")
    assert (len(got) == 1 and "comes out through" in got[0]) if bad else not got


def test_a_pot_hung_over_the_flame_is_no_roof_of_it(monkeypatch):
    tris = {"hearth.nif": slab(35, 60), "pot.nif": slab(65, 12)}
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: tris.get(m))
    pot = {"edid": "CraftingCookingPotSm", "model": "pot.nif", "bounds": [[-12, -12, 0], [12, 12, 65]]}
    bases = {"hearth": {"edid": "ArgoniaKitThorn_Hearth", "model": "hearth.nif", "bounds": [[-60, -60, 0], [60, 60, 35]]},
             "Skyrim.esm:1010B3": pot, "hood": pot, "Skyrim.esm:033DA4": {"edid": "FXfireWithEmbersHeavy", "model": "fx.nif"}}
    fire = {"id": "b", "kind": "brazier", "at": [0, 0, .5], "width": .9, "light": False, "why": "a test"}
    stands = [{"id": "p.h", "base": "hearth", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]}, *kit_fires.rows([fire], "p", "Inn")]
    over = {"id": "p.p", "kind": "furniture", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    said = [" ".join(fires.faults([*stands, {**over, "base": b}], bases, None, room="Inn")) for b in ("Skyrim.esm:1010B3", "hood")]
    assert ["comes out through" in s for s in said] == [False, True]


def test_a_pit_too_small_for_logs_takes_the_cook_fires_flame():
    from tools.places import kit_fires as F
    pit = {"id": "p", "kind": "hearth", "at": [0, 0, 0], "width": 0.74, "light": True, "fixture": "x"}
    small, wide = (F.rows([{**pit, "width": w}], "town", "R") for w in (0.74, 1.2))
    assert small[0]["base"] == F.KINDS["cook"]["flame"] and wide[0]["base"] == F.KINDS["hearth"]["flame"]


def test_every_bed_the_skill_lists_has_a_flame_and_no_other():
    """The skill's table is the list of cases a hand-over is read against, so it and the tool say the same."""
    text = (kit_fires.ROOT / ".claude/skills/place-kit-interiors/SKILL.md").read_text()
    table = {k: (float(lo), float(hi)) for k, lo, hi in re.findall(r"^\| (\w+) \| ([\d.]+) \| ([\d.]+) \|$", text, re.M)}
    assert set(table) == {k for k, v in kit_fires.KINDS.items() if "bed" in v}
    for kind, (lo, hi) in table.items():
        def lay(width):
            return kit_fires.rows([{"id": 1, "kind": kind, "at": [0, 0, 0], "width": width, "why": "a test"}], "p", "Room")
        for i in range(21):                                     # no gap between the least bed and the widest
            assert lay(lo + (hi - lo) * i / 20)
        for width in (lo - .04, hi + .04):
            with pytest.raises(SystemExit):
                lay(width)


def test_a_fire_under_a_pan_it_would_rise_through_burns_as_coals():
    """Coldbrine's six pans: the flame stood up through the brine; the pans hang half a metre over their trenches."""
    trench = {"id": "t", "kind": "cook", "at": [0, 0, 0], "width": 0.62, "light": True, "fixture": "x"}
    base = lambda **k: kit_fires.rows([{**trench, **k}], "mine", "R")[0]["base"]
    assert base(over=0.52) == kit_fires.KINDS["coals"]["flame"]
    assert base() == base(over=2.0) == kit_fires.KINDS["cook"]["flame"]


def test_a_kits_fire_is_kept_free_as_a_cask_that_stands_in_a_forge_burns():
    """Gideon's smithy had its cask of oil in the forge: the scene knew a flame as no body."""
    import numpy as np
    from tools.places.kit_fires import KINDS
    from tools.places.placing.space import flames
    m = np.diag([1.4, 1.4, 1.4, 1.0])
    m[:3, 3] = [-231.0, -31.5, 9.1]
    got = flames([dict(id="g.F", base=KINDS["forge"]["flame"], m=m), dict(id="g.C", base=KINDS["candle"]["flame"], m=np.eye(4)), dict(id="g.T", base="x", m=np.eye(4))])
    assert [k.id for k in got] == ["the fire F"] and got[0].kind == "flame"

    def cask(x, y):
        a = np.array([[x - .2, y - .2, .1], [x + .2, y - .2, .1], [x, y + .2, .9]])
        return a[None]
    assert got[0].holds(cask(-3.5, -.8)) and not got[0].holds(cask(-2.0, -.8))


def test_a_pot_hung_over_a_kits_sunk_hearth_is_over_its_fire(monkeypatch):
    from tools.places.draft import fires as F
    monkeypatch.setattr(F, "bowl", lambda r: r["pos"][:2])
    bases = {"POT": {"edid": "CraftingCookingPotSm"}, "FIRE": {"edid": "FXfireWithEmbers01"}}
    monkeypatch.setattr(F, "is_flame", lambda r, b: r["base"] == "FIRE")
    monkeypatch.setattr(F, "kit_fire_faults", lambda *a, **k: [])
    pot = dict(id="p.POT", base="POT", pos=[0, 0, 37.2])
    fire = dict(id="p.FIRE", base="FIRE", pos=[4, 0, 35.0])
    assert "no flame under it" in " ".join(F.cook_faults([pot, fire], bases))          # another's flame starts over its feet
    assert F.cook_faults([pot, fire | {"kit": {"fire": "hearth"}}], bases) == []
