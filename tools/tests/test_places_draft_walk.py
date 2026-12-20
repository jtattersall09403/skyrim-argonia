"""Walking heights, door facing and the island clean-up: seat.top_at, geom.front / run.face_out, check.stands_inside on
a walkway's deck, walk.cut and walk.rehome, streets and patrols on the built walkable network (walk.Walkable, walk.mend),
and decks joined by steps (walk.hang, walk.flush_steps, the one carrier rule)."""
import json
import math

import numpy as np

from tools.places import check as C
from tools.places.draft import geom, walk
from tools.places.draft.run import face_out
from tools.places.seat import top_at

# a door leaf 40 thick standing 150 in front of (-x of) its origin, as BM&V's in-place hut doors are modelled
DOOR = {"bounds": [[-170, -100, 0], [-130, 100, 200]]}
LEAF = {"bounds": [[-20, -100, 0], [20, 100, 200]]}


def test_top_at_takes_the_highest_upward_face_over_the_point():
    deck = [[[-50, -50, 0], [50, -50, 0], [0, 50, 0]]]
    rail = [[[-50, -50, 60], [50, -50, 60], [0, 50, 60]]]
    wall = [[[-50, 0, 0], [50, 0, 0], [0, 0, 90]]]
    assert top_at(np.array(deck + wall), 0, 0) == 0.0
    assert top_at(np.array(deck + rail), 0, 0) == 60.0
    assert top_at(np.array(deck), 500, 500) is None


def test_front_is_the_face_away_from_the_origin_and_none_on_the_leaf():
    assert geom.front(DOOR) == (-1.0, 0.0)
    assert geom.front(LEAF) is None


def test_face_out_turns_a_door_whose_front_faces_in_about_its_leaf():
    rot = [0.0, 0.0, 0.0]
    # the arrival is on +x of the leaf (x = -150): the front (-x) faces in, so the door turns half round
    x, y = face_out(rot, 0.0, 0.0, DOOR, (100.0, 0.0))
    assert math.isclose(rot[2], math.pi, abs_tol=1e-4)
    leaf = (x + geom.turn([-150.0, 0.0], rot[2])[0], y)
    assert math.isclose(leaf[0], -150.0, abs_tol=0.5)       # the leaf stays where it stood
    rot2 = [0.0, 0.0, 0.0]
    assert face_out(rot2, 0.0, 0.0, DOOR, (-400.0, 0.0)) == (0.0, 0.0) and rot2[2] == 0.0


