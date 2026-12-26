"""tools/places/check.py: a small synthetic place passes every check, and one broken fixture per check fails it.

The fixture is made here (no game data): one exterior cell with flat ground at z 800, a hut, a door paired with an
interior door, one person with an owned bed and two stops, one navmesh per space, a cleared plant, a path."""
import base64
import copy
import json
import math
from types import SimpleNamespace
import sys
from pathlib import Path

import numpy as np
import pytest

from tools.navmesh import nvnm
from tools.places import check as C

sys.path.insert(0, str(Path(__file__).parent))
import stock_fixture as SF  # noqa: E402

W = "ArgoniaNewWorld.esm"
P = "ArgoniaNWPlaces.esp"
CELL = (0, 0)
FLAT = 100  # steps (800 units)


def k(n, f=P):
    return f"{f}:{n:06X}"


def nav(fk, space, cell, x0, y0, x1, y1, z, doors=()):
    verts = np.array([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], np.float32)
    tris = np.zeros(2, nvnm.TRI)
    tris[0] = ((0, 1, 2), (-1, -1, 1), nvnm.FOUND, 0)
    tris[1] = ((0, 2, 3), (0, -1, -1), nvnm.FOUND, 0)
    n = nvnm.Nvnm(1 if space == "exterior" else 0, cell, None if space == "exterior" else 1, verts, tris)
    n.doors = np.array([(t, nvnm.PATHING_DOOR, 0) for t, _ in doors], nvnm.DOOR_TRI) if doors else np.zeros(0, nvnm.DOOR_TRI)
    out = C.Nav(fk, space, cell, n, lambda r: "")
    out.doors = list(doors)
    return out


def land_cell(x, y, steps=FLAT):
    d = np.zeros((33, 33), np.int8)
    return {"x": x, "y": y, "fk": k(0x100, W), "land": k(0x101, W), "offset": float(steps),
            "deltas": base64.b64encode(d.tobytes()).decode(), "refs": [
                {"fk": k(0x500, W), "base": k(0x10, W), "base_type": "TREE", "pos": [3000.0, 3000.0, 800.0], "flags": 0},
                {"fk": k(0x501, W), "base": k(0x10, W), "base_type": "TREE", "pos": [1000.0, 3500.0, 800.0], "flags": 0}]}


def ctx():
    hut = {"fk": k(1), "id": "t.hut", "kind": "building", "space": "exterior", "pos": [2000.0, 2000.0, 800.0], "rot": [0, 0, 0],
           "seat": {"mode": "ground", "dz": 0}}
    door = {"fk": k(2), "id": "t.door", "kind": "door", "space": "exterior", "pos": [2000.0, 1700.0, 800.0], "rot": [0, 0, 0],
            "seat": {"mode": "ground", "dz": 0}}
    idoor = {"fk": k(3), "id": "t.idoor", "kind": "door", "space": "house", "pos": [100.0, 0.0, 0.0], "rot": [0, 0, 0], "src": "X.esm:000001"}
    bed = {"fk": k(4), "id": "t.bed", "kind": "furniture", "space": "house", "pos": [300.0, 300.0, 0.0], "rot": [0, 0, 0]}
    work = {"fk": k(5), "id": "t.work", "kind": "marker", "space": "exterior", "pos": [2500.0, 1500.0, 800.0], "rot": [0, 0, 0],
            "seat": {"mode": "ground", "dz": 0}}
    rent = {"fk": k(6), "id": "t.rentbed", "kind": "furniture", "space": "house", "pos": [300.0, 500.0, 0.0], "rot": [0, 0, 0]}
    plan = {"refs": [hut, door, idoor, bed, work, rent], "cells": [{"x": 0, "y": 0, "cell": k(0x100, W)}],
            "clear": [{"fk": k(0x500, W), "base": k(0x10, W), "pos": [3000.0, 3000.0, 800.0], "cell": [0, 0]}],
            "people": {"npcs": [{"fk": k(10), "id": "t.person", "from": "Src.esp:000001"}], "actors": [{"fk": k(11)}], "markers": []}}

    def dref(r, **kw):
        d = {"fk": r["fk"], "base": k(0x20, "Skyrim.esm"), "base_type": "STAT", "base_edid": "SwampHut", "model": "meshes/x/hut.nif",
             "pos": r["pos"], "rot": r["rot"], "scale": 1.0, "flags": 0, "space": "exterior" if r["space"] == "exterior" else "house",
             "bounds": [-50, -50, 0, 50, 50, 100]}
        d.update(kw)
        return d
    dump = {"masters": ["Skyrim.esm", W], "unresolved": [], "levelled": [],
            "refs": [dref(hut, bounds=[-200, -200, 0, 200, 200, 400]),
                     dref(door, base_type="DOOR", base_edid="SwampDoor", persistent=True, bounds=[-40, -5, 0, 40, 5, 200],
                          door={"to_ref": k(3), "to_pos": [200.0, 0.0, 0.0], "to_rot": [0, 0, 0]}),
                     dref(idoor, base_type="DOOR", base_edid="SwampDoor", persistent=True, bounds=[-40, -5, 0, 40, 5, 200],
                          door={"to_ref": k(2), "to_pos": [2000.0, 1500.0, 800.0], "to_rot": [0, 0, 0]}),
                     dref(bed, base_type="FURN", base_edid="Bed", owner=k(10), bounds=[-50, -100, 0, 50, 100, 60]),
                     dref(work, base_type="STAT", base_edid="XMarkerHeading", bounds=None),
                     dref({"fk": k(6), "pos": [300.0, 500.0, 0.0], "rot": [0, 0, 0], "space": "house"}, base_type="FURN", base_edid="Bed",
                          owner=k(31), bounds=[-50, -100, 0, 50, 100, 60])],
            "overrides": [{"fk": k(0x500, W), "flags": 0x800}],
            "land": [], "actors": [{"fk": k(11), "base": k(10)}], "cells": [],
            "rent_voices": ["Skyrim.esm:013AEE", "Skyrim.esm:013AEF"],
            "rent_offer": [{"fn": "GetInFaction", "run_on": "Subject", "op": "EqualTo", "value": 1.0, "faction": "Skyrim.esm:09CC97"},
                           {"fn": "GetActorValue", "run_on": "Subject", "op": "EqualTo", "value": 0.0, "actor_value": "Variable09"},
                           {"fn": "GetItemCount", "run_on": "Target", "op": "GreaterThanOrEqualTo", "value": "Skyrim.esm:09CC98", "item": "Skyrim.esm:00000F"}],
            "npcs": [{"fk": k(10), "packages": [k(20), k(21)], "factions": ["ANP_t_CrimeFaction", "ANP_t_vendor", "ANP_ServiceTalkBarterFaction", "JobInnkeeperFaction", "JobRentRoomFaction"],
                      "faction_keys": [k(30), k(31), "ArgoniaNWPlaces.esp:000F00", "Skyrim.esm:05091B", "Skyrim.esm:09CC97"], "class": "",
                      "faction_ranks": [{"faction": "Skyrim.esm:09CC97", "rank": -1}, {"faction": "Skyrim.esm:05091B", "rank": 0},
                                        {"faction": "ArgoniaNWPlaces.esp:000F00", "rank": 0}],
                      "voice": "Skyrim.esm:013AEE",
                      "scripts": [{"name": "RentRoomScript", "props": [{"name": "Bed", "type": "object", "value": k(6)},
                                                                      {"name": "WI", "type": "object", "value": "Skyrim.esm:035D64"}]}]}],
            "packages": [{"fk": k(20), "edid": "sleep", "location": k(4)},
                         {"fk": k(21), "edid": "work", "location": k(5), "hour": 8, "minutes": 720}],
            "factions": [{"fk": k(30), "vendor": False}, {"fk": k(31), "vendor": True, "chest": k(40), "plvd": {"ref": k(5)},
                                                          "vendor_hours": [8, 20]}], "classes": [],
            "topics": [{"fk": "ArgoniaNWPlaces.esp:000F03", "edid": "ANP_ServiceTalkOfferServicesTopic",
                        "infos": [{"conditions": [{"fn": "GetInFaction"}, {"fn": "GetOffersServicesNow"}]}]}]}
    navs = {k(0x600, W): nav(k(0x600, W), "exterior", (0, 0), 1000, 1000, 3500, 3500, 800, doors=[(0, k(2))]),
            k(50): nav(k(50), "house", None, -200, -200, 600, 600, 0, doors=[(0, k(3))])}
    return {"place_id": "t", "faces_resolver": SimpleNamespace(ident=lambda p: "held"), "faces_full_head": lambda key: False,
            "plan": plan, "dump": dump, "facts": {"cells": [land_cell(0, 0)]}, "navs": navs,
            "gives": [{"give_kind_id": "trader-general", "detail": "trader"}, {"give_kind_id": "inn-room", "detail": "a room"}],
            "land_rows": [], "paths": [{"id": "t.path", "points": [[2000.0, 1600.0], [2600.0, 1200.0]], "width": 200}]}


def test_the_good_fixture_passes_every_check():
    res = C.run(ctx())
    assert not any(res.values()), res


def with_links(c, door_link=True, room_location=True):
    """The fixture as a dump that reads door links and room locations: each door names its own side's navmesh."""
    d = c["dump"]
    c["plan"]["interiors"] = [{"fk": k(70), "space": "house"}]
    d["cells"] = [{"fk": k(0x100, W), "edid": None, "space": "exterior", "grid": [0, 0], "override": True, "navm": [k(0x600, W)],
                   "location": k(0x700, W)},
                  {"fk": k(70), "edid": "house", "space": "house", "grid": None, "override": False, "navm": [k(50)],
                   "location": k(0x700, W) if room_location else None}]
    for r in d["refs"]:
        if r.get("door") and door_link:
            r["door"]["navlink"] = [k(0x600, W) if r["space"] == "exterior" else k(50), 0]
    return c


def test_door_links_and_room_locations_pass_when_written():
    assert C.check_doors(with_links(ctx())) == []


def test_a_door_without_its_navmesh_link_fails():
    bad = C.check_doors(with_links(ctx(), door_link=False))
    assert len(bad) == 2 and all("no navmesh door link" in b for b in bad)


def test_a_room_without_a_location_fails():
    bad = C.check_doors(with_links(ctx(), room_location=False))
    assert bad == ["room house: no location (no door from the ground leads to it)"]


def test_another_places_room_and_a_teleport_marker_are_not_charged():
    c = with_links(ctx(), room_location=False)
    c["plan"]["interiors"] = []                       # the room without a location is not this place's
    for r in c["dump"]["refs"]:
        if r.get("door"):
            r["base_edid"] = "PrisonMarker"           # a jail's teleport marker (a door record that is no door)
            r["door"].pop("navlink", None)
    assert C.check_doors(c) == []


def test_an_interior_door_linked_to_another_space_fails():
    c = with_links(ctx())
    next(r for r in c["dump"]["refs"] if r["fk"] == k(3))["door"]["navlink"] = [k(0x600, W), 0]
    assert any("no navmesh of its own space" in b for b in C.check_doors(c))


