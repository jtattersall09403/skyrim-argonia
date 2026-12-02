"""People's dress (issue #118): guards wear and carry what Karsh-Naal's guards do, a place's people wear varied clothes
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
# the 24 November guard rule's pieces: the An-Wamasu robe and boots, the Saxhleel gloves, the hood, the leather helmet
WITHDRAWN = {"King of the Murkmire.esp:00ADB5", "King of the Murkmire.esp:00ADB4", "King of the Murkmire.esp:000D6B",
             "King of the Murkmire.esp:00ADB8", "ArgoniaNewWorld.esm:0211D6", "ArgoniaNewWorld.esm:0211D3",
             "ArgoniaNewWorld.esm:0205FE", "ArgoniaNewWorld.esm:0206DA"}


def _row(rid):
    return next(r for r in split.scale()["guard_issue"]["table"] if r["id"] == rid)


def test_the_levy_issue_is_the_tribal_hide_kit_and_names_nothing_of_the_withdrawn_rule():
    row, tribal = _row("saxhleel-issue"), _row("tribal-hide")
    for k in ("materials", "fallback", "weapon_materials"):
        assert row[k] == tribal[k], k
    assert "saxhleel" not in row["materials"] + row["fallback"] + row["weapon_materials"]
    assert not row.get("items") and not row.get("weapon")


@pytest.mark.parametrize("place", PLACES)
def test_no_guard_of_a_stocked_place_wears_or_carries_the_withdrawn_pieces(place):
    doc = json.loads((REPO / "newworld/sources/stock/places" / f"{place}.json").read_text())
    role = {}
    for line in (REPO / "newworld/places" / place / "people.jsonl").read_text().splitlines():
        r = json.loads(line)
        role[r["id"]] = r["role"]
    gear = split.item_materials()["gear"]
    for p in doc["possessions"]:
        if role.get(p["person"]) != "guard":
            continue
        for i in p["items"]:
            assert i["item"] not in WITHDRAWN, (p["person"], i["item"])
            assert (gear.get(i["item"]) or {}).get("material") != "saxhleel", (p["person"], i["item"], i["why"])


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


def test_ashgate_as_built_fails_both_checks():
    shard = REPO / "out/places/shards/outpost-m13-m65/plan.json"
    dump = next(iter(sorted((REPO / "out/places/cache").glob("dump*"))), None) if (REPO / "out/places/cache").exists() else None
    if not shard.exists() or dump is None:
        pytest.skip("the built Ashgate Landing is not on this machine")
    plan = json.loads(shard.read_text())
    outfits = {o["fk"]: o["items"] for o in plan["stock"]["outfits"]}
    npcs = plan["people"]["npcs"]
    d = {n["fk"]: {"face_from": n["fk"], "outfit_items": outfits.get(n.get("outfit"))} for n in npcs}
    same = F.dress_findings({"id": "ashgate", "npcs": npcs}, d, lambda k: k == "Skyrim.esm:0209A5")
    assert {c for c, *_ in same} == {"same_dress", "hidden_face"}


def test_a_copied_armour_puts_its_beast_addon_first():
    src = (REPO / "tools/ArgoniaPlugin/ForeignCopy.cs").read_text()
    body = src[src.index("void BeastAddonFirst"):]
    assert re.search(r"if \(dup is Armor \w+\) BeastAddonFirst", src)
    assert "ArgonianRace" in src and "KhajiitRace" in src and "AdditionalRaces" in body
    assert body.index("Where(l => Beast(") < body.index("Concat(")
