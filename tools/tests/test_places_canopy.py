"""Which pieces the canopy cut takes away (tools/places/look/canopy.py, the same names as the page)."""
from tools.places.look import canopy


def test_a_hist_is_canopy_its_sap_pool_and_roots_never():
    assert canopy.is_canopy({"edid": "HistTree04", "kind": "static"})
    assert not canopy.is_canopy({"edid": "ArgoniaHistSapPool", "kind": "activator", "model": "water/waterpuddle01.nif"})
    assert not canopy.is_canopy({"edid": "HistGland03Roots", "kind": "static"})