def test_one_stands_on_a_walkways_deck_not_in_it():
    dock = {"pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0, "bounds": [-160, -250, -430, 160, 250, 70]}
    assert C.stands_inside(dock, [0, 0, 1])                   # under the rail tops: inside by the record box
    assert not C.stands_inside({**dock, "walk": 0.0}, [0, 0, 1])   # on the deck
    assert C.stands_inside({**dock, "walk": 0.0}, [0, 0, -100])    # under the deck


def test_an_arrival_in_the_air_of_a_cliffs_box_is_not_inside_it():
    from tools.places.seat import SOLID_GRID
    n = SOLID_GRID
    zmax = np.full((n, n), 100.0)
    zmax[: n // 2] = 900.0          # the cliff stands high over the west half of its box, low over the east
    prof = {"lo": np.array([-500.0, -500.0]), "span": np.array([1000.0, 1000.0]), "zmin": np.zeros((n, n)), "zmax": zmax}
    cliff = {"pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0, "bounds": [-500, -500, 0, 500, 500, 900],
             "kind": "rock", "model": "landscape/rockcliff01.nif", "profile": prof}
    assert C.stands_inside(cliff, [-250, 0, 500])     # in the high half's rock
    assert not C.stands_inside(cliff, [250, 0, 500])  # over the low half: air in the box, not rock


def test_a_street_laid_on_a_deck_keeps_its_height_between_its_points():
    s = walk.samples([[0, 0, 500], [256, 0, 600]], 128)
    assert [q for _, q in s] == [(0, 0, 500), (128, 0, 550), (256, 0, 600)]
    assert all(len(q) == 2 for _, q in walk.samples([[0, 0], [256, 0, 600]], 128))


def _place(tmp, people):
    p = tmp / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "spaces" / "hold").mkdir()
    (p / "spaces" / "hold" / "space.json").write_text(json.dumps({"space_id": "hold", "parent": "exterior",
                                                                    "door_from": "d1", "copy_of": "s/hold"}))
    (p / "people.jsonl").write_text("".join(json.dumps(x) + "\n" for x in people))
    (p / "ledger.jsonl").write_text(json.dumps({"src": "S:1", "space": "exterior", "status": "placed"}) + "\n")
    rows = [{"id": "d1", "src": "S:1", "kind": "door", "door": {"to_space": "hold"}}, {"id": "x", "kind": "static"}]
    return p, rows


def test_cut_leaves_out_an_unreachable_room_nobody_uses(tmp_path):
    p, rows = _place(tmp_path, [])
    assert walk.cut("p", ["d1"], rows, p, log=lambda *_: None) == 1
    assert not (p / "spaces" / "hold").exists()
    assert [r["id"] for r in walk.io.read_jsonl(p / "spaces" / "exterior" / "refs.jsonl")] == ["x"]
    led = walk.io.read_jsonl(p / "ledger.jsonl")
    assert {(r["src"], r["status"]) for r in led} == {("S:1", "dropped"), ("*", "dropped")}


def test_cut_keeps_a_room_someone_lives_in(tmp_path):
    p, rows = _place(tmp_path, [{"id": "a", "home": "hold"}])
    assert walk.cut("p", ["d1"], rows, p, log=lambda *_: None) == 0
    assert (p / "spaces" / "hold").exists()


class _Nav:
    """A flat mesh of 100-unit squares (two triangles each) at the given (column, row) cells, neighbours over shared
    edges, as the build's navmesh is read."""

    def __init__(self, fk, cells, z=0.0):
        self.fk, self.space, self.links, self.doors = fk, "exterior", [], []
        verts, vid, tris = [], {}, []

        def v(x, y):
            if (x, y) not in vid:
                vid[(x, y)] = len(verts)
                verts.append([x * 100.0, y * 100.0, z])
            return vid[(x, y)]
        for cx, cy in cells:
            a, b, c, d = v(cx, cy), v(cx + 1, cy), v(cx + 1, cy + 1), v(cx, cy + 1)
            tris += [[a, b, c], [a, c, d]]
        self.verts, self.tri = np.asarray(verts, float), np.asarray(tris, int)
        edge_of = {}
        for i, t in enumerate(tris):
            for k in range(3):
                edge_of.setdefault(frozenset((t[k], t[(k + 1) % 3])), []).append(i)
        self.edge = np.full((len(tris), 3), -1, int)
        for i, t in enumerate(tris):
            for k in range(3):
                self.edge[i][k] = next((o for o in edge_of[frozenset((t[k], t[(k + 1) % 3]))] if o != i), -1)
        self.flags = np.zeros(len(tris), int)


def _town():
    """A street's ground 10 squares long and 3 wide with a hole cut across its lower two rows (a big static's
    collision), and a small island apart."""
    cells = [(x, y) for x in range(10) for y in range(3) if not (4 <= x < 6 and y < 2)]
    return {"navs": {"main": _Nav("main", cells), "isl": _Nav("isl", [(20, 0)])}}


def test_walkable_finds_the_main_network_and_not_holes_or_islands():
    ctx = _town()
    W = walk.Walkable(ctx, comp=C.components(ctx["navs"], {}))
    assert W.on((50, 50)) and W.on((500, 250))
    assert not W.on((500, 50))                 # in the hole
    assert not W.on((2050, 50))                # on the island
    assert not W.on((50, 50, 900))             # a point far above the mesh is another level


def test_mend_relays_a_stretch_off_the_network_along_the_mesh_and_patrols_follow():
    ctx = _town()
    W = walk.Walkable(ctx, comp=C.components(ctx["navs"], {}))
    street = {"id": "s", "points": [[50.0, 50.0], [950.0, 50.0]]}
    assert walk.off_network([street], [], W)[0]
    assert walk.mend(street, W) == 1
    assert walk.off_network([street], [], W)[0] == []
    assert street["points"][0] == [50.0, 50.0] and street["points"][-1] == [950.0, 50.0]
    assert max(q[1] for q in street["points"]) >= 200 - walk.ON_TOL      # it goes round by the top row
    from tools.places.draft import people
    beat = people.beats([{"points": [[50, 50], [500, 50], [950, 50]]}])
    assert people.patrol(beat, 0, W.on) == [[50, 50], [950, 50]]    # the point in the hole is left out
    assert people.patrol(people.beats([street]), 0, W.on)[0] == [50.0, 50.0]


def test_mend_leaves_a_street_with_no_way_on_the_mesh():
    ctx = _town()
    W = walk.Walkable(ctx, comp=C.components(ctx["navs"], {}))
    street = {"id": "s", "points": [[50.0, 50.0], [2050.0, 50.0]]}
    assert walk.mend(street, W) is None and street["points"] == [[50.0, 50.0], [2050.0, 50.0]]


class _Src:
    def __init__(self, beds):
        self.spaces = {"home": type("S", (), {"refs": beds})()}


def test_rehome_moves_a_sleeper_off_the_network_into_a_home_bed(tmp_path, monkeypatch):
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "spaces" / "home").mkdir()
    (p / "spaces" / "home" / "space.json").write_text(json.dumps({"space_id": "home", "parent": "exterior",
                                                                    "copy_of": "s/home"}))
    walk.io.write_jsonl(p / "spaces" / "exterior" / "refs.jsonl",
                        [{"id": "camp", "pos": [550, 50, 0]}, {"id": "near", "pos": [50, 50, 0]}])
    bed = {"space": "exterior", "ref": "camp", "radius": 128}
    walk.io.write_jsonl(p / "people.jsonl", [
        {"id": "g", "role": "guard", "bed": bed, "home": "exterior", "routine": [{"kind": "sleep", "at": dict(bed)}]},
        {"id": "r", "role": "resident", "bed": {"space": "home", "ref": "B"}, "home": "home"}])
    navs = {"main": _Nav("main", [(0, 0), (1, 0), (0, 1), (1, 1)]), "isl": _Nav("isl", [(5, 0)])}
    from tools.places.draft import interiors
    monkeypatch.setattr(interiors, "beds_in", lambda refs, *a: [{"ref": "B", "sleeps": 1}])
    W = walk.Walkable({"navs": navs}, comp=C.components(navs, {}))
    n = walk.rehome("p", W, {}, _Src([]), p, log=lambda *_: None)
    assert n == 1
    ppl = {q["id"]: q for q in walk.io.read_jsonl(p / "people.jsonl")}
    assert set(ppl) == {"g"}                                   # the resident gave up the only bed
    assert ppl["g"]["bed"]["space"] == "home" and ppl["g"]["home"] == "home"
    assert ppl["g"]["routine"][0]["at"]["space"] == "home"


def test_arrivals_puts_a_door_arrival_off_the_mesh_on_it_in_front_of_its_door(tmp_path):
    ctx = _town()
    W = walk.Walkable(ctx, comp=C.components(ctx["navs"], {}))
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "spaces" / "hold").mkdir()
    door = {"id": "d", "kind": "door", "pos": [150.0, -300.0, 0.0], "base": "x", "seat": {"mode": "ground"},
            "door": {"to_space": "hold", "to_ref": "b", "arrival": [150.0, -150.0, 0.0]}}
    walk.io.write_jsonl(p / "spaces" / "exterior" / "refs.jsonl", [door])
    walk.io.write_jsonl(p / "spaces" / "hold" / "refs.jsonl",
                        [{"id": "b", "kind": "door", "door": {"to_ref": "d", "to_pos": [150.0, -150.0, 0.0]}}])
    assert walk.arrivals("p", p, W, {}, log=lambda *_: None) == 1
    a = walk.io.read_jsonl(p / "spaces" / "exterior" / "refs.jsonl")[0]["door"]["arrival"]
    assert W.on(a) and a[1] > -150.0
    assert walk.io.read_jsonl(p / "spaces" / "hold" / "refs.jsonl")[0]["door"]["to_pos"] == a
    assert walk.arrivals("p", p, W, {}, log=lambda *_: None) == 0


def test_a_base_taking_its_stats_from_a_template_we_cannot_see_is_levelled():
    from tools.places.draft import people
    merchant = {"edid": "ArgMerchant", "race_edid": "ArgonianRace", "template": "Skyrim.esm:03DECB", "template_flags": "Stats"}
    assert not people.usable(merchant, {})
    assert people.usable(merchant, {"Skyrim.esm:03DECB": {"edid": "ArgTrader", "race_edid": "ArgonianRace"}})
    assert people.usable({**merchant, "template_flags": ""}, {})


