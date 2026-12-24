"""People's dress (issue #118): the guards' kit stands but for the Saxhleel gloves, a place's people wear varied clothes
chosen by a stable hash of their ids, headgear never hides the faces of most of a place, and a beast addon comes first
in a copied armour's Armature."""
from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.places import faces as F
from tools.places.stock import split

REPO = Path(__file__).resolve().parents[2]
PLACES = ("helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68")
# the Saxhleel gloves: the worn audit finds an env-mapped shape and human-hand shapes tinted with skin in them
WITHDRAWN = {"King of the Murkmire.esp:000D6B"}
BRACERS = "King of the Murkmire.esp:27F428"     # Karsh-Naal's Saxhleel Tribal Bracers, worn without fault


def _row(rid):
    return next(r for r in split.scale()["guard_issue"]["table"] if r["id"] == rid)


def test_the_levy_kit_stands_and_only_its_gauntlets_are_replaced_by_the_tribal_bracers():
    row = _row("saxhleel-issue")
    assert row["materials"] == ["saxhleel"] and row["weapon_materials"] == ["saxhleel", "bog-iron"]
    assert row["slot_pieces"] == {"ArmorGauntlets": BRACERS}
    tribal = _row("tribal-hide")
    assert tribal["materials"] == ["hide"] and not tribal.get("slot_pieces")     # Karsh-Naal's kit stays its own


@pytest.mark.parametrize("place", PLACES)
def test_no_one_in_a_stocked_place_wears_the_withdrawn_gloves(place):
    doc = json.loads((REPO / "newworld/sources/stock/places" / f"{place}.json").read_text())
    for p in doc["possessions"]:
        for i in p["items"]:
            assert i["item"] not in WITHDRAWN, (p["person"], i["item"])


def _who(pid, race="ArgonianRace"):
    return SimpleNamespace(id=pid, race_id=race, culture_id="jade", person_role_id="resident", trade="fisher",
                           place_id="outpost-m13-m65")


def _picker():
    from tools.places.stock.derive import Picker, ladder_records
    recs = ladder_records()
    if recs is None:
        pytest.skip("the clothing mods' plugins are not on this machine")
    return Picker(None, split.scale(), None, recs)


def test_clothes_are_picked_by_a_stable_hash_of_the_id_and_differ_across_a_place():
    pick = _picker()
    ids = [f"outpost-m13-m65.P{i:02d}" for i in range(13)]

    def dress(order):
        taken: set[str] = set()
        return {i: pick.clothing(["cloth"], _who(i), 2, taken=taken)["key"] for i in order}

    a, b = dress(ids), dress(ids)
    assert a == b                                           # stable: a fact of the id, not a die
    assert len(set(a.values())) > 3                       # not one set for a whole village
    solo = pick.clothing(["cloth"], _who(ids[0]), 2, taken=set())["key"]
    assert solo == pick.clothing(["cloth"], _who(ids[0]), 2, taken=set())["key"]


def test_wearers_of_one_garment_are_set_apart_by_plain_footwear_gloves_and_hats():
    """Seven of Tsonac's people wore one bare garment: there are fewer garments than people."""
    sets = _picker().trimmings(_who("x.a"))
    keys = [tuple(i["key"] for i in s) for s in sets]
    assert keys[0] == () and len(set(keys)) == len(keys) >= 12
    gear = split.item_materials()["gear"]
    assert all("ArgonianRace" in gear[k]["races"] and not gear[k].get("people") for s in keys for k in s)
    assert not any((i.get("slots") or 0) & 0x4 for s in sets for i in s)
    dunmer = {i["key"] for s in _picker().trimmings(_who("x.a", race="DarkElfRace")) for i in s}
    assert "Dragonborn.esm:03705A" in dunmer and all("DarkElfRace" in gear[k]["races"] and not gear[k].get("office") for k in dunmer)
    assert _picker().trimmings(_who("x.a", race="KhajiitRace")) == [[]]
    assert not any(gear[k].get("never") for s in keys for k in s)     # a piece the worn audit failed is barred by its row


def test_without_a_place_the_pick_is_the_banded_one():
    pick = _picker()
    assert pick.clothing(["cloth"], _who("x.a"), 1)["key"] == pick.clothing(["cloth"], _who("x.b"), 1)["key"]


def _dump(dress):
    return {f"O:{i:02d}": {"face_from": f"O:{i:02d}", "race_edid": "ArgonianRace", "female": False, "outfit_items": d}
            for i, d in enumerate(dress)}


def _plan(dress, full_head=lambda k: k.startswith("Hat")):
    npcs = [{"id": f"p.{i}", "name": f"N{i}", "fk": f"O:{i:02d}", "from": f"S:{i:02d}"} for i in range(len(dress))]
    return F.plan([{"id": "p", "npcs": npcs}], _dump(dress), {}, lambda path: True, full_head)[1]


