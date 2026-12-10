"""Every stall is someone's (tools/places/draft/stalls.py): a stall with no service-giver at it by day fails, and so
does a kept stall with nothing on it; a kept stall with goods passes."""
from tools.places.draft import stalls

BASES = {"stall": {"edid": "01Market1", "model": "architecture/market stand/marketstand01.nif", "type": "STAT"},
         "bread": {"edid": "FoodBread01A", "type": "ALCH"}}
STALL = {"id": "p.STALL", "base": "stall", "pos": [0.0, 0.0, 0.0]}
SELLER = {"id": "p.S", "name": "Seller", "services": [{"kind": "trader-general"}],
          "routine": [{"start": 8, "hours": 10, "kind": "work", "at": {"space": "exterior", "ref": "p.STALL", "radius": 128}}]}
IDLE = {"id": "p.I", "name": "Idle", "services": [],
        "routine": [{"start": 8, "hours": 10, "kind": "work", "at": {"space": "exterior", "pos": [0.0, 50.0]}}]}


def test_a_stall_is_kept_and_stocked():
    goods = {"id": "p.G", "base": "bread", "pos": [10.0, 80.0, 100.0]}
    sign = {"id": "p.SIGNSTALL", "base": "x", "pos": [120.0, -140.0, 200.0]}
    assert stalls.faults({"exterior": [STALL, goods, sign]}, BASES, [SELLER]) == []
    assert "no trade sign" in stalls.faults({"exterior": [STALL, goods]}, BASES, [SELLER])[0]
    assert "bare" in stalls.faults({"exterior": [STALL, sign]}, BASES, [SELLER])[0]
    assert "no one keeps it" in stalls.faults({"exterior": [STALL, goods]}, BASES, [IDLE])[0]


def test_a_prop_on_show_counts_as_goods():
    bases = {**BASES, "book": {"edid": "HighPolyBasicBook07", "type": "STAT", "kind": "clutter"}}
    prop = {"id": "p.B", "base": "book", "pos": [0.0, 60.0, 76.0]}
    sign = {"id": "p.SIGNSTALL", "base": "x", "pos": [120.0, -140.0, 200.0]}
    assert stalls.faults({"exterior": [STALL, prop, sign]}, bases, [SELLER]) == []


def test_a_keeper_keeps_the_stall_all_its_hours():
    goods = {"id": "p.G", "base": "bread", "pos": [10.0, 80.0, 100.0]}
    sign = {"id": "p.SIGNSTALL", "base": "x", "pos": [120.0, -140.0, 200.0]}
    at = {"space": "exterior", "ref": "p.STALL", "radius": 128}
    split = dict(SELLER, routine=[{"start": 8, "hours": 2, "kind": "work", "at": at},
                                  {"start": 10, "hours": 1, "kind": "wander", "at": {"space": "exterior", "pos": [20000.0, 0.0]},
                                   "why": "the town scene plays here"},
                                  {"start": 11, "hours": 7, "kind": "work", "at": at}])
    bad = stalls.faults({"exterior": [STALL, goods, sign]}, BASES, [split])
    assert len(bad) == 1 and "leaves it at 10:00" in bad[0]