def test_a_beast_of_the_source_is_no_person_to_build_on():
    from tools.places.draft import people
    assert not people.usable({"edid": "EncMarshFox", "race_edid": "FoxRace"}, {})
    assert not people.usable({"edid": "EncMarshBoar", "race_edid": "DLC2BoarRace"}, {})
    assert people.usable({"edid": "ArgCitizen", "race_edid": "ArgonianRaceVampire"}, {})
    blight = {"edid": "BogBlight01Ambush", "race_edid": "ArgonianRace", "ai": {"Aggression": "Aggressive"},
              "factions": [{"edid": "CreatureFaction"}, {"edid": "BogBlightFaction"}]}
    assert not people.usable(blight, {})                                   # a creature on the Argonian race
    assert not people.usable({**blight, "ai": {"Aggression": "Unaggressive"}}, {})
    assert not people.usable({**blight, "factions": []}, {})               # one that attacks on sight
    assert people.usable({**blight, "edid": "ArgTownsman", "factions": [], "ai": {"Aggression": "Unaggressive"}}, {})
    assert people.usable({"edid": "OldImperial", "race_edid": "ElderRace"}, {})


def _water(fk, cells, z):
    n = _Nav(fk, cells, z)
    n.flags |= C.WATER
    return n


def _link(a, ai, b, bi):
    """An edge link both ways between triangle ai of a (its edge 0) and triangle bi of b."""
    for n, i, o, j in ((a, ai, b, bi), (b, bi, a, ai)):
        n.links.append((0, o.fk, j))
        n.edge[i][0] = len(n.links) - 1
        n.flags[i] |= 1


def test_water_triangles_join_the_network_as_skyrims_do():
    shore, sea, deck = _Nav("shore", [(0, 0)]), _water("sea", [(1, 0)], -150.0), _Nav("deck", [(2, 0)], 250.0)
    _link(shore, 0, sea, 0)
    _link(sea, 1, deck, 0)
    comp = C.components({"shore": shore, "sea": sea, "deck": deck}, {})
    assert comp[("shore", 0)] == comp[("sea", 0)] == comp[("deck", 0)]
    assert not C.walked(sea, lambda x, y: 0.0).any()           # too deep to lay a street on
    sea.verts[:, 2] = -40.0
    assert C.walked(sea, lambda x, y: 0.0).all()               # a ford


def test_a_walkway_point_stands_on_the_deck_not_the_seabed_under_it(monkeypatch):
    sea = _water("sea", [(x, 0) for x in range(10)], -150.0)
    land = _Nav("land", [(x, y) for x in range(10) for y in (1, 2)], 0.0)

    def deck(x, y):
        if 700 <= x <= 900 and 100 <= y <= 300:
            return 1300.0          # a bridge high over the street
        return 250.0 if 300 <= x <= 600 and 0 <= y <= 100 else None

    def wet(x, y):
        return 0.0 if y < 100 else None

    def ground(x, y):
        return -150.0 if y < 100 else 0.0
    navs = {"land": land, "sea": sea}
    W = walk.Walkable({"navs": navs}, ground, deck, wet, comp=C.components(navs, {}))
    assert W.on((50, 150))                                                # on land
    assert W.on((800, 150))                                               # on land under a bridge
    assert not W.on((450, 50)) and "deck at z 250" in W.why((450, 50))   # over the deck: only the seabed under it
    assert not W.on((150, 50)) and "open water" in W.why((150, 50))      # beside the deck, in the water
    navs = {"deck": _Nav("deck", [(3, 0), (4, 0), (5, 0)], 245.0)}
    W = walk.Walkable({"navs": navs}, ground, deck, wet, comp=C.components(navs, {}))
    assert W.on((450, 30))                                                # the deck's own triangles, within DECK_TOL


def test_middle_line_runs_along_the_longer_side(monkeypatch):
    monkeypatch.setattr(geom, "model_bounds", lambda base: base["bounds"])
    bases = {"b": {"model": "dock.nif", "bounds": [[-160, -250, -400], [160, 250, 70]]}}
    pts = geom.middle_line({"base": "b", "pos": [1000.0, 0.0, 0.0], "rot": [0, 0, 0]}, bases, 100.0)
    assert len(pts) == 6 and all(abs(x - 1000.0) < 1e-6 for x, _ in pts)
    assert min(y for _, y in pts) == -250.0 and max(y for _, y in pts) == 250.0


def test_a_deck_reached_only_by_swimming_is_its_own_island_when_wading_is_asked():
    shore, sea, deck = _Nav("shore", [(0, 0)]), _water("sea", [(1, 0)], -150.0), _Nav("deck", [(2, 0)], 250.0)
    _link(shore, 0, sea, 0)
    _link(sea, 1, deck, 0)
    navs = {"shore": shore, "sea": sea, "deck": deck}
    comp = C.components(navs, {}, lambda x, y: 0.0)
    assert comp[("shore", 0)] != comp[("deck", 0)]
    sea.verts[:, 2] = -40.0                                    # a ford: waded, it joins
    comp = C.components(navs, {}, lambda x, y: 0.0)
    assert comp[("shore", 0)] == comp[("deck", 0)]


FLIGHT = {"axis": 0, "v": 0.0, "top": -256.0, "foot": 256.0, "us": [-240.0, 0.0, 240.0], "zs": [128.0, 0.0, -112.0]}
PIER = {"id": "pier", "base": "dock", "kind": "building", "pos": [1000.0, 2000.0, 250.0], "rot": [0.0, 0.0, 0.0],
        "scale": 1.0, "seat": {"mode": "stilts", "dz": 250.0}}


def test_a_flight_hangs_on_its_deck_top_end_at_the_edge_top_tread_at_the_decks_height():
    for d in ((1.0, 0.0), (0.0, 1.0), (-0.6, 0.8)):
        pos, rot, seat = walk.hang(FLIGHT, PIER, 253.0, (1000.0, 2000.0), d)
        assert math.isclose(pos[2], 253.0 - 128.0)                 # as Skyrim.esm's dock steps: no step under the deck
        assert seat == {"mode": "on", "on": "pier", "dz": round(pos[2] - 250.0, 2)}
        rz = rot[2]
        c, s = math.cos(rz), math.sin(rz)
        for u in (-256.0, 256.0):     # local (u, 0) in the world, as geom.contains_xy reads a ref's frame
            x, y = pos[0] + u * c, pos[1] - u * s
            t = (x - 1000.0) * d[0] + (y - 2000.0) * d[1]
            assert math.isclose(t, u + 256.0, abs_tol=0.05)     # the top end at the deck edge, the run along d


