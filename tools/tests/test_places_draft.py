"""The place draft and seating on a synthetic source and ground (tools/tests/places_fixture.py)."""
import json
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import places_fixture as F  # noqa: E402

from tools.places import seat  # noqa: E402
from tools.places.draft import check, geom, io, lights, people, render, run  # noqa: E402


@pytest.fixture(scope="module")
def fx(tmp_path_factory):
    """The draft over the fixture's own catalogue (the station the record promises is added from it), never the
    tree's out/places/catalogue."""
    root = F.build(tmp_path_factory.mktemp("places"))
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(io, "CATALOGUE", F.catalogue(root))
        mp.setattr(io, "_stations", None)
        mp.setattr(lights, "_lights", None)
        counts = run.draft("fx", root / "bundles", root / "places", record=(F.RECORD, F.GIVES))
        _plan(root / "places" / "fx")
        yield root, counts


def _plan(pdir: Path) -> None:
    """The agent's plan against the record (place-plan): every look line delivered, every standing building of the
    source judged kept."""
    place = json.loads((pdir / "place.json").read_text())
    refs = [json.loads(line) for line in (pdir / "spaces/exterior/refs.jsonl").read_text().splitlines()]
    clusters = sorted({r["cluster"] for r in refs if r.get("kind") == "building" and r.get("src") and r.get("cluster")})
    place.setdefault("draft", {})["plan"] = {
        "look": [{"line": "a river town of houses and a hall", "by": "S0 S1 S2 HALL"},
                 {"line": "a pier on the river", "by": "PIER"}],
        "structures": [{"cluster": c, "what": "source building", "verdict": "kept", "why": "the record's town"}
                       for c in clusters]}
    (pdir / "place.json").write_text(json.dumps(place, indent=1))


def test_ground_queries(tmp_path):
    root = F.build(tmp_path)
    g = seat.Ground.load(root / "bundles" / "ground.fx")
    for x, y in ((38000.0, 1500.0), (41000.5, -700.25), (36864.0, 0.0)):
        assert g.height(x, y) == pytest.approx(F.our_height(x, y), abs=8.0)
    assert g.wet(42000, 0) and not g.wet(38000, 0)
    assert g.slope(39000, 3000) == pytest.approx(math.degrees(math.atan(0.08)), abs=0.5)
    a = g.at(39000, 3000)
    assert set(a) >= {"ground", "water", "slope", "normal", "sha"} and a["sha"] == "bbb"


def test_seat_rules(tmp_path):
    root = F.build(tmp_path)
    g = seat.Ground.load(root / "bundles" / "ground.fx")
    base = {"id": "a", "pos": [38000.0, 0.0, 999.0], "rot": [0, 0, 0]}
    h = g.height(38000, 0)
    assert seat.seat_z({**base, "seat": {"mode": "above", "dz": 50}}, g) == pytest.approx(h + 50, abs=0.01)
    assert seat.seat_z({**base, "seat": {"mode": "free"}}, g) == 999.0
    w = {**base, "pos": [42000.0, 0.0, 0.0], "seat": {"mode": "water", "dz": -5}}
    assert seat.seat_z(w, g) == pytest.approx(-5)
    sup = {**base, "id": "t", "pos": [38000.0, 0.0, 0.0], "seat": {"mode": "above", "dz": 0}}
    on = {**base, "id": "b", "pos": [38000.0, 0.0, 0.0], "seat": {"mode": "on", "on": "t", "dz": 80}}
    refs = [on, sup]
    seat.seat_all(refs, g)
    assert on["pos"][2] == pytest.approx(sup["pos"][2] + 80)
    footed = {**base, "seat": {"mode": "ground", "dz": 0, "foot": [300, 300]}}
    assert seat.seat_z(footed, g) <= h   # the lowest ground under the footprint


def test_patches_shift_vertices(tmp_path):
    root = F.build(tmp_path)
    g = seat.Ground.load(root / "bundles" / "ground.fx")
    before = g.vertex(9 * 32 + 3, 4)
    g.apply_patches([{"cell": [9, 0], "verts": [[4, 3, 25.0]]}])
    assert g.vertex(9 * 32 + 3, 4) == pytest.approx(before + 25)


