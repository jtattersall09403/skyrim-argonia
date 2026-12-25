"""How people live in a place (tools/places/life.py; town-life.md rules 28 to 34 and 41)."""
from __future__ import annotations

import json
from collections import Counter

from tools.places import life
from tools.places.draft import people as dp

BASES = {
    "b:roll": {"edid": "AshlanderBedrollL", "type": "Furniture"},
    "b:hist": {"edid": "HistTree04", "type": "Tree"},
    "b:tent": {"edid": "ALPAScaleTent03", "type": "Static"},
    "b:warm": {"edid": "WarmHandsIdleMarker", "type": "IdleMarker"},
    "b:spit": {"edid": "CraftingCookingFireSpit", "type": "Furniture"},
    "b:bench": {"edid": "ALPARusticBench02", "type": "Furniture"},
    "b:fire": {"edid": "LightCampFire01", "type": "Light"},
}


def resident(i, start=0, hours=7, at=None, bed=None, **kw):
    at = at or {"space": "exterior", "pos": [0.0, 0.0], "radius": 1024}
    bed = bed or {"space": "exterior", "ref": f"bed{i}", "radius": 128}
    return {"id": f"p.{i}", "name": f"P{i}", "role": "resident", "bed": bed, "home": "exterior", "services": [],
            "routine": [{"start": start, "hours": hours, "kind": "sleep", "at": bed},
                        {"start": 7, "hours": 1, "kind": "eat", "at": {"space": "exterior", "pos": [5.0, 5.0]}},
                        {"start": 8, "hours": 10, "kind": "wander", "at": dict(at)},
                        {"start": 18, "hours": 2, "kind": "eat", "at": {"space": "exterior", "pos": [5.0, 5.0]}},
                        {"start": 20, "hours": 4, "kind": "wander", "at": dict(at)}], **kw}


def smith():
    room = "Smithy"
    return {"id": "p.smith", "name": "Smith", "role": "smith", "home": "House", "work": {"space": room, "radius": 256},
            "services": [{"kind": "trader-blacksmith"}], "routine_hand": True,
            "bed": {"space": "House", "ref": "bedS"},
            "routine": [{"start": 0, "hours": 7, "kind": "sleep", "at": {"space": "House", "ref": "bedS"}},
                        {"start": 7, "hours": 1, "kind": "eat", "at": {"space": "House"}},
                        {"start": 8, "hours": 3, "kind": "work", "at": {"space": "exterior", "pos": [1.0, 1.0]}},
                        {"start": 11, "hours": 9, "kind": "work", "at": {"space": room}},
                        {"start": 20, "hours": 1, "kind": "eat", "at": {"space": "House"}},
                        {"start": 21, "hours": 3, "kind": "wander", "at": {"space": "exterior", "pos": [9.0, 9.0]}}]}


def P(folk, refs=()):
    return {"place": {"radius_m": 100, "fit": {"anchor": [0, 0]}}, "folk": folk, "refs": list(refs), "bases": BASES}


def test_synchronised_days_fail_then_stagger_passes():
    folk = [resident(i) for i in range(10)]
    assert life.sync_faults(P(folk))
    dp.stagger(folk)
    assert not life.sync_faults(P(folk))
    again = json.loads(json.dumps(folk))
    assert dp.stagger(again) == [] and again == folk          # a second run changes nothing
    for p in folk:          # every hour of a day is covered at most once
        cover = Counter(h for s in p["routine"] for h in ((s["start"] + k) % 24 for k in range(s["hours"])))
        assert max(cover.values()) == 1 and len(cover) == 24, p["routine"]


def test_a_shared_bed_keeps_one_rest():
    bed = {"space": "exterior", "ref": "dbl", "radius": 128}
    a = resident(1, bed=bed, household={"id": "h", "relation": "head"})
    b = resident(2, bed=bed, household={"id": "h", "relation": "partner"})
    dp.stagger([a, b])
    assert a["routine"][0]["start"] == b["routine"][0]["start"] and a["routine"][0]["hours"] == b["routine"][0]["hours"]


def test_the_smith_keeps_shop_all_its_hours():
    s = smith()
    assert life.shop_faults(P([s]))
    dp.stagger([s])
    assert not life.shop_faults(P([s]))
    assert all((dp.stop_at(s, h) or {}).get("at", {}).get("space") == "Smithy" for h in range(8, 20))


