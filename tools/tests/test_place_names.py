"""A name of ours without attested words behind it is caught (tools/newworld/place_names.py)."""
from tools.newworld import place_names as N

LEX = N.lexicon()


def built(language, *words, **more):
    return {"from": "built", "by": "the tribe, since the Duskfall", "language": language, "means": "x", "like": "Norg-Tzel, Lore:Norg-Tzel",
            "words": [dict(zip(("word", "means", "source", "language"), w)) for w in words]} | more


def test_the_tables_are_read():
    assert LEX["jel"]["norg"].startswith("Forbidden") and "stone" in LEX["ayleid"]["bal"]
    assert "ithix" not in LEX["jel"] and "teel" not in LEX["jel"]


def test_an_attested_name_passes_and_a_map_name_needs_nothing():
    norg = built("jel", ("Norg", "forbidden", "primer"), ("Tzel", "place", "Norg-Tzel"))
    assert N.faults_of("Norg-Tzel", norg, False, LEX) == []
    assert N.faults_of("Tsonashap", built("jel", ("Tsona", "swim", "p"), ("Shap", "frog", "p")), False, LEX) == []
    farm = built("english", ("Urvyn", "a Dunmer family", "its people file", "person"), ("Farm", "farm", "Keema-Ru's Farm"))
    assert N.faults_of("Urvyn's Farm", farm, False, LEX) == []
    assert N.faults_of("Bucalos", None, True, LEX) == []


def test_no_derivation_a_made_up_word_and_a_word_left_out_are_caught():
    assert "no `name_from`" in N.faults_of("Kyrenos", None, False, LEX)[0]
    teel = built("jel", ("Teel", "sapling", "ours"), ("Fen", "fen", "English", "english"))
    assert any("no Jel word" in f for f in N.faults_of("Teel-Fen", teel, False, LEX))
    assert any("not in the derivation" in f for f in N.faults_of("Norg-Kesh", built("jel", ("Norg", "forbidden", "p")), False, LEX))
    assert N.faults_of("Bucalos Rise", {"from": "map"}, False, LEX)


def test_a_name_used_twice_and_too_many_the_are_caught():
    place = {i: {"id": i, "name": n, "map_label": n} for i, n in (("a", "Oju"), ("b", "Oju"))}
    assert len(N.check({"a": {"name": "Oju"}}, place, lex=LEX)) == 1
    place = {"a": {"id": "a", "name": "The Held Breath", "map_label": None}}
    assert any("begin with 'The'" in f for f in N.check({"a": {"name": "The Held Breath"}}, place, lex=LEX))