def test_draft_passes_its_checks(fx):
    root, counts = fx
    from tools.places.draft import edges
    edges.baseline("fx", root / "places")   # the fixture's bare door aprons are owed, as a real place's are (14c ratchet)
    owed = root.parent / "newworld/sources/cast_owed.json"   # its people are the draft's own, no cast judged by a hand
    owed.parent.mkdir(parents=True, exist_ok=True)
    owed.write_text('{"fx": "a fixture"}')
    assert check.check("fx", root / "bundles", root / "places", gives=F.GIVES) == []
    place = json.loads((root / "places/fx/place.json").read_text())
    assert check.plan_checks({}, []) and check.plan_checks(place, []) == []
    assert counts["interiors"] == 4            # three houses share one source interior: three copies, and the hall
    assert counts["people"]["boatman"] == 1 and counts["people"]["guard"] >= 2


def test_fit_turns_the_town_onto_our_river(fx):
    root, _ = fx
    place = json.loads((root / "places" / "fx" / "place.json").read_text())
    # the source's river is to its south; ours is to the east of the anchor: the town turns to face it
    assert 200 <= place["fit"]["rot_deg"] <= 340
    refs = [json.loads(line) for line in (root / "places/fx/spaces/exterior/refs.jsonl").read_text().splitlines()]
    pier = next(r for r in refs if r["src"] == "PIER")
    g = seat.Ground.load(root / "bundles" / "ground.fx")
    assert g.wet(pier["pos"][0], pier["pos"][1])
    assert pier["seat"]["mode"] == "stilts"
    houses = [r for r in refs if r["src"] in ("S0", "S1", "S2", "HALL")]
    assert houses and not any(g.wet(r["pos"][0], r["pos"][1]) for r in houses)


def test_seating_measured_not_copied(fx):
    root, _ = fx
    refs = {r["src"]: r for r in (json.loads(line) for line in
                                  (root / "places/fx/spaces/exterior/refs.jsonl").read_text().splitlines())}
    assert refs["BWL"]["seat"]["mode"] == "on" and refs["BWL"]["seat"]["on"] == refs["TBL"]["id"]
    assert refs["S0"]["seat"]["mode"] == "ground" and refs["S0"]["seat"]["dz"] == pytest.approx(-20 + 0.08 * 250, abs=1)
    # (sunk 20 at its origin on a slope of 0.08: level with the lowest ground under its 500-deep footprint)
    assert refs["NB"]["base"] == "T.esm:000004"     # the Nordic banner replaced by the agent's choice


def test_ledger_accounts_for_every_source_ref(fx):
    root, _ = fx
    ledger = [json.loads(line) for line in (root / "places/fx/ledger.jsonl").read_text().splitlines()]
    srcs = {(r["space"], r["src"]) for r in ledger}
    assert ("exterior", "TR0") in srcs and ("HouseInt", "*") in srcs
    assert all(r.get("why") for r in ledger if r["status"] == "dropped")


def test_reseat_is_idempotent(fx, monkeypatch):
    root, _ = fx
    seat.reseat_place("fx", root / "bundles", root / "places")
    p = root / "places/fx/spaces/exterior/refs.jsonl"
    first = p.read_text()
    assert seat.reseat_place("fx", root / "bundles", root / "places") == 0
    assert p.read_text() == first


def test_draft_is_deterministic(fx, tmp_path):
    root, _ = fx
    other = F.build(tmp_path)
    run.draft("fx", other / "bundles", other / "places", record=(F.RECORD, F.GIVES))
    for name in ("spaces/exterior/refs.jsonl", "people.jsonl", "paths.jsonl", "clear.jsonl", "ledger.jsonl"):
        assert (root / "places/fx" / name).read_text() == (other / "places/fx" / name).read_text(), name


def test_check_catches_a_floating_ref(fx, tmp_path):
    root, _ = fx
    import shutil
    copy = tmp_path / "c"
    shutil.copytree(root, copy)
    p = copy / "places/fx/spaces/exterior/refs.jsonl"
    rows = [json.loads(line) for line in p.read_text().splitlines()]
    rows[0]["pos"][2] += 300
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    (copy / "places/fx/people.jsonl").write_text("")
    bad = check.check("fx", copy / "bundles", copy / "places", gives=F.GIVES)
    assert any("not seated" in b for b in bad) and any("nobody giving it" in b for b in bad)


def test_service_people_merge_trainers_and_rooms():
    ps = people.service_people(F.GIVES)
    roles = sorted(p["role"] for p in ps)
    assert roles == ["boatman", "innkeeper", "merchant"]
    trader = next(p for p in ps if p["role"] == "merchant")
    assert {g["kind"] for g in trader["gives"]} == {"trader-general", "trainer"}


