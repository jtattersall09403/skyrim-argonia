"""The looks resolver (tools/places/looks.py, docs/design/appearances.md) on the six drafted places' people: every
person resolves, deterministically, by origin not residence, and no household shares a face."""
import collections

import pytest

from tools.places import looks

PLACES = ["helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68"]
CFG = looks.load()


@pytest.mark.parametrize("pid", PLACES)
def test_every_person_resolves_and_no_household_shares_a_face(pid):
    persons = looks.persons_of(pid)
    got = looks.resolve_place(CFG, persons)
    assert set(got) == {p["id"] for p in persons}
    assert got == looks.resolve_place(CFG, list(reversed(persons)))      # deterministic, order-free
    by_house = collections.defaultdict(list)
    for p in persons:
        by_house[(p.get("household") or {}).get("id")].append(got[p["id"]]["template"])
    for hid, ts in by_house.items():
        assert len(ts) == len(set(ts)) or len(ts) > CFG["pool"]["default"], hid
    for p in persons:
        lk = got[p["id"]]
        assert lk["race"] == (p.get("race") or "ArgonianRace") and lk["sex"] == p["sex"]
        lo, hi = looks.profile(CFG, lk["race"], p.get("culture_id"))["weight"]
        assert lo <= lk["weight"] <= hi


def test_origin_not_residence_and_peoples_override():
    a = {"id": "x.1", "race": "ArgonianRace", "sex": "female", "culture_id": "jade", "household": {"id": "h"}}
    b = {**a, "id": "x.2", "people": "naga", "household": {"id": "g"}}
    got = looks.resolve_place(CFG, [a, b])
    assert got["x.1"]["template"].startswith("ArgonianRace/jade/female/")      # a Sedge-Warden wherever she lives
    assert got["x.2"]["template"].startswith("ArgonianRace/naga/female/") and got["x.2"]["weight"] >= 80
    assert looks.template_look(CFG, "ArgonianRace", "jade", "female", 3) == looks.template_look(CFG, "ArgonianRace", "jade", "female", 3)
    assert looks.profile(CFG, "DarkElfRace", "stone-grey")["skin"] == "dunmer"   # a culture's Argonian looks never reach a Dunmer
    assert looks.profile(CFG, "ArgonianRace", None, "sarpa").get("unplaceable")
