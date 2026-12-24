"""The draft's stages run alone on standing place files, the whole draft's refusal over the owner's saves, and the
lights' rules (tools/places/draft/stages.py, lights.py)."""
import json
import math
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import places_fixture as F  # noqa: E402

from tools.places import check as C  # noqa: E402
from tools.places import draft as D  # noqa: E402
from tools.places.draft import interiors, jail, lights, run, stages  # noqa: E402


def _patch(mp):
    mp.setattr(run, "place_record", lambda place_id: (F.RECORD, F.GIVES))
    mp.setattr(jail, "law", lambda place_id: ("native", "Argonian law, no cell: the fixture's elders"))


@pytest.fixture(scope="session")
def drafted(tmp_path_factory):
    """The fixture place drafted once, as a whole draft leaves it; each test works on its own copy."""
    root = F.build(tmp_path_factory.mktemp("drafted"))
    with pytest.MonkeyPatch.context() as mp:
        _patch(mp)
        run.draft("fx", root / "bundles", root / "places", record=(F.RECORD, F.GIVES))
        for st_ in ("jail", "add", "names"):   # as a whole draft ends
            stages.run(st_, "fx", root / "places", root / "bundles", log=lambda *_: None)
        stages.Standing("fx", root / "places", root / "bundles").write()  # the files as a join leaves them: canonical
    return root


def test_the_shared_draft_leaves_no_patch_behind(drafted):
    """The session's one draft patches the place record and the law only while it drafts: later tests (and other
    files in the same run) see the real functions."""
    assert run.place_record.__module__ == run.__name__ and run.place_record.__name__ == "place_record"
    assert jail.law.__module__ == jail.__name__ and jail.law.__name__ == "law"


@pytest.fixture()
def fx(drafted, tmp_path, monkeypatch):
    _patch(monkeypatch)
    root = tmp_path / "fx"
    shutil.copytree(drafted, root, symlinks=True)
    return root


def rows(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


@pytest.mark.parametrize("stage", [s for s in stages.STAGES if s != "streets"])
def test_a_stage_on_a_settled_place_changes_nothing(fx, stage):
    if stage == "ground":       # not part of a whole draft: a place carries its ground by choice; once carried, settled
        stages.run(stage, "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    before = stages.snapshot(fx / "places/fx")
    counts = stages.run(stage, "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert counts == {}, counts
    assert stages.snapshot(fx / "places/fx") == before       # every file byte for byte


def test_fit_puts_back_only_the_row_that_left_its_cluster(fx):
    p = fx / "places/fx/spaces/exterior/refs.jsonl"
    good = p.read_text()
    rs = rows(p)
    moved = next(r for r in rs if r.get("src") == "B0")
    other = next(r["cluster"] for r in rs if r.get("cluster") and r["cluster"] != moved["cluster"])
    moved["cluster"], moved["pos"][0] = other, moved["pos"][0] + 900.0
    p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))
    before = stages.snapshot(fx / "places/fx")
    counts = stages.run("fit", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert counts == {"spaces/exterior/refs.jsonl": {"changed": 1, "added": 0, "removed": 0}}
    after = stages.snapshot(fx / "places/fx")
    assert {k for k in after if after[k] != before[k]} == {"spaces/exterior/refs.jsonl"}
    back = next(r for r in rows(p) if r.get("src") == "B0")
    was = next(r for r in (json.loads(x) for x in good.splitlines()) if r.get("src") == "B0")
    assert back["cluster"] == was["cluster"] and math.dist(back["pos"], was["pos"]) < 0.05
    assert [x for x in p.read_text().splitlines() if '"B0"' not in x] == [x for x in good.splitlines() if '"B0"' not in x]


def test_a_stage_that_writes_outside_what_it_owns_changes_nothing(fx, monkeypatch):
    def rogue(st, log=print):
        st.files["paths"][0]["width"] = 999
    monkeypatch.setitem(stages.RUN, "seating", rogue)
    before = stages.snapshot(fx / "places/fx")
    with pytest.raises(stages.StageError, match="outside what it owns"):
        stages.run("seating", "fx", fx / "places", fx / "bundles")
    assert stages.snapshot(fx / "places/fx") == before


def test_a_row_of_a_finalised_save_is_the_owners(fx):
    p = fx / "places/fx/spaces/exterior/refs.jsonl"
    rs = rows(p)
    moved = next(r for r in rs if r.get("src") == "B0")
    moved["seat"] = {"mode": "above", "dz": 50.0}
    p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))
    (fx / "places/fx/edits").mkdir()
    (fx / "places/fx/edits/s1.json").write_text(json.dumps(
        {"save_id": "s1", "final": True, "ops": [{"op": "ref.move", "id": moved["id"]}]}))
    logs = []
    counts = stages.run("seating", "fx", fx / "places", fx / "bundles", log=logs.append)
    assert counts == {} and any("the owner's" in x for x in logs)
    assert next(r for r in rows(p) if r.get("src") == "B0")["seat"] == {"mode": "above", "dz": 50.0}


