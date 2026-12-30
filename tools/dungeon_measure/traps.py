"""What each trap and trigger base of the game does: its damage from its records, how it behaves (written here in our own words
after reading each script's source), what fires it where it is placed, and in how many dungeons it stands."""
from __future__ import annotations

import re
import struct
from collections import Counter, defaultdict

from tools.dungeon_measure import explore, sites
from tools.dungeon_measure.kinds import kind

SOURCE = {0: "Skyrim.esm", 1: "Update.esm", 2: "Dawnguard.esm", 3: "HearthFires.esm", 4: "Dragonborn.esm"}
CASTS = ["firebolt", "fireball", "flames", "lightning bolt", "chain lightning", "sparks", "ice spike", "frostbite", "ice storm"]
ANY = "any creature"
# plain kind -> how it is set off, who sets it off, how it is avoided or disarmed, how it is ready again
TRIGGERS = {
    "tripwire": ("walked into, hit, or worked by hand", "anything that touches it, a creature or a thrown object", "none by hand: working it fires it. Step over it, or set it off from afar with an arrow", "no: once, until the cell resets"),
    "pressure plate": ("weight on it", "anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction", "Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100)", "yes, when nothing stands on it"),
    "weight pedestal": ("the thing on it is lifted off", "whoever empties it", "none: put a weight back and it is ready again", "yes, when a weight lies on it again"),
    "tension trigger on a door or lid": ("its lock breaks, it is hit, or anyone but the player opens the door or lid", "the player only through a broken lock or a blow; any other creature by opening", "opening it unlocked, or picking its lock, disarms it", "no: once, until the cell resets"),
    "trigger volume for a trap": ("walked into", "anything that enters, unless set to the player only", "none", "yes, when it is empty"),
}
TRAPS = {
    # who is hurt, disarm, ready again, does the damage follow the level
    "bear trap": (ANY, "work it by hand: it snaps shut and hurts no one. Light Foot walks over it", "no: worked by hand it opens again"),
    "dart port": (ANY, "none; empty the plate or cut the wire's line first", "yes"),
    "flame jet": (ANY, "none", "yes, 7 s a burst"),
    "flame pillar": (ANY, "none", "yes"),
    "fire plate": ("whatever stands in the flame", "Light Foot", "yes: burns while stood on and 1 s after"),
    "swinging blade": (ANY, "none unless its lever stops it", "yes, or it runs without end"),
    "spinning blade on a rail": (ANY, "none unless its lever stops it", "yes, or it runs without end"),
    "spears": (ANY, "none", "yes, or it runs without end"),
    "battering ram": (ANY, "none", "yes"),
    "mace or skull on a chain": (ANY, "none", "no: once, until the cell resets"),
    "swinging spiked wall": (ANY, "none", "yes"),
    "leaning trap": ("nobody by script: it tips over by its animation", "none", "no"),
    "spell trap with a soul gem": (ANY, "take the soul gem, or knock it out with an arrow or a spell", "yes, while the gem is in it"),
    "falling rock": ("any creature the rock strikes while it moves fast", "none", "no: once, until the cell resets"),
    "oil pool": ("whatever stands in the flame", "none; light it from afar", "no: burns 30 s and is gone"),
    "hanging oil lamp": ("whatever stands where it bursts", "none; shoot it down from afar", "no: once, until the cell resets"),
    "explosive gas": ("whatever stands near", "put the torch and the flame spell away, or light it from afar", "no: once, until the cell resets"),
    "poison gas": ("whatever stands in it", "the Clear Skies shout clears it for 5, 10 or 15 s", "always on"),
    "piston": ("nobody by script: it pushes", "none", "yes"),
    "steam": (ANY, "none", "always on"),
    "ballista or crossbow trap": (ANY, "the Dawnguard crossbow can be taken out of its trap; the Dwemer ballista: none", "no: ends when its shots are spent"),
    "spike bed": ("any creature that falls on it", "none", "always on"),
    "rising platform with spikes": ("any creature driven into it", "none", "yes, after 2.5 s"),
    "floor that opens over a shaft": ("nobody by script: the fall hurts", "none", "not readable"),
    "tentacle": ("any creature outside its own faction", "none", "yes"),
    "infected bones": (ANY, "none; walk round it", "yes"),
    "poison flower": ("whatever stands in the gas", "pick the flower within its first 2 s: it gives the ingredient", "no: once"),
    "exploding spider egg": ("no damage of its own: a spider comes out", "sneak past it", "no: once"),
    "falling debris": ("whatever stands under it", "none", "yes"),
    "lava": (ANY, "none", "always on"),
    "beam that casts a spell": (ANY, "none", "yes"),
    "deadly volume": ("DLC2ApocryphaKillPlayerTrig kills the player at once, DLC2ApoKillTrig kills whoever enters or the one actor it is set to, bwcLightDamageTrigger takes 5 or 20 in the hundred of the player's full health each half second, the two fire boxes burn any creature", "none", "always on"),
}
# scripts of one place that work otherwise than their kind
APART = {
    "dunkarthspireplatepuzzlescript": "puzzle plate: casts a spell on whoever treads on it until the puzzle is solved; Light Foot spares the player",
    "dunarcherpressureplatescript": "archery target of one quest: hit by an arrow",
    "dlc2dunkolbjornpressuretilescript": "puzzle tile: the player only; counts for 16 s after he steps on it",
    "dlc2toldarstombpuzzleplatescript": "puzzle plate: each may be trodden once; a second step on one lights the fire",
    "ccbgs_arpressureplatescript": "Creation Club plate; not placed",
}
HOW = {"bear trap": "stepped on", "fire plate": "stepped on", "oil pool": "fire touches it", "explosive gas": "fire, a lit torch or a drawn flame spell comes near", "poison gas": "always on", "steam": "always on", "lava": "always on",
       "spike bed": "fallen on", "tentacle": "the player comes near", "poison flower": "come near", "exploding spider egg": "come near without sneaking, or hit it", "falling debris": "walked under, in one boss fight", "deadly volume": "walked into", "infected bones": "brushed against", "hanging oil lamp": "hit, or let down by a trigger"}


