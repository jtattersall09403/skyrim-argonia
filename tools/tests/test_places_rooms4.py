"""Rooms copied from a source carry none of its story; one test of whether a thing is held up; a base that names
nothing fails; the look stands in a root tunnel on its walking floor."""
import numpy as np

from tools.places import leftovers, shape
from tools.tests.test_places_room_new import _quads, _solid


def test_the_source_story_is_named_and_dropped_unless_a_row_of_ours_asks():
    """The Trappers' Hut's source cell (Cipactli's raided great house): villagers, a naga, blood sprays."""
    bases = {"a": {"edid": "CIPHTBMNagaHeavy2F", "type": "Npc"},
             "b": {"edid": "DecalBloodSprayGroundSmall", "type": "TextureSet"},
             "c": {"edid": "CIPHTBMNativeChair", "type": "Furniture", "model": "wickerchair01.nif"},
             "d": {"edid": "MQ101BanditNote", "type": "Book"},
             "e": {"edid": "BurntCorpse01", "type": "Static", "model": "clutter/corpses/burntcorpse01.nif"},
             "f": {"edid": "DecalMudSplat", "type": "TextureSet"}}
    rows = [{"id": k, "base": k, "kind": "actor" if k == "a" else "clutter"} for k in "abcdef"]
    keep, drop = leftovers.split(rows, [{"id": "ours", "src": "e", "why": "the pyre's dead, as our story asks"}], bases)
    assert sorted(d["id"] for d in drop) == ["a", "b", "d"]
    assert {r["id"] for r in keep} == {"c", "e", "f"}
    assert leftovers.why({"base_type": "NPC_"}, None) == "a source actor"


def test_a_library_book_is_no_source_note():
    """Xeech-Leel's council house keeps its shelf of the Charwich-Koniinge Letters and the Saarthal notes."""
    for e in ("Book3ValuableCharwichKoniingeLettersBookI", "Book3ValuableSaarthalNotes", "DLC2Book1SkillLetters"):
        assert leftovers.why({"kind": "clutter"}, {"edid": e, "type": "Book"}) is None, e
    assert leftovers.why({"kind": "clutter"}, {"edid": "MQ101BanditNote", "type": "Book"}) == "a source note"


def test_the_rooms_check_expects_the_room_without_the_copys_leftovers(tmp_path, monkeypatch):
    import json
    from tools.places import build as B, check as C
    monkeypatch.setattr(B, "OUT", tmp_path / "out")
    bundle = tmp_path / "out" / "bundles" / "src.s"
    bundle.mkdir(parents=True)
    (bundle / "bases.jsonl").write_text("\n".join(json.dumps(b) for b in (
        {"key": "n", "edid": "MQ101BanditNote", "type": "Book"},
        {"key": "k", "edid": "Book3ValuableSaarthalNotes", "type": "Book"},
        {"key": "c", "edid": "Chair", "type": "Furniture"})) + "\n")
    refs = [{"id": i, "base": i, "kind": "clutter", "pos": [0, 0, 0]} for i in "nkc"]
    pdir = tmp_path / "pl"
    (pdir / "spaces" / "room").mkdir(parents=True)
    (pdir / "spaces" / "room" / "refs.jsonl").write_text("")
    want, _ = C.copied_room_expected({"space": "room", "copy": True, "copy_of": "s/cell"}, pdir, {}, refs)
    assert set(want) == {"k", "c"}


def test_a_row_of_ours_placing_a_leftover_with_no_reason_fails(tmp_path, monkeypatch):
    import json
    from tools.places import draft_bundle
    pdir = tmp_path / "pl"
    (pdir / "spaces" / "room").mkdir(parents=True)
    (pdir / "place.json").write_text(json.dumps({"source_id": "s"}))
    (pdir / "spaces" / "room" / "refs.jsonl").write_text(
        json.dumps({"id": "x", "base": "K:1", "pos": [0, 0, 0]}) + "\n" + json.dumps({"id": "y", "base": "K:1", "pos": [0, 0, 0], "why": "the ambush"}) + "\n")
    monkeypatch.setattr(draft_bundle, "catalogue", lambda *a: {"K:1": {"edid": "DecalBloodPool01", "type": "TextureSet"}})
    got = leftovers.faults("pl", tmp_path, tmp_path / "bundles")
    assert len(got) == 1 and got[0].startswith("room/x")


