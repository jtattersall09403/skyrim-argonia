"""Stock a hearing changes for good: each `stock` effect of a hearing's outcome (newworld/story/scenes/<place>.yaml) is
one levelled list in that trader's merchant chest, its chance of none a global the hearing sets, as Skyrim gates a
merchant's stock (Eorlund's Skyforge steel, VendorEorlundSkyforgeSteelSet 0x10FDEB under CompanionsGearChanceNone
0x10FDEA) and a fence's gold (VendorGoldFenceStage00 to 04, 0xD54BF to 0xD54C3, under TGFenceStage00 to 04). The list
survives every restock, so the change lasts; a put or take on a chest that respawns would be undone at the next one.

An effect is `{stock: <trader's person id>, item: <form key or stock word>, count: N, now: on|off}`: `on` the stock
comes in with the hearing (the global starts at 100, the hearing sets 0); `off` it goes (the global starts at 0, the
hearing sets 100, and the trader row's own count of that item is lessened by N so the chest holds it only by the list).
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

BUILT_NAME = "@scenes-stock"                     # its row among the files a place build read (build.built_files)
STOCK_WORDS ={"item.gold": "Skyrim.esm:00000F"}   # the scenes' stock words, as the stock plan writes items
START = {"on": 100.0, "off": 0.0}                  # the global before the hearing: the chance of none
AFTER = {"on": 0.0, "off": 100.0}                  # the value the hearing's stage 20 sets


def plan_item(item: str) -> str:
    """A scene's item (`FORMID:Plugin` or a stock word) as the stock plan writes it (`Plugin:FORMID`)."""
    if item in STOCK_WORDS:
        return STOCK_WORDS[item]
    fid, plugin = item.split(":", 1)
    return f"{plugin}:{int(fid, 16):06X}"


def slug(item: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", plan_item(item).lower()).strip("-")


def keys(who: str, item: str) -> tuple[str, str]:
    """The place's form id keys of the gate's levelled list and its global."""
    return f"lvli:stock:{who}:{slug(item)}", f"glob:stock:{who}:{slug(item)}"


def gates(place: str, root: Path) -> list[dict]:
    """Every stock effect of the place's hearings, in the scenes file's order."""
    f = root / "newworld/story/scenes" / f"{place}.yaml"
    if not f.exists():
        return []
    doc = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    out = []
    for s in doc.get("scenes") or []:
        for e in (s.get("outcome") or {}).get("effects") or []:
            if "stock" in e:
                out.append({"scene": s["id"], "who": e["stock"], "item": e["item"], "count": int(e["count"]),
                            "now": e["now"]})
    return out


def digest(place: str, root: Path) -> str | None:
    """What the place build reads of the scenes, by content: None when no hearing changes the place's stock."""
    g = gates(place, root)
    return hashlib.sha256(json.dumps(g, sort_keys=True).encode()).hexdigest() if g else None


def apply(place: str, containers: list[dict], ids, problem, root: Path) -> None:
    """Each gate of the place onto its trader's stocked merchant chest row (a `gated` list beside its `items`, written by
    the place writer as a levelled list and its global, People.cs); an `off` gate's count leaves the row's own items."""
    for g in gates(place, root):
        c = next((c for c in containers if c.get("who") == g["who"] and "items" in c), None)
        if c is None:
            problem(f"stock: hearing {g['scene']} changes the stock of {g['who']}, who has no stocked merchant chest")
            continue
        item = plan_item(g["item"])
        if g["now"] == "off":
            have = sum(i["count"] for i in c["items"] if i["item"] == item)
            if have < g["count"]:
                problem(f"stock: hearing {g['scene']} takes {g['count']} of {item} from {g['who']}, whose row holds {have}")
                continue
            left = g["count"]
            for i in c["items"]:
                n = min(left, i["count"]) if i["item"] == item else 0
                i["count"] -= n
                left -= n
            c["items"] = [i for i in c["items"] if i["count"]]
        elif g["now"] != "on":
            problem(f"stock: hearing {g['scene']}: `now` is on or off, not {g['now']}")
            continue
        lk, gk = keys(g["who"], g["item"])
        tag = "".join(w.title() for w in slug(g["item"]).split("-"))
        c.setdefault("gated", []).append({
            "fk": ids(lk), "edid": f"{c['edid']}_{tag}", "item": item, "count": g["count"],
            "global": {"fk": ids(gk), "edid": f"{c['edid']}_{tag}_ChanceNone", "value": START[g["now"]]}})