def test_no_more_than_three_on_one_spot():
    folk = [resident(i) for i in range(10)]
    assert life.target_faults(P(folk))
    spots = [{"space": "exterior", "ref": f"m{i}", "radius": 256} for i in range(3)]
    dp.spread(folk, spots)
    assert not life.target_faults(P(folk))


def test_bedroll_by_the_hist_and_a_marker_with_no_fire():
    refs = [{"id": "roll", "base": "b:roll", "space": "exterior", "pos": [0, 0, 0]},
            {"id": "hist", "base": "b:hist", "space": "exterior", "pos": [400, 0, 0]},
            {"id": "tent", "base": "b:tent", "space": "exterior", "pos": [1200, 0, 0]},
            {"id": "warm", "base": "b:warm", "space": "exterior", "pos": [3000, 0, 0]},
            {"id": "light", "base": "b:fire", "space": "exterior", "pos": [3050, 0, 0]}]
    x = P([], refs)
    assert life.bedroll_faults(x) and life.marker_faults(x)
    x["bases"]["b:hist"]["type"] = "INGR"            # a fish of the Hist's sap on a stone is no Hist
    assert not life.bedroll_faults(x)
    x["bases"]["b:hist"]["type"] = "STAT"
    refs[0]["why"] = "the p crime faction's Owing (the worker's mat)"     # the Owing is served where its mat lies
    assert not life.bedroll_faults(x)
    refs[2]["pos"] = [100, 0, 0]                     # a tent nearer than the Hist
    x["refs"].append({"id": "spit", "base": "b:spit", "space": "exterior", "pos": [3100, 0, 0]})
    assert not life.bedroll_faults(x) and not life.marker_faults(x)


def test_bedrolls_in_a_town_house_but_not_in_a_camp():
    refs = [{"id": "r", "base": "b:roll", "space": "House", "pos": [0, 0, 0]}]
    assert life.bed_faults(P([], refs), "town")
    assert not life.bed_faults(P([], refs), "outpost")


def test_count_by_kind():
    folk = [resident(i) for i in range(15)]
    assert life.count_faults(P(folk), "outpost")[0]
    assert not life.count_faults(P(folk[:8]), "outpost")[0]


def test_floors():
    folk = [resident(i) for i in range(4)]
    assert len(life.floor_faults(P(folk))) == 2
    refs = [{"id": f"w{i}", "base": "b:warm", "space": "exterior", "pos": [0, 0, 0]} for i in range(3)] + \
           [{"id": f"b{i}", "base": "b:bench", "space": "exterior", "pos": [0, 0, 0]} for i in range(3)]
    assert not life.floor_faults(P(folk, refs))


def test_a_copied_room_counts_its_source_pieces(tmp_path, monkeypatch):
    """A copied room's chairs come from the source cell, not the place's rows: they count, less what a row removes."""
    from tools.places import draft_bundle
    d = tmp_path / "x"
    (d / "spaces" / "Hut").mkdir(parents=True)
    (d / "spaces" / "Hut" / "space.json").write_text(json.dumps({"space_id": "Hut", "copy_of": "s/Hut"}))
    own = [{"id": "x.1", "src": "s:2", "base": "b:bench", "removed": True}]
    carried = [{"id": "s:1", "base": "b:bench", "kind": "furniture"}]
    monkeypatch.setattr(draft_bundle, "read_bundles", lambda: tmp_path)
    monkeypatch.setattr(draft_bundle, "copy_space", lambda info, rows, src: carried + rows)
    got = life._composed({"source_id": "s"}, d / "spaces" / "Hut", own)
    assert [r["id"] for r in life._live(got)] == ["s:1"]
    assert life._composed({"source_id": "s"}, tmp_path / "none", own) == own   # not a copied room: its rows alone


