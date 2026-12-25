"""A house of a place the player can buy (a `player-home` of the record): `homes.jsonl`, one row a house.

    {"space": the room, "seller": a person's id, "price": gold, "key": the key's name in the pack,
     "prompt": what the player says ({price} filled in), "reply": the seller's answer at the sale,
     "short": the seller's answer to a player with too little gold}

The street doors into the room need its key and no pick opens them. The seller has one topic of talk: with the gold in
hand the player pays and is given the key, and while the player has the key the topic is not offered. It runs the quest
forms' own response script (papyrus/ARG_LineEffects.psc) with two of its rows, the gold taken and the key given, so no
script is made for it. A house's room is lived in by nobody: a household there would own its beds and chests."""
from __future__ import annotations

import json
from pathlib import Path

FILE = "homes.jsonl"
SCRIPT, GOLD = "ARG_LineEffects", "Skyrim.esm:00000F"
TAKE_GOLD, GIVE_ITEM = 23, 20      # papyrus/ARG_Effects.psc
NEEDS_KEY = 255                    # the lock level only a key opens
FIELDS = ("space", "seller", "price", "key", "prompt", "reply", "short")


def rows(pdir: Path) -> list[dict]:
    f = pdir / FILE
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []


def faults(row: dict, npcs: dict, doors: list[dict], lived_in: set) -> list[str]:
    """What stops a house from being sold (empty: nothing)."""
    where = f"{FILE} {row.get('space')}"
    lacks = [k for k in FIELDS if not row.get(k)]
    if lacks:
        return [f"{where}: has no {', '.join(lacks)}"]
    out = []
    if row["seller"] not in npcs:
        out.append(f"{where}: its seller {row['seller']} is nobody of the place's build")
    if not doors:
        out.append(f"{where}: no street door leads into it")
    if row["space"] in lived_in:
        out.append(f"{where}: somebody lives there: a house for sale is empty")
    if "{price}" not in row["prompt"]:
        out.append(f"{where}: its prompt does not say the price ({{price}})")
    return out


def plan(pid: str, pdir: Path, folk: list[dict], people: dict | None, refs: list[dict], stock: dict, ids, problem) -> dict | None:
    """The sales the plugin builds (`folk`: the place's people rows); the doors locked to the key, the key among the stock's keys."""
    from tools.places.stock.plan import KEY_TEMPLATE
    got = rows(pdir)
    if not got:
        return None
    npcs = {n["id"]: n for n in (people or {}).get("npcs", [])}
    lived = {p.get("home") for p in folk} | {b["space"] for p in folk if isinstance(b := p.get("bed"), dict) and b.get("space")}
    out = []
    for r in got:
        sp = r.get("space")
        doors = [d for d in refs if d["space"] == "exterior" and (d.get("door") or {}).get("to_space") == sp and not d.get("removed")]
        bad = faults(r, npcs, doors, lived)
        for b in bad:
            problem(b)
        if bad:
            continue
        key = ids(f"keym:home:{sp}")
        stock["keys"].append({"fk": key, "edid": f"ANP_{pid}_HomeKey_{sp}", "from": KEY_TEMPLATE, "name": r["key"],
                              "opens": doors[0]["fk"], "held": {"sale": r["seller"]}})
        for d in doors:
            d["lock"], d["persistent"] = {"level": NEEDS_KEY, "key": key}, True
        out.append({"space": sp, "npc": npcs[r["seller"]]["fk"], "key": key, "price": int(r["price"]),
                    "prompt": r["prompt"].format(price=r["price"]), "reply": r["reply"], "short": r["short"],
                    "edid": f"ANP_{pid}_Home_{sp}", "branch": ids(f"brnc:home:{sp}"), "topic": ids(f"dial:home:{sp}"),
                    "info": ids(f"info:home:{sp}"), "short_info": ids(f"info:home:{sp}:short")})
    return {"quest": {"fk": ids("quest:homes"), "edid": f"ANP_{pid}_Homes", "name": "Houses for sale"}, "gold": GOLD, "script": SCRIPT,
            "ops": [TAKE_GOLD, GIVE_ITEM], "sales": out} if out else None


def dump_problems(space: str, plan_: dict | None, dump: dict) -> list[str]:
    """What the built plugin lacks of one sale, read back (empty: nothing)."""
    s = next((x for x in (plan_ or {}).get("sales", []) if x["space"] == space), None)
    if s is None:
        return [f"no sale of {space} is planned ({FILE})"]
    infos = {i["fk"]: i for t in dump.get("topics") or [] for i in t.get("infos") or []}
    sale, short = infos.get(s["info"]), infos.get(s["short_info"])
    if not sale or not short:
        return ["the seller's line is not in the plugin"]
    conds = {c["fn"]: c for c in sale.get("conditions") or []}
    out = []
    if (conds.get("GetGold") or {}).get("value") != s["price"]:
        out.append(f"the sale does not ask for {s['price']} gold")
    for i, what in ((sale, "sale"), (short, "short answer")):
        if not any(c["fn"] == "GetItemCount" and c.get("item") == s["key"] and c["op"] == "EqualTo" and c["value"] == 0 for c in i.get("conditions") or []):
            out.append(f"the {what} is offered to a player who has the key already")
    if not any(x["name"] == SCRIPT for x in sale.get("scripts") or []) or (sale.get("fragment") or {}).get("on_end") != "Fragment_End":
        out.append(f"the sale does not run {SCRIPT}")
    return out
