"""tools/places/voices.py: voices dealt by age and standing, spread over a place, stable, and checked."""
from collections import Counter

import pytest

from tools.places import voices as V

SIX = ["helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68"]
NEVER = ("Nord", "MaleGuard", "Khajiit", "ElfHaughty", "Bandit", "Forsworn", "Unique", "Accented", "DarkElf")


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
    rows = [_row(i) for i in range(6)]
    got = V.deal("x", rows)
    assert len(set(got.values())) == 6 and Counter(got.values())["MaleArgonian"] == 1


def test_a_large_place_puts_about_a_third_on_the_native_voice_and_households_differ():
    rows = [_row(i, house=f"h{i // 3}") for i in range(30)]
    got = V.deal("x", rows)
    assert 7 <= Counter(got.values())["MaleArgonian"] <= 10
    for h in range(10):
        vs = [got[f"p.{i}"] for i in range(h * 3, h * 3 + 3)]
        assert len(set(vs)) == 3
    assert V.faults("x", rows, got) == []


def test_age_and_standing_choose_the_voice():
    assert V.allowed(_row(1, trade="child of the cook")) == ["MaleChild"]
    elder = V.allowed(_row(2, trade="elder of the clan"))
    assert all(v == "MaleArgonian" or "Old" in v or "Condescending" in v for v in elder)
    guard = V.allowed(_row(3, role="guard", trade="guard of the weir"))
    assert "MaleSoldier" in guard and "MaleCommander" not in guard and "MaleCommoner" not in guard
    assert "MaleCommander" in V.allowed(_row(4, role="guard", trade="captain of the guard"))
    assert "MaleCoward" not in V.allowed(_row(5)) and "MaleCoward" in V.allowed(_row(6, trade="beggar"))
    assert "MaleDrunk" not in V.allowed(_row(7)) and "MaleDrunk" in V.allowed(_row(8, trade="the inn's regular"))


def test_the_check_fails_a_crowded_voice_and_a_household_of_one_voice():
    rows = [_row(i, house="h") for i in range(4)]
    one = {r["id"]: "MaleArgonian" for r in rows}
    f = V.faults("x", rows, one)
    assert any("serves 4 of its 4" in x for x in f) and any("household h of 4" in x for x in f)
