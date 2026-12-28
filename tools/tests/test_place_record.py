"""The one form of a place's record (docs/design/place-record.md; tools/newworld/place_record.py)."""
import copy

from tools.newworld import place_record as R, prose_lint

REC = {"id": "p", "name": "P", "what": "white columns on a mound", "status": "ruined", "held_by": "wild", "population": 0, "footprint_radius_m": 30,
       "siting": "inland", "danger_band_id": "D2", "importance": 1, "statement_tier_id": "EXTRAPOLATED", "lore_page": None, "aliases": [],
       "summary": "White columns climb the mound.", "under": "small", "gives": [], "terrain_needs": [],
       "notes": [{"aspect": a, "text": f"The {a} of it.", "tier": "EXTRAPOLATED"} for a in R.SECTIONS], "lore": [{"rests": "the columns"}],
       "made": {"kits": [{"kit": "stone"}]}}


def faults(**edit):
    r = copy.deepcopy(REC) | edit
    return R.faults({k: v for k, v in r.items() if v != "GONE"}, "ayleid-ruin", {"stone"}, {"mn07"})


def test_a_record_in_the_form_passes_and_a_strange_or_missing_field_is_told():
    assert faults() == []
    assert any("discovery: not a field" in f for f in faults(discovery={}))
    assert any("no summary" in f for f in faults(summary="GONE"))
    assert any("no what" in f for f in faults(what="GONE"))


def test_a_fact_beside_the_one_it_follows_from_is_told():
    d = {"counts": {"ArgonianRace": 4}}
    assert any("population" in f for f in faults(demographics=d, population=5))
    assert faults(demographics=d, population=0) == []            # a band works it and none lives there
    assert R.population({"demographics": d}) == 4 and R.population({"demographics": d, "population": 0}) == 0
    g = [{"faction": "The council", "role": "governs", "what": "it meets"}]
    assert any("held_by" in f for f in faults(influences=g))
    assert R.held_by({"influences": g}) == "The council: it meets"


def test_a_sentence_said_twice_and_a_key_that_points_at_nothing_are_told():
    twice = copy.deepcopy(REC["notes"])
    twice[0]["text"] = twice[1]["text"] = "The bell rang once in the night."
    assert any("repeats" in f for f in faults(notes=twice))
    assert any("not in newworld/places/kits" in f for f in faults(made={"kits": [{"kit": "gold"}]}))
    assert any("no quest mn99" in f for f in faults(quest_needs=[{"asked_by": ["mn99"], "needs": "a door"}]))


def test_a_place_the_owner_signed_off_stays_as_it_is():
    assert R.signed(REC, REC | {"population": 3, "made": {}}) == []
    assert R.signed(REC, REC | {"summary": "New."}, {})
    new = REC | {"summary": "New."}
    seals = {REC["id"]: R.seal(new)}                              # he approved this change, and no other
    assert R.signed(REC, new, seals) == [] and R.signed(REC, new | {"summary": "Newer."}, seals)


def test_what_is_happening_is_told_of_no_place_that_is_not_built():
    now = REC["notes"] + [{"aspect": "present", "text": "A boat is late.", "tier": "EXTRAPOLATED"}]
    assert any("note present" in f for f in faults(id="no-such-place", notes=now))
    assert {"bell-station", "orestheia", "aphon-belvedere"} <= R.kept()
    bare = {k: v for k, v in REC.items() if k != "what"}         # and nothing is asked of it that it did not have
    assert any("no what" in f for f in R.faults(bare, "ayleid-ruin", {"stone"}, set()))
    assert R.faults(bare, "ayleid-ruin", {"stone"}, set(), stands={"p"}) == []


def test_a_new_text_has_its_limit_and_one_extrapolation():
    assert R.written(REC, False) == []
    assert R.written(REC | {"summary": "word " * 51}, False) and not R.written(REC | {"summary": "word " * 51}, True)
    assert R.written(REC | {"lore": []}, False)


def test_a_figurative_keep_is_hard_in_a_place_and_the_building_is_not():
    lint = prose_lint._lint()
    hard = lambda t: prose_lint.hits(lint, "summary", t, True)[0]
    assert hard("The elders hold that the tree is asleep.") and hard("She keeps the shrine.")
    assert not hard("He keeps his wine in the cellar. The keep stands on a mound.")


def test_the_checks_of_a_record_import_nothing_that_a_bare_clone_lacks():
    import subprocess
    import sys
    from tools import venv_guard
    for m in venv_guard.LIGHT:
        code = f"import sys; sys.orig_argv = ['p', '-m', '{m}']; sys.modules['numpy'] = sys.modules['scipy'] = None; import importlib; importlib.import_module('{m}')"
        assert subprocess.run([sys.executable, "-c", code], cwd=R.ROOT, capture_output=True, text=True).stderr == "", m
