"""Every item we sell, set out or hand out has a model the menus and the ground show (tools/places/stock/ground.py,
run by the built stock check): the barter menu showed nothing for BM&V's Argonian Light Armor, whose record has no
world model (ask:barter-preview-model). The catalogue is a tmp copy: a test never reads out/."""
import json

import pytest

from tools.places.stock import ground

BMARG = "Black Marsh North.esp:037DF0"


@pytest.fixture
def cat(tmp_path, monkeypatch):
    p = tmp_path / "bases.jsonl"
    rows = [{"key": BMARG, "edid": "BMArgBody", "type": "ARMO", "name": "Argonian Light Armor", "model": None},
            {"key": "Skyrim.esm:012E49", "edid": "ArmorIronCuirass", "type": "ARMO", "name": "Iron Armor",
             "model": "armor/iron/male/cuirasslightgnd.nif"}]
    p.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    monkeypatch.setattr(ground, "CATALOGUE", p)
    ground.catalogue.cache_clear()
    yield p
    ground.catalogue.cache_clear()


def test_helstroms_items_pass_with_the_override(cat):
    # every other item of Helstrom is outside this small catalogue and is skipped unless it is in our item table,
    # where it fails as having no model: only the two the catalogue holds are judged here
    bad = [b for b in ground.faults("helstrom", exists=lambda m: True) if BMARG in b or "012E49" in b]
    assert bad == []


def test_an_armour_with_no_world_model_fails(cat, monkeypatch):
    monkeypatch.setattr(ground, "own", lambda: {})
    bad = ground.faults("helstrom", exists=lambda m: True)
    assert any(BMARG in b and "no world model" in b and "helstrom" in b for b in bad), bad


def test_a_model_off_the_card_fails(cat):
    bad = ground.faults("helstrom", exists=lambda m: "armor_go" not in m)
    assert any(BMARG in b and "not on the NewWorld card" in b for b in bad), bad


def test_the_override_is_the_makers_ground_mesh():
    assert ground.own()[BMARG]["model"].lower().endswith("_go.nif")


def test_an_item_the_catalogue_lacks_takes_its_records_model(cat, monkeypatch):
    # a spell mod's tome is in no catalogue row: its plugin record's MODL is the model judged (gideon's sellers)
    monkeypatch.setattr(ground, "record_model", lambda k: "clutter/books/spelltome.nif" if k == "X.esp:000801" else None)
    assert ground.model_of("X.esp:000801") == ("clutter/books/spelltome.nif", "its record")
    assert ground.model_of("X.esp:000802") == (None, "its record")