def player_levels(fx: dict) -> tuple[float, float] | None:
    """(above, up to) of an effect whose own conditions ask the player's level (function 80 GetLevel, run on a reference)."""
    lo, hi, asked = 0.0, 999.0, False
    for s, v in fx["subs"]:
        if s == "CTDA" and struct.unpack_from("<H", v, 8)[0] == 80:
            asked, op, to = True, v[0] >> 5, struct.unpack_from("<f", v, 4)[0]
            if op in (2, 3):
                lo = to
            elif op in (4, 5):
                hi = to
    return (lo, hi) if asked else None


def nums(ix: dict, g: int) -> str:
    """What a weapon, arrow, spell, hazard or explosion does, from its record."""
    b = ix["bases"].get(g)
    if not b:
        return "?"
    s, d = b["sig"], sites.field(b, "DATA")
    out = []
    ench = sites.field(b, "EITM")
    if s == "WEAP" and len(d) >= 10 and struct.unpack_from("<H", d, 8)[0]:
        out.append(f"{struct.unpack_from('<H', d, 8)[0]}")
    elif s == "AMMO" and len(d) >= 12 and struct.unpack_from("<f", d, 8)[0]:
        out.append(f"{struct.unpack_from('<f', d, 8)[0]:g}")
    elif s == "AMMO":       # an arrow with no damage of its own does it by the explosion of what it shoots
        out.append(nums(ix, sites.remap(b, struct.unpack_from("<I", d)[0])))
    elif s == "PROJ":
        boom = struct.unpack_from("<I", d, 36)[0]
        out.append(nums(ix, sites.remap(b, boom)) if boom else "")
    elif s == "EXPL":
        if struct.unpack_from("<f", d, 28)[0]:
            out.append(f"{struct.unpack_from('<f', d, 28)[0]:g}")
    elif s == "HAZD":
        out.append(nums(ix, sites.remap(b, struct.unpack_from("<I", d, 24)[0])))
    elif s in ("SPEL", "ENCH"):
        cast = sites.field(b, "SPIT")
        held = s == "SPEL" and struct.unpack_from("<I", cast, 16)[0] == 2      # a spell held on, felt each second
        fx, tiers = None, []
        for sig, v in b["subs"]:
            if sig == "EFID":
                fx = ix["bases"].get(sites.remap(b, struct.unpack("<I", v)[0])) or {"subs": []}
            elif sig == "EFIT" and fx:
                mag, _, dur = struct.unpack("<fII", v)
                say = (fx.get("name") or fx.get("edid") or "?") + (" a second" if held else f" for {dur} s" if dur else "")
                lv = player_levels(fx)
                if mag and lv:
                    tiers.append((lv[0], f"{mag:g}", say))
                elif mag:
                    out.append(f"{mag:g} {say}")
                fx = None
        if tiers:
            tiers.sort()
            out.append("/".join(t[1] for t in tiers) + f" {tiers[0][2]} (by the player's own level: above " + ", ".join(f"{t[0]:g}" for t in tiers[1:]) + ")")
    if ench:
        out.append(nums(ix, sites.remap(b, struct.unpack("<I", ench)[0])))
    if s == "EXPL":         # a hazard it leaves where it bursts
        left = [sites.remap(b, f) for f in struct.unpack_from("<6I", d) if f]
        out += ["leaves fire: " + nums(ix, g2) for g2 in left if (ix["bases"].get(g2) or {}).get("sig") == "HAZD"]
    return " + ".join(x for x in out if x)


