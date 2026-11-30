"""The one thing carrying a place's shrine blessing: the drafter's choice, else a living Hist or shrine itself."""
from types import SimpleNamespace

from tools.places.draft import run as R
from tools.places.draft.stages import shrine_carrier

BASES = {"k:tree": {"edid": "HistTree03"}, "k:gland": {"edid": "HistGland03"}, "k:roots": {"edid": "HistGland03Roots"},
         "k:dead": {"edid": "HistTree01Dead"}, "k:tap": {"edid": "dunSleepingTreeSapSpigot"}}


def _st(refs):
    return SimpleNamespace(place_id="fx", bases=BASES, files={"spaces": {"exterior": {"refs": refs}}})


REFS = [{"id": "tree", "base": "k:tree"}, {"id": "gland", "base": "k:gland"}, {"id": "roots", "base": "k:roots"},
        {"id": "dead", "base": "k:dead"}, {"id": "tap", "base": "k:tap"}]
EVERY = {r["id"] for r in REFS}


def test_the_rule_takes_a_living_hist_never_a_gland_its_roots_or_a_dead_twin():
    assert R.SHRINE_EDID.search("HistTree03") and R.SHRINE_EDID.search("HistTrunk01Moss")
    assert not any(R.SHRINE_EDID.search(e) for e in ("HistGland03", "HistGland02Roots", "HistTree01Dead", "HistRoot04"))


def test_glands_listed_by_an_old_draft_are_dropped_and_the_hist_kept():
    said = []
    got = shrine_carrier(_st(REFS), {}, ["gland", "roots", "tree"], set(), EVERY, said.append)
    assert got == ["tree"] and "2 rows no longer listed" in said[0]


def test_the_drafters_choice_is_the_one_carrier():
    got = shrine_carrier(_st(REFS), {"shrine": {"ref": "tap"}}, ["gland", "roots", "tree"], set(), EVERY, lambda *_: None)
    assert got == ["tap"]


def test_a_choice_that_is_no_ref_falls_back_to_the_rule_and_the_stages_own_young_hist_stays():
    got = shrine_carrier(_st(REFS), {"shrine": {"ref": "gone"}}, ["gland", "young"], {"young"}, EVERY | {"young"},
                         lambda *_: None)
    assert got == ["young"]
