"""Wave function collapse suitability: every town-like place has one valid row; the table is its source."""
from tools.argonia_world import db
from tools.newworld import frame as f
from tools.newworld import wfcdb


def test_every_town_like_place_scored_once_and_valid():
    assert wfcdb.check() == []


def test_table_is_its_source():
    w = db.open(f.ROOT)
    table = {r["place_id"]: r for r in wfcdb.world_rows(w, wfcdb.TABLE)}
    src = {r["id"]: r for r in wfcdb.rows()}
    assert set(table) == set(src)
    for i, r in src.items():
        for c in wfcdb.COLUMNS:
            assert table[i][c] == r[c], (i, c)


def test_check_catches_bad_rows():
    errs = wfcdb.check(src=[{"id": "no-such-place", "score": 7, "variant": "maze", "form": "stilts", "reason": ""}])
    text = "\n".join(errs)
    assert "no such place" in text and "score must be" in text and "variant must be" in text and "reason is empty" in text and "form is stored here" in text
    assert "town-like and not scored" in text


def test_listing_best_first():
    ls = wfcdb.listing()
    assert [r["score"] for r in ls] == sorted((r["score"] for r in ls), reverse=True)
    assert all(r["variant"] == "plan and fill" for r in wfcdb.listing(variant="plan and fill"))