def _docks(monkeypatch):
    monkeypatch.setattr(walk, "flight", lambda base: FLIGHT if base.get("model") == "docksteps.nif" else None)
    monkeypatch.setattr(walk, "deck_rect", lambda base: (3.0, (-160.0, -256.0, 160.0, 256.0))
                        if base.get("model") == "dock.nif" else None)
    return {"dock": {"model": "dock.nif", "bounds": [[-160, -256, -400], [160, 256, 70]]},
            "steps": {"model": "docksteps.nif", "bounds": [[-256, -150, -500], [256, 150, 190]]},
            "ship": {"model": "ship.nif", "bounds": [[-400, -1000, -400], [600, 800, 1500]]}}


def test_the_sources_steps_that_abut_a_deck_off_its_height_are_hung_flush_on_it(monkeypatch):
    bases = _docks(monkeypatch)
    # the top end (local -256) against the pier's east edge (x 1160), the top tread 31 under the deck (253)
    low = {"id": "low", "base": "steps", "kind": "building", "pos": [1160.0 + 256.0 + 3.0, 2000.0, 94.0],
           "rot": [0.0, 0.0, 0.0], "scale": 1.0, "seat": {"mode": "stilts", "dz": 94.0, "foot": [1, 2, 3, 4]}}
    far = {**low, "id": "far", "pos": [3000.0, 2000.0, 94.0], "seat": {"mode": "stilts", "dz": 94.0}}
    deep = {**low, "id": "deep", "pos": [low["pos"][0], 2000.0, 20.0], "seat": {"mode": "stilts", "dz": 20.0}}
    rows = [dict(PIER), low, far, deep]
    assert walk.flush_steps(rows, bases, log=lambda *_: None) == 1
    assert low["pos"][2] == 125.0 and low["seat"] == {"foot": [1, 2, 3, 4], "mode": "on", "on": "pier", "dz": -125.0}
    assert far["seat"]["mode"] == "stilts" and deep["pos"][2] == 20.0     # no deck there; too far under to be its flight
    assert walk.flush_steps(rows, bases, log=lambda *_: None) == 0         # settled


def test_one_carrier_rule_for_the_drafter_and_the_build(monkeypatch):
    from tools.places.draft import overlap
    bases = _docks(monkeypatch)
    ship = {"id": "ship", "base": "ship", "kind": "building", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0,
            "seat": {"mode": "stilts"}}
    plank = {"id": "plank", "base": "dock", "kind": "building", "pos": [100.0, 0.0, 200.0], "rot": [0, 0, 0],
             "scale": 1.0, "seat": {"mode": "free"}}
    assert overlap.hits(plank, [ship], bases) == [ship]                    # a piece inside a ship
    for seat in ({"mode": "free", "carrier": "ship"}, {"mode": "on", "on": "ship", "dz": 200.0}):
        gang = {**plank, "seat": seat}
        assert overlap.hits(gang, [ship], bases) == []                     # the drafter lets its gangway rest on it
        things = [overlap.thing(r, bases) for r in (ship, gang)]
        assert C.rests(things[0], things[1]) and C.overlap_pairs(things) == []   # and so does the build's check
    assert C.overlap_pairs([overlap.thing(r, bases) for r in (ship, plank)])


def test_a_ship_of_several_pieces_carries_what_rests_on_it(monkeypatch):
    from tools.places.draft import overlap
    bases = _docks(monkeypatch)
    hull = {"id": "hull", "base": "ship", "kind": "building", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0,
            "seat": {"mode": "stilts"}}
    masts = {**hull, "id": "masts"}
    steps = {"id": "fl", "base": "steps", "kind": "building", "pos": [100.0, 0.0, 200.0], "rot": [0, 0, 0],
             "scale": 1.0, "seat": {"mode": "on", "on": "quay", "carrier": "hull"}}
    assert overlap.hits(steps, [hull, masts], bases) == [masts]
    steps["seat"]["carrier"] = ["hull", "masts"]
    assert overlap.hits(steps, [hull, masts], bases) == []
    pairs = C.overlap_pairs([overlap.thing(r, bases) for r in (hull, masts, steps)])
    assert not any("fl" in (a["id"], b["id"]) for a, b in pairs)          # the build's check agrees


def test_joins_are_laid_of_walkway_pieces_never_a_tent_or_a_flight(monkeypatch):
    monkeypatch.setattr(walk.io, "walkway_base", lambda: None)
    bases = {"dock": {"model": "architecture/docks/dockstrent01.nif", "bounds": [[-179, -256, -438], [157, 287, 64]]},
             "tent": {"model": "camp/tent01.nif"}, "steps": {"model": "architecture/docks/dockstepsdown01.nif"}}
    added = [{"id": f"t{i}", "base": "tent", "kind": "building", "why": "a cutters' tent", "src": None} for i in range(3)]
    flights = [{"id": f"s{i}", "base": "steps", "kind": "building", "why": "brings a deck down", "src": None} for i in range(2)]
    quay = [{"id": "q", "base": "dock", "kind": "building", "src": "X.esm:1"}]
    assert walk.walk_base(added + flights + quay, bases) == "dock"
    assert walk.walk_base(added, bases) is None


def test_a_deck_with_no_steps_of_the_source_takes_the_steps_of_its_own_kit(tmp_path, monkeypatch):
    monkeypatch.setattr(walk, "flight", lambda base: FLIGHT if "steps" in base.get("model", "") else None)
    cat = tmp_path / "bases.jsonl"
    rows = [{"key": "S:2", "edid": "DockStepsDown02", "model": "architecture/docks/dockstepsdown02.nif", "kind": "building", "nordic": False},
            {"key": "S:1", "edid": "DockStepsDown01", "model": "architecture/docks/dockstepsdown01.nif", "kind": "building", "nordic": False},
            {"key": "S:3", "edid": "RTDockStairs", "model": "architecture/riften/docks/rtdockstairs.nif", "kind": "building", "nordic": True},
            {"key": "S:4", "edid": "FarmSteps", "model": "architecture/farmhouse/steps01.nif", "kind": "building", "nordic": False},
            {"key": "S:5", "edid": "DockStrEnt01", "model": "architecture/docks/dockstrent01.nif", "kind": "building", "nordic": False}]
    cat.write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(walk, "deck_rect", lambda base: (0.0, (-160.0, -256.0, 160.0, 256.0))
                        if "dockstrent" in base.get("model", "") else None)
    bases = {"Q": {"model": "architecture/docks/dockstrent01.nif"}}
    quay = [{"id": "q", "base": "Q", "kind": "building", "pos": [0.0, 0.0, 100.0], "rot": [0, 0, 0], "scale": 1.0}]

    class G:
        @staticmethod
        def wet(x, y):
            return False
    assert walk.steps_bases(quay, bases, G, cat) == ["S:1", "S:2"]          # the docks' own steps, by name
    assert bases["S:1"]["edid"] == "DockStepsDown01"                      # known to the draft from then on


