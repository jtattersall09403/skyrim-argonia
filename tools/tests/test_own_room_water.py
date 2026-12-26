"""A room whose water is a type of ours is written with the place's copy of it, never with the pseudo plugin's key."""
from __future__ import annotations

from tools.places import own_bases


def test_a_rooms_own_water_type_is_swapped_to_the_places_copy():
    rooms = [{"water": {"height": 0, "type": own_bases.BASIN_WATER}}, {"water": {"height": 5, "type": "Skyrim.esm:000018"}}, {"water": None}, {}]
    refs = [{"base": own_bases.BASIN}]
    made: list[str] = []

    def ids(name):
        made.append(name)
        return f"Places.esp:{len(made):06X}"

    rows = own_bases.plan_own(refs, ids, "mine-28-m65", rooms)
    water = [r for r in rows if r["kind"] == "water"]
    assert len(water) == 1   # the basin and the room share the one copy
    assert rooms[0]["water"] == {"height": 0, "type": water[0]["fk"]}
    assert rooms[1]["water"]["type"] == "Skyrim.esm:000018"
    assert not own_bases.is_own(refs[0]["base"])


def test_only_a_place_with_a_room_of_our_water_is_planned_again_by_its_version(tmp_path):
    """Coldbrine's plan with the untranslated key stood under the cured code: its files and the shared code version were the same."""
    import json

    from tools import output_versions
    from tools.places import build
    for pid, water in (("ours", own_bases.BASIN_WATER), ("theirs", "Skyrim.esm:000018")):
        d = tmp_path / pid / "spaces/Mine"
        d.mkdir(parents=True)
        (d / "space.json").write_text(json.dumps({"water": {"height": 0, "type": water}}))
        (tmp_path / pid / "people.jsonl").write_text('{"id": "a"}\n')
    v = output_versions.version("places-own-water")
    assert v in build.kind_versions(tmp_path / "ours")
    assert v not in build.kind_versions(tmp_path / "theirs")