def test_a_whole_draft_is_refused_over_the_owners_saves(fx, capsys):
    pdir = fx / "places/fx"
    assert D.refusal("fx", None, fx / "places") is None
    (pdir / "edits").mkdir()
    (pdir / "edits/draft.json").write_text(json.dumps({"save_id": "draft", "ops": []}))
    assert D.refusal("fx", None, fx / "places") is None          # a save not finalised is no edit of record
    (pdir / "edits/s1.json").write_text(json.dumps({"save_id": "s1", "final": True, "ops": []}))
    why = D.refusal("fx", None, fx / "places")
    assert "s1" in why and "draft <fit|pieces|ground|seating" in why and "--force" in why
    assert D.refusal("fx", "", fx / "places") == why             # --force with no reason is still refused
    assert D.refusal("fx", "the ground bundle changed under the whole town", fx / "places") is None


# --- lights ---
BASES = {"L:1": {"edid": "CandleLanternwithCandle01"}, "L:2": {"edid": "SLightCandle"}, "L:3": {"edid": "Crate01"},
         "L:4": {"edid": "01mudwindow"}}


def test_a_light_is_bound_to_the_nearest_fixture_within_reach():
    refs = [{"id": "lantern", "base": "L:1", "kind": "clutter", "pos": [0, 0, 100]},
            {"id": "crate", "base": "L:3", "kind": "container", "pos": [10, 0, 100]},
            {"id": "window", "base": "L:4", "kind": "static", "pos": [1000, 0, 100]},
            {"id": "glow", "base": "L:2", "kind": "light", "pos": [30, 0, 110]},
            {"id": "pane", "base": "L:2", "kind": "light", "pos": [1000, 100, 100]},
            {"id": "alone", "base": "L:2", "kind": "light", "pos": [5000, 0, 100]}]
    assert lights.fixtures(refs, BASES) == {"glow": "lantern", "pane": "window"}


def test_a_light_follows_its_fixture_and_the_check_sees_one_that_does_not():
    src = {"f": {"id": "f", "pos": [0.0, 0.0, 100.0]}, "l": {"id": "l", "pos": [20.0, 0.0, 130.0]}}
    ours = [{"id": "o.f", "src": "f", "cluster": "b1", "pos": [500.0, 500.0, 40.0]},
            {"id": "o.l", "src": "l", "cluster": "s9", "pos": [900.0, 100.0, 300.0], "seat": {"mode": "above"}}]
    turn = lambda cid: math.pi / 2      # noqa: E731
    assert len(lights.off_fixture(ours, src, {"l": "f"}, turn)) == 1
    assert lights.follow(ours, src, {"l": "f"}, turn) == 1
    assert ours[1]["pos"][:2] == [500.0, 480.0]                   # the offset turned a quarter clockwise
    ours[1]["pos"][2] = 40.0 + lights.seat(src["l"], src["f"])["dz"]
    assert lights.off_fixture(ours, src, {"l": "f"}, turn) == []
    assert lights.off_fixture(ours[1:], src, {"l": "f"}, turn)    # its fixture left out


def test_a_light_keeps_its_place_on_a_fixture_scaled_from_its_source():
    # a house shrunk whole to 0.75 of its source size: its lamp stands three quarters as far from it
    src = {"f": {"id": "f", "pos": [0.0, 0.0, 100.0], "scale": 2.0}, "l": {"id": "l", "pos": [400.0, 0.0, 300.0]}}
    ours = [{"id": "o.f", "src": "f", "cluster": "b1", "pos": [0.0, 0.0, 100.0], "scale": 1.5},
            {"id": "o.l", "src": "l", "cluster": "b1", "pos": [300.0, 0.0, 250.0]}]
    turn = lambda cid: 0.0      # noqa: E731
    assert lights.off_fixture(ours, src, {"l": "f"}, turn) == []
    ours[1]["pos"] = [400.0, 0.0, 300.0]                          # where the unscaled offset would put it
    assert lights.off_fixture(ours, src, {"l": "f"}, turn)
    assert lights.follow(ours, src, {"l": "f"}, turn) == 1 and ours[1]["pos"] == [300.0, 0.0, 250.0]


def test_a_light_whose_fixture_is_left_out_is_dropped_and_one_whose_fixture_stands_is_kept():
    rows = [{"id": "o.f1", "src": "f1"}, {"id": "o.l1", "src": "l1"}, {"id": "o.l2", "src": "l2"}]
    bound = {"l1": "f1", "l2": "f2"}                              # f2 is left out
    assert [r["id"] for r in lights.orphans(rows, bound)] == ["o.l2"]
    assert lights.orphans(rows[:2], bound) == []


def test_an_added_forge_carries_its_fire_light_and_a_smelter_none():
    ext = [{"id": "p.forge", "pos": [100.0, 100.0, 10.0], "rot": [0, 0, 0.0]}, {"id": "p.smelter", "pos": [0, 0, 0], "rot": [0, 0, 0]}]
    stn = {"added": [{"station": "forge", "id": "p.forge", "space": "exterior"},
                     {"station": "smelter", "id": "p.smelter", "space": "exterior"}]}
    got = lights.station_lights("p", ext, stn)
    assert [(r["base"], r["seat"]["on"], r["pos"]) for r in got] == [(lights.FORGE_LIGHT, "p.forge", [84.0, 267.0, 94.0])]