def damage(ix: dict, b: dict) -> list[dict]:
    """Each scaled family of a base's scripts: {what, steps [6], above [5]}, and the explosion it breaks with."""
    out = []
    for s, d in b["subs"]:
        boom = sites.remap(b, struct.unpack_from("<I", d, 8)[0]) if s == "DSTD" and len(d) >= 12 and struct.unpack_from("<I", d, 8)[0] else 0
        if boom and nums(ix, boom):
            out.append({"what": "as it breaks", "steps": [nums(ix, boom)], "above": None})
    for script, p in (b["vmad"] or {}).items():
        lv = [p.get(f"lvlthreshold{i}", p.get(f"lvlthreshold0{i}")) for i in range(1, 6)]
        lv = lv if all(x is not None for x in lv) else None
        if p.get("lvldamage1") is not None:
            out.append({"what": "damage", "steps": [p.get(f"lvldamage{i}", 0) for i in range(1, 7)], "above": lv})
            continue
        fam = defaultdict(dict)
        for k, v in p.items():
            m = re.match(r"(.+?)0?([1-6])$", k)
            if m and isinstance(v, tuple) and v[0] == "f" and (ix["bases"].get(v[1]) or {}).get("sig") in ("WEAP", "AMMO", "SPEL", "HAZD", "EXPL"):
                fam[m[1]][int(m[2])] = v[1]
        for f, got in fam.items():
            if len(got) >= 5:
                out.append({"what": re.sub(r"^slvl|^lvl|^trap", "", f), "steps": [nums(ix, got[i]) if i in got else None for i in range(1, 7)], "above": lv})
        if not fam:
            for k, v in p.items():
                b2 = ix["bases"].get(v[1]) if isinstance(v, tuple) and v[0] == "f" else None
                if b2 and (b2["sig"] == "EXPL" or b2["sig"] == "HAZD") and nums(ix, v[1]):
                    out.append({"what": b2["edid"], "steps": [nums(ix, v[1])], "above": None})
    return out


# damage that is written in a script or beside the base, not in its own records
SAID = {"DLC2ApocryphaKillPlayerTrig": "kills the player at once", "DLC2ApoKillTrig": "kills at once whoever enters, or the one actor it is set to",
        "bwcLightDamageTrigger": "5% or 20% of the player's full health each half second", "DB10FireDamageTriggerBox": "15 for 2 s, then 2 for 4 s, the same at every level", "dunCGFireDamageTriggerBox": "5 for 2 s, then 1 for 4 s, the same at every level", "TrapRiggedRockFall01": "none by script or record: it is an animation",
        "LeanToTrap01": "none by script or record: it is an animation", "TrapDwePipePiston01": "none by script: it pushes", "DwePipe1wayPistonAnim01": "none by script: it pushes",
        "DweShaftTrap01": "none by script: the fall hurts", "DLC2ToldarsTombPuzzlePlate": "none of its own", "DLC2ToldarsTombPuzzlePlateMasterTRIG": "lights one of six hazards placed beside it, above level 15, 25, 35, 45, 55",
        "DLC1TrapPoisonBloom01": "none of its own: it lets out the gas below"}