def with_jail(c):
    """The fixture's town with a jail as vanilla's holds have one: the crime faction names the exterior prison marker
    (JAIL, WAIT) and two evidence chests in the house (STOL, PLCN); the markers' teleports lead to each other."""
    d, p = c["dump"], c["plan"]
    crime = k(30)
    jail = {"exterior": k(60), "marker": k(61), "stolen": k(62), "inventory": k(63), "space": "house"}
    p["people"]["crime_faction"] = {"fk": crime, "edid": "ANP_t_CrimeFaction", "jail": jail}
    rows = [{"fk": k(60), "id": "t.release", "kind": "marker", "space": "exterior", "pos": [2000.0, 1500.0, 800.0],
             "rot": [0, 0, 0], "seat": {"mode": "free"}},
            {"fk": k(61), "id": "t.jailmarker", "kind": "marker", "space": "house", "pos": [100.0, 100.0, 0.0], "rot": [0, 0, 0]},
            {"fk": k(62), "id": "t.stolen", "kind": "container", "space": "house", "pos": [0.0, 300.0, 0.0], "rot": [0, 0, 0]},
            {"fk": k(63), "id": "t.inventory", "kind": "container", "space": "house", "pos": [0.0, 400.0, 0.0], "rot": [0, 0, 0]}]
    p["refs"] += rows
    base = {"base": "Skyrim.esm:000004", "base_type": "DOOR", "base_edid": "PrisonMarker", "model": None, "rot": [0, 0, 0],
            "scale": 1.0, "flags": 0x400, "persistent": True, "bounds": None}
    d["refs"] += [{**base, "fk": k(60), "pos": rows[0]["pos"], "space": "exterior",
                   "door": {"to_ref": k(61), "to_pos": [100.0, 100.0, 0.0], "to_rot": [0, 0, 0]}},
                  {**base, "fk": k(61), "pos": rows[1]["pos"], "space": "house",
                   "door": {"to_ref": k(60), "to_pos": [2000.0, 1500.0, 800.0], "to_rot": [0, 0, 0]}},
                  {"fk": k(62), "base": "Skyrim.esm:0267E7", "base_type": "CONT", "pos": rows[2]["pos"], "rot": [0, 0, 0], "scale": 1.0,
                   "flags": 0x400, "space": "house", "owner": crime, "contents": [], "respawns": False, "bounds": None},
                  {"fk": k(63), "base": "Skyrim.esm:108D36", "base_type": "CONT", "pos": rows[3]["pos"], "rot": [0, 0, 0], "scale": 1.0,
                   "flags": 0x400, "space": "house", "owner": crime, "contents": [], "respawns": False, "bounds": None}]
    f = next(x for x in d["factions"] if x["fk"] == crime)
    f.update({"jail": k(60), "wait": k(60), "stolen": k(62), "inventory": k(63), "arrest": True,
              "flag_names": "TrackCrime, CrimeGoldUseDefaults, CanBeOwner"})
    return c


def test_a_jail_as_vanilla_passes_and_a_place_without_one_fines_only():
    res = C.run(with_jail(ctx()))
    assert not any(res.values()), res
    C.run(ctx())
    assert any("fines only" in n for n in C.NOTES) is False  # a place with no crime faction says nothing
    c = ctx()
    c["plan"]["people"]["crime_faction"] = {"fk": k(30), "edid": "ANP_t_CrimeFaction"}
    assert not C.run(c)["jail"] and any("fines only" in n for n in C.NOTES)
    c["dump"]["npcs"][0]["faction_keys"].append("Skyrim.esm:02BE3B")  # a jail-less town's guard offering "go to jail"
    c["plan"]["people"]["npcs"][0]["role"] = "guard"
    assert C.check_jail(c)


@pytest.mark.parametrize("what", ["unset", "off_mesh", "release", "chest", "guard"])
def test_a_broken_jail_fails(what):
    c = with_jail(ctx())
    d = c["dump"]
    if what == "unset":
        next(x for x in d["factions"] if x["fk"] == k(30))["stolen"] = ""
    elif what == "off_mesh":
        next(x for x in d["refs"] if x["fk"] == k(61))["pos"] = [5000.0, 5000.0, 0.0]
    elif what == "release":
        next(x for x in d["refs"] if x["fk"] == k(61))["door"]["to_pos"] = [9000.0, 9000.0, 800.0]
    elif what == "chest":
        next(x for x in d["refs"] if x["fk"] == k(62))["respawns"] = True
    elif what == "guard":
        c["plan"]["people"]["npcs"][0]["role"] = "guard"
    assert C.check_jail(c), what


def with_owing(c):
    """The fixture's town keeping native law: the crime faction names the return spot's prison marker (JAIL, WAIT)
    and the stolen goods chest under the ground (STOL); the return and work markers lead to each other outside; the
    worker's mat by the work spot; the Owing's line first in vanilla's go-to-jail topic."""
    from tools.places.people import OUR_GO_TO_JAIL as GO_TO_JAIL, OWING_PROMPT
    d, p = c["dump"], c["plan"]
    crime = k(30)
    owing = {"topic": GO_TO_JAIL, "info": k(0x80), "prompt": OWING_PROMPT}
    jail = {"exterior": k(60), "wait": k(60), "marker": k(61), "stolen": k(62), "bed": k(64), "space": "exterior", "owing": owing}
    p["people"]["crime_faction"] = {"fk": crime, "edid": "ANP_t_CrimeFaction", "law": "native", "jail": jail}
    pos = {60: [2050.0, 1520.0, 800.0], 61: [2000.0, 1500.0, 800.0], 62: [2050.0, 1520.0, 800.0], 64: [2000.0, 1650.0, 800.0]}
    p["refs"] += [{"fk": k(n), "id": f"t.owing{n}", "kind": kind, "space": "exterior", "pos": pos[n], "rot": [0, 0, 0],
                   "seat": {"mode": "free"}} for n, kind in ((60, "marker"), (61, "marker"), (62, "container"), (64, "furniture"))]
    base = {"base": "Skyrim.esm:000004", "base_type": "DOOR", "base_edid": "PrisonMarker", "model": None, "rot": [0, 0, 0],
            "scale": 1.0, "flags": 0x400, "persistent": True, "bounds": None, "space": "exterior"}
    d["refs"] += [{**base, "fk": k(60), "pos": pos[60], "door": {"to_ref": k(61), "to_pos": pos[61], "to_rot": [0, 0, 0]}},
                  {**base, "fk": k(61), "pos": pos[61], "door": {"to_ref": k(60), "to_pos": pos[60], "to_rot": [0, 0, 0]}},
                  {"fk": k(62), "base": "Skyrim.esm:0267E7", "base_type": "CONT", "pos": pos[62], "rot": [0, 0, 0], "scale": 1.0,
                   "flags": 0x400, "space": "exterior", "owner": crime, "contents": [], "respawns": False, "bounds": None},
                  {"fk": k(64), "base": "Skyrim.esm:036ED3", "base_type": "FURN", "pos": pos[64], "rot": [0, 0, 0], "scale": 1.0,
                   "flags": 0x400, "space": "exterior", "bounds": None}]
    f = next(x for x in d["factions"] if x["fk"] == crime)
    f.update({"jail": k(60), "wait": k(60), "stolen": k(62), "inventory": "", "arrest": True,
              "flag_names": "TrackCrime, CrimeGoldUseDefaults, CanBeOwner"})
    info = {"fk": k(0x80), "prompt": OWING_PROMPT, "previous": "", "text": ["..."], "link_to": [],
            "conditions": [{"fn": "GetInFaction", "run_on": "Subject", "op": "EqualTo", "value": 1.0, "faction": crime}],
            "scripts": [{"name": "TIF__00020F99", "props": []}], "fragment": {"file": "TIF__00020F99", "on_end": "Fragment_0"}}
    d.setdefault("topics", []).append({"fk": GO_TO_JAIL, "edid": "DGCrimeGoToJail", "infos": [info]})
    # the resist line: the guards take no surrender
    from tools.places.people import OUR_RESIST as RESIST_TOPIC, RESIST_SCRIPT
    guards = k(31)
    jail["resist"] = {"topic": RESIST_TOPIC, "info": k(0x81), "script": RESIST_SCRIPT, "guards": guards}
    rinfo = {"fk": k(0x81), "prompt": "", "previous": "", "text": ["..."], "link_to": [],
             "conditions": [{"fn": "GetInFaction", "run_on": "Subject", "op": "EqualTo", "value": 1.0, "faction": crime}],
             "scripts": [{"name": RESIST_SCRIPT, "props": [{"name": "Guards", "value": guards}]}],
             "fragment": {"file": RESIST_SCRIPT, "on_begin": "Fragment_0", "on_end": None}}
    d["topics"].append({"fk": RESIST_TOPIC, "edid": "DGCrimeResistArrest", "infos": [rinfo]})
    return c


def test_native_laws_owing_as_built_passes():
    res = C.run(with_owing(ctx()))
    assert not res["jail"], res["jail"]


@pytest.mark.parametrize("what", ["missing", "inventory", "buried", "line", "late", "anyone", "fragment", "mat"])
def test_a_broken_owing_fails(what):
    c = with_owing(ctx())
    d = c["dump"]
    info = d["topics"][-2]["infos"][0]
    if what == "missing":
        c["plan"]["people"]["crime_faction"]["jail"] = None
    elif what == "inventory":
        next(x for x in d["factions"] if x["fk"] == k(30))["inventory"] = k(62)
    elif what == "buried":   # the chest stands in the law-keeper's room or by their tent, never under the ground
        next(x for x in d["refs"] if x["fk"] == k(62))["pos"] = [2050.0, 1520.0, -1248.0]
    elif what == "line":
        d["topics"][-2]["infos"] = []
    elif what == "late":
        info["previous"] = "Skyrim.esm:0267E1"
    elif what == "anyone":
        info["conditions"] = []
    elif what == "fragment":
        info["fragment"] = {"file": "TIF__000267E1"}
    elif what == "mat":
        next(x for x in d["refs"] if x["fk"] == k(64))["pos"] = [2600.0, 1500.0, 800.0]
    assert C.check_jail(c), what


@pytest.mark.parametrize("what", ["missing", "late", "anyone", "fragment", "guards"])
def test_a_native_resist_that_takes_a_surrender_fails(what):
    c = with_owing(ctx())
    rinfo = c["dump"]["topics"][-1]["infos"][0]
    if what == "missing":
        c["dump"]["topics"][-1]["infos"] = []
    elif what == "late":
        rinfo["previous"] = "Skyrim.esm:0267E2"
    elif what == "anyone":
        rinfo["conditions"] = []
    elif what == "fragment":
        rinfo["fragment"] = {"file": "TIF__000267E2", "on_begin": "Fragment_0"}
    elif what == "guards":
        rinfo["scripts"][0]["props"] = []
    probs = C.check_jail(c)
    assert any("resist" in p for p in probs), (what, probs)


@pytest.mark.parametrize("what", ["ours", "stock", "voice", "none", "foreign", "apart"])
def test_a_guard_hears_only_our_arrest_talk(what):
    """A native law's guard is in IsGuardFaction and our native guard talk faction; one in Skyrim's GuardDialogueFaction
    ("by order of the Jarl") or of a GuardVoiceTypes voice (the Jarl, an arrow in the knee) fails, as one in no talk
    faction or the other law's does, and one outside the place's own guard faction ("apart")."""
    from tools.places.people import GUARD_TALK
    c = with_owing(ctx())
    c["place_id"] = "t"
    c["plan"]["people"]["factions"] = [{"fk": k(90), "edid": "ANP_t_GuardFaction", "name": "t guard"}]
    c["plan"]["people"]["npcs"][0]["role"] = "guard"
    got = c["dump"]["npcs"][0]
    got["faction_keys"] += [] if what == "apart" else [k(90)]
    got["faction_keys"] += {"ours": [C.IS_GUARD_FACTION, GUARD_TALK["native"]],
                            "stock": [C.IS_GUARD_FACTION, GUARD_TALK["native"], C.STOCK_GUARD_FACTION],
                            "voice": [C.IS_GUARD_FACTION, GUARD_TALK["native"]],
                            "none": [C.IS_GUARD_FACTION], "foreign": [C.IS_GUARD_FACTION, GUARD_TALK["foreign"]],
                            "apart": [C.IS_GUARD_FACTION, GUARD_TALK["native"]]}[what]
    if what == "voice":
        got["voice_edid"] = "MaleGuard"
    probs = C.guard_talk_problems(c, "native")
    assert (probs == []) == (what == "ours"), (what, probs)