def test_a_copied_rooms_lights_go_back_to_the_sources_own_bases():
    src = [{"id": "w0", "kind": "static", "pos": [0, 0, 0]},
           {"id": "l0", "kind": "light", "base": "S:1", "pos": [0.0, 0, 0], "rot": [0, 0, 0], "src": "X.esm"},
           {"id": "l1", "kind": "light", "base": "S:1", "pos": [100.0, 0, 0], "rot": [0, 0, 0], "src": "X.esm"}]
    ov = [{"id": "x", "src": "w0", "removed": True},
          {**src[1], "id": "p.l0", "src": "l0", "seat": {"mode": "free"}, "base": "S:2", "twin_of": "S:1"},
          {**src[2], "id": "p.l1", "src": "l1", "seat": {"mode": "free"}, "base": "S:2", "twin_of": "S:1",
           "pos": [150.0, 0, 0]}]
    rows, back, gone = interiors.own_lights(src, ov)
    assert (back, gone) == (1, 1)                                 # the plain twin row goes; the moved one keeps its move
    assert rows == [ov[0], {**src[2], "id": "p.l1", "src": "l1", "seat": {"mode": "free"}, "pos": [150.0, 0, 0]}]
    assert interiors.own_lights(src, rows) == (rows, 0, 0)       # run again on its own output: the same rows


def test_one_building_with_several_doors(monkeypatch):
    """A cell whose ways out all open into one walkable island is one building with several doors (copied once); one
    whose ways out open into islands of their own packs several houses' rooms."""
    def door(i, to="exterior"):
        return {"id": i, "kind": "door", "door": {"to_space": to, "to_ref": "x" + i}}
    refs = [door("A"), door("B"), door("C", "cellar"), {"id": "bed", "kind": "furniture"}]
    one = frozenset({"bed", "A", "B"})
    monkeypatch.setattr(interiors, "rooms_of", lambda co: {"A": one, "B": one})
    assert interiors.one_building("s/house", refs)
    monkeypatch.setattr(interiors, "rooms_of", lambda co: {"A": frozenset({"bed", "A"}), "B": frozenset({"B"})})
    assert not interiors.one_building("s/house", refs)
    assert not interiors.one_building("s/house", refs[:1])     # one way out: nothing to decide


# --- the build's checks ---
def test_a_source_places_own_piece_is_not_judged_nordic_and_an_added_one_is():
    import test_places_check as T
    c = T.ctx()
    c["dump"]["refs"][0].update(model="meshes/architecture/whiterun/wrhouse01.nif", base_type="STAT")
    c["plan"]["refs"][0]["base"] = "Skyrim.esm:0AAAAA"
    c["nordic_review"] = {}
    c["source_bases"] = {"Skyrim.esm:0AAAAA"}
    assert not C.check_nordic(c)
    c["source_bases"] = set()
    assert C.check_nordic(c)


