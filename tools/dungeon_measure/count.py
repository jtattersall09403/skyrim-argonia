"""The rooms of every dungeon of Skyrim, Dawnguard and Dragonborn, and what stands at the wrecks that have no inside.

    python -m tools.dungeon_measure.count out.jsonl          one row a dungeon
    python -m tools.dungeon_measure.count --wrecks out.jsonl  the wreck locations, their cells read outdoors"""
from __future__ import annotations

import json
import math
import re
import struct
import sys
from collections import Counter
from pathlib import Path

from tools.dungeon_measure import index, people, rooms, sites
from tools.dungeon_measure.kinds import kind

ORE = re.compile(r"^(DLC\w)?(MineOre|Mineable|DLC1?2?MineOre)|^(DLC2)?(MineOre|Stalhrim)", re.I)
MINE_KIT = re.compile(r"^(DLC\d)?Mine(Wood|Beam|Rail|Scaff|CSup|Support|C[A-Z]|Room|Cart|Door|Platform)", re.I)


def cell_rooms(navs: dict) -> dict:
    """Rooms, big rooms, passages and floor of one cell's walking mesh."""
    if not navs:
        return {"rooms": 0, "big": 0, "passages": 0, "m2": 0}
    p = rooms.cut(rooms.mesh(navs))["parts"]
    r = [x for x in p if x["room"]]
    return {"rooms": len(r), "big": sum(1 for x in r if x["half"] >= 175 and x["m2"] >= 40), "passages": len(p) - len(r), "m2": round(sum(x["m2"] for x in p))}


def dungeon(ix: dict, name: str, what: str, cells: list[int]) -> dict:
    B = ix["bases"]
    t: Counter = Counter()
    for c in cells:
        t.update(cell_rooms(ix["navs"].get(c, {})))
        for r in ix["refs"].get(c, {}).values():
            b = B.get(r["base"]) or {}
            e = b.get("edid") or ""
            t["markers"] += r["base"] == 0x1F
            t["foes"] += people.foe(ix, ix["refs"][c], r)
            t["ore"] += bool(ORE.match(e))
            t["mine_pieces"] += bool(MINE_KIT.match(e))
            g = kind(b)[0]
            t["traps"] += g == "trap"
            t["triggers"] += g == "trigger"
            t["barriers"] += g == "barrier"
    return {"name": name, "kind": what, "cells": [ix["cells"][c]["edid"] for c in cells], "has_mesh": all(c in ix["navs"] for c in cells),
            **{k: t[k] for k in ("rooms", "big", "passages", "markers", "m2", "foes", "ore", "mine_pieces", "traps", "triggers", "barriers")}}


def wrecks(ix: dict) -> list[dict]:
    """Each wreck location's outdoor grid cells and what stands in them: the hull's pieces, people, chests, doors."""
    from tools.argonia_world import esm
    B = ix["bases"]
    want: dict = {}
    for g, b in B.items():
        if b["sig"] == "LCTN" and sites.keywords(b, ix) & {"LocTypeShipwreck"}:
            for s, d in b["subs"]:
                if s == "LCEC":
                    w = sites.remap(b, struct.unpack_from("<I", d)[0])
                    for y, x in struct.iter_unpack("<2h", d[4:]):
                        want.setdefault((w, x, y), []).append(b["name"] or "Icerunner")
    out: dict = {}
    low = {n.lower(): i for i, n in enumerate(ix["order"])}
    for plug in ("Skyrim.esm", "Dragonborn.esm"):
        p = esm.Plugin.stream(index.DATA / plug)
        table = [low[m.lower()] for m in p.masters] + [low[plug.lower()]]
        for rec in p.records():
            if rec.sig not in ("REFR", "ACHR") or not rec.sub("DATA") or not rec.sub("NAME"):
                continue
            world = next((lbl for t, lbl in rec.parents if t == 1), None)
            if world is None:
                continue
            x, y, z = struct.unpack_from("<3f", rec.sub("DATA"))
            w = (table[min(world >> 24, len(p.masters))] << 24) | (world & 0xFFFFFF)
            for loc in want.get((w, math.floor(x / 4096), math.floor(y / 4096)), ()):
                f = struct.unpack("<I", rec.sub("NAME"))[0]
                b = B.get((table[min(f >> 24, len(p.masters))] << 24) | (f & 0xFFFFFF)) or {}
                e = b.get("edid") or ""
                o = out.setdefault(loc, {"location": loc, "hull": Counter(), "living": 0, "chests": 0, "inside_doors": 0})
                if re.match(r"(DLC2)?Ship(wreck|Large|LongBoat|Med|Small)", e):
                    o["hull"][e] += 1
                elif rec.sig == "ACHR":
                    o["living"] += not (rec.flags & index.STARTS_DEAD or e.startswith("TreasCorpse"))
                elif b.get("sig") == "CONT" and re.search("chest|strongbox", e, re.I):
                    o["chests"] += 1
                elif rec.sub("XTEL"):
                    o["inside_doors"] += 1
    return list(out.values())


def main(*a: str) -> None:
    ix = index.load()
    if a[0] == "--wrecks":
        got = wrecks(ix)
    else:
        got = [dungeon(ix, n, k, c) for n, (k, c) in sorted(sites.dungeons(ix).items())]
    Path(a[-1]).write_text("".join(json.dumps(r) + "\n" for r in got))
    print(len(got), "rows")


if __name__ == "__main__":
    main(*sys.argv[1:])
