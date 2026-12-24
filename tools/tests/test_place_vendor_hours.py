from tools.places.people import vendor_hours, vendor_where


def stop(start, hours, kind="work"):
    return {"start": start, "hours": hours, "kind": kind, "at": {"space": "x"}}


def test_split_day_spans_every_work_stop():
    # Fuleeka: work 8-9, wander 9-10, work 10-15 -> trades 8 to 15, not 8 to 9
    assert vendor_hours([stop(7, 1, "eat"), stop(8, 1), stop(9, 1, "wander"), stop(10, 5), stop(15, 5, "wander")]) == (8, 15)


def test_one_stop_and_none():
    assert vendor_hours([stop(11, 5)]) == (11, 16)
    assert vendor_hours([stop(0, 8, "sleep")]) == (8, 20)


def test_a_day_past_midnight_ends_at_24_and_a_whole_day_is_0_to_24():
    # Skyrim.esm's vendor factions never wrap: 0-24 for an innkeeper, never 0-0; a late shop ends at 24, never 12-0
    assert vendor_hours([stop(18, 4), stop(22, 4)]) == (18, 24)
    assert vendor_hours([stop(12, 12)]) == (12, 24)
    assert vendor_hours([stop(0, 24)]) == (0, 24)


def test_a_trader_trades_in_their_room_or_at_their_stall():
    made = []
    def place_at(at, why):
        made.append(why)
        return at.get("ref") or "marker"
    shop = {"routine": [stop(7, 1, "eat"), {"start": 8, "hours": 12, "kind": "work", "at": {"space": "Shop"}}]}
    assert vendor_where(shop, "p", place_at) == {"cell": "Shop"}
    stall = {"routine": [{"start": 7, "hours": 1, "kind": "work", "at": {"space": "Smithy"}},
                         {"start": 8, "hours": 10, "kind": "work", "at": {"space": "exterior", "ref": "stall", "radius": 128}}]}
    assert vendor_where(stall, "p", place_at) == {"ref": "stall", "radius": 256}
    assert vendor_where({"routine": []}, "p", place_at) == {"near_self": 512}


def test_a_trader_who_works_longer_elsewhere_sells_where_the_service_says():
    day = [{"start": 7, "hours": 5, "kind": "work", "at": {"space": "Yard"}},
           {"start": 13, "hours": 4, "kind": "work", "at": {"space": "Shop"}}]
    def person(**s):
        return {"routine": day, "services": [{"seq": 1, "kind": "trader-general", **s}]}
    assert vendor_where(person(), "p", lambda at, why: "marker") == {"cell": "Yard"}
    assert vendor_where(person(sells="Shop"), "p", lambda at, why: "marker") == {"cell": "Shop"}
    assert vendor_where(person(sells="near_self"), "p", lambda at, why: "marker") == {"near_self": 512}


def test_the_check_reads_where_and_when_each_vendor_trades():
    from tools.places.check import vendor_day_problems
    dump = {"factions": [{"fk": "v", "edid": "V", "vendor": True, "plvd": {"cell": "c"}, "vendor_hours": [8, 20]}],
            "packages": [{"fk": "w", "hour": 8, "minutes": 720, "location": "m"},
                         {"fk": "s", "hour": 0, "minutes": 480, "location": "bed"}],
            "refs": [{"fk": "m", "space": "Shop"}, {"fk": "bed", "space": "Home"}],
            "cells": [{"fk": "c", "space": "Shop"}]}
    npc = {"faction_keys": ["v"], "packages": ["s", "w"]}
    assert not vendor_day_problems(dump, [npc])
    dump["factions"][0]["plvd"] = None
    assert "no place" in vendor_day_problems(dump, [npc])[0]
    dump["factions"][0].update(plvd={"cell": "c"}, vendor_hours=[12, 0])
    assert "wrap" in vendor_day_problems(dump, [npc])[0]
    dump["factions"][0]["vendor_hours"] = [8, 20]
    dump["refs"][0]["space"] = "Street"
    assert "package is in Street" in vendor_day_problems(dump, [npc])[0]


def test_a_general_goods_vendor_trades_everything_but_its_list():
    """VendorItemsMisc names what a vendor does NOT trade: every general-goods vendor and fence of Skyrim.esm carries
    the not-sell-buy flag with it; without the flag the trader shows an empty trade window (Okeeh, 2026-12-10)."""
    from tools.places.check import vendor_day_problems
    from tools.places.people import SELLS_ALL_BUT_LIST, TRADE
    assert TRADE["trader-general"][1] in SELLS_ALL_BUT_LIST and TRADE["fence"][1] in SELLS_ALL_BUT_LIST
    assert TRADE["trader-blacksmith"][1] not in SELLS_ALL_BUT_LIST
    dump = {"factions": [{"fk": "v", "edid": "V", "vendor": True, "plvd": {"cell": "c"}, "vendor_hours": [8, 20],
                          "list": "Skyrim.esm:06CB48", "not_sell_buy": False}],
            "packages": [{"fk": "w", "hour": 8, "minutes": 720, "location": "m"}],
            "refs": [{"fk": "m", "space": "Shop"}], "cells": [{"fk": "c", "space": "Shop"}]}
    npc = {"faction_keys": ["v"], "packages": ["w"]}
    assert "empty" in vendor_day_problems(dump, [npc])[0]
    dump["factions"][0]["not_sell_buy"] = True
    assert not vendor_day_problems(dump, [npc])


def test_a_market_hall_of_several_sellers_has_no_owner():
    from tools.places.check import market_owner_problems
    dump = {"cells": [{"fk": "c", "space": "Cave", "owner": "v1", "public": True}, {"fk": "s", "space": "Shop", "owner": "v3"}],
            "factions": [{"fk": "v1", "edid": "A", "vendor": True, "plvd": {"cell": "c"}},
                         {"fk": "v2", "edid": "B", "vendor": True, "plvd": {"cell": "c"}},
                         {"fk": "v3", "edid": "C", "vendor": True, "plvd": {"cell": "s"}}]}
    bad = market_owner_problems(dump)
    assert len(bad) == 1 and "Cave" in bad[0]
    dump["cells"][0]["owner"] = "hall"   # the hall's own faction
    assert not market_owner_problems(dump)
    dump["cells"][0]["public"] = False
    assert "not public" in market_owner_problems(dump)[0]


def test_every_trader_buys_stolen_goods():
    """Skyrim's fences differ from its other traders only in VENV's Only Buys Stolen Items byte; every trader of ours
    carries it (owner, #128 item 29: "normal traders don't have the setting that prevents you")."""
    from tools.places.check import vendor_day_problems
    dump = {"factions": [{"fk": "v", "edid": "V", "vendor": True, "plvd": {"cell": "c"}, "vendor_hours": [8, 20],
                          "buys_stolen": False}],
            "packages": [{"fk": "w", "hour": 8, "minutes": 720, "location": "m"}],
            "refs": [{"fk": "m", "space": "Shop"}], "cells": [{"fk": "c", "space": "Shop"}]}
    npc = {"faction_keys": ["v"], "packages": ["w"]}
    assert "stolen" in vendor_day_problems(dump, [npc])[0]
    dump["factions"][0]["buys_stolen"] = True
    assert not vendor_day_problems(dump, [npc])
