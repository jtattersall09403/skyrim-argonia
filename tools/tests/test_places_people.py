"""tools/places/people.plan on small rows: where stops are seated, patrol chains, and rows it cannot read."""
import base64

import numpy as np
import pytest

from tools.places import build as B
from tools.places import people

P = "ArgoniaNWPlaces.esp"


class Ids:
    def __init__(self):
        self.n = {}

    def __call__(self, key):
        return f"{P}:{self.n.setdefault(key, 0x800 + len(self.n)):06X}"


def facts(patched=None):
    cell = {"x": 0, "y": 0, "offset": 100.0, "deltas": base64.b64encode(np.zeros((33, 33), np.int8).tobytes()).decode()}
    return {"by_cell": {(0, 0): cell}, "patched": patched or {}}


def plan(rows, patched=None):
    B.PROBLEMS.clear()
    out = people.plan({"place": {"place_id": "t"}, "people": rows}, {"refs": [], "by_id": {}}, Ids(), facts(patched), [])
    return out, list(B.PROBLEMS)


def guard(**kw):
    return {"id": "t.guard", "base_from": "Skyrim.esm:000001", "role": "guard",
            "routine": [{"start": 8, "hours": 4, "kind": "patrol"}, {"start": 20, "hours": 4, "kind": "patrol"}],
            "patrol": {"points": [[64, 128], [500, 500], [900, 200]], "loop": True}, **kw}


def test_a_stop_outside_is_seated_on_the_built_land_between_its_vertices():
    out, problems = plan([guard()], patched={(1, 1): 110})  # one vertex raised 10 steps by a land patch
    assert not problems
    first = next(m for m in out["markers"] if m["pos"][:2] == [64, 128])
    assert first["pos"][2] == pytest.approx(840.0)  # halfway from 800 (the world's) to 880 (the patched vertex)


def test_a_day_that_starts_on_patrol_is_placed_and_two_patrol_stops_walk_one_chain():
    out, problems = plan([guard()])
    assert not problems
    assert len({m["fk"] for m in out["markers"]}) == len(out["markers"]) == 4  # three patrol points and home
    chain = [m for m in out["markers"] if m.get("linked")]
    assert len(chain) == 3 and all(len(m["linked"]) == 1 for m in chain)
    actor = out["actors"][0]
    assert actor["pos"][:2] == [64.0, 128.0] and actor["linked"][0]["ref"] == chain[0]["fk"]
    kinds = [p["kind"] for p in out["packages"]]
    assert kinds == ["patrol", "patrol", "sandbox"] and all(p.get("target_linked") for p in out["packages"][:2])


def test_rows_the_builder_cannot_seat_or_read_are_problems_and_the_rest_are_planned():
    rows = [guard(),
            {"id": "t.off", "base_from": "Skyrim.esm:000001", "routine": [{"start": 8, "hours": 8, "kind": "work", "at": {"pos": [99999, 99999]}}]},
            {"id": "t.room", "base_from": "Skyrim.esm:000001", "routine": [{"start": 8, "hours": 8, "kind": "work", "at": {"space": "house", "pos": [10, 10]}}]},
            {"id": "t.bed", "base_from": "Skyrim.esm:000001", "bed": {"space": "house"}, "routine": []}]
    out, problems = plan(rows)
    assert [n["id"] for n in out["npcs"]] == ["t.guard"]
    assert len(problems) == 3
    assert "off the land" in problems[0] and "no height" in problems[1] and "t.bed" in problems[2]


def test_a_guard_of_a_jail_less_town_speaks_no_arrest_lines_and_a_stop_by_space_lands_by_a_door_never_a_prison_marker():
    out, problems = plan([guard()])
    keys = {f["faction"] for f in out["npcs"][0]["factions"]}
    assert not problems and people.IS_GUARD in keys and not set(people.GUARD_TALK.values()) & set(keys) and people.STOCK_GUARD_DIALOGUE not in keys  # no jail: no "go to jail" line
    S = {"refs": [{"id": "t.a", "fk": "P:1", "kind": "marker", "space": "exterior", "pos": [0, 0, 0], "teleport": {"to": "P:3", "pos": [5, 5, 5]}},
                  {"id": "t.b", "fk": "P:2", "kind": "door", "space": "exterior", "pos": [0, 0, 0], "teleport": {"to": "P:4", "pos": [7, 7, 7]}},
                  {"id": "t.c", "fk": "P:3", "kind": "marker", "space": "jail", "pos": [5, 5, 5]},
                  {"id": "t.d", "fk": "P:4", "kind": "door", "space": "jail", "pos": [7, 7, 7]}]}
    S["by_id"] = {r["id"]: r for r in S["refs"]}
    row = {"id": "t.w", "base_from": "Skyrim.esm:000001", "routine": [{"start": 8, "hours": 8, "kind": "work", "at": {"space": "jail"}}]}
    B.PROBLEMS.clear()
    out = people.plan({"place": {"place_id": "t"}, "people": [row]}, S, Ids(), facts(), [])
    assert out["actors"][0]["pos"] == [7.0, 7.0, 7.0]  # by the door, not at the jail marker