def test_render_writes_pngs(fx):
    root, _ = fx
    out = render.render("fx", root / "bundles", root / "places", out=root / "renders")
    assert all(p.exists() and p.stat().st_size > 1000 for p in out)


def test_xf_compose():
    xf = geom.Xf((0, 0), (10, 0), 0.0).then(5, 0, math.pi / 2, (10, 0))
    x, y = xf.pt(1, 0)
    assert (round(x, 6), round(y, 6)) == (15.0, -1.0)


def test_check_refuses_a_large_or_waterline_patch(fx, tmp_path):
    root, _ = fx
    import shutil
    copy = tmp_path / "c"
    shutil.copytree(root, copy)
    # cell (10, 0) holds our river's edge at x = 40000 (col 24): lift a wet point across the waterline, far past the bound
    (copy / "places/fx/land.jsonl").write_text(json.dumps({"cell": [10, 0], "verts": [[4, 30, 400.0]], "why": "t"}) + "\n")
    bad = check.check("fx", copy / "bundles", copy / "places", gives=F.GIVES)
    assert any("bound" in b for b in bad) and any("waterline" in b for b in bad)


def test_innkeeper_keeps_the_inn_all_night(fx):
    root, _ = fx
    folk = [json.loads(line) for line in (root / "places/fx/people.jsonl").read_text().splitlines()]
    inn = next(p for p in folk if p["role"] == "innkeeper")
    assert inn["bed"] is None and [s["hours"] for s in inn["routine"]] == [24]


def test_patches_never_fill_water(fx):
    root, _ = fx
    land = [json.loads(line) for line in (root / "places/fx/land.jsonl").read_text().splitlines()]
    assert all(abs(v[2]) <= 105 for p in land for v in p["verts"])


def test_nordic_review_outranks_the_folder_rule(tmp_path):
    from tools.places.draft import io as dio
    p = tmp_path / "review.jsonl"
    p.write_text('{"base": "A:1", "verdict": "neutral", "why": "leaves"}\n'
                 '{"base": "A:2", "verdict": "nordic", "why": "planter", "replace": {"base": "K:9"}}\n')
    rv = dio.nordic_review(p)
    assert not dio.is_nordic("A:1", {"nordic": True}, rv)
    assert dio.is_nordic("A:2", {"nordic": False}, rv)
    assert dio.is_nordic("A:3", {"nordic": True}, rv)        # unreviewed: the folder rule stands
    # the place's own replacements stand alone: the review replaces nothing, and a Nordic replacement is refused
    refused = []
    rep = dio.replacements({"replace": {"A:5": "K:5", "A:1": "K:1"}}, {"K:1": {"nordic": True}}, refused)
    assert rep == {"A:5": {"base": "K:5"}}
    assert refused == ["replace A:1 -> refused: the replacement is a Nordic piece (decision 0006)"]


def test_a_copied_rooms_nordic_pieces_follow_the_review():
    from tools.places.draft import adds
    review = {"J:1": {"base": "J:1", "verdict": "neutral", "why": "a stone house's shell, plain stone and thatch"},
              "J:2": {"base": "J:2", "verdict": "nordic", "why": "a carved dragon post"}}
    bases = {"J:1": {"nordic": True}, "J:2": {"nordic": False}, "J:3": {"nordic": True}, "J:4": {"nordic": False}}
    assert adds.room_nordic({"J:1", "J:2", "J:3", "J:4", "J:5"}, bases, review) == {"J:2", "J:3"}


def test_a_placed_bases_nordic_check_follows_the_review():
    from tools.places.draft import check
    review = {"J:1": {"base": "J:1", "verdict": "neutral", "why": "a plain stone house"}}
    assert check.added_nordic("J:1", {"nordic": True, "edid": "Stonehouse"}, review) is None
    assert check.added_nordic("J:2", {"nordic": True, "edid": "NordPost"}, review) == " from outside the source place"
    assert check.added_nordic("J:1", {"nordic": False, "edid": "DoomstoneLord"}, review) == " (a Nordic sign)"


