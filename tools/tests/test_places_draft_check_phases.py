"""The draft check runs what needs no build first, and the build only when that is clean."""
from tools.places.draft import check as dc


def test_a_fast_fault_stops_before_the_build():
    built = []
    bad, phase = dc.phases("p", fast=lambda p: ["unaccounted source ref x"], built=lambda p: built.append(p) or [])
    assert phase == "fast" and bad == ["unaccounted source ref x"] and built == []


def test_a_clean_fast_phase_runs_the_build():
    bad, phase = dc.phases("p", fast=lambda p: [], built=lambda p: ["check doors: d"])
    assert phase == "build" and bad == ["check doors: d"]


def test_no_build_stops_after_the_fast_phase():
    built = []
    bad, phase = dc.phases("p", no_build=True, fast=lambda p: [], built=lambda p: built.append(p) or [])
    assert phase == "fast" and bad == [] and built == []


def test_a_path_reaches_a_door_by_its_source_id_or_its_own():
    ends = {"S:1": [0, 0], "p.ADDED": [5, 5]}
    assert dc.door_end({"id": "p.X", "src": "S:1"}, ends) == [0, 0]
    assert dc.door_end({"id": "p.ADDED", "src": "S:9"}, ends) == [5, 5]
    assert dc.door_end({"id": "p.ADDED"}, ends) == [5, 5]
    assert dc.door_end({"id": "p.NONE", "src": "S:9"}, ends) is None
