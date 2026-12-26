"""tools/places/draft/edges.py: a street's bare hard edge and a place's bare doors (docs/design/road-edges.md)."""
from tools.places.draft import edges

STREET = {"id": "s", "kind": "street", "style": "street", "width": 256, "points": [[0, 0], [7000, 0]]}  # 100 m


def door(x=3500, y=600):
    return {"id": "d", "kind": "door", "pos": [x, y, 0], "door": {"to_space": "inside"}}


def test_a_bare_side_is_a_hard_edge_and_a_dressed_one_is_not():
    left = [{"id": f"r{i}", "kind": "plant", "pos": [i * 1400.0, 300, 0]} for i in range(6)]   # every 20 m, left
    got = edges.faults(left, [STREET])
    assert len(got) == 1 and "on its right" in got[0] and "bare hard edge" in got[0]
    right = [{"id": f"q{i}", "kind": "rock", "pos": [i * 1400.0, -300, 0]} for i in range(6)]
    assert edges.faults(left + right, [STREET]) == []


def test_a_plant_on_the_street_dresses_nothing_and_a_boardwalk_has_no_edge():
    on = [{"id": f"r{i}", "kind": "plant", "pos": [i * 1400.0, 0, 0]} for i in range(6)]
    assert len(edges.faults(on, [STREET])) == 2
    assert edges.faults([], [{**STREET, "kind": "walkway", "style": "boardwalk"}]) == []


def test_a_place_is_at_fault_for_its_doors_together_and_never_for_one():
    """Each door was asked for two pieces, where six of ten of Skyrim's have none."""
    side = [{"id": f"w{i}", "kind": "plant", "pos": [i * 700.0, sgn * 300, 0]} for i in range(11) for sgn in (1, -1)]
    doors = [{**door(700 + 1400 * i), "id": f"d{i}"} for i in range(5)]
    cask = {"id": "b", "kind": "container", "pos": [800, 700, 0]}
    got = edges.faults(side + doors + [cask], [STREET])
    assert len(got) == 1 and got[0].startswith("doors: 4 of 5") and edges.key_of(got[0]) == "doors"
    lit = {"id": "f", "kind": "other", "kit": {"fire": "brazier-1"}, "pos": [2200, 750, 0]}      # a kit's brazier, modelled in its building
    assert edges.faults(side + doors + [cask, lit], [STREET]) == []
    assert edges.faults(side + doors[1:], [STREET]) == []        # four doors: no share


def test_the_check_fails_only_on_a_finding_the_place_does_not_owe(tmp_path):
    bare = edges.faults([], [STREET])
    assert len(bare) == 2 and edges.ratchet(bare, tmp_path) == bare
    (tmp_path / edges.OWED).write_text('{"key": "edge s left"}\n')
    assert edges.ratchet(bare, tmp_path) == [bare[1]] and "on its right" in bare[1]


def test_each_thing_of_a_kits_joined_dressing_counts_where_it_stands(monkeypatch):
    import numpy as np
    from tools.places.draft import io
    from tools.places.look import outline

    def jar(x, y):
        a, b, c, d = np.array([[0, 0, 0], [30, 0, 0], [0, 30, 0], [0, 0, 60]], float) + [x, y, 0]
        return [(a, b, d), (b, c, d), (c, a, d)]
    monkeypatch.setattr(io, "catalogue_bases", lambda b: {"D": {"model": "m"}})
    monkeypatch.setattr(outline, "model_tris", lambda m: np.array(jar(-900, 0) + jar(-1000, 80)))
    row = {"id": "k", "kind": "static", "base": "D", "pos": [4500, 600, 0], "kit": {"section": "Thorn/dressing"}}
    assert len(edges.parts(outline.model_tris("m"))) == 2
    monkeypatch.setattr(edges, "FEW", 1)
    assert edges.bare_doors([door()] + edges.joined_things([row]), []) == []
    assert len(edges.bare_doors([door()] + edges.joined_things([{**row, "pos": [4500, 600, 900]}]), [])) == 1
