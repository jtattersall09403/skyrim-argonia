"""What a seller offers is of use to the player (owner, 2026-12-08: "most things anybody sells should have a use to
the player"). Each trader's list in a place's stock source is read row by row: a row is of use when the player can
wear or wield it, shoot it, drink or eat it for its effect, craft or brew with it, read it to learn a spell or a
recipe, cast it, fill or use it, or when the row says what use it has (`use`: a quest or recipe that wants it). The
large majority of a list's rows must be of use (USEFUL_SHARE), and food and plain wares alone are of only minor use
(owner, 2026-12-09), so a list with nothing beyond them falls short too; a list that falls short is a finding, unless the place owes it
(`useful_owed.jsonl`, written by --baseline and cured row by row by the place's agent: a ratchet, as edges are).

    python3 -m tools.places.stock.useful [place_id ...]            the share per seller and the sellers under it
    python3 -m tools.places.stock.useful --baseline place_id ...   write the place's sellers under it as owed
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STOCK = ROOT / "newworld" / "sources" / "stock" / "places"
PLACES = ROOT / "newworld" / "places"
OWED = "useful_owed.jsonl"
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
    """Per trader: its person, its rows, the rows of use and their share, the rows of more than food's use, and the
    rows of no use."""
    out = []
    for t in stock.get("traders") or []:
        rows = t.get("items") or []
        use = [r for r in rows if of_use(r, bases.get(r.get("item")))]
        more = [r for r in use if not is_food(r, bases.get(r.get("item")))]
        out.append({"person": t.get("person"), "rows": len(rows), "useful": len(use), "beyond_food": len(more),
                    "share": round(len(use) / len(rows), 2) if rows else 1.0,
                    "no_use": [r.get("item") for r in rows if r not in use]})
    return out


def under(s: dict) -> str | None:
    """Why a seller's list falls short, or None."""
    if s["share"] < USEFUL_SHARE:
        return f"{s['useful']} of {s['rows']} rows of use to the player ({s['share']:.0%}, under {USEFUL_SHARE:.0%})"
    if s["rows"] and not s["beyond_food"]:
        return "food and plain wares alone, of only minor use to the player"
    return None


def hidden(stock: dict, folk: list[dict], bases: dict) -> list[str]:
    """Each ware its seller's vendor list never offers (people.offered): it lies in the chest and no player sees it."""
    from tools.places.people import TRADE, offered, vendor_list
    serves = {(p["id"], s.get("seq")): s for p in folk for s in p.get("services") or []}
    out = []
    for t in stock.get("traders") or []:
        s = serves.get((t.get("person"), t.get("give_seq")))
        if not s or s.get("kind") not in TRADE:
            continue
        out += [f"seller {t['person']}: {b.get('name') or r['item']} is never offered: a {s.get('deals') or s['kind']}'s list "
                f"names none of its keywords; swap the ware, or give the service `deals` with the trade whose list "
                f"covers all they sell (place-stock, Traders' lists)"
                for r in t.get("items") or [] if (b := bases.get(r["item"])) and not offered(vendor_list(s), b.get("keywords"))]
    return out


def _load(place_id: str):
    from tools.places.draft import io
    p = STOCK / f"{place_id}.json"
    if not p.exists():
        return None, {}
    st = json.loads(p.read_text())
    keys = {r["item"] for t in st.get("traders") or [] for r in t.get("items") or []}
    return st, io.catalogue_bases(keys)


def owed(place_id: str, places: Path = PLACES) -> set[str]:
    p = places / place_id / OWED
    return {json.loads(line)["person"] for line in p.read_text().splitlines() if line.strip()} if p.exists() else set()


def faults(place_id: str, places: Path = PLACES) -> list[str]:
    """A seller under the share that the place does not owe."""
    st, bases = _load(place_id)
    if st is None:
        return []
    o = owed(place_id, places)
    f = places / place_id / "people.jsonl"
    folk = [json.loads(line) for line in f.read_text().splitlines() if line.strip()] if f.exists() else []
    return [f"seller {s['person']}: {under(s)}; give the list goods of use that fit who the seller is (place-stock, "
            f"Traders' lists)" for s in shares(st, bases) if under(s) and s["person"] not in o] + hidden(st, folk, bases)


def baseline(place_id: str, places: Path = PLACES) -> int:
    st, bases = _load(place_id)
    short = [s["person"] for s in shares(st, bases) if under(s)] if st else []
    (places / place_id / OWED).write_text("".join(json.dumps({"person": p}) + "\n" for p in short))
    return len(short)


def main(argv: list[str]) -> int:
    base = "--baseline" in argv
    pids = [a for a in argv if a != "--baseline"] or sorted(p.stem for p in STOCK.glob("*.json"))
    for pid in pids:
        if base:
            print(f"{pid}: {baseline(pid)} seller(s) owed")
            continue
        st, bases = _load(pid)
        for s in shares(st, bases) if st else []:
            why = under(s)
            print(f"{pid}\t{s['person']}\t{s['useful']}/{s['rows']}\t{s['share']:.0%}" + (f"\tUNDER: {why}" if why else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