def test_guards_of_a_place_whose_law_was_never_built_fail(monkeypatch):
    """A crime faction that carries no law at all, with guards, where the database gives the place one: the jail stage
    has not run. Where the database says no one keeps law, nothing is owed."""
    from tools.places.draft import jail
    c = ctx()
    c["plan"]["people"]["crime_faction"] = {"fk": k(30), "edid": "ANP_t_CrimeFaction"}
    c["plan"]["people"]["npcs"][0]["role"] = "guard"
    monkeypatch.setattr(jail, "law", lambda pid: ("native", "Argonian law"))
    assert any("draft jail" in p for p in C.check_jail(c))
    monkeypatch.setattr(jail, "law", lambda pid: ("none", "no one keeps law"))
    assert C.check_jail(c) == []


def test_a_foreign_law_keeps_vanillas_yield():
    """A foreign law's faction carries no resist line of ours: one there fails."""
    c = with_owing(ctx())
    assert C.resist_problems(c, c["plan"]["people"]["crime_faction"], {}, native=False) != []
    c["dump"]["topics"][-1]["infos"] = []
    assert C.resist_problems(c, c["plan"]["people"]["crime_faction"], {}, native=False) == []


def with_primitives(c, built=True, why="a trigger of the source's quest"):
    """A collision marker outside built with its source's box; a trigger in the copied house dropped with its reason."""
    box = {"type": "Box", "bounds": [100.0, 8.0, 200.0], "color": [255, 255, 0], "unknown": 0.0}
    c["plan"]["refs"].append({"fk": k(70), "id": "t.wall", "kind": "marker", "space": "exterior", "src": "X.esm:000070",
                              "pos": [1500.0, 3000.0, 800.0], "rot": [0, 0, 0], "seat": {"mode": "free"}})
    c["dump"]["refs"].append({"fk": k(70), "base": "Skyrim.esm:000021", "base_type": "STAT", "pos": [1500.0, 3000.0, 800.0],
                              "rot": [0, 0, 0], "scale": 1.0, "flags": 0, "space": "exterior", "bounds": None,
                              **({"primitive": box} if built else {})})
    c["plan"]["interiors"] = [{"space": "house", "copy_of": "x/house"}]
    trig = {"id": "X.esm:000071", "primitive": {**box, "color": [204, 76, 51]}}
    c["primitive_inputs"] = ({"exterior": [{"id": "X.esm:000070", "primitive": box}], "house": [trig]},
                             [{"src": "X.esm:000070", "space": "exterior", "status": "placed", "as": "t.wall"},
                              {"src": "X.esm:000071", "space": "house", "copy": "house", "status": "dropped", "why": why}],
                             {"house": {"X.esm:000071"}})
    return c


def test_a_primitive_built_identical_or_dropped_with_its_reason_passes():
    c = with_primitives(ctx())
    assert not C.check_primitives(c) and c["primitives"] == {"written": 1, "dropped": 1}
    assert C.check_primitives(with_primitives(ctx(), built=False))
    assert C.check_primitives(with_primitives(ctx(), why=""))


def broken(name):
    c = copy.deepcopy(ctx())
    d, p = c["dump"], c["plan"]
    if name == "faces":
        p["people"]["npcs"].append({"fk": k(12), "id": "t.other", "from": "Src.esp:000001"})   # not in the built plugin
    elif name == "plugin":
        d["unresolved"].append(f"{k(1)} -> Gone.esp:000001 <IStaticGetter>")
    elif name == "seat":
        d["refs"][0]["pos"] = [2000.0, 2000.0, 900.0]
    elif name == "overlap":
        d["refs"][4]["pos"] = [2010.0, 2010.0, 800.0]
        p["refs"][4]["kind"] = "static"
    elif name == "doors":
        d["refs"][2]["door"]["to_ref"] = k(99)
    elif name == "people":
        d["refs"][3]["owner"] = ""
    elif name == "navmesh":
        n = c["navs"][k(50)]
        n.flags[1] |= 1
        n.links = [(0, k(0x600, W), 0)]
        n.edge[1][0] = 0
    elif name == "streets":
        c["paths"][0]["points"][1] = [3900.0, 1200.0]     # past the navmesh's edge
    elif name == "land":
        c["land_rows"] = [{"cell": [0, 0], "verts": [[5, 5, 64.0]]}]
    elif name == "clear":
        d["overrides"][0]["flags"] = 0
    elif name == "services":
        c["gives"].append({"give_kind_id": "trainer", "detail": "Expert Alchemy"})
    elif name == "nordic":
        d["refs"][0]["model"] = "meshes/architecture/whiterun/wrhouse01.nif"
        c["source_bases"] = set()
    elif name == "rulings":   # a place's rule bans built stone; the hut is drawn in stone
        c["rulings"] = [{"id": "no-stone", "words": "no stone", "source": "test",
                         "rule": {"ban": {"material": "built-stone"}}}]
        c["textures"] = lambda model, key=None: ["textures/architecture/farmhouse/stonewall01.dds"]
    elif name == "rooms":  # the house copies a source room whose lantern light was not built
        p["interiors"] = [{"space": "house", "copy": {"plugin": "X.esm"}, "copy_of": "x/house"}]
        c["room_refs"] = {"x/house": [{"id": "X.esm:000001", "kind": "door", "pos": [100.0, 0.0, 0.0]},
                                      {"id": "X.esm:000002", "kind": "light", "pos": [0.0, 0.0, 200.0]}]}
    elif name == "levelled":
        d["levelled"].append("ANP_t_person -> Skyrim.esm:09AF07 LItemMiscVendorArmor75")
    elif name == "stock":
        c["stock"] = SF.stock()
        c["stock"]["built"]["containers"][("house", "X.esm:000009")]["contents"].append((SF.DAGGER, 1))
    elif name == "promises":
        c["stock"] = SF.stock()
        c["stock"]["deliveries"][0]["status"] = "open"
    elif name == "jail":
        c = with_jail(c)
        next(x for x in c["dump"]["factions"] if x["fk"] == k(30))["jail"] = ""
    elif name == "primitives":
        c = with_primitives(c, built=False)
    elif name == "population":
        from tools.places import populations as P
        c["population_measure"] = P.Measure("x", P.RULES["outpost"], 8, 0, 0, 8.0)
    elif name == "wildlife":   # a place whose arrival has no calm animal within Skyrim's 78 m in the world's ecology
        import json
        import tempfile
        from pathlib import Path
        import atexit, shutil
        root = Path(tempfile.mkdtemp(prefix="pc-fixture-"))
        atexit.register(shutil.rmtree, root, True)
        (root / "places/camp").mkdir(parents=True)
        (root / "places/camp/arrival.json").write_text(json.dumps({"x": 0.0, "y": 0.0}))
        (root / "places/camp/approaches.json").write_text(json.dumps({"ways": []}))
        (root / "eco/ecology").mkdir(parents=True)
        (root / "eco/ecology/actors.json").write_text(json.dumps({"actors": [{"name": "calm", "hostile": False}]}))
        (root / "eco/ecology/cy+000.jsonl").write_text(json.dumps({"actor": "calm", "hostile": False, "x": 9000.0, "y": 0.0,
                                                                   "id": "approach/camp/0,0/x/0"}) + "\n")
        c["place_dir"], c["eco_plugin"] = root / "places/camp", root / "eco"
    elif name == "parity":
        next(r for r in c["dump"]["refs"] if r["fk"] == k(1))["flags"] = 0x800   # the hut hidden at the start
    elif name == "owners":   # the Sisei-Xul's banner hung by the door of a hut whose records name no owner
        import json
        import tempfile
        from pathlib import Path
        import atexit, shutil
        top = Path(tempfile.mkdtemp(prefix="pc-fixture-"))
        atexit.register(shutil.rmtree, top, True)
        pd = top / "places/banner-camp"
        for sid, nm in (("exterior", "Camp"), ("Hut", "A Hut")):
            (pd / "spaces" / sid).mkdir(parents=True)
            (pd / "spaces" / sid / "space.json").write_text(json.dumps({"name": nm}))
        (pd / "spaces/exterior/refs.jsonl").write_text(
            json.dumps({"id": "c.door", "base": "x", "kind": "door", "pos": [0, 0, 0], "door": {"to_space": "Hut"}}) + "\n"
            + json.dumps({"id": "c.banner", "base": "ArgoniaOwn.esp:00D015", "kind": "clutter", "pos": [200, 0, 0]}) + "\n")
        c["place_dir"] = pd
    elif name == "footing":   # a lean-to whose four posts stop 64 units over the land (tools/tests/test_places_footing.py)
        from tools.places import shape, xform
        from tools.tests.test_places_footing import mesh
        shape.register("test/leanto-check.nif", *mesh((0, 0, 200, 300, 120, 220), (0, 0, 0, 16, 16, 200),
                                                      (284, 0, 0, 300, 16, 200), (0, 104, 0, 16, 120, 200),
                                                      (284, 104, 0, 300, 120, 200)))
        lean = {"id": "t.leanto", "model": "test/leanto-check.nif", "m": xform.matrix([0, 0, 64], [0, 0, 0], 1.0),
                "lo": [0, 0, 0], "hi": [300, 120, 220], "resolved": True, "kind": "building", "edid": "leanto"}
        c["footing_scene"], c["ground_fn"] = ([lean], []), (lambda x, y: 0.0)
    elif name == "kitsigns":   # a kit-built place with no table of what its kit built
        import json
        import tempfile
        from pathlib import Path
        import atexit, shutil
        top = Path(tempfile.mkdtemp(prefix="pc-fixture-"))
        atexit.register(shutil.rmtree, top, True)
        pd = top / "places/kit-town"
        (pd / "spaces" / "exterior").mkdir(parents=True)
        (pd / "place.json").write_text(json.dumps({"kind": "kit"}))
        (pd / "spaces/exterior/refs.jsonl").write_text("")
        c["kitsigns_dir"] = pd
    elif name == "takeable":   # the hut's base made a chest of ours with no name: no prompt to open it
        r = next(r for r in c["dump"]["refs"] if r["fk"] == k(1))
        r.update(base="ArgoniaNWPlaces.esp:000999", base_type="CONT", base_name="")
    elif name == "foes":   # a foe of the plan with no base in the built plugin
        p["foes"] = {"faction": {"fk": k(80)}, "npcs": [{"fk": k(81), "id": "ghost", "level": 5}], "actors": []}
    return c


@pytest.mark.parametrize("name", list(C.CHECKS))
def test_each_check_can_fail(name):
    res = C.run(broken(name))
    assert res[name], f"{name} did not fail on its broken fixture"


def test_a_link_into_our_own_plugin_that_lacks_the_record_names_the_cause():
    c = ctx()
    c["dump"]["unresolved"].append(f"{k(1)} -> {C.B.PLUGIN}:0181F5 <IKeyGetter>")
    got = C.run(c)["plugin"]
    assert len(got) == 2 and "written by a build older than its shards' plans" in got[1]


