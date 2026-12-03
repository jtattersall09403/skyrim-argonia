"""A place's people's days (tools/places/draft/people.py): work hours by the building at its markers, bedtimes spread
so no hour puts more than a fifth of the place to bed, elders and children keeping the homes, evenings divided
between a place's hearths."""
from __future__ import annotations

import json
import math
from collections import Counter

from tools.places.draft import people as dp

TOWN = {"space": "exterior", "pos": [0.0, 0.0], "radius": 1024}


def _resident(i, home=None, **kw):
    home = home or f"H{i % 10}"
    return {"id": f"x.p.{i}", "name": f"P{i}", "role": "resident", "home": home, "work": dict(TOWN),
            "bed": {"space": home, "ref": f"bed{i}"},
            "routine": dp.routine("resident", {"space": home, "ref": f"bed{i}"}, dict(TOWN), {"space": home},
                                  dict(TOWN)), **kw}


def _starts(folk):
    return Counter(s["start"] for p in folk for s in p["routine"] if s["kind"] == "sleep")


def _covered(p):
    cover = Counter(h for s in p["routine"] for h in ((s["start"] + k) % 24 for k in range(s["hours"])))
    return len(cover) == 24 and max(cover.values()) == 1


def test_no_hour_puts_more_than_a_quarter_to_bed_and_all_are_down_by_midnight():
    folk = [_resident(i) for i in range(110)]
    assert max(_starts(folk).values()) == 110                    # the old shape: everyone at midnight
    dp.stagger(folk)
    starts = _starts(folk)
    assert max(starts.values()) <= math.ceil(dp.REST_CAP * 110), starts
    assert set(starts) == {21, 22, 23, 0} and all(_covered(p) for p in folk)
    again = json.loads(json.dumps(folk))
    assert dp.stagger(again) == [] and again == folk             # a second run changes nothing


def test_a_shared_bed_still_lies_down_together_under_the_cap():
    folk = []
    for i in range(30):
        bed = {"space": f"H{i}", "ref": f"dbl{i}"}
        for j in range(2):
            p = _resident(i * 2 + j, home=f"H{i}", household={"id": f"h{i}", "relation": "head"})
            p["bed"] = bed
            p["routine"][0]["at"] = bed
            folk.append(p)
    dp.stagger(folk)
    for i in range(30):
        a, b = folk[2 * i], folk[2 * i + 1]
        assert a["routine"][0]["start"] == b["routine"][0]["start"]
    assert max(_starts(folk).values()) <= math.ceil(dp.REST_CAP * 60) + 1      # a bed of two moves whole


def test_children_and_elders_go_to_bed_early_and_keep_the_home_by_day():
    folk = [_resident(i) for i in range(40)]
    ages = {f"x.p.{i}": "child" for i in range(4)} | {f"x.p.{i}": "old" for i in range(4, 8)}
    got = dp.days(folk, "city", ages=ages)
    for i in range(8):
        assert got["set"][f"x.p.{i}"][0] == "home"
    dp.stagger(folk, ages)
    for i in range(8):
        p = folk[i]
        assert (dp.stop_at(p, 13) or {})["at"]["space"] == p["home"]
        assert p["routine"][0]["start"] in ((20, 21, 22) if i < 4 else (21, 22, 23)) and _covered(p)
    assert max(_starts(folk).values()) <= max(2, int(dp.REST_CAP * 40))