def test_people_re_reads_a_service_from_the_record_and_changes_that_row_alone(fx):
    """A service left from an older record (a dead kind, old words) is re-read from the record's promise at its seq
    by the people stage: that person's row changes and nothing else; the services check sees the stale row."""
    from tools.places.draft import people
    p = fx / "places/fx/people.jsonl"
    folk = rows(p)
    boat = next(r for r in folk if any(s["seq"] == 1 for s in r.get("services") or []))
    good = [dict(s) for s in boat["services"]]
    boat["services"] = [{"seq": 1, "kind": "carriage-or-boat", "detail": "raft-boatman to Truowa and Julo"}]
    p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in folk))
    stale = C.service_rows({"folk": rows(p), "gives": F.GIVES, "routes": {}})
    assert any("carriage-or-boat" in b for b in stale) and any("raft-boatman" in b for b in stale), stale
    counts = stages.run("people", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert counts == {"people.jsonl": {"changed": 1, "added": 0, "removed": 0}}, counts
    again = next(r for r in rows(p) if r["id"] == boat["id"])
    assert again["services"] == good and good[0]["kind"] == "boat-stop" and good[0]["destinations"] == []
    assert C.service_rows({"folk": rows(p), "gives": F.GIVES, "routes": {}}) == []
    assert people.refresh_services(rows(p), F.GIVES, {}) == []      # settled: nothing more to change


def test_clearance_takes_a_reused_world_ref_as_the_plant_the_world_has_now(fx):
    p = fx / "places/fx/clear.jsonl"
    rs = rows(p)
    stale = next(r for r in rs if r.get("by") == "draft")
    true_pos = list(stale["pos"])
    stale["pos"] = [true_pos[0] + 500.0, true_pos[1], true_pos[2]]     # the row of a plant an older world had there
    p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))
    counts = stages.run("clearance", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert counts == {"clear.jsonl": {"changed": 1, "added": 0, "removed": 0}}
    assert next(r for r in rows(p) if r["ref"] == stale["ref"])["pos"] == true_pos


def test_add_brings_a_room_of_another_source_behind_an_added_door_and_takes_it_out_again(fx, monkeypatch):
    """A `draft.add` door with `room` copies that source interior as a room of ours, its way out paired with the door
    and the door seated on the building row it names by `on`; a Nordic piece of the room is removed; a rerun changes
    nothing; dropping the rows takes the room out again."""
    from tools.places.draft import io
    monkeypatch.setattr(io, "catalogue_bases", lambda keys, path=None: {k: {"key": k, "nordic": True} for k in keys
                                                                        if k == "T.esm:000007"})
    pj = fx / "places/fx/place.json"
    place = json.loads(pj.read_text())
    before = list(place["draft"].get("add") or [])
    place["draft"]["add"] = before + [
        {"base": "T.esm:000001", "kind": "building", "pos": [40500, 1500], "why": "a hall"},
        {"base": "T.esm:000005", "kind": "door", "pos": [40500, 1240], "on": io.mint("fx", "add", str(len(before)), "T.esm:000001"), "dz": 5.0, "why": "its door",
         "room": {"copy_of": "t.fx/HallInt", "space": "AddedHall", "arrival": [40500, 1100]}},
        {"base": "Skyrim.esm:000010", "kind": "marker", "pos": [40600, 1100], "map_marker": "Hall Landing", "why": "a marker"}]
    pj.write_text(json.dumps(place, indent=1) + "\n")
    stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    ext = {r["id"]: r for r in rows(fx / "places/fx/spaces/exterior/refs.jsonl")}
    house = ext[io.mint("fx", "add", str(len(before)), "T.esm:000001")]
    door = ext[io.mint("fx", "add", str(len(before) + 1), "T.esm:000005")]
    mark = ext[io.mint("fx", "add", str(len(before) + 2), "Skyrim.esm:000010")]
    assert door["seat"] == {"mode": "on", "on": house["id"], "dz": 5.0} and abs(door["pos"][2] - house["pos"][2] - 5.0) < 1e-3
    assert mark["map_marker"]["Name"] == "Hall Landing" and "persistent" in mark["flags"]
    sj = json.loads((fx / "places/fx/spaces/AddedHall/space.json").read_text())
    assert sj["copy_of"] == "t.fx/HallInt" and sj["door_from"] == door["id"] and sj["added"] and sj["parent"] == "exterior"
    inside = rows(fx / "places/fx/spaces/AddedHall/refs.jsonl")
    back = next(r for r in inside if r.get("src") == "HLD")
    assert door["door"]["to_space"] == "AddedHall" and door["door"]["to_ref"] == back["id"]
    assert back["door"]["to_ref"] == door["id"] and back["door"]["to_pos"][:2] == [40500.0, 1100.0]
    assert sum(1 for r in inside if r.get("removed")) == 8          # the hall's eight Nordic beds
    assert stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None) == {}
    place["draft"]["add"] = before
    pj.write_text(json.dumps(place, indent=1) + "\n")
    stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert not (fx / "places/fx/spaces/AddedHall").exists()
    assert door["id"] not in {r["id"] for r in rows(fx / "places/fx/spaces/exterior/refs.jsonl")}


def test_add_keeps_a_room_added_by_hand_behind_a_door_that_still_stands(fx):
    """A room added by hand (its space marked added, behind a door of the exterior that no `draft.add` row lists)
    is not the add stage's to take out: only a room whose listing row and door are gone goes."""
    ext = rows(fx / "places/fx/spaces/exterior/refs.jsonl")
    door = next(r for r in ext if r.get("kind") == "door") if any(r.get("kind") == "door" for r in ext) else ext[0]
    hand = fx / "places/fx/spaces/HandRoom"
    hand.mkdir()
    (hand / "space.json").write_text(json.dumps({"space_id": "HandRoom", "copy_of": "t.fx/HallInt", "name": "A Room",
                                                 "door_from": door["id"], "parent": "exterior", "room": None,
                                                 "added": True}, indent=1) + "\n")
    (hand / "refs.jsonl").write_text(json.dumps({"id": "fx.RPHAND001", "base": "T.esm:000001", "kind": "static",
                                                 "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "scale": 1.0}) + "\n")
    stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert (hand / "space.json").exists() and "fx.RPHAND001" in (hand / "refs.jsonl").read_text()


def _hall(fx):
    """The fixture with a hall added by `draft.add` rows (a building, its door with a room) and the stage run."""
    from tools.places.draft import io
    pj = fx / "places/fx/place.json"
    place = json.loads(pj.read_text())
    n = len(place["draft"].get("add") or [])
    place["draft"]["add"] = (place["draft"].get("add") or []) + [
        {"base": "T.esm:000001", "kind": "building", "pos": [40500, 1500], "why": "a hall"},
        {"base": "T.esm:000005", "kind": "door", "pos": [40500, 1240], "on": io.mint("fx", "add", str(n), "T.esm:000001"),
         "why": "its door", "room": {"copy_of": "t.fx/HallInt", "space": "AddedHall", "arrival": [40500, 1100]}}]
    pj.write_text(json.dumps(place, indent=1) + "\n")
    stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    return pj, place, io.mint("fx", "add", str(n + 1), "T.esm:000005")


def _write(p: Path, rs: list[dict]) -> None:
    p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))


def test_add_is_narrow_over_what_hands_set_on_a_room_and_its_doors(fx):
    """Over a hall it added, hands turned the outer door's landing, moved where one steps out of the room, moved a
    carried piece of the room and left the room's rows in their own order: a rerun keeps every one of those values
    and every file byte for byte (Helstrom: 27 room files rewritten, four doors' headings put back)."""
    _, _, door_id = _hall(fx)
    ep, rp = fx / "places/fx/spaces/exterior/refs.jsonl", fx / "places/fx/spaces/AddedHall/refs.jsonl"
    ext = rows(ep)
    door = next(r for r in ext if r["id"] == door_id)
    door["door"]["to_rot"] = [0.0, 0.0, 1.234]
    _write(ep, ext)
    inside = rows(rp)
    back = next(r for r in inside if r["id"] == door["door"]["to_ref"])
    back["door"]["to_pos"], back["door"]["to_rot"] = [40510.0, 1090.0, 7.0], [0.0, 0.0, 2.5]
    piece = next(r for r in inside if r.get("src") and not r.get("removed") and r is not back) if any(
        r.get("src") and not r.get("removed") and r is not back for r in inside) else None
    inside.append({"id": "fx.RPHANDMOVED", "src": "HLDX", "base": "T.esm:000001", "kind": "static",
                   "pos": [1.0, 2.0, 3.0], "rot": [0.0, 0.0, 0.0], "scale": 1.0, "layer": "place"})
    if piece:
        piece["pos"] = [p_ + 10.0 for p_ in piece["pos"]]
    _write(rp, list(reversed(inside)))
    before = stages.snapshot(fx / "places/fx")
    assert stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None) == {}
    assert stages.snapshot(fx / "places/fx") == before