def test_a_broken_link_of_a_neighbours_own_record_is_not_this_places(tmp_path):
    """Coldbrine's first landing went red for a bed and a room of Thorn's, whose owner Thorn's own rows left unwritten."""
    for place, ids in {"here": {"ref:A": 0x000001}, "there": {"ref:B": 0x08A153}}.items():
        (tmp_path / place).mkdir()
        (tmp_path / place / "formids.json").write_text(json.dumps(ids))
    P = C.B.PLUGIN
    mine, theirs, unknown = (f"{P}:{x} -> {P}:0892D4 <IOwnerGetter>" for x in ("000001", "08A153", "0AAAAA"))
    assert C.anothers_links([mine, theirs, unknown], "here", tmp_path) == [theirs]
    assert C.anothers_links([mine, theirs, unknown], "there", tmp_path) == [mine]


def test_a_link_to_a_record_of_the_wrong_kind_is_no_stale_plugin():
    """Giovesse, 2026-12-20: 38 refs placing a GRAS read as 'written by a build older than its plans'."""
    c = ctx()
    c["dump"]["unresolved"].append(f"{k(1)} -> {C.B.PLUGIN}:00131E <IPlaceableObjectGetter> is a Grass")
    got = C.run(c)["plugin"]
    assert len(got) == 2 and "wrong kind (Grass)" in got[1] and not any("older than" in g for g in got)


def test_a_cut_room_is_judged_by_the_part_inside_its_cut():
    """A room copied with a cut keeps only the source refs inside the cut's box: refs outside it are not missing."""
    c = broken("rooms")
    c["plan"]["interiors"][0]["cut"] = {"box": [-50, -50, 150, 50]}
    c["room_refs"]["x/house"][1]["pos"] = [0.0, 900.0, 200.0]          # the lantern lies outside the cut
    assert not C.run(c)["rooms"]
    c["plan"]["interiors"][0]["cut"] = {"box": [-50, -50, 150, 1000]}  # the lantern inside the cut, not built: fails
    assert C.run(c)["rooms"]


def test_a_plant_on_a_path_fails_clear():
    c = ctx()
    c["facts"]["cells"][0]["refs"][1]["pos"] = [2300.0, 1400.0, 800.0]
    assert C.run(c)["clear"]


def patrol_ctx(link_actor=True):
    """The person's work package patrols, the vanilla way: target = the actor's linked ref, a chain of two markers."""
    c = copy.deepcopy(ctx())
    d = c["dump"]
    m2 = {"fk": k(6), "base": k(0x21, "Skyrim.esm"), "base_type": "STAT", "base_edid": "XMarkerHeading", "model": None,
          "pos": [2600.0, 1600.0, 800.0], "rot": [0, 0, 0], "scale": 1.0, "flags": 0, "space": "exterior", "bounds": None,
          "linked": [{"ref": k(5), "keyword": ""}]}
    d["refs"][4]["linked"] = [{"ref": k(6), "keyword": ""}]
    d["refs"].append(m2)
    d["packages"][1] = {"fk": k(21), "edid": "patrol", "location": None, "target": None, "target_linked": True}
    if link_actor:
        d["actors"][0]["linked"] = [{"ref": k(5), "keyword": ""}]
    return c


def test_a_patrol_by_linked_ref_passes_and_fails_without_the_actor_link():
    assert not C.run(patrol_ctx())["people"]
    assert any("no linked ref" in x for x in C.run(patrol_ctx(link_actor=False))["people"])


@pytest.mark.parametrize("what", ["rank", "voice", "script", "bed", "wi", "job"])
def test_a_broken_rent_wiring_fails_services(what):
    c = copy.deepcopy(ctx())
    n = c["dump"]["npcs"][0]
    if what == "rank":
        n["faction_ranks"][0]["rank"] = 0
    elif what == "voice":
        n["voice"] = "Skyrim.esm:013AE6"
    elif what == "script":
        n["scripts"] = []
    elif what == "bed":
        next(r for r in c["dump"]["refs"] if r["fk"] == k(6))["owner"] = k(30)
    elif what == "wi":
        n["scripts"][0]["props"][1]["value"] = ""
    elif what == "job":
        n["faction_ranks"].pop(1)
    assert C.run(c)["services"], what


def test_rent_offer_conditions_are_decided_or_named():
    v = dict(C.rent_offer_verdicts(ctx()["dump"]["npcs"][0], ctx()["dump"]["rent_offer"]))
    assert [x.split(":")[0] for x in v.values()] == ["ok", "runtime", "runtime"]
    bare = {"fk": k(10), "faction_ranks": []}
    assert "FAIL" in C.rent_offer_verdicts(bare, ctx()["dump"]["rent_offer"])[0][1]


def shrine_ctx(what=None):
    """The good fixture plus a Hist shrine: a ref of ours on an activator of ours with TempleBlessingScript."""
    c = copy.deepcopy(ctx())
    row = {"fk": k(7), "id": "t.hist", "kind": "static", "space": "exterior", "pos": [2600.0, 2400.0, 800.0], "rot": [0, 0, 0],
           "seat": {"mode": "ground", "dz": 0}}
    c["plan"]["refs"].append(row)
    d = c["dump"]
    d["refs"].append({"fk": k(7), "base": k(0x60), "base_type": "ACTI", "base_edid": "ANP_t_Shrine_hist", "model": "meshes/x/hist.nif",
                      "pos": row["pos"], "rot": row["rot"], "scale": 1.0, "flags": 0, "space": "exterior", "bounds": [-50, -50, 0, 50, 50, 100]})
    props = [{"name": "TempleBlessing", "type": "object", "value": k(0x61)},
             {"name": "BlessingMessage", "type": "object", "value": k(0x62)},
             {"name": "AltarRemoveMsg", "type": "object", "value": "Skyrim.esm:10E4F9"}]
    d["activators"] = [{"fk": k(0x60), "edid": "ANP_t_Shrine_hist", "name": "Hist", "model": "meshes/x/hist.nif",
                        "scripts": [{"name": "TempleBlessingScript", "props": props}]}]
    d["spells"] = [{"fk": k(0x61), "edid": "ANP_t_Blessing", "name": "Blessing of the Hist", "type": "Spell", "cast": "FireAndForget", "target": "Self",
                    "effects": [{"mgef": k(0x63), "mgef_edid": "ANP_t_ResistDiseaseFFSelf", "actor_value": "ResistDisease", "magnitude": 10.0, "duration": 28800, "area": 0},
                                {"mgef": "Skyrim.esm:0FBFF5", "mgef_edid": "CureDiseaseEffect", "actor_value": "None", "magnitude": 25.0, "duration": 0, "area": 0}]}]
    d["messages"] = [{"fk": k(0x62), "edid": "ANP_t_BlessingMsg", "text": "You are blessed by the Hist."}]
    c["gives"].append({"give_kind_id": "shrine-blessing", "detail": "a blessing of the Hist"})
    if what == "no_ref":
        c["plan"]["refs"].pop()
        d["refs"].pop()
        d["activators"] = []
    elif what == "no_script":
        d["activators"][0]["scripts"] = []
    elif what == "wrong_spell":
        props[0]["value"] = "Skyrim.esm:0FB999"
    elif what == "wrong_effect":
        d["spells"][0]["effects"][0]["actor_value"] = "Block"
    elif what == "short":
        d["spells"][0]["effects"][0]["duration"] = 60
    elif what == "no_message":
        props[1]["value"] = ""
    elif what == "blank_message":
        d["messages"][0]["text"] = ""
    elif what == "no_remove":
        props[2]["value"] = ""
    return c


def test_a_shrine_with_the_vanilla_blessing_passes_services():
    assert not C.run(shrine_ctx())["services"]


@pytest.mark.parametrize("what", ["no_ref", "no_script", "wrong_spell", "wrong_effect", "short", "no_message", "blank_message", "no_remove"])
def test_a_broken_shrine_fails_services(what):
    got = C.run(shrine_ctx(what))["services"]
    assert any("shrine-blessing" in x for x in got), (what, got)
    if what == "no_ref":
        assert any("no shrine ref: the draft must add one" in x for x in got)


def test_the_blessing_is_what_the_record_names_and_a_race_clause_splits_it():
    from tools.places import build as B
    got = B.blessing_effects("the Hist's sap pool: a blessing of waterbreathing from the tree-minder, and for an "
                             "Argonian, who already breathes water, a blessing of resist poison")
    assert [(e["actor_value"], e["race_is"]) for e in got] == [("WaterBreathing", False), ("PoisonResist", True)]
    assert got[0]["race"] == "Skyrim.esm:013740"
    assert [e["actor_value"] for e in B.blessing_effects("cures disease and gives Resist Fire for eight hours")] == ["ResistFire"]
    assert [e["actor_value"] for e in B.blessing_effects("a blessing of the Hist")] == ["ResistDisease"]


def test_a_shrine_missing_the_records_blessing_or_its_race_fails_services():
    c = shrine_ctx()
    c["gives"][-1]["detail"] = "a blessing of waterbreathing, and for an Argonian, a blessing of resist poison"
    got = C.run(c)["services"]
    assert any("Waterbreathing effect" in x for x in got), got
    eff = c["dump"]["spells"][0]["effects"]
    eff[0].update(actor_value="WaterBreathing", races=[{"race": "Skyrim.esm:013740", "is": False}])
    eff.insert(1, {"mgef": k(0x64), "actor_value": "PoisonResist", "magnitude": 10.0, "duration": 28800, "area": 0,
                   "races": [{"race": "Skyrim.esm:013740", "is": True}]})
    assert not C.run(c)["services"]
    eff[1]["races"] = []
    assert any("Resist Poison is for Skyrim.esm:013740 alone" in x for x in C.run(c)["services"])


def boat_ctx(what=None):
    """The good fixture plus a boat stop: a boatman of ours in a boatman faction, the network's one route from the
    place to Truowa (20 gold), and his line to Truowa's arrival point."""
    c = copy.deepcopy(ctx())
    c["place_id"] = "t"
    d = c["dump"]
    boat_f = k(0x70)
    d["factions"].append({"fk": boat_f, "edid": "ANP_t_Boatman_boater", "vendor": False})
    d["npcs"][0]["faction_keys"].append(boat_f)
    d["npcs"][0]["factions"].append("ANP_t_Boatman_boater")
    marker, julo = k(0x67, W), k(0x68, W)
    d["world_markers"] = {marker: "ANW_MapMarker_truowa", julo: "ANW_MapMarker_julo", k(0x69, W): f"ANW_MapMarker_{c['place_id']}"}
    props = [{"name": "Destination", "value": marker}, {"name": "Fare", "value": 20}, {"name": "Gold001", "value": "Skyrim.esm:00000F"}]
    info = {"fk": k(0x72), "prompt": "Take me to Truowa (20 gold).", "text": ["Truowa, then."], "link_to": [],
            "conditions": [{"fn": "GetInFaction", "run_on": "Subject", "op": "EqualTo", "value": 1.0, "faction": boat_f},
                           {"fn": "GetGold", "run_on": "Target", "op": "GreaterThanOrEqualTo", "value": 20.0}],
            "scripts": [{"name": "TIF_ARG_BoatTravel", "props": props}], "fragment": {"file": "TIF_ARG_BoatTravel", "on_end": "Fragment_0"}}
    short = {"fk": k(0x76), "prompt": info["prompt"], "text": ["That is 20 gold, and you do not have it."], "link_to": [],
             "conditions": [info["conditions"][0]], "scripts": []}
    d["topics"] = d.get("topics", []) + [{"fk": k(0x71), "edid": "ANP_t_Boat_Truowa", "name": info["prompt"], "quest": k(0x73), "branch": k(0x74), "infos": [info, short]}]
    c["routes"] = {"boat": [{"to_place_id": "truowa", "fare": 20}]}
    c["returns"] = {("boat", "truowa"): True, ("boat", "julo"): True, ("boat", "nowhere"): True}
    c["gives"].append({"give_kind_id": "boat-stop", "detail": "raft-masters at the landing"})
    if what == "no_destination":
        c["routes"]["boat"].append({"to_place_id": "julo", "fare": 25})
    elif what == "no_script":
        info["scripts"] = []
    elif what == "wrong_fare":
        props[1]["value"] = 25
        info["conditions"][1]["value"] = 25.0
    elif what == "no_gold_condition":
        info["conditions"].pop()
    elif what == "no_faction_condition":
        info["conditions"].pop(0)
    elif what == "wrong_marker":
        props[0]["value"] = julo
    elif what == "no_short_line":   # the ride's line alone: a player short of the fare sees no choice
        d["topics"][-1]["infos"].remove(short)
    elif what == "no_fragment":
        info["fragment"] = None
    elif what == "no_boatman":
        d["npcs"][0]["faction_keys"].remove(boat_f)
    elif what == "no_route":
        c["routes"] = {}
    elif what == "no_arrival_here":
        del d["world_markers"][k(0x69, W)]
    elif what == "waiting":   # a route to a place the world gives no arrival point yet: not offered, not a failure
        c["routes"]["boat"].append({"to_place_id": "nowhere", "fare": 30})
    elif what == "one_way":   # a line to Truowa, where nobody sends the player back
        c["returns"][("boat", "truowa")] = False
    elif what == "no_return_waits":   # a route to Julo, where nobody sends the player back yet, and no line to it
        c["routes"]["boat"].append({"to_place_id": "julo", "fare": 25})
        c["returns"][("boat", "julo")] = False
    elif what in ("at_stop", "map_marker_past_stop", "stop_marker_moved"):   # Truowa's drafter set its landing's arrival ref
        c["arrivals"] = {("boat", "truowa"): {"pos": [100.0, 200.0, 50.0], "rot": [0.0, 0.0, 1.0]}}
        here = k(0x75)
        d["refs"].append({"fk": here, "base": "Skyrim.esm:000034", "persistent": True, "space": "exterior",
                          "pos": [100.0, 200.0 if what != "stop_marker_moved" else 900.0, 50.0], "rot": [0, 0, 1.0]})
        if what != "map_marker_past_stop":
            props[0]["value"] = here
    return c