def props(r: dict, b: dict) -> dict:
    """A placed ref's script properties, its own over its base's."""
    out = {}
    for v in ((b.get("vmad") or {}), r.get("vmad") or {}):
        for p in v.values():
            out.update(p)
    return out


def fired_by(site, g: int) -> set[str]:
    """The kinds of thing that fire a placed trap, by its activate parents and links."""
    out = set()
    for a in site.openers(g, 30):
        r = site.refs[a]
        b = site.B.get(r["base"]) or {}
        grp, name = kind(b)
        if name == "tension trigger on a door or lid":
            on = {(site.B.get(site.refs[x]["base"]) or {}).get("sig") for x in site.into.get(a, ()) if x in site.refs}
            name += " (door)" if "DOOR" in on else " (chest)" if "CONT" in on else ""
        out.add(name if grp in ("trigger", "control") else "puzzle" if grp == "puzzle" else "a creature" if r["sig"] == "ACHR" else {"DOOR": "a door", "CONT": "a chest", "FURN": "furniture", "BOOK": "an item", "MISC": "an item", "WEAP": "an item"}.get(b.get("sig"), "a scripted volume"))
    return out


def gather(ix: dict) -> dict:
    """base -> {in: placed indoors, dungeons, out: placed outdoors, by: what fires it, level: TrapLevel, loop, once}."""
    D = sites.dungeons(ix)
    n = defaultdict(lambda: {"in": 0, "dungeons": set(), "cells": set(), "out": 0, "by": Counter(), "level": Counter(), "opts": Counter()})
    B, home = ix["bases"], {}
    for name, (_, cells) in D.items():
        for c in cells:
            home[c] = name
    want = {g for g, b in B.items() if kind(b)[0] in ("trap", "trigger", "alarm")}
    for (base, _), k in ix["out"].items():
        if base in want:
            n[base]["out"] += k
    groups = defaultdict(list)
    for c, rs in ix["refs"].items():
        v = ix["cells"].get(c)
        if v and sites.is_real(v) and any(r["base"] in want for r in rs.values()):
            groups[home.get(c, c)].append(c)
    for name, cells in groups.items():
        site = explore.Site(ix, cells)
        for g, r in site.refs.items():
            if r["base"] not in want:
                continue
            x, b = n[r["base"]], B[r["base"]]
            x["in"] += 1
            x["cells"].add(site.where[g])
            if isinstance(name, str):
                x["dungeons"].add(name)
            p = props(r, b)
            if "traplevel" in p:
                x["level"][p["traplevel"]] += 1
            for o in ("loop", "fireonlyonce", "playeronlytrigger", "startswung", "candisease"):
                x["opts"][o] += bool(p.get(o))
            if kind(b)[1].startswith("spell"):
                x["opts"][CASTS[p.get("aaspelltocast", 0)]] += 1
            if kind(b)[0] == "trap":
                x["by"].update(fired_by(site, g) or {"nothing linked"})
            elif kind(b)[1].startswith("tension"):
                x["by"].update(k for k in [next((s for s in ("DOOR", "CONT") if s in {(B.get(site.refs[a]["base"]) or {}).get("sig") for a in site.into.get(g, ()) if a in site.refs}), "other")])
    return n


def rows(ix: dict) -> list[dict]:
    got, out = gather(ix), []
    for g, b in ix["bases"].items():
        grp, name = kind(b)
        if grp not in ("trap", "trigger", "alarm"):
            continue
        x = got[g] if g in got else None
        out.append({"id": f"{g & 0xFFFFFF:06X}", "plugin": ix["order"][g >> 24], "edid": b["edid"], "kind": name, "group": grp, "model": b.get("model") or "", "scripts": sorted(b["vmad"] or {}),
                    "damage": damage(ix, b), "level": dict(x["level"]) if x else {}, "options": {k: v for k, v in x["opts"].items() if v} if x else {},
                    "fired_by": dict(x["by"].most_common()) if x else {}, "placed_indoors": x["in"] if x else 0, "cells": len(x["cells"]) if x else 0,
                    "dungeons": len(x["dungeons"]) if x else 0, "in": sorted(x["dungeons"]) if x else [], "placed_outdoors": x["out"] if x else 0})
    out.sort(key=lambda r: (r["group"], r["kind"], -r["placed_indoors"] - r["placed_outdoors"]))
    return out
