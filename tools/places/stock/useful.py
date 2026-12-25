"""What a seller offers is of use to the player (owner, 2026-12-08: "most things anybody sells should have a use to
the player"). Each trader's list in a place's stock source is read row by row: a row is of use when the player can
wear or wield it, shoot it, drink or eat it for its effect, craft or brew with it, read it to learn a spell or a
recipe, cast it, fill or use it, or when the row says what use it has (`use`: a quest or recipe that wants it). The
large majority of a list's rows must be of use (USEFUL_SHARE), and food and plain wares alone are of only minor use
(owner, 2026-12-09), so a list with nothing beyond them falls short too. The place's check asks this through `rules.py` (rules `useful`
and `food`), which holds what a place owes. A machine with no asset catalogue reads the kept table of goods (KEPT); a row
whose base is not in it is `unjudged`, and a list falls short here only if it would with every such row of use.

    python3 -m tools.places.stock.useful [place_id ...]            the share per seller and the sellers under it
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STOCK = ROOT / "newworld" / "sources" / "stock" / "places"
PLACES = ROOT / "newworld" / "places"
KEPT = ROOT / "tools" / "cloud_data" / "goods.jsonl"    # what the stock rules read of the catalogue (tools/cloud_inputs.py goods)
USEFUL_SHARE = 0.75   # "the large majority" (owner, 2026-12-08), read as three rows in four

USE_TYPES = {"WEAP", "ARMO", "AMMO", "ALCH", "INGR", "SCRL", "SLGM", "KEYM", "LIGH"}
USE_BOOK = {"VendorItemSpellTome", "VendorItemRecipe"}
USE_MISC = {"VendorItemOreIngot", "VendorItemAnimalHide", "VendorItemFirewood", "VendorItemGem", "VendorItemTool",
            "VendorItemSoulGem", "VendorItemAnimalPart", "VendorItemIngredient"}


def of_use(row: dict, base: dict | None) -> bool:
    """Whether the player has a use for a row's item: by its record type and keywords, or the row's own `use`."""
    if row.get("use"):
        return True
    b = base or {}
    t, kw = str(b.get("type") or "").upper(), set(b.get("keywords") or [])
    if t in USE_TYPES:
        return True
    if t == "BOOK":
        return bool(kw & USE_BOOK) or bool(b.get("teaches"))
    if t == "MISC":
        return bool(kw & USE_MISC)
    return False


def is_food(row: dict, base: dict | None) -> bool:
    """Food or drink: of use, but only minor use ("mostly only minorly useful for the player", owner, 2026-12-09)."""
    b = base or {}
    kw = set(b.get("keywords") or [])
    if row.get("use") or str(b.get("type") or "").upper() == "INGR":
        return False
    return bool(kw & {"VendorItemFood", "VendorItemFoodRaw"}) or (
        str(b.get("type") or "").upper() == "ALCH" and not kw & {"VendorItemPotion", "VendorItemPoison"})


def shares(stock: dict, bases: dict) -> list[dict]:
    """Per trader: its person, its rows, the rows of use and their share, the rows of more than food's use, the rows of
    no use, and those only the catalogue can judge."""
    out = []
    for t in stock.get("traders") or []:
        rows = t.get("items") or []
        ask = [r for r in rows if not r.get("use") and (bases.get(r.get("item")) or {}).get("unjudged")]
        use = [r for r in rows if of_use(r, bases.get(r.get("item")))]
        more = [r for r in use if not is_food(r, bases.get(r.get("item")))]
        out.append({"person": t.get("person"), "rows": len(rows), "useful": len(use), "beyond_food": len(more),
                    "share": round(len(use) / len(rows), 2) if rows else 1.0,
                    "no_use": [r.get("item") for r in rows if r not in use and r not in ask], "unjudged": len(ask)})
    return out


def under(s: dict) -> str | None:
    """Why a seller's list falls short, or None."""
    ask = s["unjudged"]
    if (round((s["useful"] + ask) / s["rows"], 2) if ask else s["share"]) < USEFUL_SHARE:
        return f"{s['useful']} of {s['rows']} rows of use to the player ({s['share']:.0%}, under {USEFUL_SHARE:.0%})" + \
            (f", were the {ask} not in the kept table of use too" if ask else "")
    if s["rows"] and not s["beyond_food"] and not ask:
        return "food and plain wares alone, of only minor use to the player"
    return None


def _load(place_id: str):
    from tools.places.draft import io
    p = STOCK / f"{place_id}.json"
    if not p.exists():
        return None, {}
    st = json.loads(p.read_text())
    keys = {r["item"] for t in st.get("traders") or [] for r in t.get("items") or []}
    return st, io.catalogue_bases(keys, kept=KEPT)


def main(argv: list[str]) -> int:
    pids = argv or sorted(p.stem for p in STOCK.glob("*.json"))
    for pid in pids:
        st, bases = _load(pid)
        for s in shares(st, bases) if st else []:
            why = under(s)
            print(f"{pid}\t{s['person']}\t{s['useful']}/{s['rows']}\t{s['share']:.0%}" + (f"\tUNDER: {why}" if why else "")
                  + (f"\t{s['unjudged']} not in the kept table: judged on the build machine" if s["unjudged"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