def test_every_ride_is_a_pair():
    """As Morrowind's silt striders: a ride is offered only where someone sends the player back."""
    got = C.run(boat_ctx("one_way"))["services"]
    assert any("one-way ride" in x for x in got), got
    C.WARNINGS.clear()
    assert not C.run(boat_ctx("no_return_waits"))["services"]
    assert any("julo waits on that place (nobody there sends the player back" in x for x in C.WARNINGS)


def test_return_operator_reads_the_far_ends_people(tmp_path):
    from tools.places import build as Bd
    (tmp_path / "helstrom").mkdir()
    (tmp_path / "helstrom" / "people.jsonl").write_text(json.dumps({"id": "h.1", "services": [
        {"seq": 0, "kind": "rootworm-stop", "destinations": ["jal-veesa", "gideon"]}]}) + "\n")
    assert Bd.return_operator("helstrom", "rootworm", "jal-veesa", tmp_path)
    assert not Bd.return_operator("helstrom", "rootworm", "aroxhu", tmp_path)
    assert not Bd.return_operator("helstrom", "boat", "jal-veesa", tmp_path)
    assert not Bd.return_operator("julo", "boat", "helstrom", tmp_path)


def test_a_ride_lands_at_the_destinations_stop_when_it_has_an_arrival_ref():
    """As Bethesda's carriages land on a heading marker beside the stables, not on the town's map marker."""
    assert not C.run(boat_ctx("at_stop"))["services"]
    for what in ("map_marker_past_stop", "stop_marker_moved"):
        got = C.run(boat_ctx(what))["services"]
        assert any("heading marker at truowa.ARRIVALBOAT" in x for x in got), (what, got)


def test_stop_arrival_reads_the_destinations_arrival_ref(tmp_path):
    from tools.places import build as Bd
    ext = tmp_path / "helstrom" / "spaces" / "exterior"
    ext.mkdir(parents=True)
    (ext / "refs.jsonl").write_text(json.dumps({"id": "helstrom.ARRIVALROOTWORM", "base": "Skyrim.esm:000034",
                                                "pos": [1, 2, 3], "rot": [0, 0, 1.5]}) + "\n")
    assert Bd.stop_arrival("helstrom", "rootworm", tmp_path) == {"pos": [1.0, 2.0, 3.0], "rot": [0.0, 0.0, 1.5]}
    assert Bd.stop_arrival("helstrom", "boat", tmp_path) is None


def test_a_boat_stop_with_a_line_per_route_passes_services():
    assert not C.run(boat_ctx())["services"]


def test_a_route_to_a_place_with_no_arrival_point_waits_and_passes():
    C.WARNINGS.clear()
    assert not C.run(boat_ctx("waiting"))["services"]
    assert any("nowhere waits on that place" in x for x in C.WARNINGS)


@pytest.mark.parametrize("what", ["no_destination", "no_script", "wrong_fare", "no_gold_condition", "no_faction_condition",
                                  "wrong_marker", "no_fragment", "no_boatman", "no_route", "no_arrival_here", "no_short_line"])
def test_a_broken_boat_stop_fails_services(what):
    got = C.run(boat_ctx(what))["services"]
    assert any("boat-stop" in x for x in got), (what, got)


def test_the_network_is_whole_and_its_fares_fixed():
    """The built network: no fast-travel promise, every route between stops of its mode at its fare, one network."""
    from tools.argonia_world import db
    from tools.newworld import travel
    w = db.open("newworld")
    assert travel.problems(w) == []
    boat = {"fare_base": 10, "fare_per_km": 8, "fare_step": 5, "fare_min": 10, "fare_max": 60}
    assert [travel.fare(boat, d) for d in (0, 1200, 2300, 3700, 9000)] == [10, 20, 30, 40, 60]



def seam_pair(other_y0, other_z):
    """Our cell (0,0) reaching its east line, and the world's cell (1,0) beside it from other_y0 up."""
    c = ctx()
    c["navs"] = {k(0x601): nav(k(0x601), "exterior", (0, 0), 0, 0, 4096, 4096, 800)}
    w = nav(k(0x602, W), "exterior", (1, 0), 4096, other_y0, 8192, 4096, other_z)
    w.world = True
    c["navs"][k(0x602, W)] = w
    return c


def test_an_open_seam_edge_with_ground_across_fails_navmesh():
    assert any("open seam edge" in f for f in C.check_navmesh(seam_pair(0, 820)))


def seam_sliver(linked):
    """Our cell (0,0) holds a sliver on its east line: two of its edges lie over the same 4 units of seam (one's far end
    0.8 off the line); the world's cell beside it has ground across. `linked` joins the slanting edge."""
    c = ctx()
    n = nav(k(0x601), "exterior", (0, 0), 0, 0, 4000, 4000, 800)
    n.verts = np.vstack([n.verts, np.array([[4096, 1000, 800], [4095.2, 1004, 800], [4096, 1004, 800]], np.float32)])
    n.tri = np.vstack([n.tri, [[4, 5, 6]]])
    n.flags = np.append(n.flags, nvnm.FOUND | (1 if linked else 0))
    n.edge = np.vstack([n.edge, [[0 if linked else -1, -1, -1]]])
    n.links = [(nvnm.PORTAL, k(0x602, W), 0)] if linked else []
    w = nav(k(0x602, W), "exterior", (1, 0), 4096, 0, 8192, 4096, 800)
    w.world = True
    c["navs"] = {k(0x601): n, k(0x602, W): w}
    return c


def test_a_slivers_twin_edge_over_a_joined_stretch_of_seam_is_not_an_open_seam_edge():
    seam = lambda c: [f for f in C.check_navmesh(c) if "open seam edge" in f]   # noqa: E731
    assert len(seam(seam_sliver(False))) == 2        # nothing joins the stretch: both its edges fail
    assert seam(seam_sliver(True)) == []             # the slanting edge is joined: the twin on the line is the same crossing


def test_a_seam_with_a_step_or_only_a_corner_across_is_a_boundary():
    assert not any("open seam edge" in f for f in C.check_navmesh(seam_pair(0, 1200)))  # a step: no walk across
    assert not any("open seam edge" in f for f in C.check_navmesh(seam_pair(4096, 800)))  # touches the line at a corner


def test_a_slope_meeting_a_level_top_at_one_end_only_is_a_crease_not_an_open_seam():
    c = seam_pair(0, 800)
    w = c["navs"][k(0x602, W)]
    v = np.asarray(w.verts, np.float32)
    v[(np.abs(v[:, 0] - 4096) < 1) & (v[:, 1] > 2000), 2] = 900   # the neighbour's seam rises 100 along the line
    w.verts = v
    assert not any("open seam edge" in f for f in C.check_navmesh(c))


def test_a_patrol_marker_off_the_mesh_or_on_another_island_fails_people():
    c = patrol_ctx()
    c["dump"]["refs"][-1]["pos"] = [3900.0, 3900.0, 800.0]  # the second marker: 400 units past the mesh's edge
    assert any("patrol marker 2 of 2" in x and "off the navmesh" in x for x in C.run(c)["people"])
    c = patrol_ctx()
    c["navs"][k(0x601, W)] = nav(k(0x601, W), "exterior", (1, 0), 4200, 1000, 5000, 3500, 800)  # ground no edge joins
    c["dump"]["refs"][-1]["pos"] = [4500.0, 1600.0, 800.0]
    res = C.run(c)["people"]
    assert any("patrol marker 2 of 2 is not reachable from marker 1" in x for x in res)
    assert any("patrol marker 1 of 2 is not reachable from marker 2" in x for x in res)  # the loop's way back


def test_a_point_is_looked_up_on_the_nearest_surface_of_the_meshes_round_it():
    deck = nav(k(0x602, W), "exterior", (0, 0), 1000, 1000, 3500, 3500, 1000)
    ground = nav(k(0x600, W), "exterior", (0, 0), 1000, 1000, 3500, 3500, 800)
    idx = C.NavIndex({deck.fk: deck, ground.fk: ground})
    assert idx.at("exterior", [2000.0, 2000.0, 990.0])[0] == deck.fk
    assert idx.at("exterior", [2000.0, 2000.0, 805.0])[0] == ground.fk
    assert idx.at("exterior", [3560.0, 2000.0, 800.0]) == (ground.fk, 0)  # 60 units off the edge: the triangle beside it
    assert idx.at("exterior", [3700.0, 2000.0, 800.0]) is None and idx.at("exterior", [2000.0, 2000.0, 1200.0]) is None
    assert idx.at("house", [2000.0, 2000.0, 800.0]) is None


def test_the_nordic_review_outranks_the_rule_and_a_bare_light_passes():
    c = ctx()
    d = c["dump"]["refs"][0]
    d.update(model="meshes/architecture/windhelm/whgroundpiece.nif", base_type="STAT")
    c["plan"]["refs"][0]["base"] = "X.esm:000AAA"
    c["nordic_review"] = {"X.esm:000AAA": {"verdict": "neutral"}}
    assert not C.check_nordic(c)
    c["nordic_review"] = {"X.esm:000AAA": {"verdict": "nordic"}}
    assert C.check_nordic(c)
    d.update(model=None, base_type="LIGH", base_edid="WRFireLightNS")
    c["nordic_review"] = {}
    assert not C.check_nordic(c)


