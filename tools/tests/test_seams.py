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


def test_rows_written_since_the_map_count_at_once():
    """A dressing row the hand wrote after the last refresh covers the seam it stands by, and a removed row leaves."""
    from tools.places.seams import with_place_rows
    M = {"refs": [{"id": "a", "pos": [0, 0, 0]}, {"id": "b", "pos": [5, 5, 0]}]}
    rows = [{"id": "a", "pos": [0, 0, 0]}, {"id": "b", "removed": True},
            {"id": "c", "base": "X.esm:01", "kind": "tree", "pos": [9, 9, 0]}]
    got = {r["id"]: r for r in with_place_rows(M, rows)["refs"]}
    assert set(got) == {"a", "c"} and got["c"]["pos"] == [9, 9, 0]


def test_a_row_deleted_from_the_file_leaves_the_map_at_once():
    """A dressing row deleted outright from refs.jsonl (a hand's delete, committed) no longer covers a seam before the
    map is made again (Giovesse 2026-12-20: 38 removed pieces still counted until the next map)."""
    from tools.places.seams import with_place_rows
    M = {"refs": [{"id": "a", "pos": [0, 0, 0]}, {"id": "b", "pos": [5, 5, 0]}]}
    got = {r["id"] for r in with_place_rows(M, [{"id": "a", "pos": [0, 0, 0]}])["refs"]}
    assert got == {"a"}


def test_a_rock_pile_is_dressing_at_any_size():
    """A big rock pile set against a seam covers it and is never itself a structure owed dressing."""
    M = _map([])
    M["refs"].append({"id": "rocks", "kind": "static", "base": "B:rocks", "pos": [0, -400]})
    M["base_models"]["B:rocks"] = "landscape/rocks/rockpiles01.nif"
    M["models"]["landscape/rocks/rockpiles01.nif"] = {"area": 90000.0, "rings": [SQ]}
    rows = {x["ref"]: x for x in S.measure(M)}
    assert set(rows) == {"hut"} and rows["hut"]["share"] < 1.0


def test_thin_keeps_both_faces_of_a_narrow_piece():
    """A wall a metre thick: its two faces' rows are under the step apart, and each face keeps its own."""
    rows = [((x, 0.0), 35.0, (0.0, -1.0)) for x in range(0, 400, 35)] + \
           [((x, 70.0), 35.0, (0.0, 1.0)) for x in range(0, 400, 35)]
    got = S.thin(rows, 105.0)
    assert {g[2] for g in got} == {(0.0, -1.0), (0.0, 1.0)} and len(got) == 2 * len({g[0][0] for g in got if g[2][1] < 0})


def test_a_wide_dressing_piece_covers_the_seam_within_reach_of_its_edge():
    """A rock pile three metres across whose middle is two metres off the seam covers the stretch beside it."""
    M = _map([])
    M["refs"].append({"id": "rocks", "kind": "static", "base": "B:rocks", "pos": [0, -350 - 140], "scale": 1})
    M["base_models"]["B:rocks"] = "landscape/rocks/rockpiles01.nif"
    M["models"]["landscape/rocks/rockpiles01.nif"] = {"area": 210.0 ** 2, "rings": []}
    bare = S.measure(M)[0]["bare_m"]
    M["models"]["landscape/rocks/rockpiles01.nif"]["area"] = 0.0
    assert bare < S.measure(M)[0]["bare_m"]


def test_a_row_whose_base_the_map_never_held_covers_by_its_own_footprint(monkeypatch):
    """A dressing row written since the map was made, of a base the map has no model for, covers the seam by its
    catalogue model's footprint, as the edge run counts it (Giovesse 2026-12-20: edge called the terrace foot dressed,
    the check called it bare)."""
    from tools.places import draft_bundle, placemap
    monkeypatch.setattr(draft_bundle, "catalogue", lambda *a: {"B:rocks": {"model": "landscape/rocks/rockpiles01.nif"}})
    monkeypatch.setattr(placemap, "footprint", lambda m: {"area": 210.0 ** 2, "rings": []} if "rockpiles" in m else None)
    M = _map([])
    M["refs"].append({"id": "rocks", "kind": "static", "base": "B:rocks", "pos": [0, -350 - 140], "scale": 1})
    covered = S.measure(M)[0]["bare_m"]
    M["refs"][-1]["base"] = "B:unknown"
    assert covered < S.measure(M)[0]["bare_m"]


def test_a_piece_whose_mesh_never_meets_the_land_has_no_seam():
    """A hut standing on a paved court above the land (its mesh read, crossing no land) has no seam to dress; only a
    piece with no mesh in the scene falls back to its outline (Giovesse's hut 3 on its reed court, 2026-12-20)."""
    M = _map([])
    assert S.measure(M, {"hut": []}) == []
    assert S.measure(M, {})[0]["bare_m"] > 0