def test_a_copied_rooms_nordic_check_follows_the_review(tmp_path, monkeypatch):
    from types import SimpleNamespace as NS
    from tools.places.draft import check, io as dio
    room = tmp_path / "spaces" / "Hut"
    room.mkdir(parents=True)
    (room / "space.json").write_text('{"space_id": "Hut", "copy_of": "other/Hut", "added": true}')
    (room / "refs.jsonl").write_text("")
    cell = NS(refs=[{"id": "S:1", "base": "J:1", "kind": "building"}, {"id": "S:2", "base": "J:2", "kind": "static"}])
    monkeypatch.setattr(dio, "copied_space", lambda *a, **k: cell)
    monkeypatch.setattr(dio, "catalogue_bases", lambda keys, *a: {"J:1": {"nordic": True}, "J:2": {"nordic": True}})
    monkeypatch.setattr(dio, "nordic_review", lambda *a: {"J:1": {"base": "J:1", "verdict": "neutral", "why": "plain"}})
    assert check.nordic_in_copies(tmp_path, NS(meta={"source_id": "mine"}), {}) == ["Hut/S:2 keeps a Nordic base J:2"]


def test_a_kit_made_rooms_added_nordic_base_is_reported_by_its_folder(tmp_path, monkeypatch):
    """A room taken in from the kit has no space_id of its own: the finding says its folder, and never breaks."""
    from types import SimpleNamespace as NS
    from tools.places.draft import check, io as dio
    room = tmp_path / "spaces" / "Hut"
    room.mkdir(parents=True)
    (room / "space.json").write_text('{"copy_of": "other/Hut", "cut": {"empty": true}, "kit": {"room": "Hut"}}')
    (room / "refs.jsonl").write_text('{"id": "p.1", "base": "J:3"}\n')
    monkeypatch.setattr(dio, "copied_space", lambda *a, **k: NS(refs=[]))
    monkeypatch.setattr(dio, "nordic_review", lambda *a: {})
    assert check.nordic_in_copies(tmp_path, NS(meta={"source_id": "mine"}), {"J:3": {"nordic": True}}) == ["Hut/p.1 adds a Nordic base J:3"]


def test_the_place_s_own_source_room_keeps_its_pieces_and_only_a_swapped_base_is_judged(tmp_path, monkeypatch):
    """A room of the place's own source is carried as it comes (its Nordic-modelled load door is BM&V's own); a row
    that swaps in a Nordic base from elsewhere is still a fault."""
    from types import SimpleNamespace as NS
    from tools.places.draft import check, io as dio
    room = tmp_path / "spaces" / "Hut"
    room.mkdir(parents=True)
    (room / "space.json").write_text('{"space_id": "Hut", "copy_of": "mine/Hut"}')
    (room / "refs.jsonl").write_text('{"id": "p.2", "src": "S:2", "base": "J:3"}\n{"id": "p.3", "base": "J:1"}\n')
    cell = NS(refs=[{"id": "S:1", "base": "J:1", "kind": "door"}, {"id": "S:2", "base": "J:2", "kind": "static"}])
    monkeypatch.setattr(dio, "copied_space", lambda *a, **k: cell)
    monkeypatch.setattr(dio, "nordic_review", lambda *a: {})
    bases = {"J:1": {"nordic": True}, "J:2": {"nordic": True}, "J:3": {"nordic": True}}
    assert check.nordic_in_copies(tmp_path, NS(meta={"source_id": "mine"}), bases) == ["Hut/S:2 keeps a Nordic base J:3"]


def test_an_added_doors_arrival_on_a_deck_keeps_its_height():
    from types import SimpleNamespace as NS
    from tools.places.draft import adds

    class G:
        def height(self, x, y):
            return -80.0          # the river bed under a moored ship

    back = {"id": "S:2", "base": "D:1", "kind": "door", "pos": [0, 0, 0], "rot": [0, 0, 0],
            "door": {"to_space": "exterior", "to_ref": "S:1"}}
    sp = NS(refs=[back], meta={"name": "Hold"})
    src = NS(spaces={"Hold": sp}, bases={})
    for arrival, z in (([10.0, 20.0, 95.0], 95.0), ([10.0, 20.0], -80.0)):
        door = {"id": "p.door", "pos": [0, 0, 83.0], "rot": [0, 0, 0]}
        adds.room("p", door, {"copy_of": "s/Hold", "arrival": arrival}, src, {}, set(), G())
        assert door["door"]["arrival"] == [10.0, 20.0, z]


def test_a_replacement_keeps_the_walking_top():
    from tools.places.draft import io as dio
    steps = {"edid": "DockStepsDown02", "bounds": [[-258, -150, -508], [257, 157, 190]]}
    flat = {"edid": "DLC2RRDockStr02", "bounds": [[-158, -269, -440], [153, 287, 74]]}
    steps2 = {"edid": "OtherSteps", "bounds": [[-200, -150, -480], [200, 150, 180]]}
    bases = {"A:7": steps, "K:7": flat, "K:8": steps2}
    refused = []
    assert dio.replacements({"replace": {"A:7": "K:7"}}, bases, refused) == {}
    assert refused and "walking top" in refused[0]
    assert dio.replacements({"replace": {"A:7": "K:8"}}, bases) == {"A:7": {"base": "K:8"}}
    assert dio.keeps_function({"edid": "Lamp", "bounds": [[0, 0, 0], [1, 1, 300]]}, {"bounds": [[0, 0, 0], [1, 1, 10]]})


