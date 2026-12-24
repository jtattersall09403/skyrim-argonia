"""Building styles: every culture, region and place resolves; the table matches its source; the page data is whole."""
import json

from tools.argonia_world import db
from tools.newworld import frame as f
from tools.newworld import stylesdb


def test_every_place_resolves_and_kits_are_held():
    assert stylesdb.check() == []


def test_table_is_its_source():
    w = db.open(f.ROOT)
    table = {r["id"]: r for r in stylesdb.world_rows(w, stylesdb.TABLE)}
    src = {r["id"]: r for r in stylesdb.stored()}
    assert set(table) == set(src)
    for i, r in src.items():
        for c in stylesdb.COLUMNS:
            assert table[i][c] == r.get(c), (i, c)


def test_resolution_order():
    idx = stylesdb.index([
        {"id": "p", "place_id": "x"}, {"id": "k", "place_kind_id": "ruin"},
        {"id": "c", "culture_id": "blue"}, {"id": "g", "region_id": "r"}])
    place = {"id": "x", "place_kind_id": "ruin", "culture_id": "blue", "region_id": "r"}
    assert stylesdb.resolve(place, idx)[0]["id"] == "p"
    assert stylesdb.resolve(place | {"id": "y"}, idx)[0]["id"] == "k"
    assert stylesdb.resolve(place | {"id": "y", "place_kind_id": "town"}, idx)[1] == "culture_id"
    assert stylesdb.resolve({"id": "y", "place_kind_id": "town", "culture_id": None, "region_id": "r"}, idx)[1] == "region_id"


def test_tsonac_and_its_people_are_owner_grounded():
    by = {r["id"]: r for r in stylesdb.rows()}
    for i in ("place.tsonac", "culture.sky-blue"):
        assert by[i]["grounding"] == "OWNER" and "Mayan/Aztec" in by[i]["source"]
    assert by["region.arnesian-jungle"]["grounding"] == "EXTRAPOLATED"


def test_page_data_is_whole():
    data = stylesdb.page_data()
    assert len(data["regions"]) == len(stylesdb.world_rows(db.open(f.ROOT), "region"))
    assert all(g["style"] and g["summary"] for g in data["regions"])


def test_look_disagreement_is_caught():
    row = {"builds": "Mound villages.", "materials": "Red clay and reed thatch.", "form": "Clay houses on mounds."}
    assert stylesdb.look_disagrees("Reed-thatched houses on red mounds.", row) == []
    assert stylesdb.look_disagrees("Stilt houses round a beached ship.", row) == ["stilt", "beached ship"]


def test_a_second_copy_is_caught(tmp_path):
    (tmp_path / "styles").mkdir()
    (tmp_path / "other.jsonl").write_text(json.dumps({"id": "x", "form": "stilts", "materials": "reed"}) + "\n")
    (tmp_path / "fine.json").write_text(json.dumps({"form": "low"}))
    assert stylesdb.second_copies(tmp_path) == [f"{tmp_path.name}/other.jsonl"]
    assert stylesdb.second_copies() == []