def test_same_dress_and_hidden_face_fail_a_place_in_one_set_of_hats_and_clothes():
    farm = ["Hat:farm", "Boots:02", "Toga:short"]
    f = _plan([farm] * 13)
    assert {c for c, *_ in f} >= {"same_dress", "hidden_face"}


def test_varied_dress_with_few_hats_passes():
    dress = [[f"Tunic:{i}", "Boots:02"] + (["Hat:farm"] if i % 2 else []) for i in range(8)]
    assert not [c for c, *_ in _plan(dress) if c in ("same_dress", "hidden_face")]
    dress = [[f"Tunic:{i}", "Hat:farm"] for i in range(5)]
    assert [c for c, *_ in _plan(dress) if c == "hidden_face"] == ["hidden_face"]


def test_full_head_is_head_and_hair_slots_together():
    class R:
        def item(self, k):
            return {"hat": {"slots": 0x3}, "circlet": {"slots": 0x1000}, "boots": {"slots": 0x80}, "x": None}[k]
    f = F.full_head_of(R())
    assert f("hat") and not f("circlet") and not f("boots") and not f("x")


def test_the_faulty_ashgate_dress_fails_both_checks():
    fx = json.loads((REPO / "tools/tests/data/ashgate_dress_faulty.json").read_text())
    d = {n["fk"]: {"face_from": n["fk"], "outfit_items": fx["outfits"][n["outfit"]]} for n in fx["npcs"]}
    found = F.dress_findings({"id": "ashgate", "npcs": fx["npcs"]}, d, lambda k: k == fx["full_head"])
    assert {c for c, *_ in found} == {"same_dress", "hidden_face"}


def test_ashgate_as_built_passes_both_checks():
    shard = REPO / "out/places/shards/outpost-m13-m65/plan.json"
    dump = next(iter(sorted((REPO / "out/places/cache").glob("dump*"))), None) if (REPO / "out/places/cache").exists() else None
    if not shard.exists() or dump is None:
        pytest.skip("the built Ashgate Landing is not on this machine")
    plan = json.loads(shard.read_text())
    # `out` is shared by every tree: the built plan is this branch's only when it holds this branch's people
    rows = [json.loads(x) for x in (REPO / "newworld/places/outpost-m13-m65/people.jsonl").read_text().splitlines() if x.strip()]
    mine = {r["id"] for r in rows}
    built = {n["id"] for n in plan["people"]["npcs"]}
    assert built == mine, "the shared built plan is another tree's: rebuild outpost-m13-m65"
    outfits = {o["fk"]: o["items"] for o in plan["stock"]["outfits"]}
    npcs = plan["people"]["npcs"]
    d = {n["fk"]: {"face_from": n["fk"], "outfit_items": outfits.get(n.get("outfit"))} for n in npcs}
    same = F.dress_findings({"id": "ashgate", "npcs": npcs}, d, lambda k: k == "Skyrim.esm:0209A5")
    assert not {c for c, *_ in same} & {"same_dress", "hidden_face"}


def test_a_copied_armour_puts_its_beast_addon_first():
    src = (REPO / "tools/ArgoniaPlugin/ForeignCopy.cs").read_text()
    body = src[src.index("void BeastAddonFirst"):]
    assert re.search(r"if \(dup is Armor \w+\) BeastAddonFirst", src)
    assert "ArgonianRace" in src and "KhajiitRace" in src and "AdditionalRaces" in body
    assert body.index("Where(l => Beast(") < body.index("Concat(")


def test_a_cleared_garment_is_plain_and_an_office_wears_its_own(monkeypatch):
    """A garment whose enchantment our copy clears (`disenchant`) may be issued, and one who holds an office wears
    the office's garment before a neutral one; nobody else is given it."""
    from types import SimpleNamespace
    from tools.places.stock import derive, split
    gear = {"D:1": {"races": ["DarkElfRace"], "material": "fine-cloth", "disenchant": True},
            "D:2": {"races": ["DarkElfRace"], "material": "fine-cloth"},
            "D:3": {"races": ["DarkElfRace"], "material": "fine-cloth", "disenchant": True, "office": "temple"}}
    monkeypatch.setattr(split, "item_materials", lambda: {"gear": gear})
    monkeypatch.setattr(split, "material_of", lambda i: ("fine-cloth", ""))
    p = derive.Picker.__new__(derive.Picker)
    p.items = [{"key": k, "sig": "ARMO", "keywords": ["ArmorClothing"], "slots": 0x4, "ench": "S:1", "value": 25} for k in gear]

    def person(trade):
        return SimpleNamespace(id="x." + trade, race_id="DarkElfRace", place_id="none", culture_id=None,
                               person_role_id="resident", trade=trade)
    assert p.clothing(["fine-cloth"], person("rope-mender"), 2)["key"] == "D:1"      # D:2 is truly enchanted, D:3 not theirs
    assert p.clothing(["fine-cloth"], person("acolyte of the shrine"), 2)["key"] == "D:3"
