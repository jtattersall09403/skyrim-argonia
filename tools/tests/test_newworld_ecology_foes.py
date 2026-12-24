"""The way's encounters (tools/newworld/ecology/foes.py): reach, grouping, the number a leg wants, the friendly
clearance, and the placer's exceptions for an encounter row."""
from __future__ import annotations

import numpy as np

from tools.newworld.ecology import foes as F
from tools.newworld.ecology import place as P

U = 70.0


def _leg(m: float, way: str = "road") -> dict:
    return {"a": "a", "b": "b", "way": way, "pts": [(0.0, 0.0), (m * U, 0.0)], "km": m / 1000, "mn": 1}


def test_line_dist_is_metres_off_the_way():
    d = F.line_dist(np.array([50 * U, 50 * U]), np.array([10 * U, -3 * U]), _leg(100)["pts"]) / U
    assert np.allclose(d, [10, 3])


def test_encounters_group_within_reach(monkeypatch):
    monkeypatch.setattr(F, "reach_m", lambda rec: 36.0 if "Bandit" in rec else (7.0 if "Leech" in rec else None))
    acts = {"B@D1": {"src": "S:Bandit"}, "L@D1": {"src": "S:Leech"}, "K@D1": {"src": "S:Kotu"}}
    foes = [{"actor": "B@D1", "x": 100 * U, "y": 20 * U}, {"actor": "B@D1", "x": 103 * U, "y": 22 * U},   # one pair
            {"actor": "L@D1", "x": 300 * U, "y": 5 * U},                                                   # a ford
            {"actor": "L@D1", "x": 200 * U, "y": 20 * U},                                                  # out of reach
            {"actor": "K@D1", "x": 250 * U, "y": 1 * U}]                                                   # never attacks
    got = F.encounters_of(_leg(400), foes, acts)
    assert sorted(len(g) for g in got) == [1, 2]


def test_want_follows_skyrim_and_room(monkeypatch):
    monkeypatch.setattr(F, "roads", lambda: {"per_km_100m": {"median": 8.6}})
    monkeypatch.setattr(F, "clear_m", lambda: 69.0)
    monkeypatch.setattr(F, "_cells", lambda: {(c, 0): {"danger_band_id": "D1"} for c in range(-2, 40)})
    none = F.Near([])
    assert F.want(_leg(500), none) == 2                       # 4.3 hostiles a leg: two encounters
    assert F.want(_leg(1600), none) == 7                      # 13.8 hostiles: seven
    assert F.want(_leg(500, "water"), none) == 0              # a swim is not a road
    crowded = F.Near([(0.0, 0.0), (160 * U, 0.0)])
    assert F.want(_leg(160), crowded) == 0                    # no stretch beyond 69 m of the places


def test_near_holds_the_clearance():
    n = F.Near([(0.0, 0.0)])
    assert n.within(68 * U, 0.0, 69 * U) and not n.within(70 * U, 0.0, 69 * U)


def test_no_encounter_stands_on_a_place_held_since_the_creatures_were_laid():
    """Three serpents stood in Gideon's and Castle Giovesse's own ground, over clear_m from any piece (2026-12-23)."""
    ground = F.own_ground()
    laid = P.laid_places()
    held = F.json.loads(P.HELD.read_text())["places"]
    assert all(tuple(c) in ground for n in ("gideon", "giovesse") if n not in laid for c in held[n]["cells"])
    cx, cy = sorted(ground)[0]
    near = F.Near([], ground)
    at = ((cx + .5) * F.CELL, (cy + .5) * F.CELL)
    assert near.within(*at, U) and near.nearest(*at, U) == 0.0
    assert not F.Near([]).within(*at, U)


def test_placer_lets_an_encounter_stand_in_held_ground_at_d1():
    o = {"id": "foes/x/pair/npc/1/0", "cell": [0, 0], "hostile": True, "x": 0.0, "y": 0.0}
    assert P.clear_faults(o, {(0, 0)}, {(0, 0)}, {(0, 0): [(10.0, 0.0)]}) == []
    o2 = dict(o, id="0,0/crocodile/0")
    assert P.clear_faults(o2, {(0, 0)}, set(), {}) != []


# --- the looks of the hostile people groups (looks.py, foes.look_faults) -------------------------------------------

def test_look_faults_name_the_unaggressive_look_and_the_test_actor(monkeypatch):
    monkeypatch.setattr(F, "ai_of", lambda rec: (0, None) if "Calm" in rec else (2, None))
    bind = {"npc_groups": {"r|raiders": {"records": ["S:EncBandit1", "S:CalmBandit"], "looks": ["S:EncBandit1", "S:CalmBandit"]},
                           "r|pirates": {"records": ["S:WarehouseNPCWebActorSit"], "looks": ["S:WarehouseNPCWebActorSit"]},
                           "r|ok": {"records": ["S:EncBandit2"], "looks": ["S:EncBandit2"]}}}
    got = F.look_faults(bind)
    assert len(got) == 2
    assert "r|raiders" in got[0] and "S:CalmBandit" in got[0] and "aggression 0" in got[0]
    assert "r|pirates" in got[1] and "test actor" in got[1]
    acts = {"S:CalmBandit~low0@D2": {"name": "S:CalmBandit~low0@D2", "src": "S:CalmBandit", "kind": "npc:x", "hostile": True},
            "S:EncBandit1~low0@D2": {"name": "S:EncBandit1~low0@D2", "src": "S:EncBandit1", "kind": "npc:x", "hostile": True}}
    assert any("placed hostile person S:CalmBandit~low0@D2" in x for x in F.look_faults({"npc_groups": {}}, acts))