def test_only_the_places_own_navmeshes_are_judged_as_its_own():
    """The plugin holds every built place: another place's mesh beside ours is a neighbour, one farther off is left
    out, and only ours is checked (a far place's links into meshes round it are not this place's to load)."""
    ours = nav(k(0x601, W), "exterior", (0, 0), 0, 0, 4096, 4096, 800)
    beside = nav(k(0x602, W), "exterior", (1, 0), 4096, 0, 8192, 4096, 800)
    far = nav(k(0x603, W), "exterior", (0, -30), 0, 0, 4096, 4096, 800)
    far.links = [(0, k(0x699, W), 0)]
    far.flags[0] |= 1
    far.edge[0][0] = 0
    room = nav(k(0x604), k(0x100), None, 0, 0, 512, 512, 0)
    other_room = nav(k(0x605), k(0x200), None, 0, 0, 512, 512, 0)
    plan = {"navmesh": {"navm": [{"cell": [0, 0]}]}, "interiors": [{"fk": k(0x100)}]}
    navs = {n.fk: n for n in (ours, beside, far, room, other_room)}
    c = ctx()
    c["navs"] = dict(navs)
    assert any("not loaded" in f for f in C.check_navmesh(c))
    got = C.this_place(navs, plan, {(0, 0), (1, 0)})
    assert set(got) == {ours.fk, beside.fk, room.fk}
    assert got[beside.fk].world and not getattr(ours, "world", False) and not getattr(room, "world", False)
    c["navs"] = got
    assert not any("not loaded" in f for f in C.check_navmesh(c))


def test_a_bed_owned_by_the_sleepers_household_is_theirs_and_a_vendor_factions_is_not():
    c = ctx()
    d = c["dump"]
    d["refs"][3]["owner"] = k(31)                  # the inn's vendor faction, which the person is in
    assert any("no bed owned" in b for b in C.check_people(c))
    d["factions"].append({"fk": k(32), "edid": "ANP_t_Household_T_Hh"})
    d["npcs"][0]["faction_keys"].append(k(32))
    d["refs"][3]["owner"] = k(32)                  # a couple's bed, owned by their household
    assert not any("no bed owned" in b for b in C.check_people(c))


def test_land_check_adds_a_cells_rows_at_a_vertex_as_the_build_does(monkeypatch):
    import numpy as np
    from tools.places import build as B
    built = np.zeros((33, 33))
    built[5, 5] = 2.0                       # two rows of +8 each: the build adds them to +16 (2 steps)
    monkeypatch.setattr(C, "ground", lambda ctx: (None, {(0, 0): built}))
    monkeypatch.setattr(B, "cell_steps", lambda c: np.zeros((33, 33)))
    rows = [{"cell": [0, 0], "verts": [[5, 5, 8.0]]}, {"cell": [0, 0], "verts": [[5, 5, 8.0]]}]
    ctx = {"land_rows": rows, "facts": {"cells": [{"x": 0, "y": 0, "deltas": "x"}]}, "dump": {"land": []}}
    assert C.check_land(ctx) == []
    built[5, 5] = 1.0
    assert C.check_land(ctx) == ["land 0,0 [5,5]: built 8, land.jsonl wants 16"]


def test_an_accepted_build_finding_is_reported_apart_and_a_stale_or_bare_entry_fails():
    from tools.places import check as CK
    res = {"overlap": ["a.1 stands inside b.2", "c.3 stands inside d.4"], "doors": [], "seat": []}
    why = "The barrel sits in the hut's doorway as the source had it, seen from three sides."
    rows = [{"check": "overlap", "ids": ["a.1", "b.2"], "why": why},
            {"check": "doors", "ids": ["x.9"], "why": why},                       # matches nothing now: stale
            {"check": "overlap", "ids": ["c.3"], "why": "fine"},                  # a reason under a sentence
            {"check": "seat", "ids": ["a.1"], "why": why}]                        # not a check one may accept
    fails, acc = CK.apply_accepted(res, rows)
    assert acc["overlap"] == [f"accepted: {why} (a.1 stands inside b.2)"]
    assert fails["overlap"][0] == "c.3 stands inside d.4" and "invalid" in fails["overlap"][1]
    assert len(fails["overlap"]) == 2
    assert fails["doors"] == ["stale accepted entry doors ['x.9']: no finding names them now; delete it"]
    assert len(fails["seat"]) == 1 and "invalid" in fails["seat"][0]
    # an id is matched whole: a.1 does not accept a.10
    f2, a2 = CK.apply_accepted({"overlap": ["a.10 stands inside b.2"]}, rows[:1])
    assert a2["overlap"] == [] and f2["overlap"][0] == "a.10 stands inside b.2" and "stale" in f2["overlap"][1]
    # a door finding names its door before a colon; an id's own colon still binds ("P.esm:1A" is not "P.esm:1AB")
    door = "door p.door: its arrival point is inside p.masts"
    why = "the rigging's bounds span the deck where nothing stands, seen at eye level"
    f3, a3 = CK.apply_accepted({"doors": [door]}, [{"check": "doors", "ids": ["p.door", "p.masts"], "why": why}])
    assert f3["doors"] == [] and a3["doors"] == [f"accepted: {why} ({door})"]
    assert not CK._names("Room/P.esm:1AB stands inside x", "P.esm:1A")


def test_an_accepted_spacing_row_is_left_to_the_spacing_check():
    """spacing.py reads its own accepted rows ({check: "spacing"}); the build's check neither fails nor counts them."""
    from tools.places import check as CK
    why = "the owner's own placement (his note g4): kept where his hand put it"
    fails, acc = CK.apply_accepted({"overlap": []}, [{"check": "spacing", "ids": ["q/npc.crab"], "why": why}])
    assert fails == {"overlap": []} and acc == {"overlap": []}


def test_the_streets_check_accepts_an_approach_row_and_never_a_walk_blocker():
    """An approach finding (A1 to A8) that stays true is accepted like an overlap; a thing standing in a walk is not."""
    from tools.places import check as CK
    why = "the town's warden walks out past this threshold at night; looked at from the road"
    a7 = "A7 guards: way east's threshold has no guard's post or patrol stop within 20 m"
    walk = "way p.W1: p.LOOK1 (Post) stands in the walk at [0, 0], 3 units from its middle: move it off the way"
    fails, acc = CK.apply_accepted({"streets": [a7, walk]}, [{"check": "streets", "ids": ["A7", "east"], "why": why},
                                                             {"check": "streets", "ids": ["p.LOOK1"], "why": why}])
    assert acc["streets"] == [f"accepted: {why} ({a7})"]
    assert walk in fails["streets"] and any("stale accepted entry streets ['p.LOOK1']" in f for f in fails["streets"])


def test_an_accepted_door_is_matched_when_its_id_ends_a_clause():
    """The doors check names a door as "door <id>: ..."; the colon ending the clause is not part of the id."""
    from tools.places import check as CK
    why = "The carpenter's arrival is on the low ramp walkway, seen at eye level from the door."
    res = {"doors": ["door p.D1: its arrival point is inside p.W2"]}
    fails, acc = CK.apply_accepted(res, [{"check": "doors", "ids": ["p.D1"], "why": why}])
    assert fails["doors"] == [] and acc["doors"] == [f"accepted: {why} (door p.D1: its arrival point is inside p.W2)"]
    assert not CK._names("door p.D1:x is another key", "p.D1") and not CK._names("p.D1.2 stands", "p.D1")


def test_two_states_of_one_thing_on_one_enable_parent_may_stand_in_each_other():
    """A living Hist and its dead twin share a pose: one shows while the parent is off, the other while it is on."""
    from tools.places import check as CK
    opp = "SetEnableStateToOppositeOfParent"
    living = {"id": "p.H", "enable_parent": {"ref": "p.DEAD", "flags": opp}}
    dead = {"id": "p.D", "enable_parent": {"ref": "p.DEAD", "flags": "0"}}
    assert CK.never_together(living, dead) and CK.never_together(dead, living)
    assert not CK.never_together(living, dict(dead, enable_parent={"ref": "p.DEAD", "flags": opp}))   # shown together
    assert not CK.never_together(living, dict(dead, enable_parent={"ref": "p.OTHER", "flags": "0"}))
    assert not CK.never_together({"id": "a"}, {"id": "b"})
    built = {"id": "f1", "enable_parent": "000801:P.esp", "enable_parent_flags": opp}     # a build row's shape
    assert CK.never_together(built, {"id": "f2", "enable_parent": "000801:P.esp"})


def test_two_quest_states_no_state_shows_together_may_stand_in_each_other():
    """The sick Hist's fouled pool and the healed one's amber pool, each on its own state marker: no state of the
    place enables both markers, so the pair never shows together; a third thing shown in the sick state does."""
    from tools.places import check as CK
    sts = [{"id": "sick", "default": True, "parents": {"p.SICK": True, "p.HEALED": False}},
           {"id": "healed", "parents": {"p.SICK": False, "p.HEALED": True}},
           {"id": "dead", "parents": {"p.SICK": False, "p.HEALED": False}}]
    foul = {"id": "p.FOUL", "enable_parent": {"ref": "p.SICK", "flags": "0"}}
    amber = {"id": "p.AMBER", "enable_parent": {"ref": "p.HEALED", "flags": "0"}}
    assert CK.never_together(foul, amber, sts) and not CK.never_together(foul, amber)
    assert not CK.never_together(foul, {"id": "p.leaf", "enable_parent": {"ref": "p.SICK", "flags": "0"}}, sts)
    assert not CK.never_together(foul, {"id": "p.rock"}, sts)
    box = [-50, -50, 0, 50, 50, 20]
    rows = [dict(r, kind="static", space="exterior", pos=[0.0, 0.0, 5.0], rot=[0, 0, 0], scale=1.0, bounds=box)
            for r in (foul, amber)]
    assert CK.overlap_pairs(rows, states=sts) == [] and CK.overlap_pairs(rows)


def test_a_plain_marker_no_package_goes_to_holds_no_ground():
    """A quest state's enable parent (a plain XMarker) on ground nothing reaches is a handle, not a placement; a
    marker a package goes to, or an idle marker, still holds its ground."""
    ground = nav(k(0x600, W), "exterior", (0, 0), 1000, 1000, 2000, 2000, 100)
    ctx = {"navs": {ground.fk: ground}, "dump": {"packages": [{"location": k(0x11)}]},
           "plan": {"refs": [
               {"fk": k(0x10), "base": C.XMARKER, "kind": "marker", "space": "exterior", "pos": [1500.0, 1500.0, 100.0]}]}}
    assert C.held_triangles(ctx, ctx["navs"]) == {}
    ctx["plan"]["refs"].append({"fk": k(0x11), "base": C.XMARKER, "kind": "marker", "space": "exterior",
                                "pos": [1200.0, 1200.0, 100.0]})
    assert C.held_triangles(ctx, ctx["navs"])
    ctx["plan"]["refs"] = [{"fk": k(0x12), "base": "Skyrim.esm:052FF5", "kind": "marker", "space": "exterior",
                            "pos": [1500.0, 1500.0, 100.0]}]
    assert C.held_triangles(ctx, ctx["navs"])


def test_a_person_is_hostile_only_where_the_record_says_so():
    n = {"id": "jal-veesa.T", "from": "Here There Be Monsters - Curse of Cipactli.esp:012432"}
    calm = {"aggression": "Unaggressive", "faction_keys": ["ANW.esp:000801"]}
    assert C.hostility_problems(n, calm) == []
    assert any("VeryAggressive" in b for b in C.hostility_problems(n, {**calm, "aggression": "VeryAggressive"}))
    assert any("template" in b for b in C.hostility_problems(n, {**calm, "ai_from_template": True}))
    assert any("aggro radius" in b for b in C.hostility_problems(n, {**calm, "aggro_radius": True}))
    assert any("source mod" in b for b in C.hostility_problems(
        n, {**calm, "faction_keys": ["Here There Be Monsters - Curse of Cipactli.esp:029DC2"]}))
    camp = {**n, "aggression": "aggressive"}             # Karsh-Naal's people: hostile by their rows
    assert C.hostility_problems(camp, {**calm, "aggression": "VeryAggressive", "crime_faction": ""}) == []
    c = ctx()
    c["dump"]["npcs"][0]["aggression"] = "VeryAggressive"
    assert any("hostile to the player" in b for b in C.check_people(c))


