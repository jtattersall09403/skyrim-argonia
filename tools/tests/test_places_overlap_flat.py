"""The overlap rule: a rug lying under a bed is no overlap (a bed is set on it); a stool under a bed still is; a marker is a
point, inside nothing."""
from tools.places import check as C


def _t(i, kind, bounds, pos=(0, 0, 0)):
    return {"id": i, "kind": kind, "space": "room", "pos": list(pos), "rot": [0, 0, 0], "scale": 1.0,
            "bounds": list(bounds)}


def test_a_rug_under_a_bed_is_no_overlap():
    bed = _t("bed", "furniture", (-90, -120, 0, 90, 120, 70))
    rug = _t("rug", "static", (-100, -60, 0, 100, 60, 3))
    assert C.overlap_pairs([bed, rug]) == []


def test_a_stool_under_a_bed_still_is():
    bed = _t("bed", "furniture", (-90, -120, 0, 90, 120, 70))
    stool = _t("stool", "static", (-20, -20, 0, 20, 20, 45))
    assert [(a["id"], b["id"]) for a, b in C.overlap_pairs([bed, stool])] == [("stool", "bed")]


def test_a_bench_over_a_marker_is_no_overlap():
    """Karsh-Naal's hall marker (a static by its record) read as standing inside the bench by the fire."""
    bench = _t("bench", "furniture", (-83, -73, 0, 83, 18, 98))
    marker = {**_t("marker", "static", (-18, -20, 0, 18, 18, 16)), "base": "Skyrim.esm:00003B"}
    assert C.overlap_pairs([bench, marker]) == []
    assert C.overlap_pairs([bench, {**marker, "base": "Skyrim.esm:03199A"}])
