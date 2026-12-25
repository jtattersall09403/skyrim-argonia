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
    meal = dict(split, routine=[split["routine"][0], {"start": 10, "hours": 1, "kind": "eat", "at": at}, split["routine"][2]])
    assert stalls.faults({"exterior": [STALL, goods, sign]}, BASES, [meal]) == []      # eaten at the stall


def test_a_kit_citys_stall_takes_no_sign_of_ours():
    ours = {**BASES, "stall": {**BASES["stall"], "edid": "ArgoniaMarketStall"}}
    goods = {"id": "p.G", "base": "bread", "pos": [10.0, 80.0, 100.0]}
    wall = {"id": "p.W", "base": "x", "pos": [900.0, 0.0, 0.0], "kit": {"id": "gideon/1", "section": "Curtain"}}
    assert "no trade sign" in stalls.faults({"exterior": [STALL, goods]}, ours, [SELLER])[0]
    assert stalls.faults({"exterior": [STALL, goods, wall]}, ours, [SELLER]) == []


def test_a_keepers_marker_facing_a_wall_fails(monkeypatch):
    import numpy as np
    wall = np.array([[[30, -100, 0], [30, 100, 0], [30, 100, 300]], [[30, -100, 0], [30, 100, 300], [30, -100, 300]]], float)
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: wall if m == "wall.nif" else None)
    bases = {"marker": {"edid": "CounterLeanMarker", "type": "FURN"}, "wall": {"edid": "Wall", "model": "wall.nif", "type": "STAT"}}
    seller = {"id": "p.S", "name": "Seller", "services": [{"kind": "trader-general"}],
              "routine": [{"start": 8, "hours": 12, "kind": "work", "at": {"space": "R", "ref": "p.KEEP"}}]}
    into = {"id": "p.KEEP", "base": "marker", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 1.5708]}      # facing +x, the wall
    wallrow = {"id": "p.WALL", "base": "wall", "kind": "static", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0}
    assert "faces p.WALL" in stalls.facing_faults({"R": [into, wallrow]}, bases, [seller])[0]
    out = dict(into, rot=[0, 0, -1.5708])                                                            # facing the room
    # with no counter before it, a counter lean marker leans the keeper over nothing into a buyer's face (F115)
    assert "no counter within 40" in stalls.facing_faults({"R": [out, wallrow]}, bases, [seller])[0]
    counter = {"id": "p.COUNTER", "base": "wall", "kind": "static", "pos": [-55.0, 0.0, -230.0], "rot": [0, 0, 0],
               "scale": 1.0}                                         # the wall's top 70 high, 25 in front of the marker
    assert stalls.facing_faults({"R": [out, wallrow, counter]}, bases, [seller]) == []


def test_a_seller_stands_behind_a_stall_that_looks_at_its_buyers(monkeypatch):
    """Gideon F023: the fish seller stood in the street, her stall's front to a house wall."""
    import numpy as np
    wall = np.array([[[-500, 0, 0], [500, 0, 0], [500, 0, 400]], [[-500, 0, 0], [500, 0, 400], [-500, 0, 400]]], float)
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: wall if m == "wall.nif" else None)
    bases = {"ArgoniaOwn.esp:1": {"model": "Argonia/Townware/MarketStallRed.nif", "bounds": [[-92, -68, -1], [92, 70, 195]], "type": "STAT"},
             "wall": {"model": "wall.nif", "type": "STAT"}}
    stall = {"id": "p.STALL", "base": "ArgoniaOwn.esp:1", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0]}
    def faults(pos, radius=48, wall_y=5000.0):
        folk = [dict(SELLER, routine=[{"start": 8, "hours": 10, "kind": "work", "at": {"space": "exterior", "pos": pos, "radius": radius}}])]
        house = {"id": "p.HOUSE", "base": "wall", "pos": [0.0, wall_y, 0.0], "rot": [0, 0, 0], "scale": 1.0}
        return stalls.post_faults({"exterior": [stall, house]}, bases, folk)
    assert faults([0.0, 45.0, 0.0]) == []
    assert "ring of 256" in faults([0.0, 45.0, 0.0], 256)[0]
    assert "before" in faults([0.0, -100.0, 0.0])[0]
    assert "not behind its counter" in faults([370.0, 45.0, 0.0])[0]
    assert "looks into a wall 60" in faults([0.0, 45.0, 0.0], wall_y=-130.0)[0]
