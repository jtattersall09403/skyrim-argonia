"""Every sap water of ours reads as a pool of liquid, never a flat coloured plane (owner ruling A-sap-pool-real-water):
the bank shows through its rim, its surface keeps a sheen, and it moves."""
from tools.places import own_bases


def test_every_sap_water_reads_as_liquid():
    assert own_bases.WATER, "no waters of our own"
    for key, w in own_bases.WATER.items():
        s = w["set"]
        assert s["Opacity"] < 100, f"{w['edid']}: fully opaque water reads as a flat plate"
        assert s["WaterReflectivity"] >= 0.4 and s["WaterReflectionMagnitude"] >= 0.25, f"{w['edid']}: no sheen"
        assert s["NoiseLayerOneWindSpeed"] > 0.003, f"{w['edid']}: a still surface reads as a plate"


def test_the_foul_pool_is_a_sap_water():
    assert own_bases.ACTIVATORS[own_bases.FOUL_POOL]["water"] in own_bases.WATER
