"""Who a placed actor is, and what he is doing when the player comes: asleep, set to burst out, on a patrol, or neither."""
from __future__ import annotations

import re
import struct

from tools.dungeon_measure.sites import field, remap

AMBUSH = re.compile(r"ambush", re.I)
# the marker or furniture an ambusher waits in, by editor id, in plain words
SPOTS = [(r"DragonPriestCoffin|Sarcophagus|CoffinMarker|VampireCoffin", "in a coffin"), (r"CreatureAlcove", "upright in a wall niche"),
         (r"PipeCapSpider", "in a wall pipe"), (r"SphereCenturionPort", "in a wall port"), (r"CenturionAmbush", "in its standing frame"),
         (r"BallistaGround", "folded in the floor"), (r"RieklingGround", "under the snow or ground"), (r"GroundAmbush", "under the ground"),
         (r"FalmerWallPod|WallPod", "in a wall hole"), (r"WalkThroughWall", "behind a wall it breaks or walks through"), (r"SpiderAmbush", "on the ceiling"),
         (r"CreatureSit", "seated, still as the dead"), (r"Gargoyle", "as a statue"), (r"LayDown", "lying asleep"), (r"BenthicLurker", "under the water"),
         (r"IceWraith", "in the ice"), (r"Spriggan", "in a tree"), (r"Bed", "asleep in a bed"), (r"Chair|Bench|Throne", "seated"), (r"Barrel", "in a barrel"),
         (r"Marker|Lean|Browse|WarmHands|Anvil", "standing at a spot")]
_S = [(re.compile(a, re.I), t) for a, t in SPOTS]
RACES = {"draugr": "draugr", "falmer": "Falmer", "frostbitespider": "frostbite spider", "chaurus": "chaurus", "skeever": "skeever", "dwarvenspider": "Dwemer spider",
         "dwarvensphere": "Dwemer sphere", "dwarvencenturion": "Dwemer centurion", "skeleton": "skeleton", "troll": "troll", "wolf": "wolf", "bear": "bear"}


def resolve(ix: dict, g: int, want: str, depth: int = 0) -> dict | None:
    """The first record down a template or levelled list that has the subrecord `want`."""
    b = ix["bases"].get(g)
    if not b or depth > 12:
        return None
    if b["sig"] == "LVLN":
        for s, d in b["subs"]:
            if s == "LVLO" and len(d) >= 8:
                r = resolve(ix, remap(b, struct.unpack_from("<I", d, 4)[0]), want, depth + 1)
                if r:
                    return r
        return None
    if want == "name" and b["name"] or want != "name" and field(b, want):
        return b
    t = field(b, "TPLT")
    return resolve(ix, remap(b, struct.unpack("<I", t)[0]), want, depth + 1) if t else None


def traits(ix: dict, g: int, depth: int = 0) -> dict | None:
    """The record that gives an actor its race: down a list to its first entry, and to the template where the actor takes its traits from it."""
    b = ix["bases"].get(g)
    if not b or depth > 12:
        return None
    if b["sig"] == "LVLN":
        return next((t for s, d in b["subs"] if s == "LVLO" and len(d) >= 8 for t in [traits(ix, remap(b, struct.unpack_from("<I", d, 4)[0]), depth + 1)] if t), None)
    acbs, t = field(b, "ACBS"), field(b, "TPLT")
    if t and acbs and len(acbs) >= 20 and struct.unpack_from("<H", acbs, 18)[0] & 1:
        return traits(ix, remap(b, struct.unpack("<I", t)[0]), depth + 1) or b
    return b


def race(ix: dict, g: int) -> str:
    b = traits(ix, g)
    b = b if b and field(b, "RNAM") else resolve(ix, g, "RNAM")
    r = ix["bases"].get(remap(b, struct.unpack("<I", field(b, "RNAM"))[0])) if b else None
    return (r or {}).get("edid") or "?"


def name(ix: dict, g: int) -> str:
    b = resolve(ix, g, "name")
    return b["name"] if b else race(ix, g)