def test_a_trade_works_its_buildings_hours_at_its_marker():
    """A fisher at the net frame from 7 to 18; an elder at the assembly's bench 9 to 12 and in her hall 13 to 19."""
    frame = {"space": "Fishery", "ref": "netframe", "radius": 256}
    bench = {"space": "Xanmeer", "ref": "bench1", "radius": 256}
    seat = {"space": "RootTalk", "ref": "seat", "radius": 256}
    fisher = _resident(1, role="merchant")
    elder = _resident(2)
    spots = {"P1": [{"at": frame, "hours": [7, 18]}],
             "P2": [{"at": seat, "hours": [13, 19]}, {"at": bench, "hours": [9, 12]}]}
    assert dp.work_at([fisher, elder], {k: sorted(v, key=lambda w: w["hours"][0]) for k, v in spots.items()}) \
        == ["x.p.1", "x.p.2"]
    assert elder["work"] == bench and [w["hours"] for w in elder["work_windows"]] == [[9, 12], [13, 19]]
    dp.stagger([fisher, elder])
    for h in range(7, 18):
        s = dp.stop_at(fisher, h)
        assert s["kind"] == "work" and s["at"] == frame, (h, fisher["routine"])
    assert dp.stop_at(fisher, 6)["kind"] == "eat" and dp.stop_at(fisher, 18)["kind"] == "eat"
    for h in range(9, 12):
        assert dp.stop_at(elder, h)["at"] == bench
    assert dp.stop_at(elder, 12)["kind"] == "wander"
    for h in range(13, 19):
        assert dp.stop_at(elder, h)["at"] == seat
    sleep = next(s for s in fisher["routine"] if s["kind"] == "sleep")
    assert sleep["hours"] >= dp.REST_MIN and all(_covered(p) for p in (fisher, elder))


def test_a_shop_open_till_midnight_sleeps_after_closing():
    keeper = _resident(3, role="merchant")
    keeper["work"] = {"space": "StewPot", "ref": "pot", "radius": 256}
    keeper["work_windows"] = [{"hours": [7, 24], "at": dict(keeper["work"])}]
    dp.stagger([keeper])
    for h in range(7, 24):
        assert dp.stop_at(keeper, h)["at"]["space"] == "StewPot"
    assert next(s for s in keeper["routine"] if s["kind"] == "sleep")["start"] in (0, 1) and _covered(keeper)


def test_evenings_divide_between_two_hearths_by_the_nearest_door():
    """A city of 100 with a lodge in the south and an eating house in the north: each takes guests, and each guest
    goes to the hearth nearest their own door."""
    folk = [{"id": "x.inn", "role": "innkeeper", "home": "Lodge", "work": {"space": "Lodge"},
             "routine": [{"start": 0, "hours": 24, "kind": "work", "at": {"space": "Lodge"}}]}]
    folk += [_resident(i) for i in range(100)]
    doors = {"Lodge": (0.0, -5000.0), "StewPot": (0.0, 5000.0)}
    doors |= {f"H{k}": (0.0, -4000.0 if k < 5 else 4000.0) for k in range(10)}
    big = {"seats": 20, "idles": 6}
    got = dp.days(folk, "city", holds={"Lodge": big, "StewPot": big}, hearths=["StewPot"], where=doors.get)
    by = {v["space"]: v["guests"] for v in got["venues"]}
    assert by["Lodge"] > 0 and by["StewPot"] > 0 and sum(by.values()) == got["venue"]["wanted"]
    for p in folk[1:]:
        at = (dp.evening_stop(p) or {}).get("at") or {}
        if at.get("space") in doors and at["space"] in ("Lodge", "StewPot"):
            south = int(p["home"][1:]) < 5
            assert at["space"] == ("Lodge" if south else "StewPot")
    assert dp.venue_faults(folk, {"Lodge": big, "StewPot": big}) == []


def test_a_full_hearth_sends_the_rest_to_the_other():
    folk = [{"id": "x.inn", "role": "innkeeper", "home": "Lodge", "work": {"space": "Lodge"},
             "routine": [{"start": 0, "hours": 24, "kind": "work", "at": {"space": "Lodge"}}]}]
    folk += [_resident(i) for i in range(100)]
    doors = {"Lodge": (0.0, 0.0), "StewPot": (0.0, 9000.0)} | {f"H{k}": (0.0, 10.0) for k in range(10)}
    got = dp.days(folk, "city", holds={"Lodge": {"seats": 6, "idles": 2}, "StewPot": {"seats": 30, "idles": 0}},
                  hearths=["StewPot"], where=doors.get)
    by = {v["space"]: v["guests"] for v in got["venues"]}
    assert by["Lodge"] == 3 and by["StewPot"] == got["venue"]["wanted"] - 3


