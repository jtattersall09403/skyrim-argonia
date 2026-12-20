"""Land rows across places: one value per vertex, and the kit edge's feather bounded (tools/places/draft/landshare)."""
import json

from tools.places.draft import landshare as L

KIT = {"cell": [0, 0], "by": "kit", "verts": [[r, c, -400.0] for r in range(0, 33) for c in range(0, 11)]}


def test_one_vertex_two_values_across_places_is_refused(tmp_path):
    ours = [{"cell": [0, 0], "by": "kit", "verts": [[11, 0, 96.0]]}]
    for name, dz in (("a", 96.0), ("b", 40.0)):
        (tmp_path / name).mkdir()
        (tmp_path / name / "land.jsonl").write_text(json.dumps({"cell": [-1, 0], "by": "kit", "verts": [[11, 32, dz]]}))
    others = L.neighbours("us", tmp_path, ours)
    bad, found = L.clashes("us", ours, others)
    assert not bad and len(found) == 1 and "in b" in found[0]     # two kit rows: the intake's finding
    hand = [{"cell": [0, 0], "by": "agent", "verts": [[11, 0, 96.0]]}]
    bad, found = L.clashes("us", hand, others)
    assert len(bad) == 1 and "in b" in bad[0]                     # a row of our hand: ours to cure


def test_one_vertex_two_values_in_ones_own_cells_is_refused():
    rows = [{"cell": [0, 0], "verts": [[0, 0, 8.0]]}, {"cell": [-1, 0], "verts": [[0, 32, 16.0]]}]
    assert L.clashes("us", rows, {})[0]


def test_a_feather_eases_from_the_kit_edge_and_falls_away():
    good = {"cell": [0, 0], "feather_of": "kit-edge", "by": "agent",
            "verts": [[5, 10 + d, round(-400 * (1 - d / 13) / 8) * 8] for d in range(1, 13)]}
    assert L.feather_faults([KIT, good]) == []


def test_a_feather_steeper_than_the_kit_or_past_the_band_or_the_other_way_fails():
    rows = [KIT, {"cell": [0, 0], "feather_of": "kit-edge", "by": "agent",
                  "verts": [[5, 14, -400.0], [5, 30, -8.0], [6, 12, 48.0]]}]
    bad = L.feather_faults(rows)
    assert len(bad) == 3


def test_a_feather_copy_of_a_kit_vertex_must_equal_it():
    rows = [KIT, {"cell": [0, 0], "feather_of": "kit-edge", "verts": [[3, 3, -392.0]]}]
    assert L.feather_faults(rows) and not L.feather_faults([KIT, {"cell": [0, 0], "feather_of": "kit-edge",
                                                                   "verts": [[3, 3, -400.0]]}])
