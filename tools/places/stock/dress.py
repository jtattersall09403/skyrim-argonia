"""Whose dress a garment is: a garment is worn only by the people and offices it belongs to.

`newworld/sources/stock/item_material.json` carries the rule table (`dress`: each people and each office with its lore
source and who wears it) and tags each garment that belongs to a people (`people`) or an office (`office`). An untagged
garment is neutral: any wearer its race row fits may take it. A person's own people is the optional `people` of the
people source (`newworld/sources/people/<place>.json`), read here; their culture is the person's `culture_id`.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache

from tools.places.stock import split

PEOPLE = split.STOCK.parent / "people"


@lru_cache(maxsize=1)
def rules() -> dict:
    p = split.STOCK / "item_material.json"
    return json.loads(p.read_text(encoding="utf-8")).get("dress", {}) if p.exists() else {}


@lru_cache(maxsize=None)
def _people_of(place_id: str) -> dict[str, str]:
    p = PEOPLE / f"{place_id}.json"
    if not p.exists():
        return {}
    return {r["id"]: r["people"] for r in json.loads(p.read_text(encoding="utf-8")).get("people", []) if r.get("people")}


def peoples_of(person) -> set[str]:
    """The peoples a person belongs to: their people source's `people`, and every people whose `places` (the places
    the place record says are that people's own: item_material.json `dress`) hold the person's place."""
    own = _people_of(person.place_id).get(person.id)
    return ({own} if own else set()) | {k for k, v in rules().get("peoples", {}).items()
                                         if person.place_id in v["wearers"].get("places", [])}


def may_wear(garment_row: dict, person) -> bool:
    """True when the garment (its item_material row) is neutral or belongs to this person's people or office."""
    tab = rules()
    people, office = garment_row.get("people"), garment_row.get("office")
    if people:
        r = tab["peoples"][people]["wearers"]
        if people not in peoples_of(person) and getattr(person, "culture_id", None) not in r.get("cultures", []):
            return False
    if office:
        r = tab["offices"][office]["wearers"]
        if person.person_role_id not in r.get("roles", []) and \
                not re.search(r.get("match", r"(?!)"), person.trade or "", re.I):
            return False
    return True


def may_stock(garment_row: dict, place_id: str | None, secondhand: bool = False, count: int = 1) -> bool:
    """True when the place may hold the piece with no wearer named (a trader's list, a body's knife): a people's
    gear at that people's own places, or, sold second-hand by a trader (a list row whose why says so, a few at most),
    at a place the people's `secondhand` row names; an office's piece is anyone's to sell."""
    people = garment_row.get("people")
    if not people:
        return True
    row = rules()["peoples"][people]
    if place_id in row["wearers"].get("places", []):
        return True
    sh = row.get("secondhand") or {}
    return secondhand and place_id in sh.get("places", []) and count <= sh.get("max_count", 0)


def misdressed(place_id: str) -> list[str]:
    """Every breach of the place's stock source, in words (`breaches`). Empty when everyone is dressed as their people
    and office allow."""
    sp, pp = split.STOCK / "places" / f"{place_id}.json", PEOPLE / f"{place_id}.json"
    if not sp.exists():
        return []
    who = json.loads(pp.read_text(encoding="utf-8")).get("people", []) if pp.exists() else []
    return [f"{place_id}: {h}: {why}" for h, _, why in breaches(place_id, json.loads(sp.read_text(encoding="utf-8")), who)]


def breaches(place_id: str, st: dict, folk: list[dict]) -> list[tuple[str, str, str]]:
    """(holder, item, why) for every worn piece of the stock source `st` that its wearer has no claim to by `may_wear`
    (a people's dress or arms on someone not of that people, an office's on someone who does not hold it), and every
    people's piece a container, the ground or a trader's list holds outside that people's places (`may_stock`)."""
    from types import SimpleNamespace
    who = {r["id"]: r for r in folk}
    gear = split.item_materials()["gear"]
    bad = []
    held = [(f"container {c.get('ref')} in {c.get('space')}", c.get("items", []), False) for c in st.get("containers", [])] + \
        [(f"loose {x.get('id')} in {x.get('space')}", [x], False) for x in st.get("loose", [])] + \
        [(f"trader {t.get('person')}", t.get("items", []), True) for t in st.get("traders", [])]
    for where, items, trader in held:
        for i in items:
            g = gear.get(i["item"]) or {}
            sh = trader and "second-hand" in str(i.get("why") or "").lower()
            if g.get("people") and not may_stock(g, place_id, sh, int(i.get("count") or 1)):
                bad.append((where, i["item"], f"{i['item']} ({g['people']} gear) outside that people's places"))
    for h in st.get("possessions", []):
        r = who.get(h.get("person"), {})
        person = SimpleNamespace(id=h.get("person"), place_id=place_id, race_id=r.get("race"),
                                 culture_id=r.get("culture_id"), person_role_id=r.get("role"), trade=r.get("trade"))
        for i in h.get("items", []):
            g = gear.get(i["item"]) or {}
            if i.get("worn") and (g.get("people") or g.get("office")) and not may_wear(g, person):
                bad.append((f"person {h.get('person')}", i["item"], f"{r.get('name') or h.get('person')} wears {i['item']} "
                            f"({g.get('people') or g.get('office')} dress) with no claim to it"))
    return bad


def places() -> list[str]:
    """The places with a stock source."""
    return sorted(p.stem for p in (split.STOCK / "places").glob("*.json"))
