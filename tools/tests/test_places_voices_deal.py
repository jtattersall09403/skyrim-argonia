"""tools/places/voices.py: voices dealt by age and standing, spread over a place, stable, and checked."""
from collections import Counter

import pytest

from tools.places import voices as V

SIX = ["helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68"]
NEVER = ("Nord", "MaleGuard", "Khajiit", "Orc", "ElfHaughty", "Bandit", "Forsworn", "Unique", "Accented", "DarkElf")


def _row(i, sex="male", trade="reed-cutter", house=None, **kw):
    return dict({"id": f"p.{i}", "sex": sex, "race": "ArgonianRace", "role": "resident", "trade": trade,
                 "wealth": "W2", "household": {"id": house or f"h{i}"}, "notes": []}, **kw)


@pytest.mark.parametrize("pid", SIX)
def test_the_six_places_pass_and_deal_the_same_each_time(pid):
    rows = V.rows_of(pid)
    got = V.deal(pid, rows)
    assert V.faults(pid, rows, got) == []
    assert got == V.deal(pid, list(reversed(rows)))          # stable whatever the row order
    for r in rows:
        if r["race"] == "ArgonianRace":
            assert not any(n in got[r["id"]] for n in NEVER), (r["name"], got[r["id"]])


def test_a_small_place_hears_each_voice_once_and_the_native_voice_once():
    rows = [_row(i) for i in range(5)]   # a reed-cutter's five: native, even-toned, commoner, young-eager, brute
    got = V.deal("x", rows)
    assert len(set(got.values())) == 5 and Counter(got.values())["MaleArgonian"] == 1


def test_a_large_place_puts_about_a_third_on_the_native_voice_and_households_differ():
    rows = [_row(i, house=f"h{i // 3}") for i in range(30)]
    got = V.deal("x", rows)
    assert 7 <= Counter(got.values())["MaleArgonian"] <= 10
    for h in range(10):
        vs = [got[f"p.{i}"] for i in range(h * 3, h * 3 + 3)]
        assert len(set(vs)) == 3
    assert V.faults("x", rows, got) == []


def test_age_and_standing_choose_the_voice():
    assert V.allowed(_row(1, age_band="child")) == ["MaleChild"]
    elder = V.allowed(_row(2, age_band="old", trade="weaver"))
    assert elder == ["MaleArgonian", "MaleOldKindly", "MaleOldGrumpy"]
    guard = V.allowed(_row(3, role="guard", trade="guard of the weir"))
    assert "MaleSoldier" in guard and "MaleCommander" not in guard and "MaleCommoner" not in guard
    assert "MaleCommander" in V.allowed(_row(4, role="guard", trade="captain of the guard"))
    assert "MaleCoward" not in V.allowed(_row(5)) and "MaleCoward" in V.allowed(_row(6, trade="beggar"))
    assert "MaleDrunk" not in V.allowed(_row(7)) and "MaleDrunk" in V.allowed(_row(8, trade="the inn's regular"))
    plain = V.allowed(_row(9, sex="female", trade="weaver"))
    assert plain == ["FemaleArgonian", "FemaleEvenToned", "FemaleCommoner", "FemaleYoungEager"]
    assert "FemaleShrill" in V.allowed(_row(10, sex="female", trade="weaver", relations=[{"to": "p.1", "kind": "rival-of"}]))


def test_a_marked_voice_is_capped_and_never_overflow():
    rows = [_row(i, sex="female", trade="fish hawker") for i in range(50)]
    got = Counter(V.deal("x", rows).values())
    assert got["FemaleShrill"] <= 3 and got["FemaleSultry"] == 0


def test_the_age_band_comes_from_the_records_and_is_flagged_where_nothing_says():
    kid = _row(2, household={"id": "h", "role": "child"})
    grown = _row(3, household={"id": "h", "role": "grown child"}, relations=[{"to": "p.2", "kind": "parent-of"}])
    gran = _row(4, household={"id": "h", "role": "head"}, relations=[{"to": "p.3", "kind": "parent-of"}])
    lodger = _row(5, household={"id": "h", "role": "lodger"})
    rows = {r["id"]: r for r in (kid, grown, gran, lodger)}
    assert V.age_band(kid, rows)[0] == "child" and V.age_band(gran, rows)[0] == "old"
    assert V.age_band(lodger, rows)[0] is None
    old = _row(6, household={"id": "h", "role": "lodger"}, notes=[{"text": "She has cut reed for forty years."}])
    assert V.age_band(old, rows)[0] == "old"


def test_the_check_fails_a_crowded_voice_and_a_household_of_one_voice():
    rows = [_row(i, house="h") for i in range(4)]
    one = {r["id"]: "MaleArgonian" for r in rows}
    f = V.faults("x", rows, one)
    assert any("serves 4 of its 4" in x for x in f) and any("household h of 4" in x for x in f)


def test_a_town_of_thirteen_with_five_men_puts_one_man_on_the_native_voice():
    rows = [_row(i, house=f"h{i}") for i in range(5)] + [_row(i, sex="female", house=f"h{i}") for i in range(5, 13)]
    got = V.deal("x", rows)
    assert Counter(got[f"p.{i}"] for i in range(5))["MaleArgonian"] == 1
    assert V.faults("x", rows, got) == []


def test_a_watch_of_many_women_does_not_all_speak_with_the_native_voice():
    from tools.places import voices as V
    rows = [{"id": f"p{i}", "sex": "female", "race": "ArgonianRace", "role": "guard", "trade": "spear of the watch"} for i in range(4)]
    got = V.deal("fort", rows)
    assert not V.faults("fort", rows, got) and "FemaleArgonian" in got.values()
