from tools.places import seams as S

SQ = [[-350, -350], [350, -350], [350, 350], [-350, 350]]   # a 10 m square footprint


def _map(dressing):
    refs = [{"id": "hut", "kind": "static", "base": "B:hut", "pos": [0, 0], "rot": [0, 0, 0], "scale": 1}]
    refs += [{"id": f"g{i}", "kind": "static", "base": "B:grass", "pos": p} for i, p in enumerate(dressing)]
    return {"refs": refs, "base_models": {"B:hut": "hut.nif", "B:grass": "grass.nif"},
            "models": {"hut.nif": {"area": 490000.0, "rings": [SQ]}, "grass.nif": {"area": 100.0, "rings": []}},
            "paths": []}


def test_a_bare_seam_fails_and_a_dressed_one_passes():
    row = S.measure(_map([]))[0]
    assert row["seam_m"] == 40.0 and row["share"] == 1.0 and S.faults(_map([]))
    ring = [(x, y) for x in range(-350, 351, 140) for y in (-350, 350)] + \
           [(x, y) for y in range(-350, 351, 140) for x in (-350, 350)]
    assert S.faults(_map(ring)) == []


def test_a_door_and_a_walk_are_kept_clear_and_not_counted():
    M = _map([])
    M["refs"].append({"id": "d", "kind": "door", "base": "B:door", "pos": [0, -350]})
    M["paths"] = [{"points": [[350, -400], [350, 400]]}]
    assert S.measure(M)[0]["seam_m"] < 40.0 - 9
