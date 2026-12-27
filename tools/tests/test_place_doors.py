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
    assert doors.level({"kind": "home", "wealth": "W1"}) == "Novice" and doors.level({"kind": "home", "wealth": "W2"}) == "Novice"


def test_a_trader_working_in_their_own_home_keeps_it_private_and_every_home_is_locked_as_alvors(monkeypatch):
    people = [{"id": "p.t", "role": "spell-trader", "home": "Hut", "work": {"space": "Hut"}}]
    rooms = doors.kinds(people, {"h.t": {"home_space": "Hut"}}, {"p.t": {"household_id": "h.t", "wealth": "W1"}})
    assert rooms["Hut"]["kind"] == "home"                   # Falion's House, Arcadia's Cauldron: private
    from tools.places import life
    monkeypatch.setattr(life, "place_kind", lambda pid: ("village", None))
    st = NS(persons={"p.t": NS(household_id="h.t", person_wealth_band_id="W1")},
            households={"h.t": NS(home_space="Hut")}, locks={"Novice": 1})
    refs = [{"id": "d", "fk": "Ours.esp:000B01", "space": "Hut", "door": {"to_space": "exterior"}}]
    S = {"refs": refs, "interiors": [{"space": "Hut", "name": "Hut"}]}
    npc_of = {"p.t": {"id": "p.t", "fk": _ids("p.t"), "factions": []}}
    plan.lock_doors({"place": {"place_id": "p"}, "people": people}, S, {"factions": []}, st, _ids, {"keys": []}, npc_of, set())
    hut = S["interiors"][0]
    # the poorest home locked Novice and its door owned, as Alvor's: the lock list opens it while one is home
    assert hut["public"] is False and hut["lock_list"] and refs[0]["lock"]["level"] == 1 and refs[0]["owner"] == hut["owner"]


def _ids(s):
    return f"Ours.esp:{abs(hash(s)) % 0xFFFFFF:06X}"


def test_lock_doors_owns_locks_and_keys_and_keeps_a_hands_lock(monkeypatch):
    from tools.places import life
    monkeypatch.setattr(life, "place_kind", lambda pid: ("city", None))   # a city locks about half its homes, the richest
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
    # the Lock List: the household's actor bases on the home, its way-in door owned by the household (Skyrim.esm's
    # RiverwoodAlvorsHouseLockList); a public room has none, nor a room with no owner
    assert house["lock_list"] == {"fk": _ids("flst:lock:HouseA"), "edid": "ANP_p_LockList_HouseA",
                                  "members": [_ids("p.a"), _ids("p.b")]}
    assert refs[0]["owner"] == house["owner"] and refs[0]["persistent"] is True
    assert "lock_list" not in inn and "owner" not in refs[2]
    assert "lock_list" not in store


def test_a_shop_lists_its_workers_and_a_hands_door_owner_stands(monkeypatch):
    from tools.places import life
    monkeypatch.setattr(life, "place_kind", lambda pid: ("city", None))
    st = NS(persons={k: NS(household_id=v["household_id"], person_wealth_band_id=v["wealth"]) for k, v in PERSONS.items()},
            households={k: NS(home_space=v["home_space"]) for k, v in HOUSEHOLDS.items()},
            locks={"Novice": 1, "Apprentice": 25, "Adept": 50, "Expert": 75})
    refs = [{"id": "dS", "fk": "Ours.esp:000A02", "space": "Store", "door": {"to_space": "exterior"}, "owner": "Hand.esp:000009"},
            {"id": "dB", "fk": "Ours.esp:000A04", "space": "Barracks", "door": {"to_space": "exterior"}}]
    S = {"refs": refs, "interiors": [{"space": "Store", "name": "Store"}, {"space": "Barracks", "name": "Barracks"}]}
    npc_of = {k: {"id": k, "fk": _ids(k), "factions": [{"faction": "Ours.esp:0000F1"}] if k == "p.c" else []} for k in PERSONS}
    plan.lock_doors({"place": {"place_id": "p"}, "people": PEOPLE}, S, {"factions": [{"fk": "Ours.esp:0000F1", "vendor": True}]},
                    st, _ids, {"keys": []}, npc_of, set())
    store, barracks = S["interiors"]
    assert store["owner"] == "Ours.esp:0000F1" and store["lock_list"]["members"] == [_ids("p.c")]
    assert refs[0]["owner"] == "Hand.esp:000009" and refs[0]["lock"]["level"] == 50   # a hand's owner stands
    assert barracks["public"] is True and "lock_list" not in barracks


