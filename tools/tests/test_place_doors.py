"""Rooms kept as Skyrim's towns keep theirs (tools/places/stock/doors.py, docs/research/skyrim/routines-and-locks.md):
homes and shops owned, private and locked with a key for every holder; inns, barracks and healers' halls public and
open; and the evenings at the inn the kind of place has (tools/places/draft/people.py)."""
from types import SimpleNamespace as NS

from tools.places.draft import people as dpeople
from tools.places.stock import doors, plan

PEOPLE = [
    {"id": "p.a", "role": "resident", "home": "HouseA", "work": {"space": "exterior"}},
    {"id": "p.b", "role": "resident", "home": "HouseA", "work": {"space": "exterior"}},
    {"id": "p.c", "role": "merchant", "home": "HouseC", "work": {"space": "Store"}},
    {"id": "p.i", "role": "innkeeper", "home": "Inn", "work": {"space": "Inn"}},
    {"id": "p.g", "role": "guard", "home": "Barracks", "work": {"space": "exterior"}},
    {"id": "p.t", "role": "spell-trader", "home": "HouseC", "work": {"space": "Hall"}},
]
HOUSEHOLDS = {"h.a": {"home_space": "HouseA"}, "h.c": {"home_space": "HouseC"}, "h.i": {"home_space": "Inn"},
              "h.g": {"home_space": "Barracks"}, "h.x": {"home_space": "exterior"}}
PERSONS = {"p.a": {"household_id": "h.a", "wealth": "W2"}, "p.b": {"household_id": "h.a", "wealth": "W4"},
           "p.c": {"household_id": "h.c", "wealth": "W3"}, "p.i": {"household_id": "h.i", "wealth": "W3"},
           "p.g": {"household_id": "h.g", "wealth": "W2"}, "p.t": {"household_id": "h.c", "wealth": "W3"}}


def test_kinds_follow_skyrims_towns():
    rooms = doors.kinds(PEOPLE, HOUSEHOLDS, PERSONS)
    assert rooms["HouseA"]["kind"] == "home" and rooms["HouseA"]["holders"] == ["p.a", "p.b"]
    assert doors.level(rooms["HouseA"]) == "Adept"          # the household's richest member, W4
    assert rooms["Store"]["kind"] == "shop" and doors.level(rooms["Store"]) == "Adept" and rooms["Store"]["holders"] == ["p.c"]
    assert rooms["Inn"]["kind"] == "public" and doors.level(rooms["Inn"]) is None
    assert rooms["Barracks"]["kind"] == "public"           # only guards live there
    assert rooms["Hall"]["kind"] == "public"               # a healer's hall, as Skyrim's temples
    assert "exterior" not in rooms
    assert doors.level({"kind": "home", "wealth": "W1"}) is None and doors.level({"kind": "home", "wealth": "W2"}) == "Novice"


def _ids(s):
    return f"Ours.esp:{abs(hash(s)) % 0xFFFFFF:06X}"


def test_lock_doors_owns_locks_and_keys_and_keeps_a_hands_lock():
    rows = [{"id": k, **v} for k, v in PERSONS.items()]
    st = NS(persons={r["id"]: NS(household_id=r["household_id"], person_wealth_band_id=r["wealth"]) for r in rows},
            households={k: NS(home_space=v["home_space"]) for k, v in HOUSEHOLDS.items()},
            locks={"Novice": 1, "Apprentice": 25, "Adept": 50, "Expert": 75})
    refs = [{"id": "dA", "fk": "Ours.esp:000A01", "space": "HouseA", "door": {"to_space": "exterior"}},
            {"id": "dS", "fk": "Ours.esp:000A02", "space": "Store", "door": {"to_space": "exterior"}, "lock": {"level": 75}},
            {"id": "dI", "fk": "Ours.esp:000A03", "space": "Inn", "door": {"to_space": "exterior"}}]
    S = {"refs": refs, "interiors": [{"space": "HouseA", "name": "A's House"}, {"space": "Store", "name": "Store"},
                                     {"space": "Inn", "name": "Inn", "owner": "Hand.esp:000001"}]}
    npc_of = {k: {"id": k, "fk": _ids(k), "factions": []} for k in PERSONS}
    out, used = {"keys": []}, set()
    plan.lock_doors({"place": {"place_id": "p"}, "people": PEOPLE}, S, {"factions": []}, st, _ids, out, npc_of, used)
    house, store, inn = S["interiors"]
    assert house["owner"] == _ids("fact:household:h.a") and house["public"] is False and "h.a" in used
    assert refs[0]["lock"] == {"level": 25 * 2, "key": _ids("keym:door:HouseA")}
    assert [k["name"] for k in out["keys"]] == ["A's House Key"]
    assert all({"item": _ids("keym:door:HouseA"), "count": 1} in npc_of[h]["inventory"] for h in ("p.a", "p.b"))
    assert refs[1]["lock"] == {"level": 75}                 # a lock a hand set stands
    assert inn["owner"] == "Hand.esp:000001" and inn["public"] is True and "lock" not in refs[2]


def test_evenings_at_the_inn_by_kind_of_place():
    folk = [{"id": "x.inn", "role": "innkeeper", "work": {"space": "Inn"}, "routine": [{"start": 0, "hours": 24, "kind": "work"}]}]
    for i in range(20):
        folk.append({"id": f"x.{i}", "role": "resident",
                     "routine": dpeople.routine("resident", {"space": "H"}, {"space": "exterior"}, {"space": "H"}, {"space": "exterior"})})
    moved = dpeople.evenings_at_inn(folk, "town")
    assert 3 <= len(moved) <= 13
    for p in folk[1:]:
        last = max(p["routine"], key=lambda s: s["start"])
        assert (last["at"] == {"space": "Inn", "radius": 1024}) == (p["id"] in moved)
    assert dpeople.evenings_at_inn([f for f in folk if f["role"] != "innkeeper"]) == []