def test_load_reads_bases_from_the_source_bundle_or_the_catalogue_alone(tmp_path, monkeypatch):
    """With the place's source and ground bundles on the machine the bases come from them; without, the catalogue."""
    from tools.places.draft import io
    d = tmp_path / "x"
    (d / "spaces" / "exterior").mkdir(parents=True)
    (d / "place.json").write_text(json.dumps({"source_id": "s", "radius_m": 50}))
    (d / "people.jsonl").write_text("")
    (d / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps({"id": "a", "base": "b:bench"}) + "\n")
    monkeypatch.setattr(io, "catalogue_bases", lambda keys: {k: {"edid": "Cat"} for k in keys})
    monkeypatch.setattr(io, "load", lambda name: name)
    monkeypatch.setattr(io, "place_bases", lambda src, ground, place: {"b:bench": {"edid": f"{src}|{ground}"}})
    assert life.load("x", tmp_path)["bases"]["b:bench"]["edid"] == "src.s|ground.x"

    def missing(name):
        raise OSError(name)
    monkeypatch.setattr(io, "load", missing)
    assert life.load("x", tmp_path)["bases"]["b:bench"]["edid"] == "Cat"


def test_check_runs_on_place_files(tmp_path):
    d = tmp_path / "x"
    (d / "spaces" / "exterior").mkdir(parents=True)
    (d / "place.json").write_text(json.dumps({"source_id": "none", "radius_m": 50}))
    (d / "people.jsonl").write_text("".join(json.dumps(resident(i)) + "\n" for i in range(5)))
    (d / "spaces" / "exterior" / "refs.jsonl").write_text("")
    got = life.load("x", tmp_path, bases=BASES)
    f, _ = life.faults(got, "outpost")
    assert any(x.startswith("R31") for x in f)
    life.apply(got)
    assert not any(x.startswith("R31") for x in life.faults(life.load("x", tmp_path, bases=BASES), "outpost")[0])


def test_warm_hands_is_proposed_by_a_ground_fire_never_a_lantern_flame(monkeypatch):
    from tools.places import shape

    class Low:
        def __init__(self, z):
            self.z = z

        def low(self):
            return self.z
    # the posed mesh's lowest point: its z position (a flame mesh hangs from its origin)
    monkeypatch.setattr(shape, "posed", lambda p: Low(float(p["m"][2][3])))
    bases = {**BASES, "b:fx": {"edid": "FXfireWithEmbersLogs01", "type": "MovableStatic", "model": "effects/fx.nif"}}
    refs = [{"id": "x.camp", "base": "b:fx", "space": "exterior", "pos": [0.0, 0.0, 110.0]},
            {"id": "x.lamp", "base": "b:fx", "space": "exterior", "pos": [3000.0, 0.0, 380.0]}]
    got = {"id": "x", "place": {"radius_m": 100, "fit": {"anchor": [0, 0]}}, "folk": [], "refs": refs, "bases": bases,
           "ground": lambda x, y: 100.0}
    out = life.handwork(got, "outpost")
    assert any("WarmHands" in x and "x.camp" in x for x in out), out
    assert not any("x.lamp" in x for x in out), out


def test_point_sounds_are_counted_and_placed_with_their_radius():
    """A sound marker (a SOUN: embers at a fire) is a placed ref the check counts; `look place --radius` sets how far
    it is heard."""
    from tools.places.look import verbs
    bases = {"s:embers": {"edid": "FXFireEmbers02LP", "type": "SOUN", "kind": "sound"}}
    P = {"folk": [], "bases": bases, "refs": [{"id": "x.s1", "base": "s:embers", "space": "exterior", "pos": [0, 0, 0]}]}
    assert life.sound_warnings(P, "camp") == ["point sounds: 1 placed (at least 2 for a camp)"]
    P["refs"].append({"id": "x.s2", "base": "s:embers", "space": "exterior", "pos": [9, 0, 0]})
    assert life.sound_warnings(P, "camp") == [] and life.sound_warnings(P, "village")

    class G:
        def height(self, x, y):
            return 10.0

    class Sc:
        refs, pieces, ground, space, place_id = {}, [], G(), "exterior", "x"
    Sc.bases = dict(bases)
    (op,) = verbs._hand(Sc(), "place", ["s:embers", "5,5", "--above", "20", "--radius", "600", "--why", "embers at the fire"], {})
    assert op["ref"]["kind"] == "sound" and op["ref"]["radius"] == 600 and op["ref"]["pos"][2] == 30


