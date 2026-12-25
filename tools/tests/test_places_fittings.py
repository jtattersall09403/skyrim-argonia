from tools.places import fittings


def test_fitting_paired_and_unlit_form():
    B = {"L": {"edid": "WallLantern01", "model": "lantern.nif"}, "O": {"edid": "CandleOff01", "model": "candle.nif"},
         "X": {"edid": "LightCandle", "type": "LIGH"}}
    refs = [{"id": "a", "base": "L", "pos": [0, 0, 0], "space": "s"}, {"id": "b", "base": "O", "pos": [900, 0, 0], "space": "s"},
            {"id": "c", "base": "X", "pos": [10, 0, 0], "space": "s", "kind": "light"}]
    got = {f["id"]: f for f in fittings.rows({"refs": refs, "bases": B})}
    assert got["a"]["lit_form"] and got["a"]["light"] == "c"
    assert not got["b"]["lit_form"] and got["b"]["light"] is None


def test_kit_window_bays_stairs_roofs_barges_and_bushes_are_not_fittings():
    names = ["ArgoniaKitGideon_ARGGidochrelight", "ArgoniaKitGideon_ARGGidplasterlightB_81840ef6b",
             "ArgoniaKitGideon_ARGGidashlarlight", "ArgoniaKitGideon_ARGGidWatchFlight", "ArgoniaKitGideon_ARGGidFirebreak2",
             "ArgoniaKitGideon_ARGGidLighter", "ArgoniaKitGideon_ARGGidWardLights", "FirewoodPileSmall01", "001yellowbush",
             "SpellTomeCandlelight", "ArgoniaKitTsonac_ARGTsoInLightHomeLattice2153901951", "1AnImLightHelmet",
             "ArgoniaKitTsonac_ARGTsoInLightWorkx3p22Slot1611301100"]
    lamps = ["ArgoniaKitGideon_ARGGidWallLamp", "ArgoniaKitGideon_ARGGidPileLight", "ArgoniaKitGideon_ARGGidProcessionLamp"]
    B = {n: {"edid": n, "model": f"Argonia/Gideon/{n}.nif"} for n in names + lamps}
    refs = [{"id": n, "base": n, "pos": [i * 1000, 0, 0], "space": "exterior"} for i, n in enumerate(names + lamps)]
    assert {f["id"] for f in fittings.rows({"refs": refs, "bases": B})} == set(lamps)
