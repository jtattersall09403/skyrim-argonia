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


TOWN = {"space": "exterior", "pos": [0.0, 0.0], "radius": 1024}


def _folk(n: int, inn: bool, trade: int = 0) -> list[dict]:
    """n adults in 10 homes (H0..H9), the first `trade` of them merchants, and an innkeeper when `inn`."""
    folk = [{"id": "x.inn", "role": "innkeeper", "home": "Inn", "work": {"space": "Inn"},
             "routine": [{"start": 0, "hours": 24, "kind": "work", "at": {"space": "Inn"}}]}] if inn else []
    for i in range(n):
        home = f"H{i % 10}"
        role = "merchant" if i < trade else "resident"
        work = {"space": home, "radius": 1024} if role == "merchant" else dict(TOWN)
        folk.append({"id": f"x.person.{i}", "role": role, "home": home, "work": work,
                     "routine": dpeople.routine(role, {"space": home}, work, {"space": home}, dict(TOWN))})
    return folk


def _evening(p):
    return max(p["routine"], key=lambda s: s["start"])["at"]


def test_evenings_by_kind_of_place_follow_the_measure():
    """Shares of 200 adults within 7 points of town-life.md section 10's row (taken over inn, home, another's home,
    outdoors) for every kind, with an inn and without; nobody at an inn where there is none."""
    for kind in ("city", "town", "village", "farm", "tribal-camp"):
        for inn in (True, False):
            folk = _folk(200, inn)
            got = dpeople.days(folk, kind)
            want = dpeople.EVENINGS[dpeople.measured_kind(kind)][inn]
            for where, sh in zip(dpeople.EVENING_WHERE, want):
                share = sum(1 for d, e in got.values() if e == where) / 200
                assert abs(share - sh / sum(want)) <= 0.07, (kind, inn, where, share)
            if not inn:
                assert all(_evening(p).get("space") != "Inn" for p in folk)
            for p in folk[inn:]:
                d, e = got[p["id"]]
                at = _evening(p)
                if e == "home":
                    assert at["space"] == p["home"]          # a person's own home is theirs
                elif e == "other-home":
                    assert at["space"] not in (p["home"], "Inn") and at["space"].startswith("H")
                elif e == "inn":
                    assert at["space"] == "Inn"
                else:
                    assert at == TOWN


def test_day_and_evening_are_stable_and_skip_hand_set_and_trades():
    a, b = _folk(200, True, trade=20), _folk(200, True, trade=20)
    b[5]["routine_hand"] = True
    b[5]["routine"][-1]["at"] = {"space": "H9", "radius": 5}
    ga, gb = dpeople.days(a, "town"), dpeople.days(b, "town")
    assert {k: v for k, v in ga.items() if k != b[5]["id"]} == gb and b[5]["routine"][-1]["at"]["radius"] == 5
    assert ga == dpeople.days(a, "town")                     # the same result twice
    day = [st["at"] for p in a[21:] for st in p["routine"] if st["kind"] == "wander" and st["start"] == 8]
    indoors = sum(1 for at in day if at["space"] != "exterior") / len(day)
    assert abs(indoors - dpeople.IDLE_INDOORS["town"]) <= 0.07
    for p in a[1:21]:                                         # people with a trade keep their work stop
        assert ga[p["id"]][0] is None
        assert next(st for st in p["routine"] if st["kind"] == "work")["at"] == p["work"]