def test_a_flight_is_never_hung_across_a_decks_rail(monkeypatch):
    """A dock piece railed along its long sides: only its two open ends take a flight."""
    from tools.places import seat
    walk._RAILED.clear()
    rail = [[[x, -250.0 + k * 100, 60.0] for k in range(3)] for x in (-150.0, 150.0)]   # rail tops along x = +-150
    deck = [[[-150.0, -250.0, 0.0], [150.0, -250.0, 0.0], [150.0, 250.0, 0.0]]]
    monkeypatch.setattr(seat, "_collision_tris", lambda m: np.array(deck + rail, float))
    monkeypatch.setattr(walk, "deck_rect", lambda base: (0.0, (-150.0, -250.0, 150.0, 250.0)))
    rect = (-150.0, -250.0, 150.0, 250.0)
    assert [walk.railed({"model": "dockrail.nif"}, rect, e) for e in range(4)] == [False, False, True, True]


def _deck_over_land():
    """Ground ten squares long with a deck 250 over squares 3 to 5, joined to the ground at its west end (a flight)."""
    land, deck = _Nav("land", [(x, 0) for x in range(10)], 0.0), _Nav("deck", [(3, 0), (4, 0), (5, 0)], 250.0)
    _link(land, 4, deck, 0)
    navs = {"land": land, "deck": deck}
    return walk.Walkable({"navs": navs}, lambda x, y: 0.0, lambda x, y: 250.0 if 300 <= x <= 600 else None,
                         lambda x, y: None, comp=C.components(navs, {}))


def test_a_line_is_walked_at_the_level_it_comes_by_never_stepping_off_a_decks_edge():
    W = _deck_over_land()
    under = W.walked([(x + 50.0, 50.0) for x in range(0, 1000, 100)])
    assert all(w is not None and w[1] == 0.0 for w in under)             # along the ground, under the deck too
    off = W.walked([(450.0, 50.0), (550.0, 50.0), (650.0, 50.0)])
    assert off[0][1] == 250.0 and off[1][1] == 250.0 and off[2] is None   # found on the deck; no step off its end
    assert W.walked([(450.0, 50.0)], 0.0)[0][1] == 0.0                     # a height given is the level taken
    assert W.reaches((50.0, 50.0), (950.0, 50.0), 0.0, 0.0) and not W.reaches((50.0, 50.0), (450.0, 50.0), 0.0, 250.0)


def test_mend_takes_stretches_close_together_as_one_and_is_settled_after_one_pass():
    ctx = {"navs": {"main": _Nav("main", [(x, y) for x in range(30) for y in range(3)
                                           if not (y < 2 and (4 <= x < 6 or 10 <= x < 12))])}}
    W = walk.Walkable(ctx, comp=C.components(ctx["navs"], {}))
    street = {"id": "s", "points": [[50.0, 50.0], [2950.0, 50.0]]}
    assert walk.mend(street, W) == 1                                       # two holes 400 apart: one stretch
    assert walk.off_network([street], [], W)[0] == []
    again = {"id": "s", "points": [list(q) for q in street["points"]]}
    assert walk.mend(again, W) == 0 and again["points"] == street["points"]


def _folk():
    bed, town = {"space": "home", "ref": "B", "radius": 128}, {"space": "exterior", "radius": 4096}
    from tools.places.draft import people
    day = people.routine("resident", bed, town, {"space": "home", "radius": 1024}, town)
    return [{"id": f"p{k}", "name": f"N{k}", "role": "resident", "bed": bed, "work": town, "services": [],
             "routine": [dict(st) for st in day]} for k in range(3)] + [
        {"id": "boat", "name": "B", "role": "boatman", "services": [{"seq": 1, "kind": "boat-stop"}]}]


def test_a_promise_a_resident_keeps_goes_to_the_resident_whose_trade_says_it_and_makes_no_person():
    from tools.places.draft import people
    gives = [{"seq": 0, "give_kind_id": "rootworm-stop", "detail": "the root landing, where a handler calls the rootworm"},
             {"seq": 1, "give_kind_id": "boat-stop", "detail": "raft-masters"},
             {"seq": 2, "give_kind_id": "trader-general", "detail": "market trader"}]
    assert [p["role"] for p in people.service_people(gives)] == ["boatman", "merchant"]   # the others keep their numbers
    who = {"p1": {"name": "Cheeval-Xu", "trade": "rootworm handler at the root landing"}, "p0": {"trade": "fisher"}}
    runs = []
    for _ in range(2):      # the same inputs give the same rows
        folk = _folk()
        assert people.give_to_residents(folk, gives, who, "hist") == ["p1"]
        people.apply_identities(folk, who)
        assert people.give_to_residents(folk, gives, who, "hist") == []           # settled: nothing given twice
        runs.append(json.dumps(folk, sort_keys=True))
    assert runs[0] == runs[1]
    p1 = folk[1]
    assert p1["name"] == "Cheeval-Xu" and p1["services"][0]["kind"] == "rootworm-stop" and p1["role"] == "resident"
    assert p1["work"] == {"space": "exterior", "ref": "hist", "radius": 384}
    assert [st["kind"] for st in p1["routine"]] == ["sleep", "eat", "work", "eat", "wander"]
    assert folk[0]["services"] == [] and folk[2]["services"] == []
    folk = _folk()
    assert people.give_to_residents(folk, gives, {}, None) == ["p0"]             # nobody named: the first resident


def test_a_work_stop_at_a_thing_the_network_does_not_reach_moves_beside_it(tmp_path):
    ctx = _town()
    W = walk.Walkable(ctx, comp=C.components(ctx["navs"], {}))
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    walk.io.write_jsonl(p / "spaces" / "exterior" / "refs.jsonl",
                        [{"id": "hist", "pos": [500.0, -150.0, 0.0]}, {"id": "forge", "pos": [150.0, 50.0, 0.0]}])
    at = {"space": "exterior", "ref": "hist", "radius": 384}
    walk.io.write_jsonl(p / "people.jsonl", [
        {"id": "h", "work": dict(at), "routine": [{"kind": "work", "at": dict(at)}]},
        {"id": "s", "work": {"space": "exterior", "ref": "forge", "radius": 384}}])
    assert walk.stops("p", p, W, log=lambda *_: None) == 1
    h, s = walk.io.read_jsonl(p / "people.jsonl")
    assert "ref" not in h["work"] and W.on(h["work"]["pos"]) and h["routine"][0]["at"] == h["work"]
    assert s["work"]["ref"] == "forge"                                           # a stop the network reaches is kept
    assert walk.stops("p", p, W, log=lambda *_: None) == 0