def test_a_work_stop_in_a_room_must_unlock_on_arrival():
    from tools.places.check import unlock_problems
    refs = {"m:in": {"space": "Store"}, "m:out": {"space": "exterior"}}
    plan_ = [{"fk": "K:1", "kind": "work"}, {"fk": "K:2", "kind": "work"}, {"fk": "K:3", "kind": "sleep"}]
    built = {"K:1": {"edid": "Work", "location": "m:in", "unlock_on_arrival": False},
             "K:2": {"edid": "Out", "location": "m:out", "unlock_on_arrival": False},
             "K:3": {"edid": "Sleep", "location": "m:in", "unlock_on_arrival": False}}
    assert unlock_problems(plan_, built, refs) == ["package Work: a work stop in Store that does not unlock its door on arrival"]
    built["K:1"]["unlock_on_arrival"] = True
    assert unlock_problems(plan_, built, refs) == []


def test_the_doors_check_wants_a_lock_list_where_skyrim_has_one():
    from tools.places.check import lock_list_problems
    npcs = {"N:1": {"faction_keys": ["F:1"]}, "N:2": {"faction_keys": ["F:1"]}, "N:3": {"faction_keys": []}}
    refs = {"in": {"fk": "in", "space": "Home", "door": {"to_ref": "out"}, "lock": 25, "owner": "F:1"},
            "out": {"fk": "out", "space": "exterior", "door": {"to_ref": "in"}}}
    home = {"fk": "C:1", "edid": "Home", "space": "Home", "owner": "F:1", "public": False}
    assert any("no Lock List" in p for p in lock_list_problems(home, refs, npcs))
    assert lock_list_problems({**home, "lock_list": "L:1", "lock_members": ["N:1", "N:2"]}, refs, npcs) == []
    assert any("lacks N:2" in p for p in lock_list_problems({**home, "lock_list": "L:1", "lock_members": ["N:1"]}, refs, npcs))
    unowned = {**refs, "in": {**refs["in"], "owner": None}}
    assert any("owned by nobody" in p for p in lock_list_problems({**home, "lock_list": "L:1", "lock_members": ["N:1", "N:2"]}, unowned, npcs))
    assert any("public, yet" in p for p in lock_list_problems({**home, "public": True, "lock_list": "L:1"}, refs, npcs))
    # an open home: its unlocked way-in door is no one's (Korir's, Lemkil's)
    listed = {**home, "lock_list": "L:1", "lock_members": ["N:1", "N:2"]}
    opened = {**refs, "in": {**refs["in"], "lock": None, "owner": None}}
    assert lock_list_problems(listed, opened, npcs) == []
    assert any("unlocked way-in door" in p for p in lock_list_problems(listed, {**opened, "in": {**opened["in"], "owner": "F:1"}}, npcs))
    # a store with a lock and nobody of its owner: a lock-only door, no list wanted
    assert lock_list_problems({**home, "owner": "F:9"}, refs, npcs) == []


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
    """With a venue of no measured size, the kind's share of 200 adults are its guests; the rest split within 7 points
    of the kind's EVENING_REST; nobody at an inn where there is none."""
    for kind in ("city", "town", "village", "farm", "tribal-camp"):
        row = dpeople.measured_kind(kind)
        for inn in (True, False):
            folk = _folk(200, inn)
            got = dpeople.days(folk, kind)["set"]
            guests = sum(1 for d, e in got.values() if e == "inn")
            assert guests == (round(dpeople.INN_GUESTS[row] * 200) if inn else 0), (kind, inn, guests)
            rest = (dpeople.EVENING_REST if inn else dpeople.EVENING_NO_VENUE)[row]
            for where, sh in zip(dpeople.EVENING_WHERE[1:], rest):
                share = sum(1 for d, e in got.values() if e == where) / (200 - guests)
                assert abs(share - sh / sum(rest)) <= 0.07, (kind, inn, where, share)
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