def test_a_camps_watch_challenges_at_range_and_its_workers_flee():
    """Karsh-Naal (owner, 2026-12-04): the camp's watch is built as bandits that challenge a stranger at Skyrim's aggro
    radius (as Mistwatch's guards), and its paid workers who do not fight have the captive's settings and report nothing."""
    n = {"id": "tribal-camp-m2-m68.J", "aggression": "aggressive", "aggro_radius": [2048, 1024, 512]}
    bandit = {"aggression": "VeryAggressive", "crime_faction": ""}
    assert any("challenge at range" in b for b in C.hostility_problems(n, bandit))
    assert C.hostility_problems(n, {**bandit, "aggro_radius": True, "aggro": [2048, 1024, 512]}) == []
    w = {"id": "tribal-camp-m2-m68.H", "fights": False}
    flees = {"aggression": "Unaggressive", "confidence": "Cowardly", "assistance": "HelpsNobody", "crime_faction": ""}
    assert C.hostility_problems(w, flees) == []
    assert any("they flee" in b for b in C.hostility_problems(w, {**flees, "confidence": "Average"}))
    assert any("report crimes" in b for b in C.hostility_problems(w, {**flees, "crime_faction": "X.esp:000801"}))


def test_a_person_is_shown_by_our_name_never_a_templates():
    n = {"id": "tribal-camp-m2-m68.O", "name": "Ozhi-Rak"}
    assert C.name_problems(n, {"name": "Ozhi-Rak", "template": ""}) == []
    assert any("built name" in b for b in C.name_problems(n, {"name": "Neebu"}))
    # Helstrom's Nesh-Deeka kept her source base's Essential flag, so MN05's death ending never came
    assert any("unkillable" in b for b in C.name_problems(n, {"name": "Ozhi-Rak", "unkillable": True}))
    # the short name, which subtitles show: Teel-Fen Weir's Heem-Jasa spoke as the source's "Neebu"
    assert any("short name" in b for b in C.name_problems(n, {"name": "Ozhi-Rak", "short_name": "Neebu"}))
    assert C.name_problems({"id": "x.D", "name": "Dockmaster Mexhira"}, {"name": "Dockmaster Mexhira", "short_name": "Mexhira"}) == []
    assert any("template's name" in b for b in C.name_problems(
        n, {"name": "Ozhi-Rak", "template": "ArgoniaNWPlaces.esp:001439", "name_from_template": True}))


def test_a_hostile_place_s_fighter_is_built_as_skyrim_s_bandits():
    n = {"id": "tribal-camp-m2-m68.G", "aggression": "aggressive", "from": "Skyrim.esm:000001"}
    bandit = {"aggression": "VeryAggressive", "crime_faction": "", "faction_keys": ["ArgoniaNWPlaces.esp:000900"]}
    assert C.hostility_problems(n, bandit) == []
    assert any("attacks only enemies" in b for b in C.hostility_problems(n, {**bandit, "aggression": "Aggressive"}))
    assert any("crime faction" in b for b in C.hostility_problems(
        n, {**bandit, "crime_faction": "ArgoniaNWPlaces.esp:038772"}))
    assert any("IsGuardFaction" in b for b in C.hostility_problems(
        n, {**bandit, "faction_keys": [C.IS_GUARD_FACTION]}))


def test_a_stop_built_under_a_deck_a_step_or_more_below_the_mesh_fails_people():
    c = copy.deepcopy(ctx())
    c["dump"]["refs"][4]["pos"] = [2500.0, 1500.0, 700.0]   # the land under a deck: the mesh is 100 units over it
    c["dump"]["packages"][1]["hour"], c["dump"]["packages"][1]["minutes"] = 18, 240
    f = [x for x in C.run(c)["people"] if "does not stand on the main walking mesh" in x]
    assert len(f) == 1 and "t.person" in f[0] and "from 18:00 for 4.0 h" in f[0] and "nearest main mesh point" in f[0]
    c["dump"]["refs"][4]["pos"] = [2500.0, 1500.0, 780.0]   # within a step: stands on it
    assert not [x for x in C.run(c)["people"] if "does not stand" in x]


def test_a_person_charged_to_a_skyrim_hold_fails():
    from tools.places.check import hostility_problems
    calm = {"aggression": "Unaggressive"}
    assert hostility_problems({"id": "p"}, calm | {"crime_faction": "000D01:ArgoniaNWPlaces.esp"}) == []
    assert any("Skyrim hold" in b for b in hostility_problems({"id": "p"}, calm | {"crime_faction": "0267E3:Skyrim.esm"}))


def test_our_crime_faction_is_ours_whichever_way_its_key_is_written():
    n = {"id": "p.1"}
    for cf in ("ArgoniaNWPlaces.esp:011897", "011897:ArgoniaNWPlaces.esp"):
        assert not [b for b in C.hostility_problems(n, {"crime_faction": cf}) if "crime faction" in b]
    assert [b for b in C.hostility_problems(n, {"crime_faction": "Skyrim.esm:028113"}) if "crime faction" in b]


# A place check added to the build lands with its owed list in every drafted place, never red on them: every check
# beyond those that stood before the rule (C.CHECKS_BEFORE_OWED) declares its list (C.OWED_LISTS); a place with no
# such file owes nothing (docs/design/what-your-change-is-tested-on.md).


def drafted():
    from tools.places.build import PLACES
    return sorted(p.name for p in PLACES.iterdir() if (p / "place.json").is_file() and "@" not in p.name)


def test_every_new_place_check_declares_its_owed_list():
    new = [n for n in C.CHECKS if n not in C.CHECKS_BEFORE_OWED]
    assert not [n for n in new if n not in C.OWED_LISTS and n not in C.NOTHING_OWED], \
        "a new place check lands with its owed list (OWED_LISTS), or says why no drafted place can owe it (NOTHING_OWED)"


def test_a_place_with_no_owed_list_owes_nothing(tmp_path, monkeypatch):
    """Every reader takes a missing owed list as an empty one, so a new place, or one whose last row is cured, carries none."""
    from tools.places import footing, owners, takeable
    from tools.places.stock import rules
    assert [m.owed_rows(tmp_path) for m in (footing, owners, takeable)] == [[], [], []]
    assert rules._jsonl(tmp_path / rules.OWED) == []
    assert set(C.OWED_LISTS) == {"footing", "owners", "takeable", "stock", "kitsigns"}   # a new list: its reader joins these


def test_every_owed_row_names_what_it_owes():
    bad = [f"{p}/{f}" for p in drafted() for f in C.OWED_LISTS.values() if (C.B.PLACES / p / f).is_file()
           for ln in (C.B.PLACES / p / f).read_text().splitlines() if ln.strip() and not ({"id", "key"} & set(json.loads(ln)))]
    assert drafted() and not bad, bad


def test_a_critter_spawner_not_on_the_rain_copy_fails(tmp_path):
    import json
    c = copy.deepcopy(ctx())
    reg = tmp_path / "ids.json"
    reg.write_text(json.dumps({"ids": {"base": {}}}))
    c["registry"] = reg
    c["catalogue"] = {"Skyrim.esm:0A914E": {"edid": "critterSpawnInsects_Bees", "plugin": "Skyrim.esm"},
                      "ArgoniaNewWorld.esm:021D00": {"edid": "ANW_CritterRain_critterSpawnInsects_Bees", "plugin": "Skyrim.esm"}}
    c["plan"]["refs"].append({"id": "t.bees", "base": "Skyrim.esm:0A914E", "space": "exterior", "pos": [0.0, 0.0, 0.0]})
    assert not any("t.bees" in f for f in C.check_wildlife(c))     # no copy in the world file yet: not judged
    reg.write_text(json.dumps({"ids": {"base": {"critter-rain:Skyrim.esm:critterSpawnInsects_Bees": "0x021D00"}}}))
    assert any("t.bees" in f for f in C.check_wildlife(c))
    c["plan"]["refs"][-1]["base"] = "ArgoniaNewWorld.esm:021D00"
    assert not any("t.bees" in f for f in C.check_wildlife(c))


def test_every_operator_says_the_fare_short_line_in_their_own_words():
    """Each travel operator of a drafted place has a fare-short line of their own; no two alike, each names the fare,
    none joins two clauses by a comma and "and" (owner, chat, 2026-12-07)."""
    from tools.places import build as Bd
    lines = Bd.fare_short_lines()
    assert not Bd.fare_short_problems(lines)
    for pf in Path(Bd.PLACES).glob("*/people.jsonl"):
        if "@" in pf.parent.name:
            continue
        for l in pf.read_text().splitlines():
            r = json.loads(l)
            if any(s.get("kind", "").endswith("-stop") for s in r.get("services") or []):
                assert r["id"] in lines, (pf.parent.name, r.get("name"))


def test_fare_short_problems_fail_a_shared_or_comma_and_line():
    from tools.places import build as Bd
    got = Bd.fare_short_problems({"a": "{fare} gold. Come back when you have it.", "b": "{fare} gold! Come back when you have it",
                                  "c": "That is {fare} gold, and you do not have it.", "d": "No coin, no ride."})
    assert any("b: says the same" in x for x in got)
    assert any("c: two clauses" in x for x in got)
    assert any("d: the fare-short line does not name the fare" in x for x in got)


def test_a_room_lit_from_no_template_fails():
    from tools.places.check import room_light_problems
    dump = {"cells": [{"space": "ANP_Cave", "grid": None, "lighting_template": None, "light_inherits": 0x7FF, "ambient_own_min": 255},
                      {"space": "ANP_House", "grid": None, "lighting_template": "Skyrim.esm:068B3E", "light_inherits": 0x7FF,
                       "ambient_own_min": 255},
                      {"space": "ANP_Own", "grid": None, "lighting_template": None, "light_inherits": 0, "ambient_own_min": 255},
                      {"space": "ANP_Hut", "grid": None, "lighting_template": None, "light_inherits": 0x1F, "ambient_own_min": 15}]}
    bad = room_light_problems(dump, {"ANP_Cave", "ANP_House", "ANP_Own", "ANP_Hut"})
    assert len(bad) == 1 and "ANP_Cave" in bad[0]


def test_our_people_trade_on_our_own_sale_line_only():
    from tools.places.check import barter_line_problems
    dump = {"factions": [{"fk": "v", "vendor": True}],
            "topics": [{"edid": "ANP_ServiceTalkOfferServicesTopic", "infos": [{"conditions": [{"fn": "GetOffersServicesNow"}]}]}]}
    ok = {"edid": "T", "factions": ["ANP_ServiceTalkBarterFaction"], "faction_keys": ["v"]}
    assert barter_line_problems(dump, [ok]) == []
    assert "JobMerchantFaction" in barter_line_problems(dump, [dict(ok, factions=ok["factions"] + ["JobMerchantFaction"])])[0]
    assert "not in" in barter_line_problems(dump, [dict(ok, factions=[])])[0]
    assert "missing" in barter_line_problems(dict(dump, topics=[]), [ok])[0]
    # a trader whom a quest opens (Heem-Jasa) is not in our barter faction: a place whose one trader she is needs no line
    from tools.places import service_gates
    shut = dict(ok, edid=sorted(service_gates.person_edids())[0], factions=[])
    assert barter_line_problems(dict(dump, topics=[]), [shut]) == []