def test_an_arrival_under_the_mesh_is_put_at_its_height_where_it_is(tmp_path):
    navs = {"main": _Nav("main", [(x, y) for x in range(4) for y in range(4)], 40.0)}
    W = walk.Walkable({"navs": navs}, comp=C.components(navs, {}))
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "spaces" / "hold").mkdir()
    door = {"id": "d", "kind": "door", "pos": [150.0, -100.0, 0.0], "base": "x", "seat": {"mode": "ground"},
            "door": {"to_space": "hold", "to_ref": "b", "arrival": [150.0, 150.0, 9.0]}}
    walk.io.write_jsonl(p / "spaces" / "exterior" / "refs.jsonl", [door])
    walk.io.write_jsonl(p / "spaces" / "hold" / "refs.jsonl",
                        [{"id": "b", "kind": "door", "door": {"to_ref": "d", "to_pos": [150.0, 150.0, 9.0]}}])
    assert walk.arrivals("p", p, W, {}, log=lambda *_: None) == 1
    assert walk.io.read_jsonl(p / "spaces" / "exterior" / "refs.jsonl")[0]["door"]["arrival"] == [150.0, 150.0, 40.0]
    assert walk.arrivals("p", p, W, {}, log=lambda *_: None) == 0


def test_the_flights_and_the_mend_give_the_same_rows_from_the_same_inputs(monkeypatch):
    bases = _docks(monkeypatch)
    out = []
    for _ in range(2):
        low = {"id": "low", "base": "steps", "kind": "building", "pos": [1419.0, 2000.0, 94.0], "rot": [0.0, 0.0, 0.0],
               "scale": 1.0, "seat": {"mode": "stilts", "dz": 94.0}}
        rows = [dict(PIER), low]
        walk.flush_steps(rows, bases, log=lambda *_: None)
        ctx = _town()
        W = walk.Walkable(ctx, comp=C.components(ctx["navs"], {}))
        street = {"id": "s", "points": [[50.0, 50.0], [950.0, 50.0]]}
        walk.mend(street, W)
        out.append(json.dumps([rows, street], sort_keys=True))
    assert out[0] == out[1]


def test_a_plugin_is_found_where_the_game_loads_it(tmp_path):
    from tools.navmesh import meshes
    data, stack = tmp_path / "Data", tmp_path / "MO2"
    (data).mkdir()
    (stack / "profiles" / meshes.PROFILE).mkdir(parents=True)
    (stack / "mods" / "bmv").mkdir(parents=True)
    (stack / "mods" / "bmv" / "North.esp").write_bytes(b"x")
    (stack / "profiles" / meshes.PROFILE / "modlist.txt").write_text("+bmv\n")
    (data / "Base.esm").write_bytes(b"x")
    assert meshes.plugin_file("Base.esm", data, stack) == data / "Base.esm"
    assert meshes.plugin_file("North.esp", data, stack) == stack / "mods" / "bmv" / "North.esp"
    assert meshes.plugin_file("Gone.esp", data, stack) is None


def test_each_travel_stop_has_its_own_operator_with_the_networks_destinations():
    """A boat stop's operator is a boatman at the landing, a coach stop's a carter where the road leaves the town
    (docs/design/travel-network.md); each operator's service carries the network's destinations, and a carter
    is chosen from a source actor that shows a carriage, never from a boatman's."""
    from tools.places.draft import people
    gives = [{"seq": 1, "give_kind_id": "boat-stop", "detail": "raft-masters"},
             {"seq": 2, "give_kind_id": "coach-stop", "detail": "the carters' yard"}]
    routes = {"boat": ["julo", "gul-tej"], "coach": ["stormhold"]}
    ops = people.service_people(gives, routes)
    assert [(p["role"], p["gives"][0]["destinations"]) for p in ops] == [("boatman", ["julo", "gul-tej"]),
                                                                       ("carter", ["stormhold"])]
    driver, sailor = {"edid": "CarriageDriver", "class": "Citizen"}, {"edid": "BoatCaptain", "class": "Citizen"}
    assert people.role_score(driver, "carter") > people.role_score(sailor, "carter")
    assert people.role_score(sailor, "boatman") > people.role_score(driver, "boatman")
    paths = [{"points": [[0, 0, 0], [500, 0, 0]]}, {"points": [[0, 0, 0], [0, 2000, 0]]}]
    assert people.road_end(paths, (0, 0)) == [0.0, 2000.0]
    assert people.road_end(paths, (0, 0), dry=lambda q: q[1] < 1000) == [500.0, 0.0]
    folk = [{"id": "c", "role": "boatman", "services": [people.service_row(gives[1], routes)]}]
    assert any("not its operator 'carter'" in b for b in people.service_problems(folk, gives, routes))


def test_an_arrival_whose_ground_moved_under_it_takes_the_meshs_height_where_it_is(tmp_path):
    ctx = _town()
    W = walk.Walkable(ctx, comp=C.components(ctx["navs"], {}))
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "spaces" / "hold").mkdir()
    door = {"id": "d", "kind": "door", "pos": [150.0, 50.0, -72.0], "base": "x", "seat": {"mode": "ground"},
            "door": {"to_space": "hold", "to_ref": "b", "arrival": [150.0, 150.0, -72.0]}}   # the land rose 72 since
    walk.io.write_jsonl(p / "spaces" / "exterior" / "refs.jsonl", [door])
    walk.io.write_jsonl(p / "spaces" / "hold" / "refs.jsonl",
                        [{"id": "b", "kind": "door", "door": {"to_ref": "d", "to_pos": [150.0, 150.0, -72.0]}}])
    assert walk.arrivals("p", p, W, {}, log=lambda *_: None) == 1
    a = walk.io.read_jsonl(p / "spaces" / "exterior" / "refs.jsonl")[0]["door"]["arrival"]
    assert a == [150.0, 150.0, 0.0]                                    # where it was, at the mesh's height
    assert walk.io.read_jsonl(p / "spaces" / "hold" / "refs.jsonl")[0]["door"]["to_pos"] == a