def test_a_venue_takes_no_more_than_half_of_what_it_holds():
    """Helstrom's shape: a city of 100 adults whose lodge holds 13 seats and 3 standing spots takes 7 guests (half of
    16, less the keeper), not the city's 15; a big hall takes the whole share; the check passes both."""
    folk = _folk(100, True)
    got = dpeople.days(folk, "city", holds={"seats": 13, "idles": 3})
    assert got["venue"]["guests"] == 7 and got["venue"]["wanted"] == 15
    assert sum(1 for d, e in got["set"].values() if e == "inn") == 7
    assert dpeople.venue_faults(folk, "Inn", {"seats": 13, "idles": 3}) == []
    big = _folk(100, True)
    assert dpeople.days(big, "city", holds={"seats": 60, "idles": 10})["venue"]["guests"] == 15


def test_the_venue_check_fails_an_overfull_room():
    folk = _folk(100, True)
    for p in folk[1:40]:
        p["routine"][-1]["at"] = {"space": "Inn", "radius": 1024}
    bad = dpeople.venue_faults(folk, "Inn", {"seats": 13, "idles": 3})
    assert bad and "holds 16" in bad[0]


def test_venue_holds_counts_seats_and_spots_round_its_door():
    bases = {"c": {"type": "Furniture", "edid": "CommonChair01L"}, "b": {"type": "FURN", "edid": "ALPARusticBench02"},
             "bed": {"type": "FURN", "edid": "ArgoniaBedBench"}, "i": {"type": "IdleMarker", "edid": "PatrolIdleMarker"},
             "s": {"type": "FURN", "edid": "ArgoniaKitThorn_FurnitureWatchSettle"}, "m": {"type": "IDLM", "edid": "DrinkMarker"}}
    refs = [{"base": "c", "pos": [0, 0, 0]}, {"base": "b", "pos": [100, 0, 0]}, {"base": "bed", "pos": [0, 50, 0]},
            {"base": "i", "pos": [0, 90, 0]}, {"base": "c", "pos": [5000, 0, 0]}, {"base": "c", "pos": [0, 0, 0], "removed": True}]
    assert dpeople.venue_holds(refs, bases, [0, 0, 0]) == {"seats": 3, "idles": 1}
    refs += [{"base": "s", "pos": [0, 0, 0]}, {"base": "m", "pos": [0, 0, 0]}]     # a kit's settle seats two, as its model's markers do
    assert dpeople.venue_holds(refs, bases, [0, 0, 0]) == {"seats": 5, "idles": 2}


