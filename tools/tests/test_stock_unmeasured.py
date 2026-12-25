"""A stock source never names an item the item catalogue has not measured: the tables would not load."""
import json

from tools.newworld import stockdb


def _stock(tmp_path, items: list[str]):
    (tmp_path / "places").mkdir()
    (tmp_path / "places" / "p.json").write_text(json.dumps({
        "containers": [{"items": [{"item": "A.esm:000001"}]}],
        "loose": [{"id": "p.BOOK", "item": "A.esm:000002"}],
        "possessions": [{"items": [{"item": "A.esm:000003"}]}]}))
    (tmp_path / "items.json").write_text(json.dumps({"items": [{"id": k} for k in items]}))
    return tmp_path


def test_a_loose_thing_no_catalogue_row_measures_is_named(tmp_path):
    assert stockdb.unmeasured(_stock(tmp_path, ["A.esm:000001", "A.esm:000003"])) == ["A.esm:000002"]


def test_every_named_item_measured_passes(tmp_path):
    assert stockdb.unmeasured(_stock(tmp_path, ["A.esm:000001", "A.esm:000002", "A.esm:000003"])) == []


def test_a_book_a_programme_gives_is_named_before_it_is_in_a_chest(tmp_path):
    stock = tmp_path / "stock"
    stock.mkdir()
    _stock(stock, ["A.esm:000001", "A.esm:000002", "A.esm:000003"])
    (tmp_path / "programmes").mkdir()
    (tmp_path / "programmes" / "p.json").write_text(json.dumps({"rooms": [{"gives": [{"kind": "skill-book", "item": "A.esm:000004"}]}]}))
    assert stockdb.unmeasured(stock) == ["A.esm:000004"]


def test_the_repository_stock_is_all_measured():
    assert stockdb.unmeasured() == []