def _scene_day(i, lodge=True):
    """A day a hand set for a scene at 9: the evening 21 to 24 at the lodge (or at home), then to bed at midnight."""
    p = _resident(i)
    p["routine_hand"] = True
    p["routine"] = [{"start": 0, "hours": 7, "kind": "sleep", "at": {"space": p["home"], "ref": f"bed{i}"}},
                    {"start": 7, "hours": 2, "kind": "eat", "at": {"space": p["home"]}},
                    {"start": 9, "hours": 1, "kind": "wander", "at": {"space": "exterior", "ref": "scene", "radius": 128}},
                    {"start": 10, "hours": 11, "kind": "wander", "at": {"space": p["home"]}},
                    {"start": 21, "hours": 3, "kind": "wander", "at": {"space": "Lodge" if lodge else p["home"]}}]
    return p


def test_a_hand_set_day_spreads_its_bedtime_and_keeps_every_hour_away():
    """Half the hand-set days spend the evening at the lodge till midnight (they keep it, and lie down at midnight);
    the other half, at home, spread over 21 to midnight round them."""
    from tools.places import hands
    folk = [_scene_day(i, lodge=i % 2 == 1) for i in range(30)]
    old = json.loads(json.dumps(folk))
    dp.stagger(folk)
    starts = _starts(folk)
    assert starts[0] == 15 and set(starts) <= {21, 22, 23, 0}, starts
    assert max(starts[h] for h in (21, 22, 23) if h in starts) <= math.ceil(dp.REST_CAP * 30), starts
    for a, b in zip(old, folk):
        assert dp.away_kept(a["routine"], b["routine"], a["home"]) and _covered(b)
        assert dp.stop_at(b, 9)["at"]["ref"] == "scene"
        if a["routine"][4]["at"]["space"] == "Lodge":
            assert all(dp.stop_at(b, h)["at"]["space"] == "Lodge" for h in (21, 22, 23))
        assert a == b or hands.rest_moved(a, b)          # the hands' guard takes the move as the hand's day held


def test_a_persons_age_reaches_the_days_stage(tmp_path):
    from tools.places import identities
    src = tmp_path / "sources" / "people"
    src.mkdir(parents=True)
    (src / "testplace.json").write_text(json.dumps({"people": [{"id": "t.1", "name": "Ixa", "age_band": "child"}]}))
    assert identities.read("testplace", tmp_path / "places")["t.1"]["age_band"] == "child"


def test_the_hands_guard_refuses_a_move_that_takes_an_hour_from_a_scene():
    from tools.places import hands
    a = _scene_day(1)
    b = json.loads(json.dumps(a))
    b["routine"][0]["start"], b["routine"][0]["hours"] = 22, 9      # to bed at 22: the lodge's 22 and 23 lost
    b["routine"][4]["hours"] = 1
    assert not hands.rest_moved(a, b)


def _home_evening(i):
    """A hand-set scene day whose evening at home runs 20 to midnight: it may lie down at any hour of the night."""
    p = _scene_day(i, lodge=False)
    p["routine"][3]["hours"] = 10
    p["routine"][4]["start"], p["routine"][4]["hours"] = 20, 4
    return p


def test_an_earlier_rest_is_a_longer_one_and_breakfast_falls_from_six():
    """A hand-set day whose rest moves from midnight to 21 sleeps longer, so its breakfast keeps its hour: never a
    meal at three in the morning."""
    p = _home_evening(1)
    assert dp.shift_rest(p, 21)
    rest = next(s for s in p["routine"] if s["kind"] == "sleep")
    meal = next(s for s in p["routine"] if s["kind"] == "eat")
    assert rest["start"] == 21 and meal["start"] >= dp.BREAKFAST_FROM and _covered(p), p["routine"]


def test_a_day_the_hands_give_back_is_counted_where_it_lies():
    """A day the stage will give back as the hand left it (kept) stays as it is and counts at its hour, so the plan
    puts no one else in an hour it fills: the cap holds after the hands' guard."""
    folk = [_home_evening(i) for i in range(12)]
    kept = {p["id"] for p in folk[:3]}
    dp.stagger(folk, kept=kept)
    starts = _starts(folk)
    assert all(next(s for s in p["routine"] if s["kind"] == "sleep")["start"] == 0 for p in folk[:3])
    assert max(starts.values()) <= math.ceil(dp.REST_CAP * 12), starts