def test_our_trainers_train_on_our_own_line_only():
    from tools.places.check import barter_line_problems
    line = {"conditions": [{"fn": "GetInFaction", "faction": "ArgoniaNWPlaces.esp:000F05"},
                           {"fn": "GetInFaction", "faction": "Skyrim.esm:0E3A4B"}]}
    dump = {"factions": [], "classes": [{"fk": "c", "teaches": "Alchemy"}],
            "topics": [{"edid": "ANP_ServiceTalkOffersTrainingTopic", "infos": [line]}]}
    ok = {"edid": "T", "class": "c", "factions": ["ANP_ServiceTalkTrainFaction", "JobTrainerAlchemyFaction"],
          "faction_keys": ["ArgoniaNWPlaces.esp:000F05", "Skyrim.esm:0E3A4B"]}
    assert barter_line_problems(dump, [ok]) == []
    assert "JobTrainerFaction" in barter_line_problems(dump, [dict(ok, factions=ok["factions"] + ["JobTrainerFaction"],
                                                                     faction_keys=ok["faction_keys"] + ["Skyrim.esm:0E3A49"])])[0]
    assert "one training line" in barter_line_problems(dict(dump, topics=[]), [ok])[0]


def test_a_trainer_s_class_teaches_the_skill_of_its_line():
    from tools.places.check import barter_line_problems
    line = {"conditions": [{"fn": "GetInFaction", "faction": "ArgoniaNWPlaces.esp:000F05"},
                           {"fn": "GetInFaction", "faction": "Skyrim.esm:0E3A50"}]}
    dump = {"factions": [], "classes": [{"fk": "c", "teaches": "Smithing"}],
            "topics": [{"edid": "ANP_ServiceTalkOffersTrainingTopic", "infos": [line]}]}
    smith = {"edid": "T", "class": "c", "factions": ["ANP_ServiceTalkTrainFaction", "JobTrainerSmithingFaction"],
             "faction_keys": ["ArgoniaNWPlaces.esp:000F05", "Skyrim.esm:0E3A50"]}
    assert barter_line_problems(dump, [smith]) == []
    dump["classes"][0]["teaches"] = "Alchemy"
    assert "class teaches Alchemy" in barter_line_problems(dump, [smith])[0]


def _room_nav(width):
    """A room's mesh: a floor west of x 0, a strip `width` wide and 64 long, a floor east of x 64 (reach's strip)."""
    h = width / 2
    n = object.__new__(C.Nav)
    n.fk, n.space, n.cell = k(0x900), "ANP_Shop", None
    n.verts = np.array([[-200, -200, 0], [0, -h, 0], [0, h, 0], [-200, 200, 0],
                        [64, -h, 0], [64, h, 0], [264, -200, 0], [264, 200, 0]], float)
    n.tri = np.array([[0, 1, 2], [0, 2, 3], [1, 4, 5], [1, 5, 2], [4, 6, 7], [4, 7, 5]])
    n.edge = np.array([[-1, 3, 1], [0, -1, -1], [-1, 3, 5], [2, -1, 0], [-1, 5, -1], [4, -1, 2]])
    n.flags, n.links, n.doors = np.zeros(6, int), [], []
    return n


def _shop_ctx(width, stop, notes=()):
    npc = {"fk": k(0x901), "name": "Ishaxa", "factions": [C.BARTER_TALK], "packages": [k(0x902)]}
    dump = {"refs": [{"fk": k(0x903), "space": "ANP_Shop", "pos": list(stop), "base_type": "STAT",
                      "rot": [0.0, 0.0, 3 * math.pi / 2]}],   # facing west, to the door's arrival
            "packages": [{"fk": k(0x902), "edid": "ANP_x_work1", "location": k(0x903)}]}
    plan = {"refs": [{"door": {"to_space": "Shop", "to_pos": [-150.0, 0.0, 0.0]}}], "notes": list(notes)}
    return {"dump": dump, "navs": {k(0x900): _room_nav(width)}, "plan": plan}, [npc]


def test_a_traders_work_stop_off_the_mesh_or_behind_a_squeeze_fails():
    # F108: a mark 72 units off the mesh (the game stands her on the nearest mesh instead), and one behind a 14 strip
    ctx, npcs = _shop_ctx(64, (150, 280, 0))
    assert any("off the walking mesh" in b for b in C.work_stop_problems(ctx, npcs))
    ctx, npcs = _shop_ctx(14, (150, 0, 0))
    assert any("no way a body wide" in b for b in C.work_stop_problems(ctx, npcs))
    ctx, npcs = _shop_ctx(64, (150, 0, 0))
    assert C.work_stop_problems(ctx, npcs) == []
    # a mesh the build generated stands back from the solids: its 14 strip is 46 on the floor, a body passes
    ctx, npcs = _shop_ctx(14, (150, 0, 0), ["interior Shop: the source has no navmesh over the kept room; generated (6 triangles)"])
    assert C.work_stop_problems(ctx, npcs) == []


def test_a_lean_marker_off_the_mesh_or_beside_a_chair_fails():
    """Leeshaa's counter lean marker stood 84 units off the mesh against a wall (she idled side-on with a basket);
    Paxu-Lei's stood 18 units from a chair, which her pinned sandbox sat her in (walk 2026-12-11)."""
    ctx, npcs = _shop_ctx(64, (150, 280, 0))
    ctx["dump"]["refs"][0].update(base_type="FURN", base_edid="CounterLeanMarker")
    assert any("off the walking mesh" in b for b in C.work_stop_problems(ctx, npcs))
    ctx, npcs = _shop_ctx(64, (150, 0, 0))
    ctx["dump"]["refs"][0].update(base_type="FURN", base_edid="CounterLeanMarker")
    ctx["dump"]["packages"][0].update(template=C.SANDBOX, radius=48)
    ctx["dump"]["refs"].append({"fk": k(0x904), "space": "ANP_Shop", "pos": [168, -4, 0], "base_type": "FURN",
                                "base_edid": "DLC2DarkElfChair01R"})
    assert any("holds DLC2DarkElfChair01R 18 units (0.26 m)" in b for b in C.work_stop_problems(ctx, npcs))
    ctx["dump"]["refs"][-1]["ignored_by_sandbox"] = True
    assert C.work_stop_problems(ctx, npcs) == []


def test_a_trader_who_says_other_hours_than_their_record_fails(tmp_path):
    """Meeja-Tsoi said eight until seven; her vendor faction traded two until seven (F132)."""
    from tools.places import service_hours as H
    assert H.ranges("It is open from eight until seven in the evening.") == [(8, 19)]
    assert H.ranges("Come between nine and six.") == [(9, 18)]
    assert H.ranges("I open at eight in the morning and close at eight in the evening.") == [(8, 20)]
    iid = "JTM30R0H4G18Z3F47P0AS01C6B"
    (tmp_path / f"p.{iid}.tsv").write_text("talk.services\tI have a stand. It is open from eight until seven in the "
                                           "evening.\ntalk.services\tMy mats cost less than Kuxeesh's, between eleven "
                                           "and four.\n")
    npc = {"fk": k(0x910), "name": "Meeja-Tsoi", "edid": f"ANP_p_{iid}", "faction_keys": [k(0x911)]}
    ctx = {"place_id": "p", "dump": {"factions": [{"fk": k(0x911), "edid": "V", "vendor": True, "vendor_hours": [14, 19]}],
                                    "npcs": [npc, {"name": "Kuxeesh"}]}}
    bad = C.said_hours_problems(ctx, [npc], tmp_path)
    assert len(bad) == 1 and "says they trade 8 to 19" in bad[0]
    ctx["dump"]["factions"][0]["vendor_hours"] = [8, 19]
    assert C.said_hours_problems(ctx, [npc], tmp_path) == []
    # the room the line names is the room the record trades in
    (tmp_path / f"p.{iid}.tsv").write_text("talk.services\tI have a stand in the Lamp Walk of the Xanmeer, from eight "
                                           "until seven in the evening.\n")
    ctx["plan"] = {"interiors": [{"fk": k(0x920), "name": "The Xanmeer"}, {"fk": k(0x921), "name": "The Offering House"}]}
    ctx["dump"]["factions"][0]["plvd"] = {"cell": k(0x921)}
    assert any("trades in The Offering House" in b for b in C.said_hours_problems(ctx, [npc], tmp_path))
    ctx["dump"]["factions"][0]["plvd"] = {"cell": k(0x920)}
    assert C.said_hours_problems(ctx, [npc], tmp_path) == []


def test_a_loose_thing_to_take_is_named_and_none_rolls_untakeable(tmp_path):
    """A thing of ours to take or open with no name, and a clutter moveable static, are found; a named one, a vanilla
    base and a banner are not; an owed row holds its finding and a cured one is called stale (owner, #128)."""
    from tools.places import takeable as T
    rows = {"A:1": {"id": "p.chest", "space": "hold"}, "A:2": {"id": "p.named", "space": "hold"},
            "A:3": {"id": "p.rag", "space": "hold"}, "A:4": {"id": "p.banner", "space": "hold"},
            "A:5": {"id": "p.vanilla", "space": "hold"}, "A:6": {"id": "p.hung", "space": "hold"},
            "A:7": {"id": "p.loose", "space": "hold"}}
    refs = {"A:1": {"base": "ArgoniaNWPlaces.esp:000001", "base_type": "CONT", "base_name": "", "pos": [1, 2, 3]},
            "A:2": {"base": "ArgoniaNWPlaces.esp:000002", "base_type": "CONT", "base_name": "Chest"},
            "A:3": {"base": "Skyrim.esm:06E7A4", "base_type": "MSTT", "base_edid": "Rag01", "model": "meshes/clutter/common/rag01.nif"},
            "A:4": {"base": "Skyrim.esm:000003", "base_type": "MSTT", "model": "meshes/clutter/banners/genericbannerred01.nif"},
            "A:5": {"base": "Skyrim.esm:000004", "base_type": "MISC", "base_name": None},
            "A:6": {"base": "Skyrim.esm:054173", "base_type": "MSTT", "base_edid": "SpitPotOpen01", "model": "meshes/clutter/woodfires/spitpotopen01.nif"},
            "A:7": {"base": "Skyrim.esm:054181", "base_type": "MSTT", "base_edid": "SpitPotOpenLoose01", "model": "meshes/clutter/woodfires/spitpotopenloose01.nif"}}
    found = T.findings(rows, refs)
    assert sorted(T._ref_of(f) for f in found) == ["p.chest", "p.loose", "p.rag"]
    fails, owed = T.apply_owed(found, [{"id": "p.rag"}, {"id": "p.gone"}])
    assert [T._ref_of(f) for f in owed] == ["p.rag"]
    assert any("p.chest" in f for f in fails) and any("p.gone" in f and "delete the row" in f for f in fails)


def test_every_built_checks_owed_list_stales_its_check():
    """An owed list a built check reads (check.OWED_LISTS) is in the check's stamp and reruns that check when edited:
    a row deleted from takeable_owed.jsonl was once judged on the old check, still calling it stale (2026-12-15)."""
    from tools.places import build as B, check as C
    for name, f in C.OWED_LISTS.items():
        assert f in B.CHECKED_TOO, f
        assert name in B.CHECK_READS.get(f, ()), f


def test_a_hostile_bands_sentry_owns_no_bed_and_is_not_faulted_for_it():
    c = ctx()
    c["dump"]["refs"][3]["owner"] = k(31)          # the bed is not theirs
    c["plan"]["people"]["npcs"][0]["aggression"] = "aggressive"
    assert not any("no bed owned" in b for b in C.check_people(c))