def test_relook_redraws_only_the_failing_people(monkeypatch):
    import json
    from tools.newworld.ecology import looks as L
    monkeypatch.setattr(L, "bad", lambda rec: "Unaggressive" if "Calm" in rec else None)
    monkeypatch.setattr(L.foes, "_by_edid", lambda plugins: {})
    row = lambda actor, kind="npc:redguard": json.dumps({"actor": actor, "kind": kind, "hostile": True, "region": "r", "id": actor, "cell": [0, 0]})
    shards = {"cy+000.jsonl": [row("S:CalmBandit~low0@D2"), row("S:EncBandit1~low0@D2"), row("S:Wolf@D2", "wolf")]}
    acts = {"S:CalmBandit~low0@D2": {"name": "S:CalmBandit~low0@D2", "src": "S:CalmBandit", "level": 10, "band": "D2", "size": "npc"},
            "S:EncBandit1~low0@D2": {"name": "S:EncBandit1~low0@D2", "src": "S:EncBandit1", "level": 10, "band": "D2", "size": "npc"}}
    bind = {"npc_groups": {"r|g": {"race": "redguard", "looks": ["S:EncBandit1", "S:EncBandit2"], "records": []}}}
    n = L.relook(shards, acts, bind, lambda a: a.rsplit("@", 1)[0].split("~")[0], lambda name, band: "x", log=lambda *_: None)
    assert n == 1
    a = json.loads(shards["cy+000.jsonl"][0])["actor"]
    assert a.split("~")[0] in ("S:EncBandit1", "S:EncBandit2") and a.endswith("~low0@D2") and a in acts
    assert json.loads(shards["cy+000.jsonl"][1])["actor"] == "S:EncBandit1~low0@D2"
    assert json.loads(shards["cy+000.jsonl"][2])["actor"] == "S:Wolf@D2"


def test_repair_replaces_a_failing_look_in_place(monkeypatch):
    from tools.newworld.ecology import looks as L
    monkeypatch.setattr(L, "bad", lambda rec: "x" if "Calm" in rec else None)
    monkeypatch.setattr(L, "_level", lambda rec: 7)
    monkeypatch.setitem(L.FALLBACK, "Calm", ["S:Tribal1"])
    bind = {"npc_groups": {"r|g": {"records": ["S:Calm1", "S:Ok"], "looks": ["S:Calm1", "S:Ok"], "levels": [1, 2],
                                   "look_voices": {"S:Calm1": "V", "S:Ok": "W"}}}}
    assert L.repair(bind, [], {}, {}) == [("r|g", "S:Calm1", "S:Tribal1")]
    g = bind["npc_groups"]["r|g"]
    assert g["looks"] == g["records"] == ["S:Tribal1", "S:Ok"] and g["levels"] == [7, 2] and "S:Calm1" not in g["look_voices"]


def test_committed_hostile_groups_hold_only_looks_that_attack():
    """bindings.json as committed: no group's look is Unaggressive in its winning record or a test actor of Skyrim's
    (the game's plugins read; skipped where they are not held)."""
    import json

    import pytest
    try:
        from tools.newworld.ecology.census import plugin_path
        plugin_path("Update.esm")
    except (FileNotFoundError, OSError):
        pytest.skip("the game's plugins are not held here")
    assert F.look_faults(json.loads((P.SRC / "bindings.json").read_text())) == []


def test_people_and_undead_meet_a_way_only_with_a_local_reason():
    enc = {"regions": {"r": {"groups": [{"group": "raiders", "support": "x"},
                                        {"group": "highwaymen", "support": "x", "on_ways": {"why": "they hold the road"}}]}}}
    bind = {"npc_groups": {"r|raiders": {"records": ["A"]}, "r|highwaymen": {"records": ["B"]}}}
    assert [g["key"] for g in F.way_groups(enc, bind)["r"]] == ["r|highwaymen"]


def test_a_way_draws_animals_and_minor_monsters_never_giants_or_the_dead():
    assert F.way_kind({"kind": "giant-snake", "size_class": "predator"})
    assert F.way_kind({"kind": "giant-leech", "size_class": "insect"})
    assert not F.way_kind({"kind": "restless-dead", "size_class": "predator"})
    assert not F.way_kind({"kind": "wamasu", "size_class": "giant"})
    assert not F.way_kind({"kind": "kotu-gava", "size_class": "insect"})   # relabelled calm


def test_reach_is_the_attack_radius_whenever_the_radius_is_on(monkeypatch):
    monkeypatch.setattr(F, "ai_of", lambda rec: {"wolf": (0, 21.4), "calm": (0, None), "biter": (2, None)}[rec])
    monkeypatch.setattr(F, "roads", lambda: {"people_off_road_m": {"q25": 36.0}})
    assert F.reach_m("wolf") == 21.4          # Skyrim's EncWolf: aggression 0, attacks inside its radius
    assert F.reach_m("calm") is None
    assert F.reach_m("biter") == 36.0
