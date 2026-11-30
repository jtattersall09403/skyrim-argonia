"""The overlap rule: a rug lying under a bed is no overlap (a bed is set on it); a stool under a bed still is."""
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