@pytest.mark.parametrize("stage", [s for s in stages.STAGES if s not in ("streets", "ground")])
def test_no_stage_takes_out_a_room_added_by_hand_whose_door_is_still_to_come(fx, stage):
    """A room added by hand whose door is a row of the hand's not laid yet (Helstrom's Root Talk House behind
    helstrom.RPOUTROOTTALKHOUSE) is no stage's: none made it, so none takes it out or rewrites it."""
    hand = fx / "places/fx/spaces/RootTalkHouse"
    hand.mkdir()
    (hand / "space.json").write_text(json.dumps({"space_id": "RootTalkHouse", "copy_of": "t.fx/HallInt",
                                                 "name": "The Root Talk House", "door_from": "fx.RPOUTROOTTALKHOUSE",
                                                 "parent": "exterior", "room": None, "added": True}, indent=1) + "\n")
    _write(hand / "refs.jsonl", [{"id": "fx.RP29045", "base": "T.esm:000001", "kind": "furniture",
                                  "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "scale": 1.0}])
    stages.run(stage, "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert (hand / "space.json").exists() and "fx.RP29045" in (hand / "refs.jsonl").read_text()


def test_add_with_one_new_row_changes_only_that_rows_own_rows(fx):
    """A run with one new `draft.add` row writes that row and nothing else: the hall's room and every other file
    stay byte for byte; a second run changes nothing."""
    pj, place, _ = _hall(fx)
    before = stages.snapshot(fx / "places/fx")
    place = json.loads(pj.read_text())
    place["draft"]["add"].append({"base": "T.esm:000001", "kind": "building", "pos": [40900, 1500], "why": "a shed"})
    pj.write_text(json.dumps(place, indent=1) + "\n")
    before["place.json"] = pj.read_text()
    counts = stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert counts["spaces/exterior/refs.jsonl"] == {"changed": 0, "added": 1, "removed": 0}
    after = stages.snapshot(fx / "places/fx")
    assert {k for k in before if before[k] != after.get(k)} <= {"spaces/exterior/refs.jsonl", "place.json"}
    got = json.loads(after["place.json"])["draft"]["add"]     # place.json: only the new row's key pinned
    assert got[:-1] == place["draft"]["add"][:-1] and got[-1] == {**place["draft"]["add"][-1], "key": got[-1]["key"]}
    assert stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None) == {}


def test_an_added_room_has_a_second_way_in_by_a_pair_of_added_doors(fx):
    """A door standing in an added room and a door outside naming it in `pair` lead into each other; the outer one
    carries its lock and is laid a path to the street."""
    from tools.places.draft import io
    pj = fx / "places/fx/place.json"
    place = json.loads(pj.read_text())
    n = len(place["draft"].get("add") or [])
    house = io.mint("fx", "add", str(n), "T.esm:000001")
    inner = io.mint("fx", "add", str(n + 2), "T.esm:000005")
    place["draft"]["add"] = (place["draft"].get("add") or []) + [
        {"base": "T.esm:000001", "kind": "building", "pos": [40500, 1500], "why": "a hall"},
        {"base": "T.esm:000005", "kind": "door", "pos": [40500, 1240], "on": house, "why": "its front door",
         "room": {"copy_of": "t.fx/HallInt", "space": "AddedHall", "arrival": [40500, 1100]}},
        {"base": "T.esm:000005", "kind": "door", "space": "AddedHall", "pos": [0, 600, 0], "rot_z": 0.0, "why": "back"},
        {"base": "T.esm:000005", "kind": "door", "pos": [40500, 1760], "on": house, "rot_z": 3.1416, "pair": inner,
         "arrival": [40500, 1900], "lock": {"level": "Expert", "key": None, "flags": "0"}, "why": "its back door"}]
    pj.write_text(json.dumps(place, indent=1) + "\n")
    stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    ext = {r["id"]: r for r in rows(fx / "places/fx/spaces/exterior/refs.jsonl")}
    back = ext[io.mint("fx", "add", str(n + 3), "T.esm:000005")]
    inside = {r["id"]: r for r in rows(fx / "places/fx/spaces/AddedHall/refs.jsonl")}[inner]
    assert back["door"]["to_space"] == "AddedHall" and back["door"]["to_ref"] == inner
    assert inside["door"]["to_space"] == "exterior" and inside["door"]["to_ref"] == back["id"]
    assert inside["door"]["to_pos"][:2] == [40500.0, 1900.0] and back["lock"]["level"] == "Expert"
    assert any(p.get("from") == back["id"] for p in rows(fx / "places/fx/paths.jsonl"))
    assert stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None) == {}


def test_a_stop_handler_works_at_the_stops_own_thing():
    """The handler of a stop works at the `draft.add` row marked with that stop, work hours and all."""
    from tools.places.draft import io, people
    place = {"draft": {"add": [{"base": "b:pool", "pos": [0, 0], "stop": "rootworm-stop"}]}}
    spot = io.mint("p", "add", "0", "b:pool")
    folk = [{"id": "p.tender", "services": [{"kind": "rootworm-stop"}], "work": {"space": "exterior", "pos": [1, 2]},
             "routine": [{"kind": "work", "at": {"space": "exterior", "pos": [1, 2]}}]}, {"id": "p.other", "services": []}]
    assert people.spots_of("p", place) == {"rootworm-stop": spot}
    assert people.stop_spots(folk, people.spots_of("p", place)) == ["p.tender"]
    assert folk[0]["work"]["ref"] == spot and folk[0]["routine"][0]["at"]["ref"] == spot
    assert people.stop_spots(folk, people.spots_of("p", place)) == []


def test_an_added_row_swapped_in_place_keeps_its_id():
    """A `draft.add` row whose base is swapped keeps the id it was minted with (`id_base`): the stories rest on it."""
    from tools.places.draft import adds, io, people
    first = io.mint("p", "add", "0", "b:puddle")
    place = {"draft": {"add": [{"base": "b:sap", "id_base": "b:puddle", "pos": [0, 0], "stop": "rootworm-stop"}]}}
    bases = {"b:sap": {"key": "b:sap", "edid": "Pool", "kind": "activator", "bounds": [[-10, -10, 0], [10, 10, 1]]}}
    (_, row), = adds.rows("p", place["draft"], bases)
    assert row["id"] == first and row["base"] == "b:sap"
    assert people.spots_of("p", place) == {"rootworm-stop": first}


def test_a_station_placed_by_hand_is_the_places_and_the_stages_own_copy_goes(monkeypatch):
    """A cooking pot placed by hand (look place) is the place's cooking pot: the stage finds it by its crafting keyword,
    adds none, and takes out a copy it added before."""
    from types import SimpleNamespace
    monkeypatch.setattr(run, "place_record", lambda place_id: ({}, [{"give_kind_id": "cooking-pot"}]))
    pot = {"key": "M:pot", "keywords": ["CraftingCookpot"]}
    hand = {"id": "p.TF29POT", "base": "M:pot", "kind": "furniture", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    old = {"id": "p.OLD", "base": "M:pot", "kind": "furniture", "pos": [500, 0, 0], "rot": [0, 0, 0]}
    ext = [hand, old]
    st = SimpleNamespace(place_id="p", bases={"M:pot": pot}, ext=ext, G=None, files={"spaces": {"exterior": {"refs": ext}}, "people": [], "paths": []},
                         place={"stations": {"found": {"cooking-pot": ["p.OLD"]},
                                             "added": [{"station": "cooking-pot", "id": "p.OLD", "base": "M:pot", "space": "exterior", "by": "x"}]}})
    monkeypatch.setattr(stages, "seat_all", lambda *a, **k: None)
    stages.stations(st, log=lambda *a: None)
    assert [r["id"] for r in ext] == ["p.TF29POT"]
    assert st.place["stations"]["found"]["cooking-pot"] == ["p.TF29POT"] and st.place["stations"]["added"] == []


def test_our_waters_whole_number_fields_are_written_as_whole_numbers():
    from tools.places.own_bases import WATER
    for w in WATER.values():
        for name in ("Opacity", "DamagePerSecond"):   # byte and ushort in the WATR record: the build reads an integer
            assert isinstance(w["set"].get(name, 0), int), name


def test_clearance_keeps_a_draft_row_another_step_made(fx, monkeypatch):
    """A draft row whose reason is not the clearance stage's own (a plant the ways check cleared off the world's road)
    is that step's: the stage keeps it as it stands while the world still places its plant."""
    monkeypatch.setattr(stages, "standing", lambda r, by_base: True)
    p = fx / "places/fx/clear.jsonl"
    rs = rows(p)
    road = {"base": "T.esm:00ROAD", "pos": [1.0, 2.0, 3.0], "by": "draft",
            "why": "it stands in the world's road through the place (the ways check)", "ref": "T.esm:ROADPLANT"}
    p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs + [road]))
    stages.run("clearance", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    assert road in rows(p)


def test_clearance_never_clears_a_plant_another_row_already_clears(fx):
    """A plant a hand edit (look, no `ref`) or the owner already cleared keeps that row alone: the stage adds no
    second row for it."""
    p = fx / "places/fx/clear.jsonl"
    rs = rows(p)
    mine = next(r for r in rs if r.get("by") == "draft")
    rs = [r for r in rs if r is not mine] + [{"base": mine["base"], "pos": list(mine["pos"]), "by": "agent"}]
    p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))
    stages.run("clearance", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    at = [r for r in rows(p) if r["base"] == mine["base"] and r["pos"] == mine["pos"]]
    assert [r["by"] for r in at] == ["agent"]


def test_a_clear_row_is_kept_only_while_the_world_still_places_its_plant():
    """After the world's plants are placed again, a hand row naming a plant the world no longer places within its
    radius clears nothing: the clearance stage lets it go; a row whose plant still stands is kept."""
    by_base = {"W:01": [[100.0, 100.0, 0.0]]}
    assert stages.standing({"base": "W:01", "pos": [130.0, 100.0, 0.0]}, by_base)
    assert not stages.standing({"base": "W:01", "pos": [200.0, 100.0, 0.0]}, by_base)
    assert not stages.standing({"base": "W:02", "pos": [100.0, 100.0, 0.0]}, by_base)


def test_clearance_lets_go_a_hand_row_whose_plant_is_gone_and_keeps_the_owners(fx):
    """The world placed its plants again and no longer has the plant a row names: an agent's row is let go, the
    owner's stays his."""
    p = fx / "places/fx/clear.jsonl"
    gone = {"base": "T.esm:0GONE0", "pos": [1.0, 2.0, 3.0], "by": "agent"}
    his = {"base": "T.esm:0GONE0", "pos": [9.0, 9.0, 3.0], "by": "owner"}
    p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows(p) + [gone, his]))
    said = []
    stages.run("clearance", "fx", fx / "places", fx / "bundles", log=said.append)
    assert gone not in rows(p) and his in rows(p)
    assert any("let go" in str(s) and "T.esm:0GONE0" in str(s) for s in said)