def test_arrival_inside_a_body_but_not_on_top_of_it():
    from tools.places.draft import geom
    bases = {"B:1": {"key": "B:1", "bounds": [[-100, -100, 0], [100, 100, 300]], "model": "x/house.nif"}}
    house = {"base": "B:1", "kind": "building", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1}
    assert geom.stands_in(house, bases, (10, 10, 0))
    assert not geom.stands_in(house, bases, (95, 0, 0))       # outside the 0.8 share in plan
    assert not geom.stands_in(house, bases, (10, 10, 300))     # standing on its top
    road = {"base": "R:1", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1}
    bases["R:1"] = {"key": "R:1", "bounds": [[-200, -200, -40], [200, 200, 20]], "model": "x/road.nif"}
    assert geom.stand_height(0, 0, 0.0, [road], bases) == 20     # one steps onto a low road


def test_plant_inside_a_placed_thing_is_cleared():
    from tools.places.draft import clear
    bases = {"B:1": {"key": "B:1", "bounds": [[-100, -100, 0], [100, 100, 300]], "model": "x/rock.nif"}}
    rock = {"id": "r", "base": "B:1", "kind": "rock", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1}
    inside = {"id": "p1", "base": "T:1", "kind": "tree", "pos": [90, 0, 10]}
    outside = {"id": "p2", "base": "T:1", "kind": "tree", "pos": [150, 0, 10]}
    assert clear.inside_placed(inside, [rock], bases)
    assert clear.stray([inside, outside], set(), [rock], bases, []) == ["world plant p1 (T:1) stands in r"]
    assert clear.stray([inside], {"p1"}, [rock], bases, []) == []


def test_a_guard_sleeping_in_the_camp_eats_by_their_bed_never_at_the_towns_middle():
    camp = {"space": "exterior", "ref": "fx.bedroll", "radius": 128}
    assert people.guard_eat(camp) == {"space": "exterior", "ref": "fx.bedroll", "radius": 1024}
    assert people.guard_eat({"space": "barracks", "ref": "fx.bunk", "radius": 128}) == {"space": "barracks", "radius": 1024}
    day = people.routine("guard", camp, {"space": "exterior", "pos": [0, 0], "radius": 256}, people.guard_eat(camp), camp)
    assert next(s for s in day if s["kind"] == "eat")["at"]["ref"] == "fx.bedroll"


def test_a_thing_added_on_another_is_seated_on_it():
    from tools.places.draft import adds
    dec = {"add": [{"base": "b:moss", "kind": "flora", "pos": [10, 20], "on": "pl.fence", "dz": 48, "why": "moss on the fence"},
                   {"base": "b:pot", "pos": [0, 0], "why": "pot"}]}
    (sp1, moss), (sp2, pot) = adds.rows("pl", dec, {})
    assert moss["seat"] == {"mode": "on", "on": "pl.fence", "dz": 48.0} and sp1 == "exterior"
    assert pot["seat"]["mode"] == "ground"


def test_no_stage_fills_or_cuts_a_place_to_its_records_number():
    """Owner, 2026-12-23: a record's number of people is an estimate, never a requirement: draft.guards takes guards
    out, and nothing adds or removes anybody to reach the number."""
    from tools.places.draft import people as P
    folk = [{"id": "g0", "role": "guard"}, {"id": "g1", "role": "guard"}, {"id": "m", "role": "merchant"}]
    assert P.keep_guards(folk, None) == [] and len(folk) == 3
    assert P.keep_guards(folk, 1) == ["g1"] and [p["id"] for p in folk] == ["g0", "m"]
    assert not hasattr(P, "fill_to_record") and not hasattr(P, "fill_homes")


