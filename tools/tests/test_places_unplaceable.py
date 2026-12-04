from tools.places.draft import check


def test_a_grass_record_placed_as_a_ref_fails_and_a_static_does_not():
    cat = {"m:1": {"edid": "Reeds", "type": "GRAS"}, "m:2": {"edid": "ReedBush", "type": "STAT"}}
    bad = check.unplaceable([{"id": "p.A", "base": "m:1"}, {"id": "p.B", "base": "m:2"}], cat)
    assert len(bad) == 1 and bad[0].startswith("p.A") and "GRAS" in bad[0]