def test_a_copied_room_counts_its_carried_seats_and_a_workbench_is_no_seat(tmp_path, monkeypatch):
    from tools.places import draft_bundle
    d = tmp_path / "x"
    room = d / "spaces" / "House.2"
    room.mkdir(parents=True)
    (d / "spaces" / "exterior").mkdir()
    (d / "spaces" / "exterior" / "refs.jsonl").write_text("")
    (d / "place.json").write_text(json.dumps({"source_id": "s", "radius_m": 50}))
    (d / "people.jsonl").write_text("")
    (room / "space.json").write_text(json.dumps({"copy_of": "s/House", "room": None}))
    (room / "refs.jsonl").write_text(json.dumps({"id": "added", "base": "b:bench", "pos": [0, 0, 0]}) + "\n")
    carried = [{"id": "src:1", "base": "b:bench", "pos": [50, 0, 0]},
               {"id": "src:2", "base": "b:work", "pos": [90, 0, 0]}]
    monkeypatch.setattr(draft_bundle, "read_bundles", lambda: tmp_path)
    monkeypatch.setattr(draft_bundle, "copy_space", lambda info, rows, src: carried + rows)
    bases = dict(BASES, **{"b:work": {"edid": "CraftingBlacksmithArmorWorkbench", "type": "Furniture"}})
    got = life.load("x", tmp_path, bases=bases)
    assert {r["id"] for r in got["refs"]} == {"src:1", "src:2", "added"}
    assert [r["id"] for r in got["refs"] if life.is_seat(got, r)] == ["src:1", "added"]


def test_a_browse_marker_at_a_shops_crate_of_goods_plays_at_it():
    bases = dict(BASES, **{"b:browse": {"edid": "BrowseIdleMarker", "type": "IdleMarker"},
                           "b:crate": {"edid": "ALPAClutterCrate01", "type": "Static"}})
    refs = [{"id": "m", "base": "b:browse", "space": "Shop", "pos": [0, 0, 0]},
            {"id": "c", "base": "b:crate", "space": "Shop", "pos": [140, 0, 0]}]
    x = dict(P([], refs), bases=bases)
    assert not life.marker_faults(x)
    refs[1]["pos"] = [400, 0, 0]
    assert life.marker_faults(x)


def test_a_life_finding_is_accepted_by_a_row_naming_it_and_a_stale_row_fails(tmp_path):
    """Jal-Veesa's elders keep a guest mat the record promises: R29 accepted by a `life` row of draft.accepted_checks
    naming the room, as the build check's rows are; a row that names no finding fails."""
    import json as _json
    from tools.places import life as _life
    why = "the record promises a traveller's mat in the elders' hut for a guest"
    (tmp_path / "place.json").write_text(_json.dumps({"draft": {"accepted_checks": [
        {"check": "life", "ids": ["SeekhatEldersHut"], "why": why},
        {"check": "life", "ids": ["NoSuchRoom"], "why": why}]}}))
    found = ["R29 beds: 1 bedroll(s) in the house SeekhatEldersHut: a house sleeps in beds", "R32 targets: 4 people wander at one spot x.A"]
    fails, acc = _life.split_accepted(found, tmp_path)
    assert len(acc) == 1 and "SeekhatEldersHut" in acc[0]
    assert fails[0].startswith("R32") and any("stale accepted entry life ['NoSuchRoom']" in f for f in fails)


