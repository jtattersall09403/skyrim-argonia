"""A stall is someone's (place-design, "Stalls"; place-npcs, "A shop that works"; place-stock, goods on a stall): every
market stall or counter we lay or keep has a service-giver whose day stands at it in trading hours, and a kept stall
has goods on it (an item, or a clutter piece shown as one: a prop book, a jar). Skyrim's market stalls are each a trader's (Whiterun's Carlotta, Anoriath, Fralia; Riften's Brand-Shei,
Marise, Grelka): the stall, its goods and its keeper by day are one thing.

`faults(spaces, bases, folk)`: for each stall (a market stand, a market stall, a counter set piece) in any space, the
service-givers (a person with a service: a trader, an innkeeper) whose work stop of the day stands within KEEP of the
stall in the same space; a stall with none fails ("no one keeps it"), and a kept stall with no item (a food, a potion,
an ingredient, a weapon, armour, a book, a misc item) within its footprint fails ("bare"), and so does a kept stall
of ours in the open with no trade sign (a row named SIGN) within SIGN.
"""
from __future__ import annotations

import math
import re

STALL = re.compile(r"market ?stand|marketstall|/counterset/", re.I)
ITEM = {"ALCH", "INGR", "MISC", "WEAP", "ARMO", "BOOK", "AMMO", "SLGM", "SCRL", "KEYM",       # the catalogue's types
        "Ingestible", "Ingredient", "MiscItem", "Weapon", "Armor", "Book", "Ammunition", "SoulGem", "Scroll", "Key"}  # a source's
KEEP = 400.0      # a keeper's work stop this near the stall's origin
REACH = 160.0     # an item this near the stall's origin, across, lies on it
SIGN = 700.0      # a kept stall's trade sign this near it (10 m: the streets check's A6 reach)
HIGH = 260.0      # and no higher over its origin than this


def _ours(r: dict) -> bool:
    return not any(t in r["id"] for t in (".esp:", ".esm:", ".esl:"))


def stalls(rows: list[dict], bases: dict) -> list[dict]:
    return [r for r in rows if r.get("pos") and not r.get("removed")
            and STALL.search(f"{(bases.get(r.get('base')) or {}).get('edid') or ''} "
                             f"{(bases.get(r.get('base')) or {}).get('model') or ''}")]


def keepers(stall: dict, space: str, folk: list[dict], at_pos) -> list[str]:
    """The people with a service whose work stop stands at the stall."""
    out = []
    for p in folk:
        if not p.get("services"):
            continue
        for s in p.get("routine") or []:
            at = s.get("at") or {}
            if s.get("kind") != "work" or at.get("space", "exterior") != space:
                continue
            pos = at_pos(at)
            if pos is not None and math.dist(pos[:2], stall["pos"][:2]) <= KEEP:
                out.append(p.get("name") or p["id"])
                break
    return out


def faults(spaces: dict[str, list[dict]], bases: dict, folk: list[dict]) -> list[str]:
    out = []
    for space, rows in spaces.items():
        by_id = {r["id"]: r for r in rows}

        def at_pos(at, by_id=by_id):
            if at.get("pos"):
                return at["pos"]
            r = by_id.get(at.get("ref"))
            return r["pos"] if r and r.get("pos") else None
        items = [r for r in rows if r.get("pos") and not r.get("removed")
                 and ((bases.get(r.get("base")) or {}).get("type") in ITEM
                      or (bases.get(r.get("base")) or {}).get("kind") == "clutter")]   # a thing on show, a prop book among them
        for st in stalls(rows, bases):
            who = keepers(st, space, folk, at_pos)
            if not who:
                if _ours(st) or space == "exterior":
                    out.append(f"stall {st['id']} in {space}: no one keeps it (no service-giver's work stop within "
                               f"{KEEP:.0f}): give it a seller by the design table, or take it away")
                continue
            on = [i for i in items if math.dist(i["pos"][:2], st["pos"][:2]) <= REACH
                  and -10 <= i["pos"][2] - st["pos"][2] <= HIGH]
            if not on:
                out.append(f"stall {st['id']} in {space}: kept by {', '.join(who)} but bare (no goods within "
                           f"{REACH:.0f}): lay the seller's goods on it (place-stock)")
            if space == "exterior" and _ours(st) and not any("SIGN" in r["id"] and r.get("pos")
                                                             and math.dist(r["pos"][:2], st["pos"][:2]) <= SIGN for r in rows):
                out.append(f"stall {st['id']}: kept by {', '.join(who)} with no trade sign within {SIGN:.0f}: hang the "
                           f"trade's mark from the palette by it (place-signs)")
    return out