def test_masks_hung_27_over_a_bench_fall_in_the_interiors_floaters_as_in_falls(monkeypatch):
    """HR rooms: two masks 27 units over a bench passed the floater check and failed falls: one test now."""
    from tools.places.draft import falls
    shape.register("test/r4_bench.nif", *_solid(60, 20, 40))
    monkeypatch.setattr(falls, "moving", lambda model, read=None: [1])
    bases = {"bench": {"edid": "Bench", "type": "FURN", "model": "test/r4_bench.nif", "bounds": [[-60, -20, 0], [60, 20, 40]]},
             "mask": {"edid": "Mask", "type": "STAT", "model": "test/r4_bench.nif", "bounds": [[-60, -20, 0], [60, 20, 40]]}}
    refs = [{"id": "b", "base": "bench", "pos": [0, 0, 0]}, {"id": "m1", "base": "mask", "pos": [0, 0, 67]},
            {"id": "m2", "base": "mask", "pos": [200, 0, 44]}]
    monkeypatch.setattr("tools.places.draft.obvious.piece", lambda r, b: {
        "id": r["id"], "model": b["_"]["model"], "kind": "static", "resolved": True, "edid": b["_"]["edid"],
        "m": [[1, 0, 0, r["pos"][0]], [0, 1, 0, r["pos"][1]], [0, 0, 1, r["pos"][2]], [0, 0, 0, 1]],
        "lo": b["_"]["bounds"][0], "hi": b["_"]["bounds"][1]})
    got = dict(falls.falling(refs, bases))
    assert "m1" in got and "m2" in got and "b" in got   # nothing under the bench either: no floor in this made-up room
    refs[1]["pos"] = [0, 0, 44]                          # 4 over the bench: held
    assert "m1" not in dict(falls.falling(refs, bases))


def test_a_base_that_names_no_record_fails(tmp_path):
    from tools.places.draft import check
    (tmp_path / "spaces" / "room").mkdir(parents=True)
    (tmp_path / "spaces" / "room" / "refs.jsonl").write_text(
        '{"id": "a", "base": "Skyrim.esm:0F2664", "pos": [0,0,0]}\n{"id": "b", "base": "K:2", "pos": [0,0,0]}\n')
    got = check.unresolved(tmp_path, {"K:2": {}}, cat={})
    assert len(got) == 1 and "Skyrim.esm:0F2664" in got[0]


def _tunnel():
    # a root tunnel: its vault (faces down, into the tunnel) and walls; its floor is another piece's
    s, h = 128.0, 260.0
    vault = [[(-s, -400, h), (-s, 400, h), (s, 400, h), (s, -400, h)]]
    shape.register("test/r4_vault.nif", *_quads(vault + [[(-s, -400, 0), (-s, 400, 0), (-s, 400, h), (-s, -400, h)]]))
    shape.register("test/r4_floor.nif", *_quads([[(-s, -400, 0), (s, -400, 0), (s, 400, 0), (-s, 400, 0)]]))
    eye = np.eye(4).tolist()
    return [{"id": "tunnel", "model": "test/r4_vault.nif", "kind": "static", "m": eye, "lo": [-s, -400, 0], "hi": [s, 400, h],
             "edid": "HistRootHall"},
            {"id": "floor", "model": "test/r4_floor.nif", "kind": "static", "m": eye, "lo": [-s, -400, 0], "hi": [s, 400, 1],
             "edid": "HistRootFloor"}]


def test_the_eye_in_a_root_tunnel_whose_floor_is_another_piece_is_in_its_air():
    from tools.places.look import framing
    assert framing.inside_mesh(_tunnel(), [0, 0, 112]) is None


def test_a_height_given_in_a_room_stands_on_that_level_not_the_lowest():
    """Highwater's floating house: the lake's bed lies 260 under its boards, and a stand at the boards' height is on them."""
    from tools.places.look import framing

    class Walk:
        def height(self, x, y):
            return 30.0

        def lowest(self, x, y):
            return -260.0
    c = framing.stand_camera([], None, [0, 0, 100], [0, 300, 0], [50, 350, 200], 400, 300, walk=Walk())
    assert abs(c["pos"][2] - 30.0 - framing.STAND_EYE) < 1
    c = framing.stand_camera([], None, [0, 0], [0, 300, 0], [50, 350, 200], 400, 300, walk=Walk())
    assert abs(c["pos"][2] + 260.0 - framing.STAND_EYE) < 1


def test_a_room_stand_takes_its_walking_floor_not_a_cavity_under_a_ramp():
    """The Singing House: under the root hall's ramp a root's top lies 210 below the floor a player walks."""
    from tools.places.look import framing

    class Walk:
        def height(self, x, y):
            return 0.0
    shape.register("test/r4_root.nif", *_solid(100, 100, 10))
    ps = _tunnel() + [{"id": "root", "model": "test/r4_root.nif", "kind": "static", "m": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -220], [0, 0, 0, 1]],
                       "lo": [-100, -100, 0], "hi": [100, 100, 10], "edid": "HistRoot01"}]
    c = framing.stand_camera(ps, None, [0, 0], [0, 300, 0], [50, 350, 200], 400, 300, walk=Walk())
    assert abs(c["pos"][2] - framing.STAND_EYE) < 2
