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
    src = {r["id"]: r for r in stylesdb.rows()}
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


def test_page_data_is_committed_and_fresh():
    data = stylesdb.page_data()
    assert len(data["regions"]) == len(stylesdb.world_rows(db.open(f.ROOT), "region"))
    assert all(g["style"] and g["summary"] for g in data["regions"])
    assert json.loads(stylesdb.PAGE_OUT.read_text()) == json.loads(json.dumps(data, ensure_ascii=False))