@pytest.mark.parametrize("stage", ["seating", "pieces", "people", "lights", "stations", "sap"])
def test_a_stage_on_a_place_hands_worked_on_leaves_standing_rows(fx, stage):
    """Once a hand has worked on a place (an agent edit or an owner save), a stage is narrow: every standing row it
    would change or take out stays byte for byte (Helstrom: seating reseated 609 carried rows laid free, pieces put
    back swaps a hand made, people re-spread 24 routines); `whole` gives the first-draft pass again."""
    pdir = fx / "places/fx"
    ep = pdir / "spaces/exterior/refs.jsonl"
    ext = rows(ep)
    for r in ext:                                   # every row stirred, as hands leave a place
        r["seat"] = {"mode": "free", "dz": 0.0}
        r["pos"] = [r["pos"][0], r["pos"][1], r["pos"][2] + 7.0]
    _write(ep, ext)
    (pdir / "agent-edits").mkdir(exist_ok=True)
    (pdir / "agent-edits/agent-x.json").write_text("{}")
    before = stages.snapshot(pdir)
    stages.run(stage, "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    after = stages.snapshot(pdir)
    old, new = stages._lines("x.jsonl", before["spaces/exterior/refs.jsonl"]), stages._lines("x.jsonl", after["spaces/exterior/refs.jsonl"])
    assert all(new.get(k) == v for k, v in old.items())
    assert stages.run(stage, "fx", fx / "places", fx / "bundles", log=lambda *_: None) == {}
    if stage == "seating":
        assert stages.run(stage, "fx", fx / "places", fx / "bundles", log=lambda *_: None, whole=True)


def test_a_first_draft_runs_every_stage_whole_without_a_flag(fx):
    """A place no hand has worked on (no agent-edits, no edits) takes each stage whole by default: seating reseats
    the stirred rows, as a first draft needs."""
    pdir = fx / "places/fx"
    assert not stages.edited(pdir)
    ep = pdir / "spaces/exterior/refs.jsonl"
    ext = rows(ep)
    for r in ext:
        r["seat"] = {"mode": "free", "dz": 0.0}
        r["pos"] = [r["pos"][0], r["pos"][1], r["pos"][2] + 7.0]
    _write(ep, ext)
    assert stages.run("seating", "fx", fx / "places", fx / "bundles", log=lambda *_: None)


def test_rehouse_takes_a_room_added_by_hand_behind_its_door(fx):
    """A room added by hand (no draft.add row leads into it) is re-housed like a carried room behind its door and
    stays marked added; one whose door is still to come is refused by name."""
    from tools.places import rehouse
    pdir = fx / "places/fx"
    hand = pdir / "spaces/HandRoom"
    hand.mkdir()
    (hand / "space.json").write_text(json.dumps({"space_id": "HandRoom", "copy_of": "t.fx/HallInt", "name": "A Room",
                                                 "door_from": "fx.RPOUTHAND", "parent": "exterior", "room": None,
                                                 "added": True}) + "\n")
    _write(hand / "refs.jsonl", [])
    with pytest.raises(ValueError, match="not laid yet"):
        rehouse.rehouse("fx", "HandRoom", "t.fx/HallInt", "test", places=fx / "places", bundles=fx / "bundles")
    ep = pdir / "spaces/exterior/refs.jsonl"
    ext = rows(ep)
    door = dict(ext[0], id="fx.RPOUTHAND", kind="door", door={"to_space": "HandRoom", "to_ref": None,
                                                             "to_pos": [0.0, 0.0, 0.0], "to_rot": [0.0, 0.0, 0.0],
                                                             "flags": "0", "arrival": list(ext[0]["pos"])})
    _write(ep, ext + [door])
    rehouse.rehouse("fx", "HandRoom", "t.fx/HallInt", "test", places=fx / "places", bundles=fx / "bundles")
    sj = json.loads((hand / "space.json").read_text())
    assert sj["added"] and sj["copy_of"] == "t.fx/HallInt" and sj["rehoused"]["why"] == "test"
    assert any(r.get("src") == "HLD" for r in rows(hand / "refs.jsonl"))


def test_add_only_derives_a_named_doors_pair_afresh(fx):
    """`draft add --only <door>` is the ask to lay that door's pair again: a stale landing a hand left on it (Helstrom:
    seven new rooms' landings carried from other rooms' copies) is derived afresh both ways, and said."""
    _, _, door_id = _hall(fx)
    ep, rp = fx / "places/fx/spaces/exterior/refs.jsonl", fx / "places/fx/spaces/AddedHall/refs.jsonl"
    fresh_ext, fresh_in = rows(ep), rows(rp)
    ext = rows(ep)
    door = next(r for r in ext if r["id"] == door_id)
    door["door"]["to_pos"] = [9999.0, 9999.0, 9999.0]
    _write(ep, ext)
    inside = rows(rp)
    back = next(r for r in inside if r["id"] == door["door"]["to_ref"])
    back["door"]["to_pos"] = [1.0, 2.0, 3.0]
    _write(rp, inside)
    assert stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None) == {}   # unnamed: kept
    logs = []
    stages.run("add", "fx", fx / "places", fx / "bundles", log=logs.append, only={door_id})
    a, b = {r["id"]: r for r in rows(rp)}, {r["id"]: r for r in fresh_in}
    assert [(k, f, a[k].get(f), b[k].get(f)) for k in a for f in set(a[k]) | set(b[k]) if a[k].get(f) != b[k].get(f)] == []
    assert rows(ep) == fresh_ext and rows(rp) == fresh_in
    assert any("afresh" in m for m in logs) and any("leads out" in m for m in logs)


