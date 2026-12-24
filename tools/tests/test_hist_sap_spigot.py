"""Every Hist spigot of every place hands out our own Hist Sap, never the Sleeping Tree's (owner #118 item 18)."""
import json

from tools.places import own_bases as ob
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SLEEPING_TREE_SPIGOT = "Skyrim.esm:0E1FC1"


def test_the_spigot_is_ours_and_gives_our_hist_sap():
    refs = [{"id": "a", "base": SLEEPING_TREE_SPIGOT}, {"id": "b", "base": "Skyrim.esm:000001"}]
    rows = ob.plan_own(refs, lambda n: "P:" + n, "helstrom")
    harvest = next(r for r in rows if r["kind"] == "harvest")
    potion = next(r for r in rows if r["kind"] == "potion")
    assert refs[0]["base"] == harvest["fk"] and refs[1]["base"] == "Skyrim.esm:000001"
    assert harvest["copy"] == SLEEPING_TREE_SPIGOT and harvest["property"] == "PotionHarvested"
    assert harvest["potion"] == potion["fk"] and potion["name"] == "Hist Sap"
    assert "Sleeping" not in potion["name"] and len(potion["effects"]) == 4


def test_every_built_place_spigot_is_swapped():
    """Each spigot a place carries is the one the build swaps: no other tap of the Sleeping Tree is placed."""
    taps = set()
    for f in (REPO / "newworld/places").glob("*/spaces/*/refs.jsonl"):
        for ln in f.read_text().splitlines():
            if ln.strip() and json.loads(ln).get("kind") == "activator" and "spigot" in (json.loads(ln).get("why") or "").lower():
                taps.add(json.loads(ln)["base"])
    assert taps and taps <= set(ob.HARVEST_REPLACES)


def test_every_sign_and_banner_of_ours_names_what_it_stands_for():
    """Owner #118 item 3: the crosshair names each sign and banner of ours (a named activator, no script)."""
    keys = list(ob.SIGNS) + list(ob.BANNERS)
    refs = [{"base": k} for k in keys]
    rows = [r for r in ob.plan_own(refs, lambda n: "P:" + n, "helstrom") if r["kind"] not in ("txst",)]
    assert len(rows) == len(keys) and all(r["kind"] == "modelactivator" and r["name"] for r in rows)
    names = {r["name"] for r in rows}
    assert "Banner of the Archwardens" in names and "Sap seller and alchemist" in names
    assert not any(":" in n or "faction banner" in n for n in names)


def test_the_sap_keys_are_no_other_base_of_ours():
    other = set()
    for n in ("WATER", "ACTIVATORS", "TEXTURE_SETS", "STATICS", "FURNITURE", "TWINS", "MATERIALS", "PACK_STATICS",
              "BANNERS", "SIGNS"):
        other |= set(getattr(ob, n, {}))
    assert not ({ob.HIST_SAP, ob.HIST_SPIGOT} & other)


def test_white_saltrice_is_a_plant_that_yields_our_own_food():
    refs = [{"id": "a", "base": ob.WHITE_RICE_PLANT}]
    rows = ob.plan_own(refs, lambda n: "P:" + n, "shipwreck-33-m67")
    food, plant = (next(r for r in rows if r["kind"] == k) for k in ("potion", "crop"))
    assert refs[0]["base"] == plant["fk"] and plant["potion"] == food["fk"] and plant["name"] == food["name"] == "White Saltrice"
    assert [e[0] for e in food["effects"]] == ["AlchWaterbreathing", "NightEyeEffect"] and food["model"]
    assert next(r for r in ob.own_rows() if r["key"] == ob.WHITE_RICE_PLANT)["type"] == "FLOR"
