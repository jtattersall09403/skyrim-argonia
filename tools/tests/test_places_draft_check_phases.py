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