def test_two_at_work_in_one_room_each_have_a_spot_of_their_own():
    def worker(i, at):
        return {"id": f"w.{i}", "name": f"W{i}", "role": "resident", "home": "House",
                "routine": [{"start": 9, "hours": 8, "kind": "work", "at": at}]}
    refs = [{"id": "m1", "base": "b:warm", "space": "Hall", "pos": [0, 0, 0]},
            {"id": "m2", "base": "b:warm", "space": "Hall", "pos": [300, 0, 0]},
            {"id": "s", "base": "b:bench", "space": "Hall", "pos": [600, 0, 0]},
            {"id": "k", "base": "b:spit", "space": "Hall", "pos": [900, 0, 0]}]
    only_room = [worker(0, {"space": "Hall"}), worker(1, {"space": "Hall"})]
    assert any("only the room" in f for f in life.spot_faults(P(only_room, refs)))
    one_marker = [worker(0, {"space": "Hall", "ref": "m1"}), worker(1, {"space": "Hall", "ref": "m1"})]
    assert any("share m1" in f for f in life.spot_faults(P(one_marker, refs)))
    close = [worker(0, {"space": "exterior", "pos": [0.0, 0.0]}), worker(1, {"space": "exterior", "pos": [20.0, 0.0]})]
    assert life.spot_faults(P(close, refs))
    own = [worker(0, {"space": "Hall", "ref": "m1"}), worker(1, {"space": "Hall", "ref": "m2"}),
           worker(2, {"space": "Hall", "ref": "s"}), worker(3, {"space": "Hall", "ref": "s"}),
           worker(5, {"space": "Hall", "ref": "k"})]
    assert not life.spot_faults(P(own, refs))   # a bench seats two
    # a visitor's stop on the furniture someone works at draws the two inside each other; beside it, it passes
    visit = dict(worker(4, {"space": "Hall", "ref": "k"}), routine=[
        {"start": 10, "hours": 2, "kind": "wander", "at": {"space": "Hall", "ref": "k", "radius": 256}}])
    assert life.spot_faults(P(own + [visit], refs))
    visit["routine"][0]["at"] = {"space": "Hall", "pos": [900.0, 160.0], "radius": 64}
    assert not life.spot_faults(P(own + [visit], refs))
    apart = [worker(0, {"space": "Hall"}), dict(worker(1, {"space": "Hall"}), routine=[
        {"start": 18, "hours": 3, "kind": "work", "at": {"space": "Hall"}}])]
    assert not life.spot_faults(P(apart, refs))


def test_an_owed_spot_finding_warns_and_a_stale_row_fails(tmp_path):
    w = [{"id": f"w.{i}", "name": f"W{i}", "role": "resident", "home": "House",
          "routine": [{"start": 9, "hours": 8, "kind": "work", "at": {"space": "Hall"}}]} for i in range(2)]
    x = dict(P(w), id="t", dir=str(tmp_path))
    found = life.spot_faults(x)
    (tmp_path / life.SPOTS_OWED).write_text(json.dumps({"key": "W0|W1|Hall", "by": "agent", "why": "owed"}) + "\n")
    f, warn = life.owed_spots(x, found)
    assert not f and warn
    f, _ = life.owed_spots(x, [])
    assert any("names no finding now" in s for s in f)


def test_a_seller_whose_walk_to_her_stall_runs_past_its_opening_fails():
    stall = {"id": "p.STALL", "space": "exterior", "pos": [15000.0, 0.0, 0.0]}
    home = {"id": "p.HOME", "space": "exterior", "pos": [0.0, 0.0, 0.0]}
    seller = {"id": "p.S", "name": "Seller", "services": [{"kind": "trader-general"}], "routine": [
        {"start": 22, "hours": 9, "kind": "sleep", "at": {"space": "exterior", "ref": "p.HOME"}},
        {"start": 7, "hours": 1, "kind": "eat", "at": {"space": "exterior", "ref": "p.HOME"}},
        {"start": 8, "hours": 14, "kind": "work", "at": {"space": "exterior", "ref": "p.STALL"}}]}
    place = P([seller], [stall, home])
    fail, notes = life.day_walk_faults(place)
    assert len(fail) == 1 and "Seller: 7:00 eat to 8:00 work" in fail[0]
    seller["routine"][1] = {"start": 7, "hours": 1, "kind": "wander", "at": {"space": "exterior", "ref": "p.STALL"}}
    seller["routine"].insert(1, {"start": 6, "hours": 1, "kind": "eat", "at": {"space": "exterior", "ref": "p.HOME"}})
    seller["routine"][0]["hours"] = 8
    assert life.day_walk_faults(place)[0] == []      # the hour before opening spent on the way and at the stall


def test_a_day_with_two_stops_at_one_hour_or_none_is_a_fault():
    day = [{"start": 21, "hours": 8, "kind": "sleep"}, {"start": 5, "hours": 10, "kind": "eat"},
           {"start": 15, "hours": 7, "kind": "work"}, {"start": 22, "hours": 23, "kind": "wander"}]
    who = {"id": "p.O", "name": "Ovinius", "routine": day}
    assert "two stops at 0:00" in life.clock_faults(P([who]))[0]
    day[2]["hours"] = 5
    day[3].update(start=20, hours=1)
    assert life.clock_faults(P([who])) == []
    day.pop()
    assert "no stop at 20:00" in life.clock_faults(P([who]))[0]
