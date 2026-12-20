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


def test_a_feather_row_is_refused():
    rows = [KIT, {"cell": [0, 0], "feather_of": "kit-edge", "by": "agent", "verts": [[5, 14, -8.0]]}]
    assert L.feather_faults(rows) and not L.feather_faults([KIT])


def test_a_cell_two_places_write_is_refused(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "land.jsonl").write_text(json.dumps({"cell": [0, 0], "by": "agent", "verts": [[5, 5, 8.0]]}))
    ours = [{"cell": [0, 0], "by": "agent", "verts": [[6, 6, 8.0]]}]
    bad, _ = L.clashes("us", ours, L.neighbours("us", tmp_path, ours))
    assert any("land cell [0, 0] is written by us and by a" in b for b in bad)