def scripts(ix: dict, g: int, depth: int = 0) -> dict:
    """The scripts on an actor's base and down its templates and lists."""
    b = ix["bases"].get(g)
    if not b or depth > 12:
        return {}
    out = dict(b["vmad"])
    nexts = [remap(b, struct.unpack("<I", d)[0]) for s, d in b["subs"] if s == "TPLT"]
    if b["sig"] == "LVLN":
        nexts = [remap(b, struct.unpack_from("<I", d, 4)[0]) for s, d in b["subs"] if s == "LVLO" and len(d) >= 8][:1]
    for n in nexts:
        for k, v in scripts(ix, n, depth + 1).items():
            out.setdefault(k, v)
    return out


def hostile(ix: dict, g: int) -> bool:
    """Its record's aggression is 1 or more (attacks on sight)."""
    b = resolve(ix, g, "AIDT")
    seen = 0
    while b and seen < 12:
        acbs = field(b, "ACBS")
        t = field(b, "TPLT")
        if acbs and len(acbs) >= 20 and t and struct.unpack_from("<H", acbs, 18)[0] & 0x10:   # takes its AI data from its template
            b, seen = resolve(ix, remap(b, struct.unpack("<I", t)[0]), "AIDT"), seen + 1
            continue
        return field(b, "AIDT")[0] >= 1
    return False


def packages(ix: dict, g: int) -> list[str]:
    b = resolve(ix, g, "PKID")
    return [(ix["bases"].get(remap(b, struct.unpack("<I", d)[0])) or {}).get("edid") or "?" for s, d in b["subs"] if s == "PKID"] if b else []


def spot(e: str) -> str:
    return next((t for r, t in _S if r.search(e)), "")


def state(ix: dict, refs: dict, r: dict) -> tuple[str, str, int | None]:
    """(what, where, the ref he waits on): what is dead, ambush, asleep, patrol, seated or ''."""
    if r.get("dead"):
        return "dead", "", None
    B = ix["bases"]
    links = r.get("links", ())
    plain = [t for k, t in links if not k]
    bases = [(t, (B.get(refs[t]["base"]) or {}).get("edid") or "") for t in plain if t in refs]
    s = {**scripts(ix, r["base"]), **r.get("vmad", {})}
    if any(AMBUSH.search(k) for k in s) and (r.get("act") or any(spot(e) and "standing" not in spot(e) for _, e in bases)):
        for t, e in bases:
            if spot(e):
                return "ambush", spot(e), t
        return "ambush", "standing at a spot", None
    for t, e in bases:
        if re.search(r"bed(roll)?|Hammock", e, re.I):
            return "asleep", "in a bed", t
    pk = " ".join(packages(ix, r["base"]))
    if re.search(r"sleep", pk, re.I) and not bases:
        return "asleep", "by his package", None
    if bases:
        t, n = bases[0][0], 0
        seen = set()
        while t in refs and t not in seen and n < 40:
            seen.add(t)
            nx = [q for k, q in refs[t].get("links", ()) if not k and q in refs]
            if not nx:
                break
            t, n = nx[0], n + 1
        if n >= 1:
            return "patrol", f"{len(seen)} stops", bases[0][0]
        b = B.get(refs[bases[0][0]]["base"]) or {}
        if b.get("sig") == "FURN":
            return "seated", b.get("name") or b.get("edid"), bases[0][0]
    return "", "", None


def foe(ix: dict, refs: dict, r: dict) -> bool:
    """A living creature the player fights: hostile by its factions or nature, waiting in ambush, or marked as the boss."""
    if r["sig"] != "ACHR" or r.get("dead"):
        return False
    boss = any("boss" == ((ix["bases"].get(x) or {}).get("edid") or "").lower() for x in r.get("lrt", ()))
    st = state(ix, refs, r)[0]
    return st != "dead" and (hostile(ix, r["base"]) or st == "ambush" or boss)
