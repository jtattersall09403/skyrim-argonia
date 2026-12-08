"""Stock a hearing changes for good (tools/places/stock/hearing_stock.py) and its proof on the built places plugin
(tools/questform/scenes.py built_faults)."""
from pathlib import Path

from tools.places.stock import hearing_stock as H
from tools.questform import scenes

WHO = "town.TRADER"
YAML = """place: town
scenes:
- id: hearing-a
  outcome:
    effects:
    - {stock: town.TRADER, item: "063B5F:Skyrim.esm", count: 2, now: "off"}
    - {stock: town.TRADER, item: item.gold, count: 100, now: "on"}
    - {grudge: [town.A, town.B]}
"""


def tree(tmp_path: Path) -> Path:
    (tmp_path / "newworld/story/scenes").mkdir(parents=True)
    (tmp_path / "newworld/story/scenes/town.yaml").write_text(YAML)
    return tmp_path


def test_gates_and_digest(tmp_path):
    root = tree(tmp_path)
    g = H.gates("town", root)
    assert [(x["item"], x["now"]) for x in g] == [("063B5F:Skyrim.esm", "off"), ("item.gold", "on")]
    assert H.digest("town", root) and H.digest("elsewhere", root) is None
    assert H.plan_item("063B5F:Skyrim.esm") == "Skyrim.esm:063B5F" and H.plan_item("item.gold") == "Skyrim.esm:00000F"


def test_apply_moves_an_off_line_into_its_list(tmp_path):
    root = tree(tmp_path)
    c = {"who": WHO, "edid": "ANP_town_Trader_Chest", "items": [{"item": "Skyrim.esm:063B5F", "count": 5},
                                                                 {"item": "Skyrim.esm:00000F", "count": 50}]}
    other = {"who": "town.OTHER", "edid": "ANP_town_Other_Chest", "items": [{"item": "Skyrim.esm:063B5F", "count": 5}]}
    probs = []
    H.apply("town", [c, other], lambda k: k, probs.append, root)
    assert not probs
    assert c["items"] == [{"item": "Skyrim.esm:063B5F", "count": 3}, {"item": "Skyrim.esm:00000F", "count": 50}]
    off, on = c["gated"]
    assert off["global"]["value"] == 0.0 and off["count"] == 2 and off["fk"] == f"lvli:stock:{WHO}:skyrim-esm-063b5f"
    assert on["global"]["value"] == 100.0 and on["item"] == "Skyrim.esm:00000F"
    assert "gated" not in other and other["items"][0]["count"] == 5   # a chest no hearing touches is as it was


def test_apply_refuses_taking_more_than_the_row_holds(tmp_path):
    root = tree(tmp_path)
    probs = []
    H.apply("town", [{"who": WHO, "edid": "X", "items": [{"item": "Skyrim.esm:063B5F", "count": 1}]}], lambda k: k, probs.append, root)
    assert any("whose row holds 1" in p for p in probs)


def test_built_faults_prove_a_lasting_outcome(tmp_path, monkeypatch):
    lk, gk = H.keys(WHO, "063B5F:Skyrim.esm")
    ids = {"ref:box": 1, "ref:shop": 2, f"cont:{WHO}:trader-general": 10, lk: 20, gk: 21}
    monkeypatch.setattr(scenes, "formids", lambda place, root=None: ids)
    doc = {"place": "town", "scenes": [{"id": "h", "outcome": {"effects": [
        {"put": "item.gold", "count": 5, "into": "ref:box"},
        {"stock": WHO, "item": "063B5F:Skyrim.esm", "count": 2, "now": "off"}]}}]}
    good = {"esp": Path("x"), "refs": {1: 30, 2: 10}, "cont": {30: {"respawns": False, "holds": set()},
                                                             10: {"respawns": True, "holds": {20}}},
            "glob": {21}, "lvli": {20: 21}}
    monkeypatch.setattr(scenes, "_built", good)
    assert scenes.built_faults(doc) == []
    # a put on a chest that respawns, and a stock list missing from the trader's chest
    bad = dict(good, refs={1: 10}, cont={10: {"respawns": True, "holds": set()}})
    monkeypatch.setattr(scenes, "_built", bad)
    f = scenes.built_faults(doc)
    assert any("respawns" in x for x in f) and any("does not hold its levelled list" in x for x in f)