class _Bank:
    """Water under y 200, a face too steep to walk from there up to a bank `top` high from y 300 on; the mesh walks
    the bank's top only."""

    def __init__(self, top):
        self.top, self.main = top, np.ones(1, bool)

    def height(self, x, y):
        return -50.0 + (self.top + 50.0) * min(1.0, max(0.0, (y - 200.0) / 100.0))

    def found(self, p):
        return (0, 0.0, self.top) if p[1] >= 300.0 else (-1, float("inf"), None)

    def line_ok(self, pts):
        return [False] * len(pts)


def test_a_street_leaving_a_deck_for_a_bank_over_it_gets_one_flight_up_the_bank(monkeypatch):
    bases = _docks(monkeypatch)
    monkeypatch.setattr(walk, "geom_walk", lambda base: None)
    dock = {"id": "dock", "base": "dock", "kind": "building", "pos": [0.0, 0.0, 13.0], "rot": [0.0, 0.0, 0.0],
            "scale": 1.0, "seat": {"mode": "stilts", "dz": 13.0}}       # its deck 16 over the water, ending in the bank
    street = [{"id": "fx.path.01", "points": [[0.0, -200.0], [0.0, 600.0]]}]
    B = _Bank(150.0)
    got = walk.bank_stairs("fx", street, B, [dock], bases, ["steps"], B)
    assert len(got) == 1
    fl = got[0]
    assert fl["seat"]["on"] == "dock" and fl["why"].endswith(walk.BANK_WHY)
    assert math.isclose(fl["pos"][2] + FLIGHT["zs"][0], 150.0)          # its top tread at the bank top's height
    top = walk.to_world(fl, FLIGHT["top"], FLIGHT["v"])
    assert abs(top[0]) < 0.1 and 300.0 <= top[1] <= 320.0               # its top end at the brink, on the deck's line
    assert walk.bank_stairs("fx", street, B, [dock, fl], bases, ["steps"], B) == []   # that end has its flight
    low = _Bank(40.0)                                                   # a bank a step over the deck: the mesh walks it
    assert walk.bank_stairs("fx", street, low, [dock], bases, ["steps"], low) == []


def test_a_flights_foot_lands_on_the_bank_or_a_shallow_ford_never_where_the_mesh_would_be_swum():
    """The water stands at 0 over a shore whose bed falls from 20 under it to 64 under it: a foot comes down on the
    shallow half, never where the bed is a wade's depth down (the mesh under the foot falls below it and is swum)."""
    shallow, deep = _Nav("shallow", [(0, 0), (1, 0)], -20.0), _Nav("deep", [(2, 0), (3, 0)], -64.0)
    _link(shallow, 2, deep, 0)
    navs = {"shallow": shallow, "deep": deep}
    W = walk.Walkable({"navs": navs}, lambda x, y: -20.0 if x < 200 else -64.0, None, lambda x, y: 0.0,
                      comp=C.components(navs, {}))
    assert walk.lands(W, (100.0, 50.0, -20.0))
    assert not walk.lands(W, (300.0, 50.0, -64.0))
    dry = walk.Walkable({"navs": navs}, lambda x, y: -64.0, None, lambda x, y: None, comp=C.components(navs, {}))
    assert walk.lands(dry, (300.0, 50.0, -64.0))           # no water there: dry ground at any height


def test_a_source_with_no_person_to_build_on_takes_its_people_from_black_marsh():
    from types import SimpleNamespace as NS
    from tools.places.draft import people
    fox = {"edid": "EncMarshFox", "race_edid": "FoxRace"}
    guard = {"edid": "ArgGuard", "race_edid": "ArgonianRace", "class_edid": "CombatWarrior1H"}
    src = NS(spaces={"exterior": NS(refs=[{"kind": "actor", "base": "k:fox"}])}, npcs={"k:fox": fox})
    town = NS(spaces={"exterior": NS(refs=[{"kind": "actor", "base": "b:guard"}])}, npcs={"b:guard": guard})
    loaded = []
    pool, npcs, frm = people.base_pool(src, {}, lambda sid: loaded.append(sid) or town)
    assert frm == list(people.PEOPLE_FALLBACK) and loaded == list(people.PEOPLE_FALLBACK)
    assert people.base_picker(pool, npcs)("guard") == "b:guard"
    folk = [{"id": "p1", "role": "guard", "base_from": "k:fox"}, {"id": "p2", "role": "guard", "base_from": None}]
    assert people.rebase(folk, src.npcs, pool, npcs) == ["p1", "p2"]
    assert {p["base_from"] for p in folk} == {"b:guard"}
    # a source with people of its own keeps them, and nothing is loaded
    src2 = NS(spaces=town.spaces, npcs=town.npcs)
    assert people.base_pool(src2, {}, lambda sid: 1 / 0)[2] == []


def test_two_pieces_set_on_one_building_rest_together():
    """A door and the walkway off its porch, both set `on` their building, stand in each other as the source laid them;
    two things on the ground do not."""
    door = {"id": "d", "seat": {"mode": "on", "on": "house", "dz": 9.0}}
    walkway = {"id": "w", "seat": {"mode": "on", "on": "house", "dz": -53.0}}
    assert C.rests(door, walkway)
    assert not C.rests({"id": "a", "seat": {"mode": "ground"}}, {"id": "b", "seat": {"mode": "ground"}})


def _room(p, sid, copy_of, refs=()):
    (p / "spaces" / sid).mkdir(parents=True)
    (p / "spaces" / sid / "space.json").write_text(json.dumps({"space_id": sid, "parent": "exterior",
                                                                "copy_of": copy_of}))
    if refs:
        walk.io.write_jsonl(p / "spaces" / sid / "refs.jsonl", list(refs))


def _other_town(refs, bases):
    return type("B", (), {"spaces": {"Bunk": type("S", (), {"refs": refs})()}, "bases": bases})()


def test_room_beds_reads_a_room_copied_from_another_source_and_beds_added_in_a_room(tmp_path, monkeypatch):
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    _room(p, "Bunk", "other.town/Bunk")
    _room(p, "Hut", "own.town/Hut", [{"id": "added.bed", "kind": "furniture", "base": "D"}])
    other = _other_town([{"id": "b1", "kind": "furniture", "base": "S", "pos": [0, 0, 0]}],
                        {"S": {"edid": "ALPAFurnSingleBed01R"}})
    monkeypatch.setattr(walk, "_bundle", lambda sid: other)
    src = type("Src", (), {"meta": {"bundle_id": "src.own.town"},
                           "spaces": {"Hut": type("S", (), {"refs": []})()}})()

    def sp(s):
        return json.loads((p / "spaces" / s / "space.json").read_text())
    assert walk.room_beds(sp("Bunk"), p / "spaces" / "Bunk", src, {}) == [{"ref": "b1", "sleeps": 1}]
    assert walk.room_beds(sp("Hut"), p / "spaces" / "Hut", src, {"D": {"edid": "ALPAFurnDoubleBed01L"}}) == \
        [{"ref": "added.bed", "sleeps": 2}]


