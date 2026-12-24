"""A seller's list is of use to the player (owner, 2026-12-08 and 2026-12-09)."""
import json

from tools.places.stock import useful


def test_a_list_of_use_passes_and_food_alone_falls_short(tmp_path, monkeypatch):
    bases = {"W": {"type": "WEAP"}, "F": {"type": "ALCH", "keywords": ["VendorItemFood"]},
             "P": {"type": "ALCH", "keywords": ["VendorItemPotion"]}, "C": {"type": "MISC", "keywords": []},
             "T": {"type": "BOOK", "keywords": ["VendorItemBook", "VendorItemSpellTome"]}}
    stock = {"traders": [
        {"person": "smith", "items": [{"item": "W"}, {"item": "P"}, {"item": "T"}, {"item": "C"}]},
        {"person": "cook", "items": [{"item": "F"}, {"item": "F"}]},
        {"person": "potter", "items": [{"item": "C"}, {"item": "C"}, {"item": "W"}]},
        {"person": "quest", "items": [{"item": "C", "use": "MN04 asks for it"}]}]}
    got = {s["person"]: useful.under(s) for s in useful.shares(stock, bases)}
    assert got["smith"] is None and got["quest"] is None
    assert "minor use" in got["cook"] and "1 of 3" in got["potter"]

    (tmp_path / "stock").mkdir()
    (tmp_path / "stock" / "p.json").write_text(json.dumps(stock))
    (tmp_path / "places" / "p").mkdir(parents=True)
    monkeypatch.setattr(useful, "STOCK", tmp_path / "stock")
    monkeypatch.setattr("tools.places.draft.io.catalogue_bases", lambda keys, *a: bases)
    assert len(useful.faults("p", tmp_path / "places")) == 2
    assert useful.baseline("p", tmp_path / "places") == 2 and useful.faults("p", tmp_path / "places") == []


def test_a_ware_outside_the_sellers_vendor_list_is_named():
    bases = {"E": {"name": "Eel", "keywords": ["VendorItemFood"]}, "S": {"name": "Scales", "keywords": ["VendorItemIngredient"]},
             "T": {"name": "Torch", "keywords": []}}
    folk = [{"id": "a", "services": [{"seq": 1, "kind": "trader-innkeeper"}]},
            {"id": "b", "services": [{"seq": 2, "kind": "trader-innkeeper", "deals": "trader-apothecary"}]},
            {"id": "c", "services": [{"seq": 3, "kind": "trader-general"}]}]
    stock = {"traders": [{"person": p, "give_seq": n, "items": [{"item": k} for k in "EST"]} for n, p in enumerate("abc", 1)]}
    got = useful.hidden(stock, folk, bases)
    assert [(g.split(":")[0][-1], g.split(": ")[1].split(" ")[0]) for g in got] == [("a", "Scales"), ("a", "Torch"), ("b", "Torch")]
