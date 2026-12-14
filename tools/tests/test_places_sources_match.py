"""Source places: one physical place is one source, and no two allocated sources share a cell."""
import pytest

from tools.places import sources_match as sm
from tools.places.sources_match import check_unique, physical_groups


def cand(sid, cells, refs, ws="W", group="skyrim", **kw):
    return {"source_id": sid, "cells": cells, "worldspace": ws, "group": group, "name": sid, "credit": group,
            "counts": {"refs": refs}, "keywords": [], "location": "L:1", "kind": "city", **kw}


def test_overlapping_candidates_are_one_place_and_the_richest_stands_for_it():
    reps = physical_groups([cand("town", [[0, 0], [1, 0]], 900), cand("marker", [[1, 0]], 50),
                            cand("other", [[5, 5]], 300), cand("elsewhere", [[0, 0]], 10, ws="X")])
    by = {r["source_id"]: r for r in reps}
    assert set(by) == {"town", "other", "elsewhere"}
    assert by["town"]["aliases"] == ["marker"]


def test_a_walled_citys_world_and_its_location_are_one_place():
    reps = physical_groups([cand("skyrim.whiterunlocation", [[3, -3]], 400, ws="Tamriel", edid="WhiterunLocation"),
                            cand("dos.cluster", [[5, -3]], 3000, ws="WR", group="dawnofskyrim",
                                 worldspace_edid="WhiterunWorld")])
    assert len(reps) == 1 and reps[0]["name"].startswith("skyrim.whiterunlocation")


def test_two_allocated_sources_on_one_cell_fail():
    with pytest.raises(AssertionError):
        check_unique([cand("a", [[0, 0]], 1), cand("b", [[0, 0], [0, 1]], 1)])
    check_unique([cand("a", [[0, 0]], 1), cand("b", [[0, 1]], 1)])


def test_counts_or_a_lair_never_make_a_settlement():
    from tools.places.sources_match import classify, settled
    lair = cand("db", [[0, 0]], 900, edid="DarkBrotherhoodSanctuaryLocation", keywords=["LocTypeTown"], residents=30)
    assert not settled(lair)
    crowd = cand("x", [[0, 0]], 900, edid="SomeBarrowLocation", residents=40, enemies=0, tags={"nordic": 9})
    assert classify(crowd)[0] not in ("city", "town", "village", "hamlet")


def test_population_is_the_records_estimate_never_the_sources_residents():
    """Decision 0040, 1: neither the match nor a pin writes a source's residents into a place's population."""
    from tools.places.sources_match import population
    p = {"status": "inhabited", "population": 100, "place_kind_id": "city"}
    assert population(p, [], {"residents": 322}) == population(p, [], {"residents": 322})
    assert population(p, [], {"residents": 322})[0] == 100
    assert population(p, [], {"residents": 0})[0] == 100
    assert population({"status": "ruined", "population": 0, "place_kind_id": "city"}, [], {"residents": 9})[0] == 0


def test_two_clusters_in_one_cell_stay_two_places():
    a = cand("a", [[0, 0]], 100, keywords=["cluster"], location=None, box=[100, 100, 900, 900])
    b = cand("b", [[0, 0]], 100, keywords=["cluster"], location=None, box=[2500, 2500, 3900, 3900])
    assert len(physical_groups([a, b])) == 2
    check_unique([a, b])


def test_a_few_huts_with_beds_are_a_hamlet_and_ruin_pieces_a_ruin_of_their_tileset():
    from tools.places.sources_match import classify
    huts = cand("h", [[0, 0]], 120, keywords=["cluster"], location=None, residents=4, enemies=0,
                counts={"refs": 120, "building": 8, "furniture": 6}, tags={"argonian": 20})
    assert classify(huts)[0] == "hamlet"
    ruin = cand("r", [[0, 0]], 120, keywords=["cluster"], location=None, residents=0, enemies=3,
                counts={"refs": 120, "building": 12}, tags={"ayleid": 15, "ruin": 12})
    assert classify(ruin)[0] == "ruin-ayleid"


def test_fixed_places_have_distinct_sources_and_a_reason_each():
    from tools.places.sources_match import FIXED, FIXED_WHY, JUDGED
    # a judged source may serve several places, each adapted differently (owner, 2026-11-19)
    ids = [sid for pid, (sid, _rx) in FIXED.items() if pid not in JUDGED]
    assert len(ids) == len(set(ids))
    assert set(FIXED) == set(FIXED_WHY)
    for sid, rx in FIXED.values():
        assert rx.search(sid) or sid.startswith("bmv.")


def test_pin_refuses_a_place_that_is_not_fixed():
    from tools.places.sources_match import pin
    with pytest.raises(SystemExit):
        pin(["no-such-place"])


def test_pin_adds_a_new_places_rows_and_replaces_a_known_ones():
    rows = [{"place_id": "a", "rank": 0, "source_place_id": "s1"}, {"place_id": "a", "rank": 1, "source_place_id": "s2"},
            {"place_id": "b", "rank": 0, "source_place_id": "s3"}]
    new = {"a": [{"place_id": "a", "rank": 0, "source_place_id": "s9"}],
           "c": [{"place_id": "c", "rank": 0, "source_place_id": "s4"}]}
    out = sm.merge_pinned(rows, new)
    assert [(r["place_id"], r["source_place_id"]) for r in out] == [("a", "s9"), ("b", "s3"), ("c", "s4")]


# Owner, #125, 2026-12-14: no two cities are clones: two major cities never share a base source; donors may be mixed.
# Archon is owed a new source after Thorn took Baan Malur; it leaves this list when it has one.
OWED_NEW_SOURCE = {"archon"}


def test_major_cities_never_share_a_source():
    import glob
    import json
    from collections import defaultdict
    major = set()
    for f in glob.glob("newworld/sources/research/places/*.json"):
        major |= {r["id"] for r in json.load(open(f))["records"] if r.get("importance") == 5}
    by = defaultdict(list)
    for pid, (sid, _why) in sm.JUDGED.items():
        if pid in major and pid not in OWED_NEW_SOURCE:
            by[sid].append(pid)
    assert {s: p for s, p in by.items() if len(p) > 1} == {}