def test_a_copied_rooms_own_door_survives_the_nordic_and_swap_passes(tmp_path, monkeypatch):
    """A room carried from another source keeps its maker's door leaves, Nordic or not (decision 0006): the copy
    neither swaps nor removes them, and the check does not flag them."""
    from types import SimpleNamespace as NS
    from tools.places.draft import adds, check, io as dio

    class G:
        def height(self, x, y):
            return 0.0

    back = {"id": "S:1", "base": "D:1", "kind": "door", "pos": [0, 0, 0], "rot": [0, 0, 0],
            "door": {"to_space": "exterior", "to_ref": "X:1"}}
    inner = {"id": "S:2", "base": "D:2", "kind": "door", "pos": [50, 0, 0], "rot": [0, 0, 0]}
    rug = {"id": "S:3", "base": "J:3", "kind": "static", "pos": [20, 0, 0], "rot": [0, 0, 0]}
    sp = NS(refs=[back, inner, rug], meta={"name": "Hut"})
    src = NS(spaces={"Hut": sp}, bases={"D:2": {"type": "DOOR", "nordic": True}, "J:3": {"nordic": True}})
    door = {"id": "p.door", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    _, _, refs = adds.room("p", door, {"copy_of": "other/Hut", "arrival": [10.0, 0.0]}, src,
                           {"D:2": {"base": "N:9"}}, {"D:2", "J:3"}, G())
    assert not any(r.get("src") == "S:2" for r in refs)                       # the inner leaf: untouched
    assert any(r.get("src") == "S:3" and r.get("removed") for r in refs)      # a loose Nordic piece still goes

    room = tmp_path / "spaces" / "Hut"
    room.mkdir(parents=True)
    (room / "space.json").write_text('{"space_id": "Hut", "copy_of": "other/Hut", "added": true}')
    (room / "refs.jsonl").write_text("")
    monkeypatch.setattr(dio, "copied_space", lambda *a, **k: NS(refs=[inner]))
    monkeypatch.setattr(dio, "catalogue_bases", lambda keys, *a: {"D:2": {"type": "DOOR", "nordic": True}})
    monkeypatch.setattr(dio, "nordic_review", lambda *a: {})
    assert check.nordic_in_copies(tmp_path, NS(meta={"source_id": "mine"}), {}) == []


def test_a_door_or_hatch_we_add_may_be_nordic():
    """Doors and hatches may be Nordic (owner, 2026-12-08): never a Nordic finding; a Nordic sign still is."""
    from tools.places import check as pcheck
    from tools.places.draft import check
    assert check.added_nordic("S:1", {"type": "DOOR", "nordic": True, "edid": "SHouseDoor02"}, {}) is None
    assert check.added_nordic("S:2", {"nordic": True, "edid": "NorHatch01"}, {}) is None
    assert check.added_nordic("S:3", {"nordic": True, "edid": "NordPost"}, {}) == " from outside the source place"
    assert pcheck.is_door_or_hatch("DOOR", "RiftenDoor02", None) and pcheck.is_door_or_hatch("STAT", "x", "a/TrapHatch.nif")
    assert not pcheck.is_door_or_hatch("STAT", "NordPost", "architecture/whiterun/post.nif")


def test_two_quest_people_never_stand_inside_each_other():
    # MN05: Keel-Raa and his two blades packed into one another in the Boatmen's Lodge
    from tools.places.draft.check import quest_body_faults
    rows = [{"id": "q/npc.a", "ref": "npc.a", "space": "01Ship", "pos": [0, 0, 0]},
            {"id": "q/npc.b", "ref": "npc.b", "space": "01Ship", "pos": [30, 0, 0]},
            {"id": "q/thing.c", "ref": "thing.c", "space": "01Ship", "pos": [10, 0, 0]},
            {"id": "r/npc.a", "ref": "npc.a", "space": "01Ship", "pos": [0, 0, 0]}]
    bad = quest_body_faults(rows)
    assert len(bad) == 2 and all("npc.b" in b for b in bad)   # a's two quests' spots are one body; the thing is no body
    rows[1]["pos"] = [80, 0, 0]
    assert quest_body_faults(rows) == []


def test_a_verdict_on_a_model_counts_for_every_base_of_it_with_no_texture_swap():
    from tools.places.draft import io as dio
    rv = {"A:1": {"model": "m/saltrice.nif", "verdict": "neutral"}, "A:2": {"model": "m/bench.nif", "verdict": "neutral", "swap": True}}
    assert not dio.is_nordic("B:1", {"nordic": True, "model": "M/saltrice.nif"}, rv)
    assert dio.is_nordic("B:2", {"nordic": True, "model": "m/saltrice.nif", "alt_tex": [1]}, rv)
    assert dio.is_nordic("B:3", {"nordic": True, "model": "m/bench.nif"}, rv)
