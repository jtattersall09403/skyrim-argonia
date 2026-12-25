import json

from tools.places import kit_services as K


def _place(tmp_path, refs):
    kit = tmp_path / "kit_statics.json"
    kit.write_text(json.dumps({"K:1": {"kit": "ARGGidReedSign"}, "K:2": {"kit": "ARGGidCanoe"}, "K:3": {"kit": "ARGGidWall"}, "K:4": {"kit": "ARGGidRimBanner"}}))
    p = tmp_path / "places" / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "place.json").write_text(json.dumps({"kind": "kit"}))
    (p / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    return tmp_path / "places", kit


SIGN = {"id": "p.s", "base": "K:1", "pos": [0, 0, 0], "rot": [0, 0, 1], "kit": {"id": "k/1", "section": "Company"}}
BOAT = {"id": "p.b", "base": "K:2", "pos": [9, 0, 0], "kit": {"id": "k/2", "section": "Dispatch boat"}}


def test_the_table_lists_the_kits_signs_and_its_outdoor_stations(tmp_path):
    places, kit = _place(tmp_path, [SIGN, BOAT, {"id": "p.w", "base": "K:3", "pos": [1, 1, 1], "kit": {"id": "k/3", "section": "Company"}}])
    t = K.table("p", places=places, kit_file=kit)
    assert [s["id"] for s in t["signs"]] == ["p.s"] and [s["id"] for s in t["stations"]] == ["p.b"]
    assert {b["section"] for b in t["buildings"]} == {"Company", "Dispatch boat"}


def test_a_kit_sign_moved_removed_or_one_of_ours_added_fails(tmp_path):
    places, kit = _place(tmp_path, [SIGN, BOAT])
    (places / "p" / K.TABLE).write_text(json.dumps(K.table("p", places=places, kit_file=kit)))
    assert K.faults("p", places, kit) == []
    refs = places / "p" / "spaces" / "exterior" / "refs.jsonl"
    refs.write_text(json.dumps(SIGN | {"pos": [50, 0, 0]}) + "\n")
    assert "not as the kit placed it" in K.faults("p", places, kit)[0]
    refs.write_text(json.dumps({"id": "p.ours", "base": "K:1", "pos": [3, 3, 3]}) + "\n")
    bad = K.faults("p", places, kit)
    assert any("kit did not place" in b for b in bad) and any("missing" in b for b in bad)


def test_a_place_not_kit_built_is_not_judged(tmp_path):
    places, kit = _place(tmp_path, [SIGN])
    (places / "p" / "place.json").write_text("{}")
    assert K.faults("p", places, kit) == []


def test_a_kit_banner_may_be_swapped_or_taken_down(tmp_path):
    banner = {"id": "p.n", "base": "K:4", "pos": [5, 5, 5], "kit": {"id": "k/4", "section": "Arena"}}
    places, kit = _place(tmp_path, [SIGN, banner])
    t = K.table("p", places=places, kit_file=kit)
    assert [s["id"] for s in t["signs"]] == ["p.s"] and t["buildings"][0]["banners"] == ["ARGGidRimBanner"]
    (places / "p" / K.TABLE).write_text(json.dumps(t))
    (places / "p" / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(SIGN) + "\n")
    assert K.faults("p", places, kit) == []


def test_a_small_places_door_slot_without_a_section_counts_for_its_building(tmp_path):
    places, kit = _place(tmp_path, [BOAT])
    (tmp_path / "reservations.json").write_text("[]")
    (tmp_path / "interactions.json").write_text(json.dumps([{"slot": "Arms.0.door", "role": "entry"}]))
    got = K.table("p", tmp_path, places, kit)["buildings"]
    assert {b["section"]: b["doors"] for b in got}["Arms"] == 1