def test_a_flat_stop_on_a_pier_stands_on_its_planks_not_the_mud_under_it():
    """A 2-D outdoor stop (the raft-master's on Helstrom's pier) takes the pier's deck by jail.stand's whole-footprint
    test, at the joint of two sections too; off the pier it takes the land."""
    dock = {"key": "S:dock", "edid": "DockStrSol01", "bounds": [[-167, -256, -438], [161, 256, 69]]}
    things = [{"id": "t.a", "base": "S:dock", "kind": "building", "pos": [0.0, 0.0, 158.0], "rot": [0, 0, 0], "walk": 0.1},
              {"id": "t.b", "base": "S:dock", "kind": "building", "pos": [0.0, 470.0, 158.0], "rot": [0, 0, 0], "walk": 0.1}]
    mud = lambda x, y: 40.0  # noqa: E731
    assert people.stop_height(0.0, 100.0, things, {"S:dock": dock}, mud) == 158.1
    assert people.stop_height(0.0, 240.0, things, {"S:dock": dock}, mud) == 158.1     # the joint
    assert people.stop_height(2000.0, 0.0, things, {"S:dock": dock}, mud) == 40.0
    assert people.stop_height(0.0, 100.0, [], {}, mud) == 40.0


def test_a_stop_by_karsh_naals_fire_stays_on_the_ground_and_helstroms_boardwalk_is_stood_on():
    """The real rows: Karsh-Naal's fire pit (LOOK008PLACE, FXfireWithEmbersLogs01, its box 312 units tall) is never
    stood on; Helstrom's boardwalk off the council house's porch (walkway02, deck 64 over its origin) is."""
    fire = {"id": "tribal-camp-m2-m68.LOOK008PLACE", "base": "Skyrim.esm:04318B", "kind": "static",
            "pos": [-43668.0, 127686.0, 275.98], "rot": [0.0, 0.0, 0.0], "scale": 1}
    fire_base = {"key": "Skyrim.esm:04318B", "edid": "FXfireWithEmbersLogs01",
                 "model": "effects/fxfirewithemberslogs01.nif", "bounds": [[-93, -129, -126], [140, 61, 186]]}
    assert people.stop_height(-43668.0, 127686.0, [fire], {fire["base"]: fire_base}, lambda x, y: 230.78) == 230.78
    walk = {"id": "helstrom.WZP84AFDFNRTBKGKFKGQ6T4HYJ", "base": "King of the Murkmire.esp:1616CD", "kind": "static",
            "pos": [-63352.5, 53708.2, 90.46], "rot": [0.0, 0.0, 0.0], "scale": 1.0, "walk": 64.0}
    walk_base = {"key": walk["base"], "model": "argonia/blackwood/walkway02.nif",
                 "bounds": [[-523, -34, -389], [-87, 798, 119]]}
    assert people.stop_height(-63640.8, 54297.4, [walk], {walk["base"]: walk_base}, lambda x, y: 144.0) == 154.46


def test_a_hostile_place_s_fighter_shares_the_town_faction_without_crime_or_guard_factions():
    calm = {"id": "t.calm", "base_from": "Skyrim.esm:000001", "faction_ranks": [{"faction": "t.town"}],
            "routine": [{"start": 8, "hours": 4, "kind": "patrol"}], "patrol": {"points": [[64, 128], [500, 500]]}}
    out, problems = plan([calm, guard(aggression="aggressive")])
    assert not problems
    g, c = (next(n for n in out["npcs"] if n["id"] == w) for w in ("t.guard", "t.calm"))
    crime = out["crime_faction"]["fk"]
    town = next(f for f in out["factions"] if f["edid"].endswith("_TownFaction"))
    gk, ck = {f["faction"] for f in g["factions"]}, {f["faction"] for f in c["factions"]}
    assert g["crime"] is False and crime not in gk and people.IS_GUARD not in gk and town["fk"] in gk
    assert town["relations"] == [{"faction": town["fk"], "reaction": "Ally"}]
    assert "crime" not in c and crime in ck and town["fk"] in ck
