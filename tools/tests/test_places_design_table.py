import json

from tools.places import design_table

DOC = """# Town

| No. | Name on the door | What it is | Ref | Door |
|---|---|---|---|---|
| 1 | The Pottery | Workplace | `ARCH1` | `DOOR1` |
| 2 | (no name on the door) | A shrine | `ARCH2` | `DOOR2` |

| No. | Plan |
|---|---|
| 1 | Somewhere |
"""


def _place(tmp_path, refs, spaces):
    pdir = tmp_path / "places" / "town"
    (pdir / "spaces" / "exterior").mkdir(parents=True)
    (pdir / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    for sid, name in spaces.items():
        (pdir / "spaces" / sid).mkdir()
        (pdir / "spaces" / sid / "space.json").write_text(json.dumps({"space_id": sid, "name": name}))
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "town-city.md").write_text(DOC)
    return pdir, docs


def _refs(skip=()):
    rows = [{"id": "town.ARCH1", "kind": "building"}, {"id": "town.ARCH2", "kind": "building"},
            {"id": "town.DOOR1", "kind": "door", "door": {"to_space": "Pottery"}},
            {"id": "town.DOOR2", "kind": "door", "door": {"to_space": "Shrine"}}]
    return [r for r in rows if r["id"] not in skip]


def test_a_table_that_matches_the_place_is_clean(tmp_path):
    pdir, docs = _place(tmp_path, _refs(), {"Pottery": "The Pottery", "Shrine": "Sithis Hut"})
    assert design_table.faults("town", pdir, docs) == []


def test_a_removed_building_or_door_fails(tmp_path):
    pdir, docs = _place(tmp_path, _refs(skip={"town.ARCH1", "town.DOOR2"}), {"Pottery": "The Pottery", "Shrine": "x"})
    bad = design_table.faults("town", pdir, docs)
    assert any("building 1" in b and "ARCH1 does not stand" in b for b in bad)
    assert any("building 2" in b and "DOOR2 does not stand" in b for b in bad)


def test_a_door_into_a_room_of_another_name_fails(tmp_path):
    pdir, docs = _place(tmp_path, _refs(), {"Pottery": "Bakheel-Ne's House", "Shrine": "x"})
    bad = design_table.faults("town", pdir, docs)
    assert len(bad) == 1 and "Bakheel-Ne's House" in bad[0]