def test_day_and_evening_are_stable_and_skip_hand_set_and_trades():
    a, b = _folk(200, True, trade=20), _folk(200, True, trade=20)
    b[5]["routine_hand"] = True
    b[5]["routine"][-1]["at"] = {"space": "H9", "radius": 5}
    ga, gb = dpeople.days(a, "town")["set"], dpeople.days(b, "town")
    assert gb["hand"] == [b[5]["id"]] and b[5]["routine"][-1]["at"]["radius"] == 5
    differ = {k for k, v in gb["set"].items() if ga[k] != v}
    # the venue keeps its count of guests: a hand-set guest's seat goes to the next person, and only that changes
    assert len(differ) <= 1 and all(gb["set"][k][1] == "inn" for k in differ)
    assert ga == dpeople.days(a, "town")["set"]              # the same result twice
    sh = dpeople.days(a, "town")["shares"]            # the whole place's day lands on the measure, work rooms and all
    assert abs(sh["13"] - dpeople.DAY_INDOORS["town"]) <= 0.05 and sh["measure13"] == dpeople.DAY_INDOORS["town"]
    spots = [{"space": "exterior", "ref": f"s{i}", "radius": 512} for i in range(9)]
    c = _folk(90, True)
    dpeople.days(c, "city", spots=spots)
    for hour in (13, 21):                              # spread over the public spots: a few to a point at any hour
        at = [str(s["at"]) for p in c for s in [dpeople.stop_at(p, hour)] if s and s["at"]["space"] == "exterior"]
        assert at and max(at.count(x) for x in set(at)) <= 6, (hour, len(at))
    for p in a[1:21]:                                         # people with a trade keep their work stop
        assert ga[p["id"]][0] is None
        assert next(st for st in p["routine"] if st["kind"] == "work")["at"] == p["work"]


def test_days_on_jal_veesa_and_ashgate_shapes():
    """Jal-Veesa: residents with a trade (a work ref 256 across: a weir, the boat-wright's yard) keep their day; one
    working at a ruin outside the place spends an outdoors evening at a public spot of the place, never the ruin.
    Ashgate Landing: tent camp people (home "exterior", a bed outdoors) spend an evening at home at their own bed."""
    ext = [{"id": f"j.hut{i}", "pos": [1000.0 * i, 0.0, 0.0], "kind": "static"} for i in range(5)] + [
        {"id": "j.weir", "pos": [500.0, 300.0, 0.0], "kind": "static"},
        {"id": "j.ruin", "pos": [13200.0, 0.0, 0.0], "kind": "static"},          # 160 m east of the middle
        {"id": "j.pot", "pos": [2000.0, 500.0, 0.0], "kind": "furniture"},
        {"id": "j.tent0", "pos": [3000.0, -500.0, 0.0], "kind": "furniture"}]
    place = {"radius_m": 120, "stations": {"found": {"cooking-pot": ["j.pot"]}}}
    spots, inside = dpeople.public_spots(place, ext)
    assert spots == [{"space": "exterior", "ref": "j.pot", "radius": 512}]
    assert not inside({"space": "exterior", "ref": "j.ruin"}) and inside({"space": "Hut"})

    def person(i, work, home="Hut", bed=None):
        w = dict(work)
        return {"id": f"j.person.{i}", "role": "resident", "home": home, "work": w, "bed": bed or {"space": home},
                "routine": dpeople.routine("resident", bed or {"space": home}, w, {"space": home}, dict(w))}
    weir = {"space": "exterior", "ref": "j.weir", "radius": 256}
    ruin = {"space": "exterior", "ref": "j.ruin", "radius": 256}
    folk = [person(i, weir) for i in range(40)] + [person(100 + i, ruin) for i in range(40)]
    tent = {"space": "exterior", "ref": "j.tent0", "radius": 128}
    folk += [person(200 + i, {"space": "exterior", "pos": [2000.0, 0.0], "radius": 1024}, "exterior", tent)
             for i in range(40)]
    got = dpeople.days(folk, "tribal-camp", spots=spots, inside=inside)
    for p in folk[:80]:
        assert got["set"][p["id"]][0] is None                       # a trade keeps its day at its work stop
        assert next(s for s in p["routine"] if s["start"] == 8)["at"] == p["work"]
    for p in folk:
        e, at = got["set"][p["id"]][1], p["routine"][-1]["at"]
        if e == "outdoors":
            assert at == (weir if p["work"] == weir else spots[0])
        if e != "home" or p["home"] != "exterior":
            assert inside(at), (p["id"], at)
    tents = [p for p in folk[80:] if got["set"][p["id"]][1] == "home"]
    assert len(tents) >= 20 and all(p["routine"][-1]["at"]["ref"] == "j.tent0" for p in tents)