def test_add_takes_on_a_room_added_by_hand_when_its_row_arrives(fx):
    """A room a hand added (Helstrom's Root Talk House: its lower way out marked removed by hand, its inner door a
    plain door until its outer door existed) is taken on as it stands when a `draft.add` row leads into it: only
    `door_from` moves to the row's door and the inner door is paired with it; its removed markers and `room` stay."""
    from tools.places.draft import io
    pdir = fx / "places/fx"
    pj = pdir / "place.json"
    place = json.loads(pj.read_text())
    n = len(place["draft"].get("add") or [])
    hand = pdir / "spaces/AddedHall"
    hand.mkdir()
    info = {"space_id": "AddedHall", "copy_of": "t.fx/HallInt", "name": "The Hall", "door_from": "fx.RPOUTHALL",
            "parent": "exterior", "room": None, "added": True}
    (hand / "space.json").write_text(json.dumps(info, indent=1) + "\n")
    inner = {"id": io.mint("fx", "AddedHall", "HLD"), "base": "T.esm:000005", "kind": "door", "src": "HLD",
             "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "scale": 1.0, "flags": ["persistent"]}
    marks = [{"id": f"fx.HANDGONE{i}", "src": f"HANDSRC{i}", "removed": True} for i in range(3)]
    _write(hand / "refs.jsonl", [inner] + marks)
    place["draft"]["add"] = (place["draft"].get("add") or []) + [
        {"base": "T.esm:000005", "kind": "door", "pos": [40500, 1240], "why": "the hall's door",
         "room": {"copy_of": "t.fx/HallInt", "space": "AddedHall", "arrival": [40500, 1100]}}]
    pj.write_text(json.dumps(place, indent=1) + "\n")
    stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None)
    door = io.mint("fx", "add", str(n), "T.esm:000005")
    sj = json.loads((hand / "space.json").read_text())
    assert sj == {**info, "door_from": door}
    got = {r["id"]: r for r in rows(hand / "refs.jsonl")}
    assert all(m["id"] in got for m in marks)
    assert got[inner["id"]]["door"]["to_ref"] == door
    assert stages.run("add", "fx", fx / "places", fx / "bundles", log=lambda *_: None) == {}


def test_a_narrow_run_says_that_it_put_place_json_back(tmp_path):
    from tools.places.draft import stages
    pdir = tmp_path / "fx"
    (pdir / "spaces/exterior").mkdir(parents=True)
    was, now = '{"id":"a","pos":[0,0,1]}\n', '{"id":"a","pos":[0,0,2]}\n'
    before = {"place.json": "{}\n", "spaces/exterior/refs.jsonl": was}
    (pdir / "place.json").write_text('{"owing":1}\n')
    (pdir / "spaces/exterior/refs.jsonl").write_text(now)
    said = []
    stages.narrow(pdir, before, set(), {}, "draft jail fx", said.append)
    assert (pdir / "place.json").read_text() == "{}\n"
    assert any("place.json left as it stood" in x for x in said)