def test_rehome_gives_a_bedless_sleeper_a_bed_of_a_room_copied_from_another_source(tmp_path, monkeypatch):
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    walk.io.write_jsonl(p / "spaces" / "exterior" / "refs.jsonl", [])
    _room(p, "Bunk", "other.town/Bunk")
    walk.io.write_jsonl(p / "people.jsonl", [{"id": "g", "role": "guard", "bed": None, "home": None,
                                             "routine": [{"kind": "sleep", "at": None}]}])
    other = _other_town([{"id": "b1", "kind": "furniture", "base": "S", "pos": [0, 0, 0]}],
                        {"S": {"edid": "ALPAFurnSingleBed01R"}})
    monkeypatch.setattr(walk, "_bundle", lambda sid: other)
    navs = {"main": _Nav("main", [(0, 0), (1, 0)])}
    W = walk.Walkable({"navs": navs}, comp=C.components(navs, {}))
    src = type("Src", (), {"meta": {"bundle_id": "src.own.town"}, "spaces": {}})()
    assert walk.rehome("p", W, {}, src, p, log=lambda *_: None) == 1
    g = walk.io.read_jsonl(p / "people.jsonl")[0]
    assert g["bed"]["space"] == "Bunk" and g["bed"]["ref"] == "b1" and g["routine"][0]["at"]["ref"] == "b1"


def test_a_piece_from_the_source_water_stands_on_carried_ground_and_only_dry_land_in_our_water_moves():
    from tools.places.draft.run import water_kept
    assert water_kept(True, False)        # the source's water, our (carried) ground: kept, its legs sunk
    assert water_kept(True, True) and water_kept(False, False)
    assert not water_kept(False, True)    # the source's dry land in our water: nudged or dropped


def test_a_ships_hull_is_walked_on_its_deck_but_not_its_sails():
    from tools.places.draft import paths
    assert paths.walked({"model": "architecture/ships/imperialship01base.nif"})
    assert not paths.walked({"model": "architecture/ships/imperialship01sail.nif"})


def test_rehome_never_moves_one_of_a_household_alone(tmp_path, monkeypatch):
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "spaces" / "home").mkdir()
    (p / "spaces" / "home" / "space.json").write_text(json.dumps({"space_id": "home", "parent": "exterior",
                                                                    "copy_of": "s/home"}))
    walk.io.write_jsonl(p / "spaces" / "exterior" / "refs.jsonl", [{"id": "camp", "pos": [550, 50, 0]}])
    bed = {"space": "exterior", "ref": "camp", "radius": 128}
    hh = {"id": "p.household.tent"}
    walk.io.write_jsonl(p / "people.jsonl", [
        {"id": "a", "role": "guard", "bed": bed, "home": "exterior", "household": hh},
        {"id": "b", "role": "guard", "bed": bed, "home": "exterior", "household": hh}])
    navs = {"main": _Nav("main", [(0, 0), (1, 0), (0, 1), (1, 1)]), "isl": _Nav("isl", [(5, 0)])}
    from tools.places.draft import interiors
    monkeypatch.setattr(interiors, "beds_in", lambda refs, *a: [{"ref": "B", "sleeps": 2}])
    W = walk.Walkable({"navs": navs}, comp=C.components(navs, {}))
    said = []
    assert walk.rehome("p", W, {}, _Src([]), p, log=said.append) == 0
    assert all(q["home"] == "exterior" for q in walk.io.read_jsonl(p / "people.jsonl"))
    assert any("rehouse" in m for m in said)


def test_the_streets_are_laid_at_most_twice():
    assert walk.keep_laying(1, 5)          # laid once and moved: prove them on the mesh built with them
    assert not walk.keep_laying(1, 0)      # settled
    assert not walk.keep_laying(2, 3)      # laid twice and still moving: no third whole build


def test_the_streets_stage_refuses_to_change_who_lives_where(tmp_path, monkeypatch):
    import pytest
    p = tmp_path / "p"
    p.mkdir()
    walk.io.write_jsonl(p / "people.jsonl", [{"id": "a", "home": "h1", "bed": {"space": "h1", "ref": "B1"}}])
    before = (p / "people.jsonl").read_text()

    def scramble(place_id, places, out, log, first):
        walk.io.write_jsonl(places / place_id / "people.jsonl",
                            [{"id": "a", "home": "h2", "bed": {"space": "h2", "ref": "B2"}}])
        return 1
    monkeypatch.setattr(walk, "_join", scramble)
    with pytest.raises(walk.HomesMoved):
        walk.join("p", places=tmp_path)
    assert (p / "people.jsonl").read_text() == before


def test_a_point_off_the_network_says_what_it_is_laid_on():
    import numpy as np
    from tools.places.draft.walk import off_network_cause
    bank = lambda x, y: x * 1.2               # land rising 1.2 in 1: a 50-degree bank
    main = np.array([[60.0, 60.0, 0.0], [500.0, 0.0, 0.0]])
    s = off_network_cause([0.0, 0.0, 132.0], bank, main)
    assert "laid on a bank of 50 degrees: too steep to walk" in s
    assert "laid 132 units above the ground" in s
    assert "the main walkable mesh is 85 units north-east" in s
    flat = lambda x, y: 10.0
    s = off_network_cause([0.0, 0.0, 20.0], flat, main)
    assert "on land of 0 degrees" in s and "above the ground" not in s


def test_the_fast_phase_leaves_a_stale_acceptance_to_the_built_check():
    from tools.places.draft.check import fast_overlap_fails
    fails = ["a stands inside b", "stale accepted entry overlap ['x', 'y']: no finding names them now; delete it"]
    assert fast_overlap_fails(fails) == ["a stands inside b"]


def test_a_viaduct_is_a_walkway_over_water():
    """The city kit's viaducts (arggidviaduct_*.nif) carry the Watch Track over the delta channel: a street over them
    crosses water on a walkway."""
    from tools.places.draft import paths
    assert paths.walked({"model": "argonia/gideon/arggidviaduct_cfbd28806.nif"})
    assert not paths.walked({"model": "argonia/gideon/arggidwatchdrum.nif"})