def test_a_hostile_place_s_rooms_are_no_one_s_as_a_bandit_lair_s(monkeypatch):
    from tools.places import life, spacing
    monkeypatch.setattr(life, "place_kind", lambda pid: ("city", None))
    monkeypatch.setattr(spacing, "disposition", lambda pid: "hostile")
    rows = [{"id": k, **v} for k, v in PERSONS.items()]
    st = NS(persons={r["id"]: NS(household_id=r["household_id"], person_wealth_band_id=r["wealth"]) for r in rows},
            households={k: NS(home_space=v["home_space"]) for k, v in HOUSEHOLDS.items()},
            locks={"Novice": 1, "Apprentice": 25, "Adept": 50, "Expert": 75})
    refs = [{"id": "dA", "fk": "Ours.esp:000A01", "space": "HouseA", "door": {"to_space": "exterior"}}]
    S = {"refs": refs, "interiors": [{"space": "HouseA", "name": "A's House"}]}
    npc_of = {k: {"id": k, "fk": _ids(k), "factions": []} for k in PERSONS}
    out, used = {"keys": []}, set()
    plan.lock_doors({"place": {"place_id": "p"}, "people": PEOPLE}, S, {"factions": []}, st, _ids, out, npc_of, used)
    house = S["interiors"][0]
    assert not house.get("owner") and "lock_list" not in house and "lock" not in refs[0] and not out["keys"]


def test_a_worker_in_someone_elses_private_room_is_named():
    people = [{"id": "p.a", "name": "A", "role": "resident", "home": "HouseA", "work": {"space": "exterior"}},
              {"id": "p.w", "name": "W", "role": "resident", "home": "HouseW", "work": {"space": "HouseA"}}]
    rooms = doors.kinds(people, {"h.a": {"home_space": "HouseA"}, "h.w": {"home_space": "HouseW"}},
                        {"p.a": {"household_id": "h.a"}, "p.w": {"household_id": "h.w"}})
    assert doors.strangers(people, rooms) == [("W", "HouseA")]


def test_every_hand_of_a_shop_holds_its_key_not_its_trader_alone():
    """Helstrom's Hide House: the leather trader works it with three tanners; a shop's key is with every person who
    works it, so its hands are on its lock list and never trespass in their own workplace."""
    people = PEOPLE + [{"id": "p.h", "role": "resident", "home": "HouseA", "work": {"space": "Store"}}]
    rooms = doors.kinds(people, HOUSEHOLDS, PERSONS)
    assert rooms["Store"]["holders"] == ["p.c", "p.h"]
    assert doors.strangers(people, rooms) == []


def test_a_door_finding_accepted_after_looking_no_longer_fails_and_a_stale_one_does(tmp_path, monkeypatch):
    import json as _json
    from tools.places import accept
    from tools.places.draft import doors as D
    monkeypatch.setattr(accept, "STILLS", tmp_path / "stills")
    still = tmp_path / "stills" / "p" / "a.png"
    still.parent.mkdir(parents=True)
    still.write_bytes(b"x")
    why = "the second source's own leaf in its own frame, seen sitting in it from the street"
    rows = [{"check": "doorfit", "ids": ["p.DOOR1"], "why": why, "still": str(still)},
            {"check": "doorfit", "ids": ["p.GONE"], "why": why, "still": str(still)}]
    (tmp_path / "place.json").write_text(_json.dumps({"draft": {"accepted_checks": rows}}))
    found = ["door p.DOOR1: crosses its frame: 12 in from the leaf's edge", "door p.DOOR2: in thin air"]
    fail, problems = D.accepted_split(found, tmp_path)
    assert fail == ["door p.DOOR2: in thin air"]
    assert len(problems) == 1 and "stale" in problems[0] and "p.GONE" in problems[0]


def test_a_shop_keepers_work_opens_the_room_at_the_hour():
    from tools.places.check import unlock_problems
    refs = {"m:in": {"space": "Shop"}}
    plan_ = [{"fk": "K:1", "kind": "work", "unlock_at_start": True}]
    built = {"K:1": {"edid": "Work", "location": "m:in", "unlock_on_arrival": True, "unlock_at_start": False}}
    assert ["Unlock doors at package start" in b for b in unlock_problems(plan_, built, refs)] == [True]
    built["K:1"]["unlock_at_start"] = True
    assert unlock_problems(plan_, built, refs) == []


def test_a_market_hall_of_several_households_is_public():
    folk = PEOPLE + [{"id": "p.m", "role": "resident", "home": "HouseA", "work": {"space": "Store"},
                      "services": [{"kind": "trader-blacksmith"}]}]
    rooms = doors.kinds(folk, HOUSEHOLDS, PERSONS | {"p.m": {"household_id": "h.a", "wealth": "W2"}})
    assert rooms["Store"]["kind"] == "public" and doors.level(rooms["Store"]) is None and rooms["Store"]["market"]
    assert doors.kinds(PEOPLE, HOUSEHOLDS, PERSONS)["Store"]["kind"] == "shop"   # one household's shop stays locked


def test_a_room_entered_from_inside_another_is_locked_on_the_door_back_to_it():
    refs = [{"id": "h", "space": "Home", "door": {"to_space": "Market"}},
            {"id": "b", "space": "Home", "door": {"to_space": "BackRoom"}},
            {"id": "s", "space": "Shop", "door": {"to_space": "exterior"}}]
    assert [d["id"] for d in doors.way_in(refs, "Home", "Market")] == ["h"]   # the hatch's pair, not its back room
    assert [d["id"] for d in doors.way_in(refs, "Shop")] == ["s"]


def test_a_hatch_is_known_by_its_name_camel_case_and_all():
    from tools.places.draft import doors as ddoors
    for name in ("ArgoniaKitGideon_ARGGidHatch", "Argonia/Gideon/ARGGidHatch.nif", "CellarHatch01", "hatch", "TrapDoor",
                 "trap door", "Hatch_Wood", "ArgoniaKitTsonac_ARGYsaSeatLid"):
        assert ddoors.HATCH_RE.search(name), name
    for name in ("ThatchHut01", "THATCHROOF", "thatched", "Hatchet01", "WoodenDoor", "Lidded01"):
        assert not ddoors.HATCH_RE.search(name), name


def test_a_leaders_hall_where_a_spell_trader_works_is_public_as_dragonsreach():
    people = [{"id": "p.l", "role": "leader", "home": "Hall", "work": {"space": "Hall"}},
              {"id": "p.m", "role": "spell-trader", "home": "Hut", "work": {"space": "Hall"}},
              {"id": "p.c", "role": "resident", "home": "Hut2", "work": {"space": "Hall"}}]
    rooms = doors.kinds(people, {"h.l": {"home_space": "Hall"}, "h.m": {"home_space": "Hut"}, "h.c": {"home_space": "Hut2"}},
                        {"p.l": {"household_id": "h.l"}, "p.m": {"household_id": "h.m"}, "p.c": {"household_id": "h.c"}})
    assert rooms["Hall"]["kind"] == "public"
    assert doors.strangers(people, rooms) == []


def test_hands_working_in_a_home_its_household_works_in_carry_its_key():
    people = [{"id": "p.m", "role": "resident", "home": "House", "work": {"space": "House"}},
              {"id": "p.c", "name": "C", "role": "resident", "home": "Hut", "work": {"space": "House"}}]
    rooms = doors.kinds(people, {"h.m": {"home_space": "House"}, "h.c": {"home_space": "Hut"}},
                        {"p.m": {"household_id": "h.m"}, "p.c": {"household_id": "h.c"}})
    assert rooms["House"]["kind"] == "home" and "p.c" in rooms["House"]["holders"]
    assert doors.strangers(people, rooms) == []
